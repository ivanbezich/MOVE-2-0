#!/usr/bin/env python3
"""Deterministic Mission Control transition & lease CLI for MOVE 2.0.

Subcommands:
  claim      Acquire a short-lived lease for an item (shared across worktrees)
  renew      Extend an active lease held by the caller session
  release    Release a lease for an item
  list       List active and stale leases across all worktrees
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
    from .mission_control_pickup import validate_receipt_ref
    from .mission_control_router import evaluate_claim_route, load_resource_register
    from .mission_control_storage import commit_transition, replace_bytes, shared_leases_dir, workspace_lock
else:
    from mission_control_pickup import validate_receipt_ref
    from mission_control_router import evaluate_claim_route, load_resource_register
    from mission_control_storage import commit_transition, replace_bytes, shared_leases_dir, workspace_lock


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


DEFAULT_KERNEL_PREFIXES: tuple[str, ...] = (
    "governance/",
    "config/schema/",
    "config/governance-policy.yaml",
    "scripts/verify_move_contracts.py",
)


def _find_unfinished_dependencies(root: Path, item: dict[str, Any]) -> list[tuple[str, str]]:
    """Return (dep_id, lane_or_missing) for any depends_on item that is not done."""
    items_dir = root / "continuity" / "items"
    unfinished: list[tuple[str, str]] = []
    for raw_dep in item.get("depends_on") or []:
        dep_id = str(raw_dep).strip()
        if not dep_id:
            continue
        dep_path = items_dir / f"{dep_id}.yaml"
        if not dep_path.is_file():
            unfinished.append((dep_id, "missing"))
            continue
        dep_data = yaml.safe_load(dep_path.read_text(encoding="utf-8")) or {}
        dep_lane = str(dep_data.get("lane") or "unknown")
        if dep_lane != "done":
            unfinished.append((dep_id, dep_lane))
    return unfinished


def _find_active_dependency_neighbors(
    root: Path,
    leases_dir: Path,
    item_id: str,
    item: dict[str, Any],
    now: datetime,
) -> list[str]:
    """Return warning messages for actively leased upstream/downstream/accelerated neighbors."""
    if not leases_dir.is_dir():
        return []
    items_dir = root / "continuity" / "items"
    my_deps = {str(d).strip() for d in (item.get("depends_on") or []) if str(d).strip()}
    my_accel = {str(a).strip() for a in (item.get("accelerates") or []) if str(a).strip()}
    warnings: list[str] = []
    for path in sorted(leases_dir.glob("*.lease.json")):
        other_lease = read_lease(path)
        if not other_lease or not is_lease_active(other_lease, now):
            continue
        other_id = str(other_lease.get("item_id") or "")
        if not other_id or other_id == item_id:
            continue
        other_session = str(other_lease.get("session_id") or "unknown")
        if other_id in my_deps:
            warnings.append(f"upstream '{other_id}' is leased by session '{other_session}'")
            continue
        if other_id in my_accel:
            warnings.append(f"accelerated item '{other_id}' is leased by session '{other_session}'")
            continue
        other_path = items_dir / f"{other_id}.yaml"
        if other_path.is_file():
            other_data = yaml.safe_load(other_path.read_text(encoding="utf-8")) or {}
            other_deps = {str(d).strip() for d in (other_data.get("depends_on") or []) if str(d).strip()}
            if item_id in other_deps:
                warnings.append(f"downstream '{other_id}' (depends on '{item_id}') is leased by session '{other_session}'")
    return warnings


def validate_track_sprint_binding(item: dict[str, Any]) -> tuple[bool, str | None]:
    """Ensure sprint_id is only attached to track=='sprint' (or legacy items without track)."""
    track = item.get("track")
    sprint_id = item.get("sprint_id")
    if sprint_id and track in ("ops", "runtime"):
        return (
            False,
            f"SPRINT_TRACK_MISMATCH: Item '{item.get('item_id')}' has sprint_id '{sprint_id}' "
            f"on track '{track}'; sprint_id is only permitted on track 'sprint'.",
        )
    return True, None


def load_governance_policy(root: Path) -> dict[str, Any] | None:
    """Load config/governance-policy.yaml if present."""
    policy_path = root / "config" / "governance-policy.yaml"
    if not policy_path.is_file():
        return None
    loaded = yaml.safe_load(policy_path.read_text(encoding="utf-8"))
    return loaded if isinstance(loaded, dict) else None


def evaluate_hotfix_eligibility(
    changed_files: list[str],
    blocking_live_work: bool,
    zero_scope_creep: bool,
    policy: dict[str, Any] | None = None,
) -> tuple[bool, list[str]]:
    """Evaluate the 3 deterministic Hotfix entry criteria."""
    gate_cfg = (policy or {}).get("hotfix_gate", {}) if isinstance(policy, dict) else {}
    max_files = int(gate_cfg.get("max_files", 2))
    prefixes = tuple(gate_cfg.get("kernel_path_prefixes") or DEFAULT_KERNEL_PREFIXES)
    reasons: list[str] = []

    if not changed_files:
        reasons.append("No changed files supplied for hotfix evaluation.")
    elif len(changed_files) > max_files:
        reasons.append(f"Changed file count {len(changed_files)} exceeds hotfix limit of {max_files}.")

    for raw_path in changed_files:
        norm = raw_path.replace("\\", "/").lstrip("./")
        if any(norm == p.rstrip("/") or norm.startswith(p) for p in prefixes):
            reasons.append(f"Kernel path '{norm}' is not eligible for hotfix.")

    if not blocking_live_work:
        reasons.append("Hotfix requires blocking_live_work=True.")
    if not zero_scope_creep:
        reasons.append("Hotfix requires zero_scope_creep=True.")

    return len(reasons) == 0, reasons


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


def _norm_paths(paths: list[str] | None) -> list[str]:
    if not paths:
        return []
    out: list[str] = []
    for raw in paths:
        cleaned = raw.replace("\\", "/").strip().lstrip("./")
        if cleaned and cleaned not in out:
            out.append(cleaned)
    return sorted(out)


def _paths_overlap(a: str, b: str) -> bool:
    if a == b:
        return True
    a_dir = a.rstrip("/") + "/"
    b_dir = b.rstrip("/") + "/"
    return b.startswith(a_dir) or a.startswith(b_dir)


def _find_path_conflicts(
    leases_dir: Path,
    *,
    exclude_item: str,
    session_id: str,
    claimed_paths: list[str],
    now: datetime,
) -> list[tuple[str, str, str, str]]:
    if not claimed_paths or not leases_dir.is_dir():
        return []
    conflicts: list[tuple[str, str, str, str]] = []
    for path in sorted(leases_dir.glob("*.lease.json")):
        try:
            other = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if not is_lease_active(other, now):
            continue
        if other.get("item_id") == exclude_item or other.get("session_id") == session_id:
            continue
        other_paths = _norm_paths(other.get("claimed_paths"))
        for mine in claimed_paths:
            for theirs in other_paths:
                if _paths_overlap(mine, theirs):
                    conflicts.append((str(other.get("item_id")), str(other.get("session_id")), mine, theirs))
    return conflicts


def _detect_branch(root: Path) -> str | None:
    if not (root / ".git").exists():
        return None
    res = subprocess.run(
        ["git", "-C", str(root), "branch", "--show-current"],
        capture_output=True,
        text=True,
        check=False,
    )
    branch = res.stdout.strip()
    return branch if res.returncode == 0 and branch else None


def cmd_claim(args: argparse.Namespace) -> int:
    with workspace_lock(Path(args.root), writer=True) as state:
        return _claim(args, state)


def _claim(args: argparse.Namespace, state: Path) -> int:
    root = Path(args.root).resolve()
    item_path = root / "continuity" / "items" / f"{args.item_id}.yaml"
    if not item_path.is_file():
        print(f"ERROR: Item not found: {item_path}", file=sys.stderr)
        return 1

    leases_dir = shared_leases_dir(root)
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

    item = yaml.safe_load(item_path.read_text(encoding="utf-8")) or {}
    dep_override = (getattr(args, "allow_dep_override", None) or "").strip()
    unfinished_deps = _find_unfinished_dependencies(root, item)
    if unfinished_deps and not dep_override:
        dep_summary = ", ".join(f"{dep} ({lane})" for dep, lane in unfinished_deps)
        print(
            f"DEP_BLOCKED: Item '{args.item_id}' has unfinished depends_on prerequisite(s): {dep_summary}. "
            f"Finish upstream first or pass --allow-dep-override \"<reason>\".",
            file=sys.stderr,
        )
        return 1
    if unfinished_deps and dep_override:
        dep_summary = ", ".join(f"{dep} ({lane})" for dep, lane in unfinished_deps)
        print(
            f"DEP_OVERRIDE: Claiming '{args.item_id}' despite unfinished prerequisite(s) [{dep_summary}]: {dep_override}",
            file=sys.stderr,
        )
    for warn in _find_active_dependency_neighbors(root, leases_dir, args.item_id, item, now):
        print(f"DEP_NEIGHBOR_WARNING: {warn}", file=sys.stderr)

    claimed_paths = _norm_paths(getattr(args, "claim_path", None))
    overlaps = _find_path_conflicts(
        leases_dir,
        exclude_item=args.item_id,
        session_id=args.session_id,
        claimed_paths=claimed_paths,
        now=now,
    )
    if overlaps:
        other_item, other_session, mine, theirs = overlaps[0]
        print(
            f"PATH_CONFLICT: Path '{mine}' overlaps '{theirs}' claimed by "
            f"item='{other_item}' session='{other_session}'",
            file=sys.stderr,
        )
        return 1

    expires_at = now + timedelta(seconds=args.ttl)
    branch = getattr(args, "branch", None) or _detect_branch(root)
    worktree_path = getattr(args, "worktree", None) or str(root)
    lease: dict[str, Any] = {
        "item_id": args.item_id,
        "session_id": args.session_id,
        "harness": args.harness,
        "actor_role": args.actor_role,
        "acquired_at": utc_iso(now),
        "expires_at": utc_iso(expires_at),
        "ttl_seconds": args.ttl,
    }
    if getattr(args, "stream", None):
        lease["stream_id"] = args.stream
    if branch:
        lease["branch"] = branch
    if worktree_path:
        lease["worktree_path"] = worktree_path
    base_sha = get_anchored_sha(root)
    if base_sha != "0000000":
        lease["base_sha"] = base_sha
    if claimed_paths:
        lease["claimed_paths"] = claimed_paths
    if unfinished_deps and dep_override:
        lease["dep_override_reason"] = dep_override

    reg_path = getattr(args, "resource_register", None)
    strict_route = bool(getattr(args, "strict_route", False))
    if reg_path or strict_route:
        resources = load_resource_register(Path(reg_path)) if reg_path else None
        route_res = evaluate_claim_route(
            item,
            resources,
            caller_capabilities=getattr(args, "caller_cap", None),
        )
        if strict_route and route_res["decision"] == "hold_for_human":
            print(
                f"ROUTE_HOLD: Item '{args.item_id}' routed to hold_for_human: "
                f"{'; '.join(route_res['reasons'])}",
                file=sys.stderr,
            )
            return 2
        lease["route_decision"] = route_res["decision"]
        lease["unattended_eligible"] = route_res["unattended_eligible"]

    replace_bytes(state, lease_path, (json.dumps(lease, indent=2) + "\n").encode())
    print(f"CLAIMED {args.item_id} for session={args.session_id} until={lease['expires_at']}")
    return 0


def cmd_route(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    item_path = root / "continuity" / "items" / f"{args.item_id}.yaml"
    if not item_path.is_file():
        print(f"ERROR: Item not found: {item_path}", file=sys.stderr)
        return 1
    item = yaml.safe_load(item_path.read_text(encoding="utf-8"))

    track_ok, track_err = validate_track_sprint_binding(item)
    if not track_ok:
        print(track_err, file=sys.stderr)
        return 1

    if item.get("execution_mode") == "hotfix" and getattr(args, "hotfix_file", None):
        policy = load_governance_policy(root)
        hf_ok, hf_reasons = evaluate_hotfix_eligibility(
            list(args.hotfix_file),
            bool(getattr(args, "blocking_live_work", False)),
            bool(getattr(args, "zero_scope_creep", False)),
            policy=policy,
        )
        if not hf_ok:
            print(f"HOTFIX_GATE_FAILED: {'; '.join(hf_reasons)}", file=sys.stderr)
            return 1
    resources = load_resource_register(Path(args.resource_register)) if args.resource_register else None
    result = evaluate_claim_route(
        item,
        resources,
        caller_capabilities=args.caller_cap,
    )
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        matched = ", ".join(r["resource_id"] for r in result["matched_resources"]) or "none"
        print(
            f"ROUTE {args.item_id}: decision={result['decision']} "
            f"unattended_eligible={result['unattended_eligible']} matched=[{matched}]"
        )
        for reason in result["reasons"]:
            print(f"  - {reason}")
    if args.strict_route and result["decision"] == "hold_for_human":
        return 2
    return 0


def cmd_renew(args: argparse.Namespace) -> int:
    with workspace_lock(Path(args.root), writer=True) as state:
        return _renew(args, state)


def _renew(args: argparse.Namespace, state: Path) -> int:
    root = Path(args.root).resolve()
    leases_dir = shared_leases_dir(root)
    lease_path = leases_dir / f"{args.item_id}.lease.json"
    existing = read_lease(lease_path)
    now = utc_now()
    if not existing:
        print(f"LEASE_NOT_FOUND: No lease for '{args.item_id}'. Run 'claim' first.", file=sys.stderr)
        return 1
    if is_lease_active(existing, now) and existing["session_id"] != args.session_id:
        print(
            f"LEASE_CONFLICT: Cannot renew '{args.item_id}' held by session '{existing['session_id']}'",
            file=sys.stderr,
        )
        return 1
    if existing["session_id"] != args.session_id:
        print(
            f"LEASE_EXPIRED: Lease for '{args.item_id}' expired (last owner '{existing['session_id']}'). "
            f"Run 'claim' to acquire.",
            file=sys.stderr,
        )
        return 1

    expires_at = now + timedelta(seconds=args.ttl)
    updated = dict(existing)
    updated["expires_at"] = utc_iso(expires_at)
    updated["renewed_at"] = utc_iso(now)
    updated["ttl_seconds"] = args.ttl
    replace_bytes(state, lease_path, (json.dumps(updated, indent=2) + "\n").encode())
    print(f"RENEWED {args.item_id} for session={args.session_id} until={updated['expires_at']}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    with workspace_lock(Path(args.root)):
        return _list_leases(args)


def _list_leases(args: argparse.Namespace) -> int:
    leases_dir = shared_leases_dir(Path(args.root))
    now = utc_now()
    active: list[dict[str, Any]] = []
    stale: list[dict[str, Any]] = []
    if leases_dir.is_dir():
        for path in sorted(leases_dir.glob("*.lease.json")):
            try:
                lease = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                stale.append({"item_id": path.name, "error": "unreadable"})
                continue
            if is_lease_active(lease, now):
                active.append(lease)
            else:
                stale.append(lease)

    if args.json:
        print(json.dumps({"active": active, "stale": stale, "leases_dir": str(leases_dir)}, indent=2))
        return 0

    print(f"Leases root: {leases_dir}")
    print(f"Active: {len(active)} | Stale: {len(stale)}")
    for lease in active:
        extra: list[str] = []
        if lease.get("stream_id"):
            extra.append(f"stream={lease['stream_id']}")
        if lease.get("branch"):
            extra.append(f"branch={lease['branch']}")
        if lease.get("claimed_paths"):
            extra.append(f"paths={','.join(lease['claimed_paths'])}")
        suffix = (" " + " ".join(extra)) if extra else ""
        print(
            f"ACTIVE {lease.get('item_id')}: session={lease.get('session_id')} "
            f"harness={lease.get('harness')} until={lease.get('expires_at')}{suffix}"
        )
    for lease in stale:
        print(
            f"STALE  {lease.get('item_id')}: session={lease.get('session_id', '?')} "
            f"expired={lease.get('expires_at', lease.get('error', '?'))}"
        )
    return 0


def cmd_release(args: argparse.Namespace) -> int:
    with workspace_lock(Path(args.root), writer=True):
        return _release(args)


def _release(args: argparse.Namespace) -> int:
    root = Path(args.root)
    lease_path = shared_leases_dir(root) / f"{args.item_id}.lease.json"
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

    track_ok, track_err = validate_track_sprint_binding(item)
    if not track_ok:
        print(track_err, file=sys.stderr)
        return 1

    if item.get("execution_mode") == "hotfix" and getattr(args, "hotfix_file", None):
        policy = load_governance_policy(root)
        hf_ok, hf_reasons = evaluate_hotfix_eligibility(
            list(args.hotfix_file),
            bool(getattr(args, "blocking_live_work", False)),
            bool(getattr(args, "zero_scope_creep", False)),
            policy=policy,
        )
        if not hf_ok:
            print(f"HOTFIX_GATE_FAILED: {'; '.join(hf_reasons)}", file=sys.stderr)
            return 1

    # 3. Lease conflict & claim-first check (shared across linked worktrees)
    lease_path = shared_leases_dir(root) / f"{args.item_id}.lease.json"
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
            f"Run 'mission_control_transition.py claim' first.",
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

    if args.to_lane == "in-progress":
        dep_override = (getattr(args, "allow_dep_override", None) or "").strip()
        unfinished_deps = _find_unfinished_dependencies(root, item)
        if unfinished_deps and not dep_override:
            dep_summary = ", ".join(f"{dep} ({lane})" for dep, lane in unfinished_deps)
            print(
                f"DEP_BLOCKED: Cannot move '{args.item_id}' to 'in-progress' with unfinished depends_on: {dep_summary}. "
                f"Finish upstream first or pass --allow-dep-override \"<reason>\".",
                file=sys.stderr,
            )
            return 1
        if unfinished_deps and dep_override:
            dep_summary = ", ".join(f"{dep} ({lane})" for dep, lane in unfinished_deps)
            print(
                f"DEP_OVERRIDE: Moving '{args.item_id}' to 'in-progress' despite unfinished [{dep_summary}]: {dep_override}",
                file=sys.stderr,
            )

    # 5. Human Gate Approval Authority check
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

    # 6a. Guard against invalid jumps into lane 'review' (applies to all harnesses, including human-ivan)
    if args.to_lane == "review" and item.get("lane") != "review":
        if item.get("lane") != "in-progress":
            print(
                f"INVALID_REVIEW_TRANSITION: Cannot move '{args.item_id}' from '{item.get('lane')}' to 'review'. "
                f"Move to 'in-progress' and record work/output first.",
                file=sys.stderr,
            )
            return 1
        effective_phase = args.to_phase or item.get("phase")
        has_output = bool(
            item.get("builder_session_id")
            or item.get("blueprint_ref")
            or item.get("receipt_ref")
            or args.receipt
        )
        if effective_phase == "CONCEIVE" and not has_output:
            print(
                f"REVIEW_REQUIRES_OUTPUT: Cannot move '{args.item_id}' to 'review' while in CONCEIVE "
                f"with no builder_session_id, blueprint_ref, or receipt_ref.",
                file=sys.stderr,
            )
            return 1

    # 6b. Independent Implementation Review self-review check on review -> done or CLOSED
    is_closing = (
        (item.get("lane") == "review" and args.to_lane == "done")
        or args.to_gate_status == "CLOSED"
        or args.event_type == "closed"
    )
    execution_mode = item.get("execution_mode")
    legacy_waiver = getattr(args, "dec06_waiver", None)  # plain-language: allow-code
    if legacy_waiver:
        print(
            "DEPRECATION: --dec06-waiver is deprecated; use --review-waiver instead.",  # plain-language: allow-code
            file=sys.stderr,
        )
    cli_waiver = args.review_waiver or legacy_waiver
    waiver = cli_waiver or item.get("review_waiver") or item.get("dec06_waiver")  # plain-language: allow-code
    if cli_waiver and execution_mode != "fast-track":
        print(
            "REVIEW_WAIVER_REQUIRES_FAST_TRACK: --review-waiver is only permitted when execution_mode is 'fast-track'",
            file=sys.stderr,
        )
        return 1
    reviewer_id = args.reviewer_session_id or item.get("reviewer_session_id")
    if is_closing:
        builder_id = item.get("builder_session_id")
        effective_reviewer = reviewer_id or args.session_id
        if execution_mode == "fast-track" and waiver:
            if effective_reviewer:
                reviewer_id = effective_reviewer
        elif not builder_id or not effective_reviewer or builder_id == effective_reviewer:
            print(
                f"SELF_REVIEW_FORBIDDEN: builder_session_id ({builder_id}) "
                f"must differ from reviewer_session_id ({effective_reviewer})",
                file=sys.stderr,
            )
            return 1
        else:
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
    if waiver and execution_mode == "fast-track":
        item["review_waiver"] = waiver
    if args.receipt:
        if is_closing:
            norm_ref, receipt_err = validate_receipt_ref(root, args.receipt, args.item_id, allow_absolute=True)
            if receipt_err:
                print(f"INVALID_RECEIPT_REF: {receipt_err}", file=sys.stderr)
                return 1
            item["receipt_ref"] = norm_ref
        else:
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
    if waiver and execution_mode == "fast-track":
        event["review_waiver"] = waiver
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
    p_claim.add_argument("--actor-role", default="COREpump", help="Actor role")  # plain-language: allow-code
    p_claim.add_argument("--ttl", type=int, default=900, help="Lease TTL in seconds (default: 900)")
    p_claim.add_argument("--stream", help="Optional logical stream ID")
    p_claim.add_argument("--branch", help="Optional git branch bound to this lease")
    p_claim.add_argument("--worktree", help="Optional git worktree path bound to this lease")
    p_claim.add_argument(
        "--claim-path",
        action="append",
        default=None,
        help="Optional repo-relative path or directory prefix to guard against overlapping writers (repeatable)",
    )
    p_claim.add_argument("--resource-register", help="Optional explicit resource-register JSON path for claim-time routing")
    p_claim.add_argument("--caller-cap", action="append", default=None, help="Caller capability available locally (repeatable)")
    p_claim.add_argument("--strict-route", action="store_true", help="Exit 2 and refuse claim if router returns hold_for_human")
    p_claim.add_argument(
        "--allow-dep-override",
        default=None,
        help="Explicit reason to override DEP_BLOCKED when depends_on prerequisites are not yet done",
    )

    p_route = subparsers.add_parser("route", help="Evaluate deterministic claim-time route for an item")
    p_route.add_argument("--root", required=True, help="Path to MOVE workspace root")
    p_route.add_argument("--item-id", required=True, help="Work item ID")
    p_route.add_argument("--resource-register", help="Optional explicit resource-register JSON path")
    p_route.add_argument("--caller-cap", action="append", default=None, help="Caller capability available locally (repeatable)")
    p_route.add_argument("--json", action="store_true", help="Emit JSON output")
    p_route.add_argument("--strict-route", action="store_true", help="Exit 2 if decision is hold_for_human")

    p_renew = subparsers.add_parser("renew", parents=[common], help="Extend an active item lease")
    p_renew.add_argument("--ttl", type=int, default=900, help="New TTL in seconds from now (default: 900)")

    subparsers.add_parser("release", parents=[common], help="Release item lease")

    p_list = subparsers.add_parser("list", help="List active and stale leases across all worktrees")
    p_list.add_argument("--root", required=True, help="Path to MOVE workspace root")
    p_list.add_argument("--json", action="store_true", help="Emit JSON output")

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
    p_trans.add_argument("--actor-role", default="COREpump", help="Actor role")  # plain-language: allow-code
    p_trans.add_argument(
        "--event-type",
        default="transition",
        choices=["transition", "gate_approved", "blocked", "closed", "note"],
        help="Event type",
    )
    p_trans.add_argument("--receipt", help="Optional receipt path for gate authority")
    p_trans.add_argument("--reviewer-session-id", help="Reviewer session ID for Independent Implementation Review")
    p_trans.add_argument(
        "--review-waiver",
        help="Explicit Independent Implementation Review waiver reason (permitted only when item execution_mode is 'fast-track')",
    )
    p_trans.add_argument(
        "--dec06-waiver",  # plain-language: allow-code
        help="Deprecated 1-cycle alias for --review-waiver",
    )
    p_trans.add_argument("--needs-ivan", choices=["true", "false"], help="Update needs_ivan flag")
    p_trans.add_argument("--hotfix-file", action="append", default=None, help="Changed file path for hotfix gate")
    p_trans.add_argument("--blocking-live-work", action="store_true", help="Confirm hotfix blocks live work")
    p_trans.add_argument("--zero-scope-creep", action="store_true", help="Confirm hotfix introduces zero scope creep")
    p_trans.add_argument(
        "--allow-dep-override",
        default=None,
        help="Explicit reason to override DEP_BLOCKED when moving to in-progress with unfinished depends_on",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    if args.command == "claim":
        return cmd_claim(args)
    if args.command == "renew":
        return cmd_renew(args)
    if args.command == "release":
        return cmd_release(args)
    if args.command == "list":
        return cmd_list(args)
    if args.command == "route":
        return cmd_route(args)
    if args.command == "transition":
        return cmd_transition(args)
    return 2


if __name__ == "__main__":
    sys.exit(main())
