#!/usr/bin/env python3
"""Structured delegation telemetry emitter & closeout compliance helper.

Appends schema-compatible JSONL records to ``<runtime_dir>/routing_telemetry.jsonl``
(default ``workbench/active/dispatch/routing_telemetry.jsonl``) and provides a
read-only, non-blocking compliance check for multi-file session closeouts.

Backward compatibility:
- Preserves the exact core keys read by ``scripts/routing_maintenance.py``
  (``resource_id``, ``valid``, ``error``) alongside existing router keys
  (``id``, ``ts``, ``scope``, ``privacy_tier``, ``ms``).
- Adds optional structured delegation visibility fields (``actor``, ``mode``,
  ``cost_tier``, ``target``, ``status``, ``session_id``).

Rule 5 (Harness-Owned Model Routing): zero concrete model or provider names are hardcoded here.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
from typing import Any
import uuid

DEFAULT_TELEMETRY_FILENAME = "routing_telemetry.jsonl"
DEFAULT_MIN_TOUCHED_FOR_CHECK = 3
NON_CODING_DELEGATABLE_SCOPES = frozenset({
    "compression",
    "triage",
    "drafting",
    "bulk_synthesis",
    "deep_reasoning",
})


def _utc_iso_now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _git_short_sha(cwd: Path | None = None) -> str | None:
    """Return git short SHA for cwd if available, else None."""
    target = cwd or Path(__file__).resolve().parent.parent
    try:
        res = subprocess.run(
            ["git", "-C", str(target), "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        sha = res.stdout.strip()
        return sha if res.returncode == 0 and sha else None
    except (OSError, subprocess.SubprocessError):
        return None


def _parse_iso_ts(value: str | None) -> datetime | None:
    if not value or not isinstance(value, str):
        return None
    raw = value.strip()
    if not raw:
        return None
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc)
    except ValueError:
        return None


def default_runtime_dir(root: Path | None = None) -> Path:
    if root is None:
        env_dir = os.environ.get("MOVE_DISPATCH_DIR")
        if env_dir:
            return Path(env_dir)
        base = Path(__file__).resolve().parent.parent
    else:
        base = root.resolve()
    return base / "workbench" / "active" / "dispatch"


def record_delegation_event(
    runtime_dir: Path,
    *,
    scope: str,
    privacy_tier: str,
    resource_id: str,
    ms: int,
    valid: bool,
    event_id: str | None = None,
    ts: str | None = None,
    error: str | None = None,
    actor: str | None = None,
    mode: str | None = None,
    cost_tier: str | None = None,
    target: str | None = None,
    status: str | None = None,
    session_id: str | None = None,
    cost_justification: str | None = None,
    system_revision: str | None = None,
) -> dict[str, Any]:
    """Append one structured delegation telemetry event to routing_telemetry.jsonl."""
    runtime_dir = Path(runtime_dir)
    runtime_dir.mkdir(parents=True, exist_ok=True)
    telemetry_path = runtime_dir / DEFAULT_TELEMETRY_FILENAME

    record: dict[str, Any] = {
        "id": event_id or f"del_{uuid.uuid4().hex[:8]}",
        "ts": ts or _utc_iso_now(),
        "scope": scope,
        "privacy_tier": privacy_tier,
        "resource_id": resource_id,
        "ms": int(ms),
        "valid": bool(valid),
    }
    if error is not None:
        record["error"] = str(error)
    if actor is not None:
        record["actor"] = actor
    if mode is not None:
        record["mode"] = mode
    if cost_tier is not None:
        record["cost_tier"] = cost_tier
    if target is not None:
        record["target"] = target
    if status is not None:
        record["status"] = status
    if session_id is not None:
        record["session_id"] = session_id
    if cost_justification is not None:
        record["cost_justification"] = cost_justification
    sys_rev = system_revision or _git_short_sha(runtime_dir)
    if sys_rev:
        record["system_revision"] = sys_rev

    line = json.dumps(record, ensure_ascii=False) + "\n"
    with telemetry_path.open("a", encoding="utf-8") as fh:
        fh.write(line)
    return record


def load_telemetry_events(
    runtime_dir: Path,
    *,
    since_ts: str | None = None,
    session_id: str | None = None,
) -> tuple[list[dict[str, Any]], int]:
    """Load valid JSONL telemetry records, optionally filtered by timestamp/session.

    Returns ``(events, malformed_count)``.
    """
    telemetry_path = Path(runtime_dir) / DEFAULT_TELEMETRY_FILENAME
    if not telemetry_path.is_file():
        return [], 0

    cutoff = _parse_iso_ts(since_ts)
    events: list[dict[str, Any]] = []
    malformed = 0

    for raw_line in telemetry_path.read_text(encoding="utf-8").splitlines():
        s = raw_line.strip()
        if not s:
            continue
        try:
            rec = json.loads(s)
        except ValueError:
            malformed += 1
            continue
        if not isinstance(rec, dict):
            malformed += 1
            continue
        if session_id is not None and rec.get("session_id") != session_id:
            continue
        if cutoff is not None:
            rec_dt = _parse_iso_ts(rec.get("ts"))
            if rec_dt is None or rec_dt < cutoff:
                continue
        events.append(rec)

    return events, malformed


def check_delegation_compliance(
    runtime_dir: Path,
    *,
    touched_paths: list[str] | None = None,
    touched_count: int | None = None,
    since_ts: str | None = None,
    session_id: str | None = None,
    min_touched_for_check: int = DEFAULT_MIN_TOUCHED_FOR_CHECK,
) -> dict[str, Any]:
    """Advisory closeout check: did multi-file sessions emit delegation telemetry?

    Never raises or blocks closeout; returns structured status:
    - ``not_required`` when touched file count < ``min_touched_for_check``
    - ``compliant`` when at least one matching telemetry event exists
    - ``advisory_missing`` when multi-file threshold is met with zero events
    """
    count = touched_count if touched_count is not None else len(touched_paths or [])
    events, malformed = load_telemetry_events(
        runtime_dir,
        since_ts=since_ts,
        session_id=session_id,
    )
    valid_count = sum(1 for ev in events if ev.get("valid") is True)
    failed_count = sum(1 for ev in events if ev.get("valid") is False)
    unjustified_paid_count = sum(
        1
        for ev in events
        if str(ev.get("cost_tier") or "").lower() == "paid"
        and str(ev.get("scope") or "").lower() in NON_CODING_DELEGATABLE_SCOPES
        and not str(ev.get("cost_justification") or "").strip()
    )
    telemetry_path = Path(runtime_dir) / DEFAULT_TELEMETRY_FILENAME

    if count < min_touched_for_check:
        status = "not_required"
        advisory = None
    elif len(events) > 0:
        if unjustified_paid_count > 0:
            status = "advisory_paid_unjustified"
            advisory = (
                f"{unjustified_paid_count} paid event(s) on non-coding delegatable scope(s) "
                "lack cost_justification (use free/local supply via delegate_task unless "
                "delegation overhead exceeds the task, or record cost_justification)."
            )
        else:
            status = "compliant"
            advisory = None
    else:
        status = "advisory_missing"
        advisory = (
            f"Multi-file session ({count} touched >= {min_touched_for_check}) has 0 "
            f"matching delegation telemetry events in {telemetry_path.name}; "
            "record a delegation visibility table in your closeout summary."
        )

    return {
        "status": status,
        "touched_count": count,
        "min_touched_for_check": min_touched_for_check,
        "event_count": len(events),
        "valid_count": valid_count,
        "failed_count": failed_count,
        "unjustified_paid_count": unjustified_paid_count,
        "malformed_lines": malformed,
        "telemetry_path": str(telemetry_path),
        "advisory": advisory,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Structured delegation telemetry emitter & closeout compliance check."
    )
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_emit = sub.add_parser("emit", help="Append one structured event to routing_telemetry.jsonl")
    p_emit.add_argument("--runtime-dir", type=Path, default=None)
    p_emit.add_argument("--id", dest="event_id", default=None)
    p_emit.add_argument("--scope", required=True)
    p_emit.add_argument("--privacy-tier", default="tier-0-public")
    p_emit.add_argument("--resource-id", required=True)
    p_emit.add_argument("--ms", type=int, default=0)
    validity = p_emit.add_mutually_exclusive_group(required=True)
    validity.add_argument("--valid", action="store_true")
    validity.add_argument("--invalid", action="store_true")
    p_emit.add_argument("--error", default=None)
    p_emit.add_argument("--actor", default=None)
    p_emit.add_argument("--mode", default=None)
    p_emit.add_argument("--cost-tier", default=None)
    p_emit.add_argument("--target", default=None)
    p_emit.add_argument("--status", default=None)
    p_emit.add_argument("--session-id", default=None)
    p_emit.add_argument("--cost-justification", default=None)
    p_emit.add_argument("--system-revision", default=None)

    p_check = sub.add_parser("check", help="Check multi-file delegation telemetry compliance (advisory)")
    p_check.add_argument("--runtime-dir", type=Path, default=None)
    p_check.add_argument("--touched-path", action="append", dest="touched_paths", default=None)
    p_check.add_argument("--touched-count", type=int, default=None)
    p_check.add_argument("--since", dest="since_ts", default=None)
    p_check.add_argument("--session-id", default=None)
    p_check.add_argument("--min-touched", type=int, default=DEFAULT_MIN_TOUCHED_FOR_CHECK)
    p_check.add_argument("--json", action="store_true")
    p_check.add_argument(
        "--strict",
        action="store_true",
        help="Exit non-zero (1) on advisory_missing or advisory_paid_unjustified.",
    )

    args = parser.parse_args(argv)
    rt = args.runtime_dir or default_runtime_dir()

    if args.cmd == "emit":
        rec = record_delegation_event(
            rt,
            event_id=args.event_id,
            scope=args.scope,
            privacy_tier=args.privacy_tier,
            resource_id=args.resource_id,
            ms=args.ms,
            valid=bool(args.valid),
            error=args.error,
            actor=args.actor,
            mode=args.mode,
            cost_tier=args.cost_tier,
            target=args.target,
            status=args.status,
            session_id=args.session_id,
            cost_justification=args.cost_justification,
            system_revision=args.system_revision,
        )
        print(json.dumps(rec))
        return 0

    result = check_delegation_compliance(
        rt,
        touched_paths=args.touched_paths,
        touched_count=args.touched_count,
        since_ts=args.since_ts,
        session_id=args.session_id,
        min_touched_for_check=args.min_touched,
    )
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(
            f"DELEGATION_COMPLIANCE [{result['status']}]: "
            f"touched={result['touched_count']} events={result['event_count']} "
            f"(ok={result['valid_count']}, fail={result['failed_count']})"
        )
        if result["advisory"]:
            print(f"ADVISORY: {result['advisory']}")
    if args.strict and result["status"] in ("advisory_missing", "advisory_paid_unjustified"):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
