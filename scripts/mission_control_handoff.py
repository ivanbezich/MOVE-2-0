#!/usr/bin/env python3
"""Deterministic auto-numbered session handoff generator for MOVE.

Creates workbench/outputs/HANDOFF_S-XXX_<slug>.md using the everyday continuity
protocol, increments session_count in continuity/pickup.yaml while preserving
existing source links, and optionally recompiles the Mission Control snapshot.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
from typing import Any

import yaml

if __package__:
    from .delegation_telemetry import check_delegation_compliance, default_runtime_dir
    from .mission_control_storage import (
        atomic_write_exclusive,
        replace_bytes,
        resolve_common_root,
        shared_mc_local_dir,
        workspace_lock,
    )
else:
    from delegation_telemetry import check_delegation_compliance, default_runtime_dir
    from mission_control_storage import (
        atomic_write_exclusive,
        replace_bytes,
        resolve_common_root,
        shared_mc_local_dir,
        workspace_lock,
    )

HANDOFF_NUM_RE = re.compile(r"^HANDOFF_S-(\d+)(?:_|\.)")
SEAL_NUM_RE = re.compile(r"^S-(\d+)\.json$")
SESSION_ID_RE = re.compile(r"^S-(\d+)$")
VALID_SESSION_MODES = ("read_only", "writer", "worktree")
VALID_SESSION_STATUSES = ("active", "awaiting_human", "closed")
DEFAULT_SESSION_TTL_SECONDS = 3600
GOVERNED_UNTRACKED_PREFIXES = (
    "capabilities/",
    "scripts/",
    "governance/",
    "config/",
    "docs/",
    "apps/",
)
BOOKKEEPING_EXACT_PATHS = {"continuity/pickup.yaml"}
BOOKKEEPING_PREFIXES = (
    "continuity/views/",
    "continuity/quarantine/",
    "continuity/.mc-local/",
)
SWEEPABLE_INBOX_STATUSES = {"closed", "promoted", "superseded"}
SWEEPABLE_INBOX_SUFFIXES = {".md", ".yaml", ".yml", ".json"}
SWEEP_EXCLUDED_PARTS = {".git", "node_modules", "__pycache__", ".venv", "dist", "ai-bus"}


def _extract_inbox_item_status(path: Path) -> str | None:
    """Return explicit frontmatter or top-level status for inbox items, never prose."""
    suffix = path.suffix.lower()
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return None

    data: Any = None
    if suffix == ".md":
        lines = raw.splitlines()
        if len(lines) < 3 or lines[0].strip() != "---":
            return None
        end_idx = None
        for idx in range(1, len(lines)):
            if lines[idx].strip() == "---":
                end_idx = idx
                break
        if end_idx is None:
            return None
        try:
            data = yaml.safe_load("\n".join(lines[1:end_idx]))
        except yaml.YAMLError:
            return None
    elif suffix in {".yaml", ".yml"}:
        try:
            data = yaml.safe_load(raw)
        except yaml.YAMLError:
            return None
    elif suffix == ".json":
        try:
            data = json.loads(raw)
        except (ValueError, json.JSONDecodeError):
            return None
    else:
        return None

    if not isinstance(data, dict):
        return None
    status = data.get("status")
    if not isinstance(status, str):
        return None
    cleaned = status.strip().lower()
    return cleaned or None


def _unique_archive_target(dest: Path) -> Path:
    if not dest.exists():
        return dest
    stem = dest.stem
    suffix = dest.suffix
    counter = 2
    while True:
        candidate = dest.with_name(f"{stem}_{counter}{suffix}")
        if not candidate.exists():
            return candidate
        counter += 1


def sweep_closed_workbench_inbox(root: Path, *, dry_run: bool = False) -> list[dict[str, str]]:
    """Move explicitly closed/promoted/superseded workbench/inbox files to workbench/outputs/archive."""
    root = root.resolve()
    inbox_dir = root / "workbench" / "inbox"
    if not inbox_dir.is_dir():
        return []

    inbox_resolved = inbox_dir.resolve()
    archive_dir = root / "workbench" / "outputs" / "archive"
    moved: list[dict[str, str]] = []

    for p in sorted(inbox_dir.rglob("*")):
        if p.is_symlink() or not p.is_file():
            continue
        try:
            resolved = p.resolve()
            rel = resolved.relative_to(inbox_resolved)
        except (OSError, ValueError):
            continue

        if any(part in SWEEP_EXCLUDED_PARTS for part in rel.parts):
            continue
        if resolved.suffix.lower() not in SWEEPABLE_INBOX_SUFFIXES:
            continue

        status = _extract_inbox_item_status(resolved)
        if status not in SWEEPABLE_INBOX_STATUSES:
            continue

        target = _unique_archive_target(archive_dir / rel)
        moved.append(
            {
                "from": f"workbench/inbox/{rel.as_posix()}",
                "to": f"workbench/outputs/archive/{target.relative_to(archive_dir).as_posix()}",
                "status": status,
            }
        )
        if not dry_run:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(resolved), str(target))
            parent = p.parent
            while parent != inbox_resolved and parent.is_dir():
                try:
                    if any(parent.iterdir()):
                        break
                    parent.rmdir()
                except OSError:
                    break
                parent = parent.parent

    return moved


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", value.strip().lower()).strip("_")
    return slug[:48] or "session"


def _git_short_sha(root: Path) -> str:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return out or "0000000"
    except (OSError, subprocess.CalledProcessError):
        return "0000000"


def _git_branch(root: Path) -> str:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "--abbrev-ref", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return out or "unknown"
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _utc_iso(dt: datetime | None = None) -> str:
    target = dt.astimezone(timezone.utc) if dt else _utc_now()
    return target.strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_iso(ts: str) -> datetime:
    if ts.endswith("Z"):
        ts = ts[:-1] + "+00:00"
    dt = datetime.fromisoformat(ts)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _active_sessions_dir(root: Path) -> Path:
    return shared_mc_local_dir(root) / "active-sessions"


def _session_events_path(root: Path) -> Path:
    return shared_mc_local_dir(root) / "session-events.jsonl"


def _load_session_record(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        raw = path.read_text(encoding="utf-8")
        if not raw.strip():
            return None
        data = json.loads(raw)
        return data if isinstance(data, dict) else None
    except (OSError, ValueError):
        return None


def _derive_live_status(record: dict[str, Any] | None, now: datetime | None = None) -> str:
    if not record or record.get("corrupt"):
        return "stale"
    status = str(record.get("status") or "").strip()
    if status == "closed":
        return "closed"
    if status == "awaiting_human":
        return "awaiting_human"
    if status != "active":
        return "stale"
    hb_raw = record.get("heartbeat_at")
    if not isinstance(hb_raw, str) or not hb_raw.strip():
        return "stale"
    try:
        hb = _parse_iso(hb_raw.strip())
    except ValueError:
        return "stale"
    ttl_raw = record.get("ttl_seconds", DEFAULT_SESSION_TTL_SECONDS)
    try:
        ttl = int(ttl_raw)
    except (TypeError, ValueError):
        ttl = DEFAULT_SESSION_TTL_SECONDS
    if ttl < 0:
        ttl = 0
    now_utc = now.astimezone(timezone.utc) if now else _utc_now()
    return "active" if (hb + timedelta(seconds=ttl)) >= now_utc else "stale"


def _parse_csv_arg(value: str | None) -> list[str] | None:
    if value is None:
        return None
    return [part.strip() for part in value.split(",") if part.strip()]


def _append_session_event_unlocked(
    root: Path,
    *,
    session_id: str,
    harness: str,
    event_type: str,
    sha: str | None = None,
    detail: str = "",
) -> dict[str, Any]:
    event_path = _session_events_path(root)
    event_path.parent.mkdir(parents=True, exist_ok=True)
    record = {
        "ts": _utc_iso(),
        "session_id": session_id,
        "harness": harness,
        "event_type": event_type,
        "sha": sha if sha is not None else _git_short_sha(root),
        "detail": detail,
    }
    line = (json.dumps(record, separators=(",", ":")) + "\n").encode("utf-8")
    with event_path.open("ab") as fh:
        fh.write(line)
        fh.flush()
    return record


def append_session_event(
    *,
    root: Path,
    session_id: str,
    harness: str,
    event_type: str,
    sha: str | None = None,
    detail: str = "",
) -> dict[str, Any]:
    """Append a live session event record to shared continuity/.mc-local/session-events.jsonl."""
    root = root.resolve()
    with workspace_lock(root, writer=True):
        return _append_session_event_unlocked(
            root,
            session_id=session_id,
            harness=harness,
            event_type=event_type,
            sha=sha,
            detail=detail,
        )


def list_active_sessions(
    root: Path,
    *,
    include_closed: bool = False,
    now: datetime | None = None,
) -> list[dict[str, Any]]:
    """List session claim records from shared active-sessions/*.json, tolerating corrupt files."""
    sessions_dir = _active_sessions_dir(root.resolve())
    if not sessions_dir.is_dir():
        return []
    now_utc = now.astimezone(timezone.utc) if now else _utc_now()
    entries: list[dict[str, Any]] = []
    for path in sorted(sessions_dir.glob("S-*.json")):
        if not SEAL_NUM_RE.match(path.name):
            continue
        data = _load_session_record(path)
        if data is None:
            entry: dict[str, Any] = {
                "session_id": path.stem,
                "status": "corrupt",
                "live_status": "stale",
                "corrupt": True,
                "error": "0-byte or corrupt JSON",
                "path": str(path),
            }
            entries.append(entry)
            continue
        rec = dict(data)
        rec.setdefault("session_id", path.stem)
        rec["live_status"] = _derive_live_status(rec, now=now_utc)
        rec["corrupt"] = False
        if not include_closed and rec["live_status"] == "closed":
            continue
        entries.append(rec)
    return entries


def _max_existing_active_session_num(root: Path) -> int:
    highest = 0
    sessions_dir = _active_sessions_dir(root)
    if not sessions_dir.is_dir():
        return 0
    for path in sessions_dir.glob("S-*.json"):
        match = SEAL_NUM_RE.match(path.name)
        if match:
            highest = max(highest, int(match.group(1)))
    return highest


def _git_commit_exists(root: Path, sha: str) -> bool:
    if not sha or sha in ("unknown", "0000000"):
        return False
    try:
        res = subprocess.run(
            ["git", "-C", str(root), "cat-file", "-e", f"{sha}^{{commit}}"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        return res.returncode == 0
    except OSError:
        return False


def _previous_seal_end_sha(root: Path) -> str | None:
    quarantine_dir = root / "continuity" / "quarantine"
    if not quarantine_dir.is_dir():
        return None
    best_num = -1
    best_path: Path | None = None
    for path in quarantine_dir.glob("S-*.json"):
        match = SEAL_NUM_RE.match(path.name)
        if not match:
            continue
        num = int(match.group(1))
        if num > best_num:
            best_num = num
            best_path = path
    if best_path is None:
        return None
    try:
        data = json.loads(best_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    end_sha = data.get("end_sha")
    if not isinstance(end_sha, str):
        return None
    end_sha = end_sha.strip()
    if not _git_commit_exists(root, end_sha):
        return None
    return end_sha


def _is_excluded_bookkeeping_path(rel_path: str) -> bool:
    norm = rel_path.replace("\\", "/").lstrip("./")
    if norm in BOOKKEEPING_EXACT_PATHS:
        return True
    if any(norm.startswith(prefix) for prefix in BOOKKEEPING_PREFIXES):
        return True
    if norm.startswith("workbench/outputs/HANDOFF_S-") and norm.endswith(".md"):
        return True
    return False


def _git_working_tree_touched_paths(root: Path) -> list[str]:
    if not (root / ".git").exists():
        return []
    touched: set[str] = set()
    try:
        diff_out = subprocess.check_output(
            ["git", "-C", str(root), "diff", "--name-only", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
        )
        for line in diff_out.splitlines():
            norm = line.strip().replace("\\", "/")
            if norm and not _is_excluded_bookkeeping_path(norm):
                touched.add(norm)
    except (OSError, subprocess.CalledProcessError):
        pass

    try:
        untracked_out = subprocess.check_output(
            ["git", "-C", str(root), "ls-files", "--others", "--exclude-standard"],
            stderr=subprocess.DEVNULL,
            text=True,
        )
        for line in untracked_out.splitlines():
            norm = line.strip().replace("\\", "/")
            if norm and not _is_excluded_bookkeeping_path(norm) and norm.startswith(GOVERNED_UNTRACKED_PREFIXES):
                touched.add(norm)
    except (OSError, subprocess.CalledProcessError):
        pass

    return sorted(touched)


def _git_touched_paths(root: Path, start_sha: str, end_sha: str) -> list[str]:
    if not start_sha or not end_sha or start_sha == end_sha:
        return []
    if start_sha in ("unknown", "0000000") or end_sha in ("unknown", "0000000"):
        return []
    try:
        out = subprocess.check_output(
            ["git", "-C", str(root), "diff", "--name-only", f"{start_sha}..{end_sha}"],
            stderr=subprocess.DEVNULL,
            text=True,
        )
        return [line.strip() for line in out.splitlines() if line.strip()]
    except (OSError, subprocess.CalledProcessError):
        return []


def _sha_matches(expected: str, actual: str) -> bool:
    exp = expected.strip().lower()
    act = actual.strip().lower()
    if not exp or not act:
        return False
    return act.startswith(exp) or exp.startswith(act)


def init_session(
    *,
    root: Path,
    harness: str,
    stream: str = "default",
    mode: str = "writer",
    conversation_id: str | None = None,
    handoff_ref: str | None = None,
    active_lead: str | None = None,
    active_items: list[str] | None = None,
    resource_claims: list[str] | None = None,
    ttl_seconds: int = DEFAULT_SESSION_TTL_SECONDS,
) -> dict[str, Any]:
    """Atomically reserve next S-XXX in shared active-sessions/ and update legacy session-start.json."""
    if mode not in VALID_SESSION_MODES:
        raise ValueError(f"Invalid session mode {mode!r}; expected one of {VALID_SESSION_MODES}")
    root = root.resolve()
    common_root = resolve_common_root(root)
    start_sha = _git_short_sha(root)
    branch = _git_branch(root)
    started_at = _utc_iso()
    stream_id = (stream or "default").strip() or "default"
    eff_ttl = int(ttl_seconds) if ttl_seconds is not None else DEFAULT_SESSION_TTL_SECONDS
    if eff_ttl < 0:
        eff_ttl = 0

    with workspace_lock(root, writer=True) as state:
        pickup_local = _load_pickup(root / "continuity" / "pickup.yaml")
        floor = _session_floor(root, pickup_local)
        if common_root != root:
            pickup_common = _load_pickup(common_root / "continuity" / "pickup.yaml")
            floor = max(floor, _session_floor(common_root, pickup_common))

        sessions_dir = _active_sessions_dir(root)
        sessions_dir.mkdir(parents=True, exist_ok=True)

        payload: dict[str, Any] | None = None
        for offset in range(1, 1000):
            nxt = floor + offset
            session_id = f"S-{nxt:03d}"
            dest = sessions_dir / f"{session_id}.json"
            candidate = {
                "session_id": session_id,
                "harness": harness,
                "conversation_id": conversation_id,
                "mode": mode,
                "stream": stream_id,
                "branch": branch,
                "worktree_path": str(root),
                "start_sha": start_sha,
                "handoff_ref": handoff_ref,
                "active_lead": active_lead,
                "active_items": list(active_items) if active_items else [],
                "resource_claims": list(resource_claims) if resource_claims else [],
                "started_at": started_at,
                "heartbeat_at": started_at,
                "ttl_seconds": eff_ttl,
                "status": "active",
            }
            try:
                atomic_write_exclusive(dest, (json.dumps(candidate, indent=2) + "\n").encode("utf-8"))
                payload = candidate
                break
            except FileExistsError:
                continue

        if payload is None:
            raise RuntimeError("Failed to allocate a unique session_id after 999 attempts")

        legacy_payload = {
            "session_id": payload["session_id"],
            "start_sha": start_sha,
            "started_at": started_at,
            "harness": harness,
            "stream": stream_id,
        }
        start_file = state / "session-start.json"
        replace_bytes(state, start_file, (json.dumps(legacy_payload, indent=2) + "\n").encode("utf-8"))

        _append_session_event_unlocked(
            root,
            session_id=payload["session_id"],
            harness=harness,
            event_type="started",
            sha=start_sha,
            detail=f"mode={mode} branch={branch}",
        )
    return payload


def update_session(
    *,
    root: Path,
    session_id: str,
    active_lead: str | None = None,
    active_items: list[str] | None = None,
    resource_claims: list[str] | None = None,
    handoff_ref: str | None = None,
    status: str | None = None,
    heartbeat: bool = False,
    ttl_seconds: int | None = None,
) -> dict[str, Any]:
    """Update fields and/or heartbeat on an existing shared active-sessions/<S-XXX>.json record."""
    if not SESSION_ID_RE.match(session_id or ""):
        raise ValueError(f"Invalid session_id {session_id!r}; expected S-XXX")
    if status is not None and status not in VALID_SESSION_STATUSES:
        raise ValueError(f"Invalid status {status!r}; expected one of {VALID_SESSION_STATUSES}")
    root = root.resolve()
    session_file = _active_sessions_dir(root) / f"{session_id}.json"

    with workspace_lock(root, writer=True) as state:
        record = _load_session_record(session_file)
        if record is None:
            raise FileNotFoundError(f"Active session record missing or corrupt: {session_file}")
        if active_lead is not None:
            record["active_lead"] = active_lead
        if active_items is not None:
            record["active_items"] = list(active_items)
        if resource_claims is not None:
            record["resource_claims"] = list(resource_claims)
        if handoff_ref is not None:
            record["handoff_ref"] = handoff_ref
        if status is not None:
            record["status"] = status
        if ttl_seconds is not None:
            record["ttl_seconds"] = max(0, int(ttl_seconds))
        if heartbeat or any(
            v is not None for v in (active_lead, active_items, resource_claims, handoff_ref, status, ttl_seconds)
        ):
            record["heartbeat_at"] = _utc_iso()

        replace_bytes(state, session_file, (json.dumps(record, indent=2) + "\n").encode("utf-8"))
        event_type = "closed" if status == "closed" else "updated"
        _append_session_event_unlocked(
            root,
            session_id=session_id,
            harness=str(record.get("harness") or "unknown"),
            event_type=event_type,
            sha=_git_short_sha(root),
            detail=f"status={record.get('status')}",
        )
        result = dict(record)
        result["live_status"] = _derive_live_status(result)
        return result


def close_session(*, root: Path, session_id: str, detail: str = "") -> dict[str, Any]:
    """Mark an existing shared active-sessions/<S-XXX>.json record as closed."""
    if not SESSION_ID_RE.match(session_id or ""):
        raise ValueError(f"Invalid session_id {session_id!r}; expected S-XXX")
    root = root.resolve()
    session_file = _active_sessions_dir(root) / f"{session_id}.json"

    with workspace_lock(root, writer=True) as state:
        record = _load_session_record(session_file)
        if record is None:
            raise FileNotFoundError(f"Active session record missing or corrupt: {session_file}")
        record["status"] = "closed"
        record["heartbeat_at"] = _utc_iso()
        replace_bytes(state, session_file, (json.dumps(record, indent=2) + "\n").encode("utf-8"))
        _append_session_event_unlocked(
            root,
            session_id=session_id,
            harness=str(record.get("harness") or "unknown"),
            event_type="closed",
            sha=_git_short_sha(root),
            detail=detail or "closed",
        )
        result = dict(record)
        result["live_status"] = "closed"
        return result


def check_fencing(
    root: Path,
    session_id: str,
    *,
    expected_sha: str | None = None,
    resource: str | None = None,
    now: datetime | None = None,
) -> dict[str, Any]:
    """Check HEAD SHA drift and conflicting resource claims from other non-stale sessions."""
    root = root.resolve()
    now_utc = now.astimezone(timezone.utc) if now else _utc_now()
    actual_sha = _git_short_sha(root)
    conflicts: list[dict[str, Any]] = []

    if expected_sha and not _sha_matches(expected_sha, actual_sha):
        conflicts.append({
            "type": "sha_drift",
            "expected_sha": expected_sha,
            "actual_sha": actual_sha,
            "message": f"HEAD drift detected: expected {expected_sha}, actual {actual_sha}",
        })

    all_active = list_active_sessions(root, include_closed=False, now=now_utc)
    own_session: dict[str, Any] | None = None
    other_sessions: list[dict[str, Any]] = []
    for rec in all_active:
        if rec.get("session_id") == session_id:
            own_session = rec
        else:
            other_sessions.append(rec)

    if resource:
        for other in other_sessions:
            if other.get("corrupt"):
                continue
            if other.get("live_status") not in ("active", "awaiting_human"):
                continue
            claims = other.get("resource_claims") or []
            if isinstance(claims, list) and resource in claims:
                conflicts.append({
                    "type": "resource_conflict",
                    "resource": resource,
                    "session_id": other.get("session_id"),
                    "harness": other.get("harness"),
                    "live_status": other.get("live_status"),
                    "message": (
                        f"Resource '{resource}' is already claimed by "
                        f"{other.get('session_id')} ({other.get('harness')}, {other.get('live_status')})"
                    ),
                })

    return {
        "ok": len(conflicts) == 0,
        "session_id": session_id,
        "actual_sha": actual_sha,
        "expected_sha": expected_sha,
        "resource": resource,
        "own_session": own_session,
        "other_sessions": other_sessions,
        "conflicts": conflicts,
    }


def _load_pickup(pickup_path: Path) -> dict[str, Any]:
    if not pickup_path.is_file():
        return {
            "session_count": 0,
            "current": "",
            "scope": "",
            "decisions_due": [],
            "return_point": "",
            "supersedes": "None",
            "holds": [],
            "sources": {},
        }
    data = yaml.safe_load(pickup_path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Invalid pickup YAML in {pickup_path}")
    if not isinstance(data.get("sources"), dict):
        data["sources"] = {}
    return data


def _max_existing_handoff_num(root: Path, index: dict[str, Any]) -> int:
    highest = 0
    outputs_dir = root / "workbench" / "outputs"
    if outputs_dir.is_dir():
        for path in outputs_dir.glob("HANDOFF_S-*.md"):
            match = HANDOFF_NUM_RE.match(path.name)
            if match:
                highest = max(highest, int(match.group(1)))
    for ref in index.get("sources", {}).values():
        if isinstance(ref, str):
            match = HANDOFF_NUM_RE.match(Path(ref).name)
            if match:
                highest = max(highest, int(match.group(1)))
    return highest


def _session_floor(root: Path, index: dict[str, Any]) -> int:
    raw = index.get("session_count", 0)
    if isinstance(raw, bool) or not isinstance(raw, int) or raw < 0:
        raise ValueError(f"Invalid session_count in pickup.yaml: {raw!r}")
    return max(raw, _max_existing_handoff_num(root, index), _max_existing_active_session_num(root))


def _next_session_number(index: dict[str, Any], root: Path | None = None) -> tuple[int, str]:
    raw = index.get("session_count", 0)
    if isinstance(raw, bool) or not isinstance(raw, int) or raw < 0:
        raise ValueError(f"Invalid session_count in pickup.yaml: {raw!r}")
    floor = raw
    if root is not None:
        floor = max(floor, _max_existing_handoff_num(root, index), _max_existing_active_session_num(root))
    nxt = floor + 1
    return nxt, f"S-{nxt:03d}"


def _render_handoff_md(
    *,
    session_id: str,
    session_count: int,
    topic: str,
    harness: str,
    anchored_sha: str,
    created_at: str,
    workspace_label: str,
    privacy_tier: str,
    goal: str,
    decision: str,
    supersedes: str,
    checkpoint: str,
    return_point: str,
    owner: str,
    next_action: str,
    evidence: list[str],
    previous_handoff: str | None,
    stream: str = "default",
    branch: str | None = None,
    worktree_path: str | None = None,
) -> str:
    ev_lines = "\n".join(f"  - {line}" for line in evidence) if evidence else "  - None cited."
    prev_line = f'previous_handoff: "{previous_handoff}"\n' if previous_handoff else ""
    stream_line = f'stream: "{stream}"\n' if stream and stream != "default" else ""
    branch_line = f'branch: "{branch}"\n' if branch else ""
    worktree_line = f'worktree_path: "{worktree_path}"\n' if worktree_path else ""
    return (
        f"---\n"
        f'session_id: "{session_id}"\n'
        f"session_count: {session_count}\n"
        f"{stream_line}"
        f'topic: "{topic}"\n'
        f'harness: "{harness}"\n'
        f'anchored_sha: "{anchored_sha}"\n'
        f"{branch_line}"
        f"{worktree_line}"
        f'created_at: "{created_at}"\n'
        f'privacy_tier: "{privacy_tier}"\n'
        f"{prev_line}"
        f"---\n\n"
        f"# {session_id} · {topic} · {created_at[:10]} · {workspace_label} ({privacy_tier}) · `{anchored_sha}`\n\n"
        f"- **Goal** — {goal}\n"
        f"- **Decision** — {decision}\n"
        f"- **Superseded instruction** — {supersedes}\n"
        f"- **Checkpoint** — {checkpoint}\n"
        f"- **Return point** — {return_point}\n"
        f"- **Owner** — {owner}\n"
        f"- **Next action** — {next_action}\n"
        f"- **Evidence**\n{ev_lines}\n"
    )


def create_handoff(
    *,
    root: Path,
    topic: str,
    harness: str,
    goal: str,
    decision: str,
    checkpoint: str,
    return_point: str,
    next_action: str,
    scope: str | None = None,
    supersedes: str | None = None,
    owner: str = "Ivan / next session",
    decisions_due: list[str] | None = None,
    evidence: list[str] | None = None,
    privacy_tier: str = "tier-0-public",
    stream: str = "default",
    stream_status: str = "paused",
    branch: str | None = None,
    worktree_path: str | None = None,
    start_sha: str | None = None,
    session_id: str | None = None,
    execution_mode: str = "governed",
    harvest_status: str | None = None,
    candidate_paths: list[str] | None = None,
    lesson_signal: bool = False,
    method_trace: dict[str, str] | None = None,
    write_seal: bool = True,
    compile_snapshot: bool = True,
    sweep_inbox: bool = True,
    item_ids: list[str] | None = None,
    item_next_action: str | None = None,
    dry_run: bool = False,
) -> dict[str, Any]:
    root = root.resolve()
    pickup_path = root / "continuity" / "pickup.yaml"
    stream_id = (stream or "default").strip() or "default"

    if session_id is not None:
        explicit_match = SESSION_ID_RE.match(session_id.strip())
        if not explicit_match:
            raise ValueError(f"Invalid session_id {session_id!r}; expected S-XXX")
        explicit_num = int(explicit_match.group(1))
        explicit_sid = f"S-{explicit_num:03d}"
    else:
        explicit_num = None
        explicit_sid = None

    def _build_and_optionally_write(state: Path | None) -> dict[str, Any]:
        index = _load_pickup(pickup_path)
        if explicit_sid is not None and explicit_num is not None:
            next_count = explicit_num
            eff_session_id = explicit_sid
        else:
            next_count, eff_session_id = _next_session_number(index, root=root)
        slug = _slugify(topic)
        rel_handoff = f"workbench/outputs/HANDOFF_{eff_session_id}_{slug}.md"
        handoff_path = root / rel_handoff

        existing_streams = index.get("streams")
        streams: dict[str, Any] = dict(existing_streams) if isinstance(existing_streams, dict) else {}

        prev_current = None
        if stream_id != "default" and isinstance(streams.get(stream_id), dict):
            prev_current = streams[stream_id].get("current")
        if not prev_current:
            prev_current = index.get("current")
        prev_handoff = None
        if isinstance(prev_current, str) and prev_current in index["sources"]:
            prev_handoff = index["sources"][prev_current]

        anchored_sha = _git_short_sha(root)
        eff_start_sha = (start_sha or "").strip()
        session_started_at: str | None = None

        active_session_file = _active_sessions_dir(root) / f"{eff_session_id}.json"
        active_session_data = _load_session_record(active_session_file)
        if active_session_data is not None:
            if not eff_start_sha and isinstance(active_session_data.get("start_sha"), str):
                eff_start_sha = active_session_data["start_sha"].strip()
            if isinstance(active_session_data.get("started_at"), str):
                session_started_at = active_session_data["started_at"].strip() or None

        start_file = root / "continuity" / ".mc-local" / "session-start.json"
        if (not eff_start_sha or not session_started_at) and start_file.is_file():
            try:
                start_data = json.loads(start_file.read_text(encoding="utf-8"))
                if isinstance(start_data, dict):
                    if not eff_start_sha and isinstance(start_data.get("start_sha"), str):
                        eff_start_sha = start_data["start_sha"].strip()
                    if not session_started_at and isinstance(start_data.get("started_at"), str):
                        session_started_at = start_data["started_at"].strip() or None
            except (OSError, ValueError):
                pass
        if not eff_start_sha:
            eff_start_sha = _previous_seal_end_sha(root) or ""
        if not eff_start_sha:
            eff_start_sha = anchored_sha
        if len(eff_start_sha) < 7:
            eff_start_sha = eff_start_sha.ljust(7, "0")
        eff_end_sha = anchored_sha if len(anchored_sha) >= 7 else anchored_sha.ljust(7, "0")

        eff_candidates_set: set[str] = {str(p).replace("\\", "/") for p in (candidate_paths or []) if str(p).strip()}
        inbox_dir = root / "workbench" / "inbox"
        if inbox_dir.is_dir():
            for entry in sorted(inbox_dir.iterdir()):
                if not entry.is_file():
                    continue
                low = entry.name.lower()
                if ("lesson" in low or low.startswith("candidate_")) and entry.suffix.lower() in {".md", ".yaml", ".yml", ".json"}:
                    eff_candidates_set.add(f"workbench/inbox/{entry.name}")
        eff_candidates = sorted(eff_candidates_set)
        touched_paths = sorted(
            set(_git_touched_paths(root, eff_start_sha, eff_end_sha))
            | set(_git_working_tree_touched_paths(root))
        )
        eff_lesson_signal = bool(lesson_signal or eff_candidates)
        eff_harvest_status = harvest_status
        if eff_harvest_status is None:
            eff_harvest_status = (
                "pending_audit"
                if (eff_candidates or eff_lesson_signal)
                else "none"
            )

        created_at = _utc_iso()
        stream_prev_supersedes = (
            streams.get(stream_id, {}).get("supersedes")
            if isinstance(streams.get(stream_id), dict)
            else None
        )
        eff_supersedes = supersedes or str(stream_prev_supersedes or index.get("supersedes") or "None")
        eff_scope = scope or topic
        eff_evidence = evidence or []
        eff_due = list(decisions_due) if decisions_due is not None else []

        md_text = _render_handoff_md(
            session_id=eff_session_id,
            session_count=next_count,
            topic=topic,
            harness=harness,
            anchored_sha=anchored_sha,
            created_at=created_at,
            workspace_label=root.name,
            privacy_tier=privacy_tier,
            goal=goal,
            decision=decision,
            supersedes=eff_supersedes,
            checkpoint=checkpoint,
            return_point=return_point,
            owner=owner,
            next_action=next_action,
            evidence=eff_evidence,
            previous_handoff=prev_handoff,
            stream=stream_id,
            branch=branch,
            worktree_path=worktree_path,
        )

        topic_key = f"session-{eff_session_id.lower()}"
        new_index = dict(index)
        new_sources = dict(index.get("sources", {}))
        new_sources[topic_key] = rel_handoff
        prev_count = int(index.get("session_count", 0) or 0)
        new_index["session_count"] = max(prev_count, next_count)
        # Do not step latest_session backward on out-of-order closeout.
        if next_count >= prev_count:
            new_index["latest_session"] = eff_session_id
        new_index["last_harness"] = harness
        new_index["sources"] = new_sources

        # Always preserve top-level fields for non-default streams so parallel
        # sessions never clobber the main conversation's return point.
        if stream_id == "default":
            new_index["current"] = topic_key
            new_index["scope"] = eff_scope
            new_index["decisions_due"] = eff_due
            new_index["return_point"] = return_point
            new_index["supersedes"] = eff_supersedes

        if stream_id != "default" or streams:
            stream_entry: dict[str, Any] = {
                "current": topic_key,
                "topic": topic,
                "scope": eff_scope,
                "decisions_due": eff_due,
                "return_point": return_point,
                "supersedes": eff_supersedes,
                "latest_session": eff_session_id,
                "last_harness": harness,
                "status": stream_status,
                "updated_at": created_at,
            }
            if branch:
                stream_entry["branch"] = branch
            if worktree_path:
                stream_entry["worktree_path"] = worktree_path
            streams[stream_id] = stream_entry
            new_index["streams"] = streams

        rel_seal = f"continuity/quarantine/{eff_session_id}.json"
        seal_path = root / rel_seal
        seal_payload = {
            "session_id": eff_session_id,
            "workspace_id": root.name,
            "harness": harness,
            "stream": stream_id,
            "start_sha": eff_start_sha,
            "end_sha": eff_end_sha,
            "touched_paths": touched_paths,
            "execution_mode": execution_mode,
            "harvest_status": eff_harvest_status,
            "candidate_paths": eff_candidates,
            "created_at": created_at,
            "harvested_at": None,
            "harvest_receipt_ref": None,
            "lesson_signal": eff_lesson_signal,
        }
        if method_trace:
            clean_trace = {
                k: str(method_trace[k])
                for k in ("method", "deviations", "lesson")
                if k in method_trace and method_trace[k] is not None
            }
            if clean_trace:
                seal_payload["method_trace"] = clean_trace

        if not dry_run:
            assert state is not None
            atomic_write_exclusive(handoff_path, md_text.encode("utf-8"))
            if active_session_data is not None:
                closed_record = dict(active_session_data)
                closed_record["status"] = "closed"
                closed_record["heartbeat_at"] = created_at
                replace_bytes(
                    state,
                    active_session_file,
                    (json.dumps(closed_record, indent=2) + "\n").encode("utf-8"),
                )
                _append_session_event_unlocked(
                    root,
                    session_id=eff_session_id,
                    harness=harness,
                    event_type="closed",
                    sha=anchored_sha,
                    detail=f"handoff={rel_handoff}",
                )
            if write_seal:
                atomic_write_exclusive(seal_path, (json.dumps(seal_payload, indent=2) + "\n").encode("utf-8"))
                other_active = [
                    rec
                    for rec in list_active_sessions(root, include_closed=False)
                    if rec.get("session_id") != eff_session_id and not rec.get("corrupt")
                ]
                start_file = root / "continuity" / ".mc-local" / "session-start.json"
                if start_file.is_file() and not other_active:
                    start_file.unlink()
            header = "# Local reading index only. These keys do not register topics or grant authority.\n"
            yaml_body = yaml.safe_dump(new_index, sort_keys=False, allow_unicode=True)
            replace_bytes(state, pickup_path, (header + yaml_body).encode("utf-8"))

            eff_item_ids: list[str] = list(item_ids or [])
            if not eff_item_ids and active_session_data is not None:
                sess_items = active_session_data.get("active_items")
                if isinstance(sess_items, list):
                    eff_item_ids = [str(x) for x in sess_items if x]
            for raw_iid in eff_item_ids:
                iid = str(raw_iid).strip()
                if not iid:
                    continue
                item_yaml = root / "continuity" / "items" / f"{iid}.yaml"
                if not item_yaml.is_file():
                    continue
                item_doc = yaml.safe_load(item_yaml.read_text(encoding="utf-8")) or {}
                item_doc["last_session_id"] = eff_session_id
                item_doc["anchored_sha"] = anchored_sha
                item_doc["handoff_ref"] = rel_handoff
                item_doc["updated_at"] = created_at
                if item_next_action is not None and item_next_action.strip():
                    item_doc["next_action"] = item_next_action.strip()
                replace_bytes(
                    state,
                    item_yaml,
                    yaml.safe_dump(item_doc, sort_keys=False, allow_unicode=True).encode("utf-8"),
                )

        delegation_compliance = check_delegation_compliance(
            default_runtime_dir(root),
            touched_paths=touched_paths,
            since_ts=session_started_at,
        )
        swept_inbox_files = sweep_closed_workbench_inbox(root, dry_run=dry_run) if sweep_inbox else []

        return {
            "session_count": next_count,
            "session_id": eff_session_id,
            "topic_key": topic_key,
            "stream": stream_id,
            "stream_status": stream_status,
            "handoff_rel": rel_handoff,
            "handoff_path": str(handoff_path),
            "seal_rel": rel_seal if write_seal else None,
            "seal_path": str(seal_path) if write_seal else None,
            "harvest_status": eff_harvest_status,
            "anchored_sha": anchored_sha,
            "start_sha": eff_start_sha,
            "end_sha": eff_end_sha,
            "touched_paths": touched_paths,
            "swept_inbox_files": swept_inbox_files,
            "delegation_compliance": delegation_compliance,
            "created_at": created_at,
            "dry_run": dry_run,
        }

    if dry_run:
        return _build_and_optionally_write(None)

    with workspace_lock(root, writer=True) as state:
        result = _build_and_optionally_write(state)

    # Compile after releasing workspace_lock so compile_mission_control can
    # acquire the lock cleanly without self-deadlock on Windows msvcrt.
    if compile_snapshot:
        compiler = root / "scripts" / "compile_mission_control.py"
        if compiler.is_file():
            subprocess.check_call([sys.executable, "-B", str(compiler), "--root", str(root)])

    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create an auto-numbered MOVE session handoff and update continuity/pickup.yaml")
    parser.add_argument("--root", default=".", help="Workspace root")
    parser.add_argument("--init", action="store_true", help="Reserve unique S-XXX in shared active-sessions/ and update session-start.json")
    parser.add_argument("--update-session", action="store_true", help="Update an active session record and/or bump heartbeat")
    parser.add_argument("--close-session", action="store_true", help="Mark an active session record as closed")
    parser.add_argument("--check-fencing", action="store_true", help="Check HEAD drift and conflicting resource claims")
    parser.add_argument("--session-id", default=None, help="Explicit claimed session ID (e.g. S-103)")
    parser.add_argument("--expected-sha", default=None, help="Expected HEAD short SHA for --check-fencing")
    parser.add_argument("--resource", default=None, help="Resource name to check for conflicts in --check-fencing")
    parser.add_argument("--mode", default="writer", choices=list(VALID_SESSION_MODES), help="Session mode for --init")
    parser.add_argument("--handoff-ref", default=None, help="Handoff path reference for --init/--update-session")
    parser.add_argument("--lead", default=None, help="Active lead role for --init/--update-session")
    parser.add_argument("--items", default=None, help="Comma-separated active item IDs for --init/--update-session")
    parser.add_argument("--claims", default=None, help="Comma-separated resource claims for --init/--update-session")
    parser.add_argument("--conversation-id", default=None, help="Optional harness conversation ID for --init")
    parser.add_argument("--ttl-seconds", type=int, default=DEFAULT_SESSION_TTL_SECONDS, help="Session stale TTL in seconds")
    parser.add_argument("--status", default=None, choices=list(VALID_SESSION_STATUSES), help="Session status for --update-session")
    parser.add_argument("--heartbeat", action="store_true", help="Bump heartbeat_at on --update-session")
    parser.add_argument("--topic", default=None, help="Short session topic/title")
    parser.add_argument("--harness", default=None, help="Harness label (e.g. antigravity, codex, hermes)")
    parser.add_argument("--goal", default=None, help="What the next session should accomplish")
    parser.add_argument("--decision", default=None, help="Approved decisions and timestamps (label proposals separately)")
    parser.add_argument("--checkpoint", default=None, help="What happened and what remains open or blocked")
    parser.add_argument("--return-point", default=None, help="Exact return point for the next session")
    parser.add_argument("--next-action", default=None, help="Single permitted next step and stopping point")
    parser.add_argument("--scope", default=None, help="Optional pickup.yaml scope override")
    parser.add_argument("--supersedes", default=None, help="Optional superseded instruction note")
    parser.add_argument("--owner", default="Ivan / next session", help="Who owes the next result")
    parser.add_argument("--decision-due", action="append", dest="decisions_due", default=None, help="Decision question due (repeatable)")
    parser.add_argument("--evidence", action="append", default=None, help="Evidence link or commit ref (repeatable)")
    parser.add_argument("--privacy-tier", default="tier-0-public", help="Workspace privacy tier")
    parser.add_argument("--stream", default="default", help="Logical stream ID (non-default streams never clobber top-level pickup keys)")
    parser.add_argument(
        "--stream-status",
        default="paused",
        choices=["active", "paused", "ready-to-merge", "merged", "closed"],
        help="Status recorded on the stream entry (default: paused)",
    )
    parser.add_argument("--branch", default=None, help="Optional git branch name for parallel stream tracking")
    parser.add_argument("--worktree", default=None, help="Optional git worktree path for parallel stream tracking")
    parser.add_argument("--start-sha", default=None, help="Optional explicit session start SHA for quarantine diff range")
    parser.add_argument(
        "--execution-mode",
        default="governed",
        choices=["fast-track", "governed", "collaboration", "exploratory"],
        help="Governance execution mode recorded in the Stage 3.5 quarantine seal",
    )
    parser.add_argument(
        "--harvest-status",
        default=None,
        choices=["pending_audit", "harvested", "none"],
        help="Override auto-computed harvest_status in the Stage 3.5 quarantine seal",
    )
    parser.add_argument("--candidate", action="append", dest="candidate_paths", default=None, help="Unconfirmed candidate path staged in workbench/inbox/ (repeatable)")
    parser.add_argument("--lesson-signal", action="store_true", help="Flag that a correction, repeated failure, or lesson occurred in-session")
    parser.add_argument("--method-trace", default=None, help="Optional JSON object with method/deviations/lesson keys")
    parser.add_argument("--no-seal", action="store_true", help="Skip writing continuity/quarantine/<session-id>.json")
    parser.add_argument("--no-compile", action="store_true", help="Skip recompiling continuity/views snapshot")
    parser.add_argument(
        "--no-sweep",
        action="store_true",
        help="Skip deterministic closeout auto-sweep of closed/promoted/superseded workbench/inbox/ files",
    )
    parser.add_argument(
        "--strict-delegation",
        action="store_true",
        help="Exit non-zero (1) when delegation_compliance is advisory_missing or advisory_paid_unjustified.",
    )
    parser.add_argument(
        "--item",
        action="append",
        dest="item_ids",
        default=None,
        help="Work item ID(s) touched in this session (repeatable or comma-separated) to attach continuation state",
    )
    parser.add_argument(
        "--item-next-action",
        default=None,
        help="Optional immediate next_action to attach to the touched --item(s)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing files")
    args = parser.parse_args(argv)

    if args.init:
        if not args.harness:
            parser.error("the following arguments are required: --harness")
        info = init_session(
            root=Path(args.root),
            harness=args.harness,
            stream=args.stream,
            mode=args.mode,
            conversation_id=args.conversation_id,
            handoff_ref=args.handoff_ref,
            active_lead=args.lead,
            active_items=_parse_csv_arg(args.items),
            resource_claims=_parse_csv_arg(args.claims),
            ttl_seconds=args.ttl_seconds,
        )
        print(json.dumps(info, indent=2))
        return 0

    if args.update_session:
        if not args.session_id:
            parser.error("the following arguments are required: --session-id")
        ttl_override = args.ttl_seconds if "--ttl-seconds" in (argv if argv is not None else sys.argv[1:]) else None
        updated = update_session(
            root=Path(args.root),
            session_id=args.session_id,
            active_lead=args.lead,
            active_items=_parse_csv_arg(args.items),
            resource_claims=_parse_csv_arg(args.claims),
            handoff_ref=args.handoff_ref,
            status=args.status,
            heartbeat=args.heartbeat,
            ttl_seconds=ttl_override,
        )
        print(json.dumps(updated, indent=2))
        return 0

    if args.close_session:
        if not args.session_id:
            parser.error("the following arguments are required: --session-id")
        closed = close_session(root=Path(args.root), session_id=args.session_id)
        print(json.dumps(closed, indent=2))
        return 0

    if args.check_fencing:
        if not args.session_id:
            parser.error("the following arguments are required: --session-id")
        res = check_fencing(
            Path(args.root),
            args.session_id,
            expected_sha=args.expected_sha,
            resource=args.resource,
        )
        print(json.dumps(res, indent=2))
        if not res["ok"]:
            for conflict in res["conflicts"]:
                print(f"FENCING CONFLICT [{conflict['type']}]: {conflict['message']}", file=sys.stderr)
            return 1
        return 0

    missing = [
        flag
        for flag, val in (
            ("--harness", args.harness),
            ("--topic", args.topic),
            ("--goal", args.goal),
            ("--decision", args.decision),
            ("--checkpoint", args.checkpoint),
            ("--return-point", args.return_point),
            ("--next-action", args.next_action),
        )
        if not val
    ]
    if missing:
        parser.error(f"the following arguments are required: {', '.join(missing)}")

    parsed_method_trace = None
    if args.method_trace:
        parsed_method_trace = json.loads(args.method_trace)
        if not isinstance(parsed_method_trace, dict):
            parser.error("--method-trace must be a JSON object")

    parsed_item_ids: list[str] = []
    for raw_i in args.item_ids or []:
        for part in str(raw_i).split(","):
            if part.strip():
                parsed_item_ids.append(part.strip())

    result = create_handoff(
        root=Path(args.root),
        topic=args.topic,
        harness=args.harness,
        goal=args.goal,
        decision=args.decision,
        checkpoint=args.checkpoint,
        return_point=args.return_point,
        next_action=args.next_action,
        scope=args.scope,
        supersedes=args.supersedes,
        owner=args.owner,
        decisions_due=args.decisions_due,
        evidence=args.evidence,
        privacy_tier=args.privacy_tier,
        stream=args.stream,
        stream_status=args.stream_status,
        branch=args.branch,
        worktree_path=args.worktree,
        start_sha=args.start_sha,
        session_id=args.session_id,
        execution_mode=args.execution_mode,
        harvest_status=args.harvest_status,
        candidate_paths=args.candidate_paths,
        lesson_signal=args.lesson_signal,
        method_trace=parsed_method_trace,
        write_seal=not args.no_seal,
        compile_snapshot=not args.no_compile,
        sweep_inbox=not args.no_sweep,
        item_ids=parsed_item_ids or None,
        item_next_action=args.item_next_action,
        dry_run=args.dry_run,
    )
    prefix = "DRY-RUN " if result["dry_run"] else ""
    stream_suffix = f" [stream={result['stream']}]" if result["stream"] != "default" else ""
    print(f"{prefix}HANDOFF {result['session_id']} -> {result['handoff_rel']} (sha={result['anchored_sha']}){stream_suffix}")
    swept = result.get("swept_inbox_files") or []
    if swept:
        summary = ", ".join(f"{e['from']} -> {e['to']} ({e['status']})" for e in swept)
        print(f"{prefix}INBOX-SWEEP moved {len(swept)} file(s): {summary}")
    dc = result.get("delegation_compliance") or {}
    if dc.get("advisory"):
        print(f"ADVISORY [delegation_compliance={dc.get('status')}]: {dc['advisory']}")
    if args.strict_delegation and dc.get("status") in ("advisory_missing", "advisory_paid_unjustified"):
        print(
            f"ERROR [delegation_compliance={dc.get('status')}]: "
            f"{dc.get('advisory') or 'Delegation telemetry compliance check failed.'}",
            file=sys.stderr,
        )
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
