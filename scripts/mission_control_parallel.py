#!/usr/bin/env python3
"""Deterministic R0 parallel-session helper for MOVE 2.0 (Layers 2 & 4).

Subcommands:
  start-worktree  Create an isolated .worktrees/<slug> checkout and optionally claim a lease
  status          Show active git worktrees, shared leases, and pickup.yaml streams
  check-merge     Read-only pre-merge check (changed files, lease path overlaps, events/pickup mergeability)
  merge-events    Deterministically union two events.jsonl ledgers (append-only, deduped)
  merge-pickup    Deterministically merge multi-stream continuity/pickup.yaml without clobbering siblings
  finish-worktree Remove a finished linked worktree, prune metadata, and optionally release a lease
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

if __package__:
    from .mission_control_storage import replace_bytes, resolve_common_root, shared_leases_dir, workspace_lock
else:
    from mission_control_storage import replace_bytes, resolve_common_root, shared_leases_dir, workspace_lock


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9._-]+", "-", value.strip().lower()).strip("-._")
    return slug[:64] or "stream"


def _run_git(root: Path, *args: str, check: bool = False) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        check=check,
    )


def _parse_iso(ts: str) -> datetime:
    if ts.endswith("Z"):
        ts = ts[:-1] + "+00:00"
    return datetime.fromisoformat(ts)


def _parse_worktrees(root: Path) -> list[dict[str, str]]:
    res = _run_git(root, "worktree", "list", "--porcelain")
    if res.returncode != 0:
        return []
    entries: list[dict[str, str]] = []
    current: dict[str, str] = {}
    for line in res.stdout.splitlines():
        if not line.strip():
            if current:
                entries.append(current)
                current = {}
            continue
        if " " in line:
            k, v = line.split(" ", 1)
            current[k] = v.strip()
        else:
            current[line.strip()] = "true"
    if current:
        entries.append(current)
    return entries


def _load_leases(root: Path) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    leases_dir = shared_leases_dir(root)
    now = datetime.now(timezone.utc)
    active: list[dict[str, Any]] = []
    stale: list[dict[str, Any]] = []
    if not leases_dir.is_dir():
        return active, stale
    for path in sorted(leases_dir.glob("*.lease.json")):
        try:
            lease = json.loads(path.read_text(encoding="utf-8"))
            if _parse_iso(str(lease["expires_at"])) > now:
                active.append(lease)
            else:
                stale.append(lease)
        except Exception:
            stale.append({"item_id": path.name, "error": "unreadable"})
    return active, stale


def _paths_overlap(a: str, b: str) -> bool:
    na = a.replace("\\", "/").strip().lstrip("./")
    nb = b.replace("\\", "/").strip().lstrip("./")
    if na == nb:
        return True
    return nb.startswith(na.rstrip("/") + "/") or na.startswith(nb.rstrip("/") + "/")


def merge_events_text(base_text: str, incoming_text: str) -> tuple[list[dict[str, Any]], list[str]]:
    """Return (merged_events, conflicts) using append-only dedupe on event_id and idempotency_key."""
    merged: list[dict[str, Any]] = []
    by_event_id: dict[str, dict[str, Any]] = {}
    by_idem_key: dict[str, dict[str, Any]] = {}
    conflicts: list[str] = []

    for label, text in (("base", base_text), ("incoming", incoming_text)):
        for lineno, line in enumerate(text.splitlines(), start=1):
            stripped = line.strip()
            if not stripped:
                continue
            try:
                evt = json.loads(stripped)
            except ValueError as exc:
                conflicts.append(f"{label}:{lineno}: invalid JSON ({exc})")
                continue
            eid = str(evt.get("event_id") or "")
            ikey = str(evt.get("idempotency_key") or "")
            if eid and eid in by_event_id:
                if by_event_id[eid] != evt:
                    conflicts.append(f"event_id conflict for '{eid}'")
                continue
            if ikey and ikey in by_idem_key:
                if by_idem_key[ikey].get("new_state") != evt.get("new_state"):
                    conflicts.append(f"idempotency_key conflict for '{ikey}'")
                continue
            merged.append(evt)
            if eid:
                by_event_id[eid] = evt
            if ikey:
                by_idem_key[ikey] = evt
    return merged, conflicts


def merge_pickup_dicts(base: dict[str, Any], incoming: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    """Deterministically merge two pickup.yaml dicts without clobbering sibling streams."""
    merged = dict(base)
    conflicts: list[str] = []

    base_count = int(base.get("session_count", 0) or 0)
    inc_count = int(incoming.get("session_count", 0) or 0)
    merged["session_count"] = max(base_count, inc_count)
    if inc_count > base_count:
        for k in ("latest_session", "last_harness"):
            if k in incoming:
                merged[k] = incoming[k]

    base_sources = dict(base.get("sources") or {})
    inc_sources = dict(incoming.get("sources") or {})
    for k, v in inc_sources.items():
        if k in base_sources and base_sources[k] != v:
            conflicts.append(f"pickup source mismatch for '{k}': {base_sources[k]!r} vs {v!r}")
        else:
            base_sources[k] = v
    merged["sources"] = base_sources

    base_holds = list(base.get("holds") or [])
    for h in incoming.get("holds") or []:
        if h not in base_holds:
            base_holds.append(h)
    merged["holds"] = base_holds

    base_streams = dict(base.get("streams") or {}) if isinstance(base.get("streams"), dict) else {}
    inc_streams = dict(incoming.get("streams") or {}) if isinstance(incoming.get("streams"), dict) else {}
    for sid, sdata in inc_streams.items():
        if sid not in base_streams:
            base_streams[sid] = sdata
        elif isinstance(base_streams[sid], dict) and isinstance(sdata, dict):
            old_ts = str(base_streams[sid].get("updated_at") or "")
            new_ts = str(sdata.get("updated_at") or "")
            if new_ts >= old_ts:
                base_streams[sid] = sdata
    if base_streams:
        merged["streams"] = base_streams

    return merged, conflicts


def _show_git_file(root: Path, ref: str, rel_path: str) -> str:
    res = _run_git(root, "show", f"{ref}:{rel_path}")
    return res.stdout if res.returncode == 0 else ""


def cmd_start_worktree(args: argparse.Namespace) -> int:
    common = resolve_common_root(Path(args.root))
    slug = _slugify(args.name)
    branch = args.branch or f"feat/{slug}"
    wt_base = common / ".worktrees"
    wt_path = wt_base / slug

    # Safety check: ensure .worktrees/ is gitignored before creating anything inside repo.
    chk = _run_git(common, "check-ignore", "-q", ".worktrees/")
    if chk.returncode != 0:
        print("ERROR: '.worktrees/' is not ignored by Git. Add it to .gitignore first.", file=sys.stderr)
        return 1

    if wt_path.exists():
        print(f"ERROR: Worktree path already exists: {wt_path}", file=sys.stderr)
        return 1

    base_ref = args.base or "HEAD"
    head_check = _run_git(common, "rev-parse", "--short", base_ref)
    if head_check.returncode != 0:
        print(f"ERROR: Invalid base ref: {base_ref}", file=sys.stderr)
        return 1
    start_sha = head_check.stdout.strip()

    wt_base.mkdir(parents=True, exist_ok=True)
    branch_exists = _run_git(common, "show-ref", "--verify", "--quiet", f"refs/heads/{branch}").returncode == 0
    if branch_exists:
        res = _run_git(common, "worktree", "add", str(wt_path), branch)
    else:
        res = _run_git(common, "worktree", "add", str(wt_path), "-b", branch, start_sha)
    if res.returncode != 0:
        print(res.stderr.strip() or f"ERROR: git worktree add failed for {wt_path}", file=sys.stderr)
        return 1

    if args.item_id:
        if not args.session_id:
            print("ERROR: --session-id is required when --item-id is given", file=sys.stderr)
            return 1
        cmd = [
            sys.executable,
            "-B",
            str(Path(__file__).resolve().parent / "mission_control_transition.py"),
            "claim",
            "--root",
            str(wt_path),
            "--item-id",
            args.item_id,
            "--session-id",
            args.session_id,
            "--harness",
            args.harness,
            "--ttl",
            str(args.ttl),
            "--stream",
            args.stream or slug,
            "--branch",
            branch,
            "--worktree",
            str(wt_path),
        ]
        for cp in args.claim_path or []:
            cmd.extend(["--claim-path", cp])
        claim_res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if claim_res.returncode != 0:
            print(claim_res.stderr.strip(), file=sys.stderr)
            print(f"WORKTREE_CREATED {wt_path} (branch={branch}, base={start_sha}) [LEASE_FAILED]", file=sys.stderr)
            return 1
        print(claim_res.stdout.strip())

    print(f"WORKTREE_READY {wt_path} (branch={branch}, base={start_sha})")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    common = resolve_common_root(root)
    worktrees = _parse_worktrees(common)
    active, stale = _load_leases(common)
    pickup_path = common / "continuity" / "pickup.yaml"
    streams: dict[str, Any] = {}
    if pickup_path.is_file():
        idx = yaml.safe_load(pickup_path.read_text(encoding="utf-8")) or {}
        if isinstance(idx.get("streams"), dict):
            streams = idx["streams"]

    payload = {
        "common_root": str(common),
        "worktrees": worktrees,
        "active_leases": active,
        "stale_leases": stale,
        "streams": streams,
    }
    if args.json:
        print(json.dumps(payload, indent=2))
        return 0

    print(f"Parallel status | {common}")
    print(f"Worktrees: {len(worktrees)}")
    for wt in worktrees:
        print(f"  WT {wt.get('worktree')} | branch={wt.get('branch', '(detached)')} | head={wt.get('HEAD', '?')[:7]}")
    print(f"Active leases: {len(active)} | Stale leases: {len(stale)}")
    for lease in active:
        paths = f" paths={','.join(lease['claimed_paths'])}" if lease.get("claimed_paths") else ""
        print(
            f"  LEASE {lease.get('item_id')} | session={lease.get('session_id')} "
            f"| stream={lease.get('stream_id', '-')} | branch={lease.get('branch', '-')}{paths}"
        )
    print(f"Streams: {len(streams)}")
    for sid, sdata in sorted(streams.items()):
        if isinstance(sdata, dict):
            print(
                f"  STREAM {sid} | status={sdata.get('status', '?')} "
                f"| latest={sdata.get('latest_session', '?')} | branch={sdata.get('branch', '-')}"
            )
    return 0


def cmd_check_merge(args: argparse.Namespace) -> int:
    common = resolve_common_root(Path(args.root))
    target = args.target
    branch = args.branch

    diff_res = _run_git(common, "diff", "--name-only", f"{target}...{branch}")
    if diff_res.returncode != 0:
        print(diff_res.stderr.strip() or "ERROR: git diff failed", file=sys.stderr)
        return 1
    changed_files = [line.strip() for line in diff_res.stdout.splitlines() if line.strip()]

    active, _ = _load_leases(common)
    overlaps: list[str] = []
    for lease in active:
        if args.session_id and lease.get("session_id") == args.session_id:
            continue
        if lease.get("branch") == branch:
            continue
        for cp in lease.get("claimed_paths") or []:
            for cf in changed_files:
                if _paths_overlap(cf, cp):
                    overlaps.append(
                        f"{cf} overlaps {cp} (item={lease.get('item_id')}, session={lease.get('session_id')})"
                    )

    base_events = _show_git_file(common, target, "continuity/events.jsonl")
    inc_events = _show_git_file(common, branch, "continuity/events.jsonl")
    _, event_conflicts = merge_events_text(base_events, inc_events)

    base_pickup_raw = _show_git_file(common, target, "continuity/pickup.yaml")
    inc_pickup_raw = _show_git_file(common, branch, "continuity/pickup.yaml")
    base_pickup = yaml.safe_load(base_pickup_raw) or {} if base_pickup_raw else {}
    inc_pickup = yaml.safe_load(inc_pickup_raw) or {} if inc_pickup_raw else {}
    _, pickup_conflicts = merge_pickup_dicts(base_pickup, inc_pickup)

    ok = not overlaps and not event_conflicts and not pickup_conflicts
    report = {
        "ok": ok,
        "target": target,
        "branch": branch,
        "changed_files": changed_files,
        "lease_overlaps": overlaps,
        "event_conflicts": event_conflicts,
        "pickup_conflicts": pickup_conflicts,
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"CHECK-MERGE {branch} -> {target} | {'PASS' if ok else 'CONFLICTS'}")
        print(f"Changed files ({len(changed_files)}): {', '.join(changed_files) or '(none)'}")
        for msg in overlaps:
            print(f"  LEASE_OVERLAP: {msg}")
        for msg in event_conflicts:
            print(f"  EVENT_CONFLICT: {msg}")
        for msg in pickup_conflicts:
            print(f"  PICKUP_CONFLICT: {msg}")
    return 0 if ok else 1


def cmd_merge_events(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    ledger = root / "continuity" / "events.jsonl"
    if args.incoming_file:
        incoming_text = Path(args.incoming_file).read_text(encoding="utf-8")
    elif args.branch:
        incoming_text = _show_git_file(root, args.branch, "continuity/events.jsonl")
    else:
        print("ERROR: Provide either --incoming-file or --branch", file=sys.stderr)
        return 1

    with workspace_lock(root, writer=True) as state:
        base_text = ledger.read_text(encoding="utf-8") if ledger.is_file() else ""
        merged, conflicts = merge_events_text(base_text, incoming_text)
        if conflicts:
            for c in conflicts:
                print(f"EVENT_CONFLICT: {c}", file=sys.stderr)
            return 1
        out = "".join(json.dumps(e, separators=(",", ":")) + "\n" for e in merged)
        if not args.dry_run:
            replace_bytes(state, ledger, out.encode("utf-8"))
        print(f"{'DRY-RUN ' if args.dry_run else ''}MERGED_EVENTS count={len(merged)}")
    return 0


def cmd_merge_pickup(args: argparse.Namespace) -> int:
    root = Path(args.root).resolve()
    pickup_path = root / "continuity" / "pickup.yaml"
    if args.incoming_file:
        inc_raw = Path(args.incoming_file).read_text(encoding="utf-8")
    elif args.branch:
        inc_raw = _show_git_file(root, args.branch, "continuity/pickup.yaml")
    else:
        print("ERROR: Provide either --incoming-file or --branch", file=sys.stderr)
        return 1

    with workspace_lock(root, writer=True) as state:
        base = yaml.safe_load(pickup_path.read_text(encoding="utf-8")) or {} if pickup_path.is_file() else {}
        inc = yaml.safe_load(inc_raw) or {} if inc_raw else {}
        merged, conflicts = merge_pickup_dicts(base, inc)
        if conflicts:
            for c in conflicts:
                print(f"PICKUP_CONFLICT: {c}", file=sys.stderr)
            return 1
        if not args.dry_run:
            header = "# Local reading index only. These keys do not register topics or grant authority.\n"
            replace_bytes(state, pickup_path, (header + yaml.safe_dump(merged, sort_keys=False, allow_unicode=True)).encode("utf-8"))
        stream_count = len(merged.get("streams") or {})
        print(f"{'DRY-RUN ' if args.dry_run else ''}MERGED_PICKUP session_count={merged.get('session_count')} streams={stream_count}")
    return 0


def cmd_finish_worktree(args: argparse.Namespace) -> int:
    common = resolve_common_root(Path(args.root))
    wt_path = Path(args.worktree)
    if not wt_path.is_absolute():
        wt_path = (common / args.worktree).resolve()

    rm_args = ["worktree", "remove"]
    if args.force:
        rm_args.append("--force")
    rm_args.append(str(wt_path))
    res = _run_git(common, *rm_args)
    if res.returncode != 0:
        print(res.stderr.strip() or f"ERROR: git worktree remove failed for {wt_path}", file=sys.stderr)
        return 1

    _run_git(common, "worktree", "prune")
    if args.item_id and args.session_id:
        rel_res = subprocess.run(
            [
                sys.executable,
                "-B",
                str(Path(__file__).resolve().parent / "mission_control_transition.py"),
                "release",
                "--root",
                str(common),
                "--item-id",
                args.item_id,
                "--session-id",
                args.session_id,
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        if rel_res.returncode != 0:
            print(rel_res.stderr.strip(), file=sys.stderr)
            return 1
        print(rel_res.stdout.strip())
    print(f"WORKTREE_REMOVED {wt_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="MOVE 2.0 parallel-session worktree & merge CLI.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_start = sub.add_parser("start-worktree", help="Create isolated .worktrees/<name> and optional lease")
    p_start.add_argument("--root", default=".", help="Repository root")
    p_start.add_argument("--name", required=True, help="Worktree slug")
    p_start.add_argument("--branch", default=None, help="Branch name (default: feat/<name>)")
    p_start.add_argument("--base", default="HEAD", help="Base ref (default: HEAD)")
    p_start.add_argument("--item-id", default=None, help="Optional item ID to claim")
    p_start.add_argument("--session-id", default=None, help="Session ID for lease claim")
    p_start.add_argument("--harness", default="antigravity", help="Harness name for lease claim")
    p_start.add_argument("--stream", default=None, help="Optional logical stream ID")
    p_start.add_argument("--ttl", type=int, default=900, help="Lease TTL seconds")
    p_start.add_argument("--claim-path", action="append", default=None, help="Repo-relative path to claim (repeatable)")

    p_stat = sub.add_parser("status", help="Show worktrees, shared leases, and streams")
    p_stat.add_argument("--root", default=".", help="Repository root")
    p_stat.add_argument("--json", action="store_true", help="Emit JSON output")

    p_chk = sub.add_parser("check-merge", help="Read-only pre-merge compatibility check")
    p_chk.add_argument("--root", default=".", help="Repository root")
    p_chk.add_argument("--branch", required=True, help="Branch to integrate")
    p_chk.add_argument("--target", default="main", help="Target branch (default: main)")
    p_chk.add_argument("--session-id", default=None, help="Ignore caller's own lease when checking overlaps")
    p_chk.add_argument("--json", action="store_true", help="Emit JSON output")

    p_me = sub.add_parser("merge-events", help="Deterministically union events.jsonl")
    p_me.add_argument("--root", default=".", help="Repository root")
    p_me.add_argument("--branch", default=None, help="Source branch")
    p_me.add_argument("--incoming-file", default=None, help="Incoming events.jsonl path")
    p_me.add_argument("--dry-run", action="store_true", help="Validate without writing")

    p_mp = sub.add_parser("merge-pickup", help="Deterministically merge multi-stream pickup.yaml")
    p_mp.add_argument("--root", default=".", help="Repository root")
    p_mp.add_argument("--branch", default=None, help="Source branch")
    p_mp.add_argument("--incoming-file", default=None, help="Incoming pickup.yaml path")
    p_mp.add_argument("--dry-run", action="store_true", help="Validate without writing")

    p_fin = sub.add_parser("finish-worktree", help="Remove a finished worktree and optionally release its lease")
    p_fin.add_argument("--root", default=".", help="Repository root")
    p_fin.add_argument("--worktree", required=True, help="Worktree path")
    p_fin.add_argument("--item-id", default=None, help="Optional leased item ID to release")
    p_fin.add_argument("--session-id", default=None, help="Session ID owning the lease")
    p_fin.add_argument("--force", action="store_true", help="Force removal")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "start-worktree":
        return cmd_start_worktree(args)
    if args.command == "status":
        return cmd_status(args)
    if args.command == "check-merge":
        return cmd_check_merge(args)
    if args.command == "merge-events":
        return cmd_merge_events(args)
    if args.command == "merge-pickup":
        return cmd_merge_pickup(args)
    if args.command == "finish-worktree":
        return cmd_finish_worktree(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
