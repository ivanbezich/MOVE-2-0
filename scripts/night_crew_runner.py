"""Deterministic whitelisted Night Crew runner for MOVE off-hours maintenance.

Executes strictly report-only catalog checks from docs/operational/off-hours-maintenance.md,
writes workbench/outputs/MORNING_BRIEF.md, and retains the last 14 run records under
continuity/.mc-local/night-crew/history/.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

MAX_HISTORY = 14
RUN_ID_RE = re.compile(r"^[0-9]{8}-[0-9]{6}Z$")
DAYS_OF_WEEK: tuple[str, ...] = ("mon", "tue", "wed", "thu", "fri", "sat", "sun")
TIME_HHMM_RE = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)$")

LANE_TO_POOL: dict[str, str] = {
    "r0_script": "r0_cpu",
    "ollama_local": "local_vram",
    "ollama_oracle": "oracle_cpu",
    "harness_hermes": "cloud_quota",
    "harness_codex": "cloud_quota",
    "harness_antigravity": "cloud_quota",
}

DEFAULT_SCHEDULER: dict[str, Any] = {
    "timezone": "local",
    "quiet_hours_start": "00:00",
    "quiet_hours_end": "06:00",
    "min_cooldown_gap_min": 15,
}

FREQUENCY_HOURS: dict[str, int | None] = {
    "every_6h": 6,
    "daily": 24,
    "weekly": 168,
    "manual": None,
}

CATALOG: list[dict[str, Any]] = [
    {
        "task_id": "contracts-strict",
        "title": "Contract & Hygiene Check",
        "description": "Run verify_move_contracts.py --strict to catch schema, registry parity, or secret-scan regressions.",
        "command_display": "py -3 -B scripts/verify_move_contracts.py --root . --strict",
        "kind": "subprocess",
        "default_lane": "r0_script",
        "default_pool": "r0_cpu",
        "estimated_duration_min": 5,
    },
    {
        "task_id": "docs-staleness",
        "title": "Docs Staleness Audit",
        "description": "Run docs_staleness.py to flag stale living docs against docs/catalog.yaml.",
        "command_display": "py -3 -B scripts/docs_staleness.py --catalog docs/catalog.yaml --root .",
        "kind": "subprocess",
        "default_lane": "r0_script",
        "default_pool": "r0_cpu",
        "estimated_duration_min": 5,
    },
    {
        "task_id": "ai-bus-peek",
        "title": "AI Bus Intake Peek",
        "description": "Run ai_bus.py intake-check to surface pending remote or staged AI Bus items.",
        "command_display": "py -3 -B scripts/ai_bus.py intake-check --workspace-descriptor workspaces/descriptors/ivan-bezich.yaml --allow-unconfigured",
        "kind": "subprocess",
        "default_lane": "r0_script",
        "default_pool": "r0_cpu",
        "estimated_duration_min": 5,
    },
    {
        "task_id": "ollama-triage",
        "title": "Ollama Cooldown Batch Triage",
        "description": "Summarize done/failed/queued jobs from ~/.gemini/ollama-jobs/queue.json so failed jobs never go silent.",
        "command_display": "~/.gemini/ollama-jobs/queue.json (read-only)",
        "kind": "builtin",
        "default_lane": "r0_script",
        "default_pool": "r0_cpu",
        "estimated_duration_min": 5,
    },
    {
        "task_id": "quarantine-prep",
        "title": "Quarantine Seal Audit Prep",
        "description": "Read-only scan of continuity/quarantine/*.json for pending_audit seals awaiting daytime harvest.",
        "command_display": "continuity/quarantine/*.json (read-only)",
        "kind": "builtin",
        "default_lane": "r0_script",
        "default_pool": "r0_cpu",
        "estimated_duration_min": 5,
    },
    {
        "task_id": "ollama-cooldown-batch",
        "title": "Ollama Cooldown Batch",
        "description": "Report-only inspect local Ollama cooldown queue & RUN_SUMMARY.md readiness (local_vram pool).",
        "command_display": "~/.gemini/ollama-jobs/queue.json (report-only batch summary)",
        "kind": "llm",
        "default_lane": "ollama_local",
        "default_pool": "local_vram",
        "estimated_duration_min": 20,
    },
    {
        "task_id": "hermes-overnight-review",
        "title": "Hermes Overnight Review",
        "description": "Report-only Hermes CLI readiness & overnight continuity/brief digest (cloud_quota pool; graceful WARN if offline).",
        "command_display": "hermes --version / read-only overnight digest",
        "kind": "llm",
        "default_lane": "harness_hermes",
        "default_pool": "cloud_quota",
        "estimated_duration_min": 15,
    },
    {
        "task_id": "system-audit-preflight",
        "title": "System Optimization Pre-Flight",
        "description": "Run read-only 0-token system_audit_preflight.py to track always-on tax, skill mirror parity, untracked hygiene, and stale worktrees.",
        "command_display": "py -3 -B scripts/system_audit_preflight.py --root . --json",
        "kind": "subprocess",
        "default_lane": "r0_script",
        "default_pool": "r0_cpu",
        "estimated_duration_min": 5,
    },
]

CATALOG_BY_ID: dict[str, dict[str, Any]] = {item["task_id"]: item for item in CATALOG}


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(raw: str | None) -> datetime | None:
    if not raw:
        return None
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(timezone.utc)
    except ValueError:
        return None


def night_crew_dir(root: Path) -> Path:
    return root / "continuity" / ".mc-local" / "night-crew"


def config_path(root: Path) -> Path:
    return night_crew_dir(root) / "config.json"


def history_dir(root: Path) -> Path:
    return night_crew_dir(root) / "history"


def brief_path(root: Path) -> Path:
    return root / "workbench" / "outputs" / "MORNING_BRIEF.md"


def default_config(now: datetime | None = None) -> dict[str, Any]:
    ts = utc_iso(now or utc_now())
    return {
        "schema_version": "2.0",
        "updated_at": ts,
        "scheduler": dict(DEFAULT_SCHEDULER),
        "tasks": {
            item["task_id"]: {
                "enabled": True,
                "frequency": "daily",
                "preferred_time": None,
                "days_of_week": list(DAYS_OF_WEEK),
                "lane": item["default_lane"],
                "pool": item["default_pool"],
                "estimated_duration_min": int(item["estimated_duration_min"]),
                "local_profile_hint": None,
                "last_run_at": None,
                "last_status": None,
            }
            for item in CATALOG
        },
    }


def _normalize_days(raw: Any) -> list[str] | None:
    if not isinstance(raw, list) or not raw:
        return None
    seen = {str(d).strip().lower() for d in raw}
    if not seen.issubset(DAYS_OF_WEEK):
        return None
    return [d for d in DAYS_OF_WEEK if d in seen]


def _merge_scheduler(raw_sched: Any) -> dict[str, Any]:
    sched = dict(DEFAULT_SCHEDULER)
    if not isinstance(raw_sched, dict):
        return sched
    tz = raw_sched.get("timezone")
    if tz in ("local", "utc"):
        sched["timezone"] = tz
    for key in ("quiet_hours_start", "quiet_hours_end"):
        val = raw_sched.get(key)
        if isinstance(val, str) and TIME_HHMM_RE.match(val):
            sched[key] = val
    gap = raw_sched.get("min_cooldown_gap_min")
    if isinstance(gap, int) and not isinstance(gap, bool) and 0 <= gap <= 120:
        sched["min_cooldown_gap_min"] = gap
    return sched


def load_config(root: Path) -> dict[str, Any]:
    cfg_file = config_path(root)
    base = default_config()
    if not cfg_file.is_file():
        return base
    try:
        raw = json.loads(cfg_file.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return base
    if not isinstance(raw, dict):
        return base

    tasks_raw = raw.get("tasks") if isinstance(raw.get("tasks"), dict) else {}
    merged_tasks: dict[str, dict[str, Any]] = {}
    for item in CATALOG:
        tid = item["task_id"]
        entry = tasks_raw.get(tid) if isinstance(tasks_raw.get(tid), dict) else {}
        freq = entry.get("frequency", "daily")
        if freq not in FREQUENCY_HOURS:
            freq = "daily"
        pref_time = entry.get("preferred_time")
        if not isinstance(pref_time, str) or not TIME_HHMM_RE.match(pref_time):
            pref_time = None
        days = _normalize_days(entry.get("days_of_week")) or list(DAYS_OF_WEEK)
        lane = entry.get("lane", item["default_lane"])
        if not isinstance(lane, str) or lane not in LANE_TO_POOL:
            lane = str(item["default_lane"])
        pool = LANE_TO_POOL[lane]
        dur = entry.get("estimated_duration_min", item["estimated_duration_min"])
        if not isinstance(dur, int) or isinstance(dur, bool) or not (1 <= dur <= 180):
            dur = int(item["estimated_duration_min"])
        hint = entry.get("local_profile_hint")
        if not isinstance(hint, str) or not hint.strip() or len(hint.strip()) > 64:
            hint = None
        else:
            hint = hint.strip()
        merged_tasks[tid] = {
            "enabled": bool(entry.get("enabled", True)),
            "frequency": freq,
            "preferred_time": pref_time,
            "days_of_week": days,
            "lane": lane,
            "pool": pool,
            "estimated_duration_min": dur,
            "local_profile_hint": hint,
            "last_run_at": entry.get("last_run_at") if isinstance(entry.get("last_run_at"), str) else None,
            "last_status": entry.get("last_status") if isinstance(entry.get("last_status"), str) else None,
        }
    return {
        "schema_version": "2.0",
        "updated_at": raw.get("updated_at") if isinstance(raw.get("updated_at"), str) else base["updated_at"],
        "scheduler": _merge_scheduler(raw.get("scheduler")),
        "tasks": merged_tasks,
    }


def save_config(
    root: Path,
    tasks_update: dict[str, Any],
    now: datetime | None = None,
    *,
    scheduler_update: dict[str, Any] | None = None,
) -> dict[str, Any]:
    if not isinstance(tasks_update, dict):
        raise ValueError("tasks must be an object.")
    current = load_config(root)
    if scheduler_update is not None:
        if not isinstance(scheduler_update, dict):
            raise ValueError("scheduler must be an object.")
        sched = current["scheduler"]
        if "timezone" in scheduler_update:
            tz = str(scheduler_update["timezone"]).strip().lower()
            if tz not in ("local", "utc"):
                raise ValueError(f"Invalid timezone '{tz}'. Allowed: local, utc.")
            sched["timezone"] = tz
        for key in ("quiet_hours_start", "quiet_hours_end"):
            if key in scheduler_update:
                val = str(scheduler_update[key]).strip()
                if not TIME_HHMM_RE.match(val):
                    raise ValueError(f"Invalid {key} '{val}'. Expected HH:MM.")
                sched[key] = val
        if "min_cooldown_gap_min" in scheduler_update:
            gap = scheduler_update["min_cooldown_gap_min"]
            if not isinstance(gap, int) or isinstance(gap, bool) or not (0 <= gap <= 120):
                raise ValueError("min_cooldown_gap_min must be an integer between 0 and 120.")
            sched["min_cooldown_gap_min"] = gap

    tasks = current["tasks"]
    for tid, patch in tasks_update.items():
        if tid not in CATALOG_BY_ID:
            raise ValueError(f"Unknown Night Crew task_id: '{tid}'")
        if not isinstance(patch, dict):
            raise ValueError(f"Task config for '{tid}' must be an object.")
        if "enabled" in patch:
            tasks[tid]["enabled"] = bool(patch["enabled"])
        if "frequency" in patch:
            freq = str(patch["frequency"])
            if freq not in FREQUENCY_HOURS:
                raise ValueError(f"Invalid frequency '{freq}' for '{tid}'. Allowed: {list(FREQUENCY_HOURS)}")
            tasks[tid]["frequency"] = freq
        if "preferred_time" in patch:
            pref = patch["preferred_time"]
            if pref is None or pref == "":
                tasks[tid]["preferred_time"] = None
            elif isinstance(pref, str) and TIME_HHMM_RE.match(pref.strip()):
                tasks[tid]["preferred_time"] = pref.strip()
            else:
                raise ValueError(f"Invalid preferred_time '{pref}' for '{tid}'. Expected HH:MM or null.")
        if "days_of_week" in patch:
            norm_days = _normalize_days(patch["days_of_week"])
            if norm_days is None:
                raise ValueError(f"Invalid days_of_week for '{tid}'. Expected non-empty subset of {list(DAYS_OF_WEEK)}.")
            tasks[tid]["days_of_week"] = norm_days
        if "lane" in patch:
            lane = str(patch["lane"]).strip()
            if lane not in LANE_TO_POOL:
                raise ValueError(f"Invalid lane '{lane}' for '{tid}'. Allowed: {list(LANE_TO_POOL)}")
            tasks[tid]["lane"] = lane
            tasks[tid]["pool"] = LANE_TO_POOL[lane]
        if "estimated_duration_min" in patch:
            dur = patch["estimated_duration_min"]
            if not isinstance(dur, int) or isinstance(dur, bool) or not (1 <= dur <= 180):
                raise ValueError(f"Invalid estimated_duration_min '{dur}' for '{tid}'. Expected 1..180.")
            tasks[tid]["estimated_duration_min"] = dur
        if "local_profile_hint" in patch:
            hint = patch["local_profile_hint"]
            if hint is None or hint == "":
                tasks[tid]["local_profile_hint"] = None
            elif isinstance(hint, str) and len(hint.strip()) <= 64:
                tasks[tid]["local_profile_hint"] = hint.strip()
            else:
                raise ValueError(f"Invalid local_profile_hint for '{tid}'. Expected string <= 64 chars or null.")

    current["updated_at"] = utc_iso(now or utc_now())
    _write_config_raw(root, current)
    return current


def _write_config_raw(root: Path, cfg: dict[str, Any]) -> None:
    cfg_file = config_path(root)
    cfg_file.parent.mkdir(parents=True, exist_ok=True)
    cfg_file.write_text(json.dumps(cfg, indent=2) + "\n", encoding="utf-8")


def is_task_due(task_cfg: dict[str, Any], now: datetime, *, timezone_mode: str = "local") -> bool:
    if not task_cfg.get("enabled"):
        return False
    freq = str(task_cfg.get("frequency") or "daily")
    hours = FREQUENCY_HOURS.get(freq)
    if hours is None:
        return False
    now_ref = now.astimezone(timezone.utc) if timezone_mode == "utc" else now.astimezone()
    days = task_cfg.get("days_of_week")
    if isinstance(days, list) and days:
        if DAYS_OF_WEEK[now_ref.weekday()] not in days:
            return False
    pref_time = task_cfg.get("preferred_time")
    if isinstance(pref_time, str):
        m = TIME_HHMM_RE.match(pref_time)
        if m and (now_ref.hour, now_ref.minute) < (int(m.group(1)), int(m.group(2))):
            return False
    last_dt = parse_iso(task_cfg.get("last_run_at"))
    if last_dt is None:
        return True
    return (now.astimezone(timezone.utc) - last_dt) >= timedelta(hours=hours)


def _maybe_skeletonize_log(text: str, workspace: Path, threshold: int = 16 * 1024) -> str:
    if len(text.encode("utf-8")) <= threshold:
        return text
    slicer = Path(__file__).resolve().parent / "artifact_slicer.py"
    if not slicer.is_file():
        return text
    try:
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                str(slicer),
                "skeletonize",
                "--input",
                "-",
                "--format",
                "log",
                "--workspace",
                str(workspace),
                "--threshold",
                str(threshold),
            ],
            input=text,
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=5,
            check=False,
        )
        if proc.returncode == 0 and "[ARTIFACT_SKELETON " in proc.stdout:
            return proc.stdout.strip()
    except (subprocess.TimeoutExpired, OSError):
        pass
    return text


def _run_subprocess(
    cmd: list[str], cwd: Path, timeout: int = 120, *, skeletonize: bool = True
) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        combined = "\n".join(part for part in (proc.stdout.strip(), proc.stderr.strip()) if part)
        return proc.returncode, (_maybe_skeletonize_log(combined, cwd) if skeletonize else combined)
    except subprocess.TimeoutExpired:
        return 124, f"Timed out after {timeout}s"
    except OSError as exc:
        return 1, f"OS error: {exc}"


def _first_meaningful_line(output: str, fallback: str) -> str:
    lines = [ln.strip() for ln in output.splitlines() if ln.strip()]
    if not lines:
        return fallback
    return lines[-1][:220]


def _execute_task(root: Path, task_id: str, ollama_queue_path: Path | None = None) -> dict[str, Any]:
    started = utc_now()
    if task_id == "contracts-strict":
        rc, out = _run_subprocess(
            [sys.executable, "-B", "scripts/verify_move_contracts.py", "--root", str(root), "--strict"],
            cwd=root,
        )
        status = "PASS" if rc == 0 else "FAIL"
        summary = "Strict contracts passed" if rc == 0 else _first_meaningful_line(out, f"exit={rc}")
    elif task_id == "docs-staleness":
        script = root / "scripts" / "docs_staleness.py"
        catalog = root / "docs" / "catalog.yaml"
        if not script.is_file() or not catalog.is_file():
            status, summary, out = "WARN", "scripts/docs_staleness.py or docs/catalog.yaml not found", ""
        else:
            rc, out = _run_subprocess(
                [sys.executable, "-B", str(script), "--catalog", str(catalog), "--root", str(root)],
                cwd=root,
                skeletonize=False,
            )
            if rc == 0:
                try:
                    report = json.loads(out)
                except json.JSONDecodeError:
                    report = None
                if isinstance(report, dict):
                    checked_n = int(report.get("entries_checked", 0))
                    counts = report.get("summary_counts") if isinstance(report.get("summary_counts"), dict) else {}
                    stale_n = int(counts.get("stale", len(report.get("stale_docs") or [])))
                    unver_n = int(counts.get("unverified", len(report.get("unverified") or [])))
                    fresh_n = int(counts.get("fresh", max(0, checked_n - stale_n - unver_n)))
                    if stale_n == 0 and unver_n == 0:
                        status = "PASS"
                        summary = f"checked={checked_n} stale=0 fresh={fresh_n}"
                    else:
                        status = "WARN"
                        summary = f"checked={checked_n} stale={stale_n} unverified={unver_n}"
                else:
                    status = "PASS"
                    summary = _first_meaningful_line(out, "All tracked docs fresh")
            else:
                status = "WARN"
                summary = _first_meaningful_line(out, f"Stale docs or exit={rc}")
    elif task_id == "ai-bus-peek":
        script = root / "scripts" / "ai_bus.py"
        desc = root / "workspaces" / "descriptors" / "ivan-bezich.yaml"
        if not script.is_file() or not desc.is_file():
            status, summary, out = "WARN", "ai_bus.py or workspace descriptor missing", ""
        else:
            rc, out = _run_subprocess(
                [
                    sys.executable,
                    "-B",
                    str(script),
                    "intake-check",
                    "--workspace-descriptor",
                    str(desc),
                    "--allow-unconfigured",
                ],
                cwd=root,
            )
            status = "PASS" if rc == 0 else "WARN"
            summary = _first_meaningful_line(out, f"exit={rc}")
    elif task_id == "ollama-triage":
        q_path = ollama_queue_path or (Path.home() / ".gemini" / "ollama-jobs" / "queue.json")
        out = ""
        if not q_path.is_file():
            status = "WARN"
            summary = f"No queue file at {q_path}"
        else:
            try:
                data = json.loads(q_path.read_text(encoding="utf-8"))
                jobs = data.get("jobs", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
                counts = {"done": 0, "failed": 0, "queued": 0, "running": 0}
                for job in jobs:
                    if isinstance(job, dict):
                        st = str(job.get("status", "")).lower()
                        if st in counts:
                            counts[st] += 1
                status = "WARN" if counts["failed"] > 0 else "PASS"
                summary = f"done={counts['done']} fail={counts['failed']} queued={counts['queued']}"
            except (OSError, json.JSONDecodeError) as exc:
                status = "FAIL"
                summary = f"Failed reading Ollama queue: {exc}"
    elif task_id == "quarantine-prep":
        q_dir = root / "continuity" / "quarantine"
        out = ""
        if not q_dir.is_dir():
            status = "PASS"
            summary = "pending=0 (no quarantine dir)"
        else:
            pending: list[str] = []
            for p in sorted(q_dir.glob("*.json")):
                try:
                    seal = json.loads(p.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    continue
                if isinstance(seal, dict) and (seal.get("harvest_status") or seal.get("status")) == "pending_audit":
                    pending.append(str(seal.get("session_id") or p.stem))
            status = "WARN" if len(pending) >= 3 else "PASS"
            sessions_str = ", ".join(pending[:6]) + ("..." if len(pending) > 6 else "")
            summary = f"pending={len(pending)}" + (f" ({sessions_str})" if pending else "")
    elif task_id == "ollama-cooldown-batch":
        q_path = ollama_queue_path or (Path.home() / ".gemini" / "ollama-jobs" / "queue.json")
        run_summary = q_path.parent / "RUN_SUMMARY.md"
        out = ""
        if not q_path.is_file():
            status = "WARN"
            summary = f"No cooldown queue at {q_path}"
        else:
            try:
                data = json.loads(q_path.read_text(encoding="utf-8"))
                jobs = data.get("jobs", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
                counts = {"done": 0, "failed": 0, "queued": 0, "running": 0}
                for job in jobs:
                    if isinstance(job, dict):
                        st = str(job.get("status", "")).lower()
                        if st in counts:
                            counts[st] += 1
                has_summary = "yes" if run_summary.is_file() else "no"
                status = "WARN" if counts["failed"] > 0 or counts["queued"] > 0 else "PASS"
                summary = f"queued={counts['queued']} done={counts['done']} fail={counts['failed']} summary={has_summary}"
            except (OSError, json.JSONDecodeError) as exc:
                status = "FAIL"
                summary = f"Failed reading cooldown batch queue: {exc}"
    elif task_id == "hermes-overnight-review":
        hermes_bin = shutil.which("hermes")
        out = ""
        if not hermes_bin:
            status = "WARN"
            summary = "hermes CLI not on PATH (skipped)"
        else:
            rc, out = _run_subprocess([hermes_bin, "--version"], cwd=root, timeout=15)
            ver = _first_meaningful_line(out, f"exit={rc}")
            if rc == 0:
                status = "PASS"
                summary = f"hermes reachable ({ver}); report-only overnight lane ready"
            else:
                status = "WARN"
                summary = f"hermes probe failed ({ver})"
    elif task_id == "system-audit-preflight":
        script = root / "scripts" / "system_audit_preflight.py"
        if not script.is_file():
            status, summary, out = "WARN", "scripts/system_audit_preflight.py not found", ""
        else:
            rc, out = _run_subprocess(
                [sys.executable, "-B", str(script), "--root", str(root), "--json"],
                cwd=root,
                skeletonize=False,
            )
            if rc != 0:
                status = "FAIL"
                summary = _first_meaningful_line(out, f"exit={rc}")
            else:
                try:
                    report = json.loads(out)
                except json.JSONDecodeError:
                    report = None
                if isinstance(report, dict):
                    tax = report.get("always_on_tax") if isinstance(report.get("always_on_tax"), dict) else {}
                    parity = report.get("skill_parity") if isinstance(report.get("skill_parity"), dict) else {}
                    hygiene = report.get("repo_hygiene") if isinstance(report.get("repo_hygiene"), dict) else {}
                    over_250 = len(tax.get("descriptions_over_250_chars") or [])
                    parity_ok = bool(parity.get("ok", True))
                    missing_m = len(parity.get("missing_in_agents_skills") or [])
                    drifted_m = len(parity.get("drifted_mirrors") or [])
                    skills_n = int(tax.get("skill_count", parity.get("checked_skills", 0)))
                    untracked_n = int(hygiene.get("untracked_total", 0))
                    worktrees_n = len(hygiene.get("worktrees") or [])
                    legacy_bp_n = len(hygiene.get("blueprints_referencing_legacy_sync_tower") or [])
                    status = "WARN" if (not parity_ok or over_250 > 0) else "PASS"
                    parity_label = "ok" if parity_ok else f"drift({missing_m}m/{drifted_m}d)"
                    summary = (
                        f"skills={skills_n} parity={parity_label} desc>250={over_250} "
                        f"untracked={untracked_n} worktrees={worktrees_n} legacy_bp={legacy_bp_n}"
                    )
                else:
                    status = "PASS"
                    summary = _first_meaningful_line(out, "system_audit_preflight passed")
    else:
        raise ValueError(f"Unknown task_id: '{task_id}'")

    finished = utc_now()
    duration_ms = max(0, int((finished - started).total_seconds() * 1000))
    return {
        "task_id": task_id,
        "title": CATALOG_BY_ID[task_id]["title"],
        "status": status,
        "summary": summary,
        "duration_ms": duration_ms,
        "output_tail": "\n".join(out.splitlines()[-15:]) if out else "",
    }


def _compute_overall_status(results: list[dict[str, Any]]) -> str:
    statuses = {r["status"] for r in results}
    if "FAIL" in statuses:
        return "FAIL"
    if "WARN" in statuses:
        return "WARN"
    return "PASS"


def render_morning_brief(run_record: dict[str, Any]) -> str:
    lines = [
        "# Morning Brief",
        "",
        f"- **Run ID:** `{run_record['run_id']}`",
        f"- **Run Timestamp:** {run_record['ran_at']}",
        f"- **Overall Status:** {run_record['overall_status']}",
        "",
        "| Check | Status | Summary / First Error |",
        "| :--- | :--- | :--- |",
    ]
    followups: list[str] = []
    for res in run_record["results"]:
        safe_summary = str(res["summary"]).replace("|", "\\|").replace("\n", " ")
        lines.append(f"| {res['title']} | {res['status']} | {safe_summary} |")
        if res["status"] in {"FAIL", "WARN"}:
            followups.append(f"- **{res['title']} ({res['status']}):** {res['summary']}")

    lines.extend(["", "## Recommended Daytime Follow-ups"])
    if followups:
        lines.extend(followups)
    else:
        lines.append("- None — all executed checks passed cleanly.")
    lines.append("")
    return "\n".join(lines)


def _prune_history(h_dir: Path, keep: int = MAX_HISTORY) -> None:
    if not h_dir.is_dir():
        return
    files = sorted(h_dir.glob("*.json"), key=lambda p: p.name, reverse=True)
    for old_file in files[keep:]:
        try:
            old_file.unlink()
        except OSError:
            pass


def list_history(root: Path, limit: int = MAX_HISTORY) -> list[dict[str, Any]]:
    h_dir = history_dir(root)
    if not h_dir.is_dir():
        return []
    entries: list[dict[str, Any]] = []
    for p in sorted(h_dir.glob("*.json"), key=lambda f: f.name, reverse=True)[:limit]:
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            continue
        if isinstance(data, dict):
            entries.append(data)
    return entries


def read_history_run(root: Path, run_id: str) -> dict[str, Any]:
    if not RUN_ID_RE.match(run_id):
        raise ValueError(f"Invalid run_id '{run_id}'")
    target = history_dir(root) / f"{run_id}.json"
    if not target.is_file():
        raise FileNotFoundError(f"Night Crew run not found: {run_id}")
    return json.loads(target.read_text(encoding="utf-8"))


def run_night_crew(
    root: Path,
    *,
    force: bool = False,
    task_ids: list[str] | None = None,
    now: datetime | None = None,
    ollama_queue_path: Path | None = None,
) -> dict[str, Any]:
    root = root.resolve()
    run_dt = (now or utc_now()).astimezone(timezone.utc)
    cfg = load_config(root)
    tasks_cfg = cfg["tasks"]

    if task_ids is not None:
        for tid in task_ids:
            if tid not in CATALOG_BY_ID:
                raise ValueError(f"Unknown Night Crew task_id: '{tid}'")
        target_ids = [tid for tid in task_ids]
    else:
        target_ids = [item["task_id"] for item in CATALOG]

    results: list[dict[str, Any]] = []
    tz_mode = str((cfg.get("scheduler") or {}).get("timezone") or "local")
    for tid in target_ids:
        t_cfg = tasks_cfg[tid]
        should_run = force or (task_ids is not None) or is_task_due(t_cfg, run_dt, timezone_mode=tz_mode)
        if not should_run:
            results.append(
                {
                    "task_id": tid,
                    "title": CATALOG_BY_ID[tid]["title"],
                    "status": "SKIPPED",
                    "summary": f"Not due (enabled={t_cfg['enabled']}, frequency={t_cfg['frequency']})",
                    "duration_ms": 0,
                    "output_tail": "",
                }
            )
            continue
        res = _execute_task(root, tid, ollama_queue_path=ollama_queue_path)
        results.append(res)
        t_cfg["last_run_at"] = utc_iso(run_dt)
        t_cfg["last_status"] = res["status"]

    run_id = run_dt.strftime("%Y%m%d-%H%M%SZ")
    run_record: dict[str, Any] = {
        "run_id": run_id,
        "ran_at": utc_iso(run_dt),
        "force": force,
        "overall_status": _compute_overall_status(results),
        "results": results,
    }

    b_path = brief_path(root)
    has_executed = any(r["status"] != "SKIPPED" for r in results)
    if has_executed or not b_path.is_file():
        brief_md = render_morning_brief(run_record)
        b_path.parent.mkdir(parents=True, exist_ok=True)
        b_path.write_text(brief_md, encoding="utf-8")

    h_dir = history_dir(root)
    h_dir.mkdir(parents=True, exist_ok=True)
    (h_dir / f"{run_id}.json").write_text(json.dumps(run_record, indent=2) + "\n", encoding="utf-8")
    _prune_history(h_dir, keep=MAX_HISTORY)

    cfg["updated_at"] = utc_iso(run_dt)
    _write_config_raw(root, cfg)
    return run_record


def main() -> int:
    parser = argparse.ArgumentParser(description="Run whitelisted MOVE Night Crew maintenance checks.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Path to MOVE workspace root")
    parser.add_argument("--force", action="store_true", help="Run all enabled tasks regardless of cadence")
    parser.add_argument("--task-id", action="append", dest="task_ids", help="Run specific whitelisted task ID(s)")
    parser.add_argument("--json", action="store_true", help="Print JSON run record")
    args = parser.parse_args()

    record = run_night_crew(args.root, force=args.force, task_ids=args.task_ids)
    if args.json:
        print(json.dumps(record, indent=2))
    else:
        print(f"NIGHT_CREW {record['run_id']}: overall={record['overall_status']} brief=workbench/outputs/MORNING_BRIEF.md")
        for res in record["results"]:
            print(f"  - [{res['status']}] {res['task_id']}: {res['summary']}")
    return 1 if record["overall_status"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main())
