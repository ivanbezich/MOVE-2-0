#!/usr/bin/env python3
"""Deterministic R0 Mission Control transition & lease CLI for MOVE 2.0.

Subcommands:
  claim      Acquire a short-lived lease for an item
  release    Release a lease for an item
  transition Apply a CAS-checked, idempotent state transition to an item
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import jsonschema
import yaml

if __package__:
    from .mc_storage import commit_transition, replace_bytes, workspace_lock
else:
    from mc_storage import commit_transition, replace_bytes, workspace_lock


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(ts: str) -> datetime:
    if ts.endswith("Z"):
        ts = ts[:-1] + "+00:00"
    return datetime.fromisoformat(ts)


def get_anchored_sha(root: Path) -> str:
    if not (root / ".git").exists():
        return "0000000"
    res = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    sha = res.stdout.strip()
    return sha if res.returncode == 0 and sha else "0000000"


def read_lease(lease_path: Path) -> dict[str, Any] | None:
    if not lease_path.is_file():
        return None
    return json.loads(lease_path.read_text(encoding="utf-8"))


def is_lease_active(lease: dict[str, Any] | None, now: datetime) -> bool:
    if not lease:
        return False
    try:
        return parse_iso(str(lease["expires_at"])) > now
    except Exception:
        return False


def cmd_claim(args: argparse.Namespace) -> int:
    with workspace_lock(Path(args.root), writer=True) as state:
        return _claim(args, state)


def _claim(args: argparse.Namespace, state: Path) -> int:
    root = Path(args.root)
    item_path = root / "continuity" / "items" / f"{args.item_id}.yaml"
    if not item_path.is_file():
        print(f"ERROR: Item not found: {item_path}", file=sys.stderr)
        return 1

    leases_dir = root / "continuity" / "leases"
    leases_dir.mkdir(parents=True, exist_ok=True)
    lease_path = leases_dir / f"{args.item_id}.lease.json"

    now = utc_now()
    existing = read_lease(lease_path)
    if is_lease_active(existing, now) and existing["session_id"] != args.session_id:
        print(
            f"LEASE_CONFLICT: Item '{args.item_id}' is leased by session '{existing['session_id']}' "
            f"until {existing['expires_at']}",
            file=sys.stderr,
        )
        return 1

    expires_at = now + timedelta(seconds=args.ttl)
    lease = {
        "item_id": args.item_id,
        "session_id": args.session_id,
        "harness": args.harness,
        "actor_role": args.actor_role,
        "acquired_at": utc_iso(now),
        "expires_at": utc_iso(expires_at),
        "ttl_seconds": args.ttl,
    }
    replace_bytes(state, lease_path, (json.dumps(lease, indent=2) + "\n").encode())
    print(f"CLAIMED {args.item_id} for session={args.session_id} until={lease['expires_at']}")
    return 0


def cmd_release(args: argparse.Namespace) -> int:
    with workspace_lock(Path(args.root), writer=True):
        return _release(args)


def _release(args: argparse.Namespace) -> int:
    root = Path(args.root)
    lease_path = root / "continuity" / "leases" / f"{args.item_id}.lease.json"
    if not lease_path.is_file():
        print(f"RELEASED {args.item_id} (no active lease)")
        return 0

    now = utc_now()
    existing = read_lease(lease_path)
    if is_lease_active(existing, now) and existing["session_id"] != args.session_id:
        print(
            f"LEASE_CONFLICT: Cannot release '{args.item_id}' held by session '{existing['session_id']}'",
            file=sys.stderr,
        )
        return 1

    lease_path.unlink()
    print(f"RELEASED {args.item_id}")
    return 0


def cmd_transition(args: argparse.Namespace) -> int:
    with workspace_lock(Path(args.root), writer=True) as state:
        return _transition(args, state)


def _transition(args: argparse.Namespace, state: Path) -> int:
    root = Path(args.root)
    events_path = root / "continuity" / "events.jsonl"
    events_path.parent.mkdir(parents=True, exist_ok=True)

    # 1. Idempotency replay check
    if events_path.is_file():
        for line in events_path.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped:
                continue
            evt = json.loads(stripped)
            if evt.get("idempotency_key") == args.idempotency_key:
                print(f"IDEMPOTENT_REPLAY: '{args.idempotency_key}' already applied; safe no-op.")
                return 0

    # 2. Load target item
    item_path = root / "continuity" / "items" / f"{args.item_id}.yaml"
    if not item_path.is_file():
        print(f"ERROR: Item not found: {item_path}", file=sys.stderr)
        return 1
    item = yaml.safe_load(item_path.read_text(encoding="utf-8"))

    # 3. Lease conflict & claim-first check
    lease_path = root / "continuity" / "leases" / f"{args.item_id}.lease.json"
    now = utc_now()
    existing_lease = read_lease(lease_path)
    if is_lease_active(existing_lease, now) and existing_lease["session_id"] != args.session_id:
        print(
            f"LEASE_CONFLICT: Item '{args.item_id}' is leased by session '{existing_lease['session_id']}'",
            file=sys.stderr,
        )
        return 1
    if args.harness != "human-ivan" and not is_lease_active(existing_lease, now):
        print(
            f"LEASE_REQUIRED: Item '{args.item_id}' has no active lease for session '{args.session_id}'. "
            f"Run 'mc_transition.py claim' first.",
            file=sys.stderr,
        )
        return 1

    # 4. CAS expected-version check
    if int(item["version"]) != int(args.expected_version):
        print(
            f"CAS_MISMATCH: Item '{args.item_id}' version is {item['version']}, "
            f"expected {args.expected_version}",
            file=sys.stderr,
        )
        return 1

    # 5. LAW-01 gate approval authority check
    is_gate_approval = args.event_type == "gate_approved" or (
        args.to_gate_status is not None and "APPROVED" in args.to_gate_status
    )
    gate_authority: str | None = None
    if is_gate_approval:
        receipt_ok = False
        if args.receipt:
            r_path = Path(args.receipt)
            if not r_path.is_absolute():
                r_path = root / args.receipt
            receipt_ok = r_path.is_file()
        if args.harness != "human-ivan" and not receipt_ok:
            print(
                "LAW_01_GATE_AUTHORITY_REQUIRED: gate_approved requires --harness human-ivan or valid --receipt",
                file=sys.stderr,
            )
            return 1
        gate_authority = "human-ivan" if args.harness == "human-ivan" else f"receipt:{args.receipt}"

    # 6. DEC-06 self-review check on review -> done or CLOSED
    is_closing = (
        (item.get("lane") == "review" and args.to_lane == "done")
        or args.to_gate_status == "CLOSED"
        or args.event_type == "closed"
    )
    reviewer_id = args.reviewer_session_id or item.get("reviewer_session_id")
    if is_closing:
        builder_id = item.get("builder_session_id")
        effective_reviewer = reviewer_id or args.session_id
        if not builder_id or not effective_reviewer or builder_id == effective_reviewer:
            print(
                f"DEC_06_SELF_REVIEW_FORBIDDEN: builder_session_id ({builder_id}) "
                f"must differ from reviewer_session_id ({effective_reviewer})",
                file=sys.stderr,
            )
            return 1
        reviewer_id = effective_reviewer

    # 7. Apply state update and validate schemas
    prior_state = {
        "lane": item["lane"],
        "phase": item["phase"],
        "gate_status": item["gate_status"],
        "version": item["version"],
    }
    now_iso = utc_iso(now)
    new_version = int(item["version"]) + 1
    item["lane"] = args.to_lane
    if args.to_phase:
        item["phase"] = args.to_phase
    if args.to_gate_status:
        item["gate_status"] = args.to_gate_status
    if args.to_lane == "done":
        item["wip_weight"] = 0
    if reviewer_id is not None:
        item["reviewer_session_id"] = reviewer_id
    if args.receipt:
        item["receipt_ref"] = args.receipt
    if args.needs_ivan is not None:
        item["needs_ivan"] = args.needs_ivan.lower() == "true"
    item["updated_at"] = now_iso
    item["version"] = new_version

    schema_dir = root / "config" / "schema"
    if not (schema_dir / "work-item.schema.json").is_file():
        schema_dir = Path(__file__).resolve().parent.parent / "config" / "schema"
    work_item_schema = json.loads((schema_dir / "work-item.schema.json").read_text(encoding="utf-8"))
    event_schema = json.loads((schema_dir / "continuity-event.schema.json").read_text(encoding="utf-8"))
    jsonschema.validate(instance=item, schema=work_item_schema)

    event = {
        "event_id": f"evt-{uuid.uuid4().hex[:12]}",
        "timestamp": now_iso,
        "item_id": args.item_id,
        "workspace_id": item["workspace_id"],
        "event_type": args.event_type,
        "expected_prior_state": prior_state,
        "new_state": {
            "lane": item["lane"],
            "phase": item["phase"],
            "gate_status": item["gate_status"],
            "version": item["version"],
        },
        "actor_role": args.actor_role,
        "harness": args.harness,
        "session_id": args.session_id,
        "anchored_sha": get_anchored_sha(root),
        "idempotency_key": args.idempotency_key,
        "gate_authority": gate_authority,
    }
    jsonschema.validate(instance=event, schema=event_schema)

    commit_transition(state, item_path, yaml.safe_dump(item, sort_keys=False, allow_unicode=True).encode(), event)

    print(
        f"TRANSITIONED {args.item_id}: {prior_state['lane']}(v{prior_state['version']}) "
        f"-> {item['lane']}(v{item['version']}) [event={event['event_id']}]"
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="MOVE 2.0 Mission Control transition & lease CLI.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--root", required=True, help="Path to MOVE workspace root")
    common.add_argument("--item-id", required=True, help="Work item ID")
    common.add_argument("--session-id", required=True, help="Caller session ID")

    p_claim = subparsers.add_parser("claim", parents=[common], help="Acquire short-lived item lease")
    p_claim.add_argument("--harness", default="antigravity", help="Harness name")
    p_claim.add_argument("--actor-role", default="COREpump", help="Actor role")
    p_claim.add_argument("--ttl", type=int, default=900, help="Lease TTL in seconds (default: 900)")

    subparsers.add_parser("release", parents=[common], help="Release item lease")

    p_trans = subparsers.add_parser("transition", parents=[common], help="Apply CAS state transition")
    p_trans.add_argument(
        "--to-lane",
        required=True,
        choices=["backlog", "ready", "in-progress", "review", "done", "blocked"],
        help="Target Scrumban lane",
    )
    p_trans.add_argument("--to-phase", choices=["CONCEIVE", "ORGANIZE", "RENDER", "EVOLVE"], help="Target phase")
    p_trans.add_argument("--to-gate-status", help="Target gate status")
    p_trans.add_argument("--expected-version", required=True, type=int, help="CAS expected item version")
    p_trans.add_argument("--idempotency-key", required=True, help="Unique idempotency key")
    p_trans.add_argument(
        "--harness",
        required=True,
        choices=["antigravity", "hermes", "human-ivan", "cli", "ci", "other"],
        help="Executing harness",
    )
    p_trans.add_argument("--actor-role", default="COREpump", help="Actor role")
    p_trans.add_argument(
        "--event-type",
        default="transition",
        choices=["transition", "gate_approved", "blocked", "closed", "note"],
        help="Event type",
    )
    p_trans.add_argument("--receipt", help="Optional receipt path for gate authority")
    p_trans.add_argument("--reviewer-session-id", help="Reviewer session ID for DEC-06")
    p_trans.add_argument("--needs-ivan", choices=["true", "false"], help="Update needs_ivan flag")

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "claim":
        return cmd_claim(args)
    if args.command == "release":
        return cmd_release(args)
    if args.command == "transition":
        return cmd_transition(args)
    return 2


if __name__ == "__main__":
    sys.exit(main())
