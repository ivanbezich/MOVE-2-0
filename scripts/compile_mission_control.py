#!/usr/bin/env python3
"""Deterministic R0 Mission Control compiler for MOVE 2.0 (Layer 1).

Reads Git SoT (continuity/items/*.yaml, continuity/events.jsonl,
continuity/current-state.yaml, continuity/receipts/*.md) and active leases
to emit derived views under continuity/views/:
  - mission-control-snapshot.json
  - board.md
  - roadmap.mmd
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

if __package__:
    from . import mc_pickup
    from .mc_storage import replace_bytes, workspace_lock
else:
    import mc_pickup
    from mc_storage import replace_bytes, workspace_lock

LANES = ("backlog", "ready", "in-progress", "review", "blocked", "done")
DEFAULT_WIP_LIMITS: dict[str, int] = {
    "in-progress": 3,
    "review": 3,
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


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


def load_items(root: Path) -> list[dict[str, Any]]:
    items_dir = root / "continuity" / "items"
    if not items_dir.is_dir():
        return []
    items: list[dict[str, Any]] = []
    for path in sorted(items_dir.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            items.append(data)
    return items


def load_sprints(root: Path) -> list[dict[str, Any]]:
    sprints_dir = root / "continuity" / "sprints"
    if not sprints_dir.is_dir():
        return []
    sprints: list[dict[str, Any]] = []
    for path in sorted(sprints_dir.glob("*.yaml")):
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            sprints.append(data)
    return sprints


def load_events(root: Path) -> list[dict[str, Any]]:
    events_path = root / "continuity" / "events.jsonl"
    if not events_path.is_file():
        return []
    events: list[dict[str, Any]] = []
    for line in events_path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        events.append(json.loads(stripped))
    return events


def load_leases(root: Path, now: datetime) -> tuple[list[dict[str, Any]], list[str]]:
    leases_dir = root / "continuity" / "leases"
    if not leases_dir.is_dir():
        return [], []
    active: list[dict[str, Any]] = []
    stale: list[str] = []
    for path in sorted(leases_dir.glob("*.lease.json")):
        try:
            lease = json.loads(path.read_text(encoding="utf-8"))
            expires_at = parse_iso(str(lease["expires_at"]))
            if expires_at > now:
                active.append(lease)
            else:
                stale.append(str(lease.get("item_id") or path.name))
        except Exception:
            stale.append(path.name)
    return active, stale


def compute_projection_hash(
    items: list[dict[str, Any]],
    events: list[dict[str, Any]],
    current_state: dict[str, Any],
    receipts: list[str],
    active_leases: list[dict[str, Any]],
    sprints: list[dict[str, Any]] | None = None,
    pickup: dict[str, Any] | None = None,
) -> str:
    canonical: dict[str, Any] = {
        "items": items,
        "events": events,
        "current_state": current_state,
        "pickup": pickup,
        "receipts": receipts,
        "active_leases": [
            {"item_id": l.get("item_id"), "session_id": l.get("session_id"), "expires_at": l.get("expires_at")}
            for l in active_leases
        ],
    }
    if sprints:
        canonical["sprints"] = sprints
    blob = json.dumps(canonical, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:16]


def build_snapshot(root: Path, now: datetime | None = None) -> dict[str, Any]:
    with workspace_lock(root):
        return _build_snapshot(root, now)


def _build_snapshot(root: Path, now: datetime | None = None, *, context=None) -> dict[str, Any]:
    now_dt = now or datetime.now(timezone.utc)
    items = load_items(root)
    sprints = load_sprints(root)
    events = load_events(root)
    active_leases, stale_leases = load_leases(root, now_dt)

    state_path = root / "continuity" / "current-state.yaml"
    current_state: dict[str, Any] = {}
    if state_path.is_file():
        loaded = yaml.safe_load(state_path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            current_state = loaded

    receipts_dir = root / "continuity" / "receipts"
    receipts = sorted(p.name for p in receipts_dir.glob("RECEIPT_*.md")) if receipts_dir.is_dir() else []

    wip_summary: dict[str, int] = {lane: 0 for lane in LANES}
    dec06_violations: list[str] = []
    needs_ivan_queue: list[dict[str, Any]] = []

    for item in items:
        lane = str(item.get("lane", "backlog"))
        weight = int(item.get("wip_weight", 0))
        if lane in wip_summary:
            wip_summary[lane] += weight if weight > 0 else (1 if lane in ("in-progress", "review") else 0)
        if item.get("needs_ivan") and lane != "done":
            needs_ivan_queue.append(
                {
                    "item_id": item["item_id"],
                    "title": item["title"],
                    "lane": lane,
                    "gate_status": item["gate_status"],
                    "accountable_role": item["accountable_role"],
                }
            )
        if str(item.get("gate_status", "")).upper() == "CLOSED":
            b_id = item.get("builder_session_id")
            r_id = item.get("reviewer_session_id")
            if not b_id or not r_id or b_id == r_id:
                dec06_violations.append(str(item.get("item_id")))

    wip_warnings: list[dict[str, Any]] = []
    for lane, cap in DEFAULT_WIP_LIMITS.items():
        cur = wip_summary.get(lane, 0)
        if cur > cap:
            wip_warnings.append(
                {
                    "lane": lane,
                    "current_wip": cur,
                    "soft_limit": cap,
                    "message": f"Soft WIP cap exceeded in '{lane}': {cur} > {cap}",
                }
            )

    pickup, index = mc_pickup.pickup_inputs(root, current_state, items, events)
    if context is not None:
        context.update(state=current_state, index=index)
    projection_hash = compute_projection_hash(items, events, current_state, receipts, active_leases,
                                              sprints=sprints, pickup=pickup)

    return {
        "schema_version": "1.0",
        "compiled_at": now_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_repo": str(root.resolve()),
        "anchored_sha": get_anchored_sha(root),
        "projection_hash": projection_hash,
        "pickup": pickup,
        "wip_limits": dict(DEFAULT_WIP_LIMITS),
        "wip_summary": wip_summary,
        "wip_warnings": wip_warnings,
        "items": items,
        "sprints": sprints,
        "needs_ivan_queue": needs_ivan_queue,
        "active_leases": active_leases,
        "health_checks": {
            "items_count": len(items),
            "events_count": len(events),
            "dec06_violations": dec06_violations,
            "stale_leases": stale_leases,
        },
    }


def render_board_md(snapshot: dict[str, Any]) -> str:
    lines: list[str] = [
        "# MOVE 2.0 Mission Control Board (Derived View)",
        "",
        f"- **Compiled At:** `{snapshot['compiled_at']}`",
        f"- **Anchored SHA:** `{snapshot['anchored_sha']}`",
        f"- **Projection Hash:** `{snapshot['projection_hash']}`",
        "",
    ]

    if snapshot.get("pickup", {}).get("closure_gaps"):
        lines.extend(["## Closure evidence to check", "",
                      "Recorded closures remain in effect. Check evidence before relying on outcomes.", ""])
        for key, reason in snapshot["pickup"]["closure_gaps"].items():
            lines.append(f"- `{key}` — {reason}")
        lines.append("")

    if snapshot["wip_warnings"]:
        lines.append("## WIP Warnings (Soft Caps)")
        for warn in snapshot["wip_warnings"]:
            lines.append(f"- **WARNING:** {warn['message']}")
        lines.append("")

    if snapshot["needs_ivan_queue"]:
        lines.append("## Needs Ivan Queue")
        for q in snapshot["needs_ivan_queue"]:
            lines.append(f"- `{q['item_id']}` ({q['lane']} / `{q['gate_status']}`): {q['title']}")
        lines.append("")

    by_lane: dict[str, list[dict[str, Any]]] = {lane: [] for lane in LANES}
    for item in snapshot["items"]:
        by_lane.setdefault(item["lane"], []).append(item)

    lines.append("## Scrumban Lanes")
    for lane in LANES:
        lane_items = by_lane.get(lane, [])
        lines.append(f"### `{lane}` ({len(lane_items)} items | WIP={snapshot['wip_summary'].get(lane, 0)})")
        if not lane_items:
            lines.append("- _Empty_")
        else:
            for item in lane_items:
                lines.append(
                    f"- **`{item['item_id']}`** — {item['title']} "
                    f"(`{item['phase']}` | `{item['gate_status']}` | role=`{item['accountable_role']}` | v{item['version']})"
                )
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def render_roadmap_mmd(snapshot: dict[str, Any]) -> str:
    lines: list[str] = ["flowchart LR"]
    for item in snapshot["items"]:
        node_id = item["item_id"].replace("-", "_")
        label = f"{item['item_id']} [{item['lane']} / {item['gate_status']}]"
        lines.append(f'    {node_id}["{label}"]')
    for item in snapshot["items"]:
        target_id = item["item_id"].replace("-", "_")
        for dep in item.get("depends_on", []):
            dep_id = str(dep).replace("-", "_")
            lines.append(f"    {dep_id} --> {target_id}")
    return "\n".join(lines).rstrip() + "\n"


def verify_mission_control(root: Path) -> tuple[bool, list[str]]:
    with workspace_lock(root):
        return _verify_mission_control(root)


def _resolve_schema_dir(root: Path) -> Path:
    local_dir = root / "config" / "schema"
    if (local_dir / "work-item.schema.json").is_file():
        return local_dir
    return Path(__file__).resolve().parent.parent / "config" / "schema"


def _verify_mission_control(root: Path) -> tuple[bool, list[str]]:
    import jsonschema

    errors: list[str] = []
    schema_dir = _resolve_schema_dir(root)
    work_item_schema = json.loads((schema_dir / "work-item.schema.json").read_text(encoding="utf-8"))
    event_schema = json.loads((schema_dir / "continuity-event.schema.json").read_text(encoding="utf-8"))
    snapshot_schema = json.loads((schema_dir / "mission-control-snapshot.schema.json").read_text(encoding="utf-8"))

    for item in load_items(root):
        try:
            jsonschema.validate(instance=item, schema=work_item_schema)
        except jsonschema.ValidationError as exc:
            errors.append(f"Item '{item.get('item_id')}' schema invalid: {exc.message}")

    for evt in load_events(root):
        try:
            jsonschema.validate(instance=evt, schema=event_schema)
        except jsonschema.ValidationError as exc:
            errors.append(f"Event '{evt.get('event_id')}' schema invalid: {exc.message}")

    sprint_schema_path = schema_dir / "sprint.schema.json"
    if sprint_schema_path.is_file():
        sprint_schema = json.loads(sprint_schema_path.read_text(encoding="utf-8"))
        for sprint in load_sprints(root):
            try:
                jsonschema.validate(instance=sprint, schema=sprint_schema)
            except jsonschema.ValidationError as exc:
                errors.append(f"Sprint '{sprint.get('sprint_id')}' schema invalid: {exc.message}")

    snapshot_path = root / "continuity" / "views" / "mission-control-snapshot.json"
    if not snapshot_path.is_file():
        errors.append(f"Missing compiled snapshot: {snapshot_path}")
        return False, errors

    existing_snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    try:
        jsonschema.validate(instance=existing_snapshot, schema=snapshot_schema)
    except jsonschema.ValidationError as exc:
        errors.append(f"Snapshot schema invalid: {exc.message}")

    fresh_snapshot = _build_snapshot(root)
    changed = mc_pickup.differences(existing_snapshot, fresh_snapshot)
    if changed:
        errors.append(f"Snapshot mismatch in fields: {', '.join(changed)}")
    if fresh_snapshot["pickup"]["ledger_conflicts"]:
        errors.append(f"Ledger mismatch: {fresh_snapshot['pickup']['ledger_conflicts']}")

    if fresh_snapshot["health_checks"]["dec06_violations"]:
        errors.append(f"DEC-06 violations: {fresh_snapshot['health_checks']['dec06_violations']}")

    return len(errors) == 0, errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile MOVE 2.0 Mission Control derived views.")
    parser.add_argument("--root", required=True, help="Path to MOVE workspace root (e.g. C:\\src\\move)")
    parser.add_argument(
        "--format",
        default="all",
        choices=["json", "md", "mermaid", "all"],
        help="Output format to compile (default: all)",
    )
    parser.add_argument(
        "--verify",
        action="store_true",
        help="Verify schemas and confirm compiled snapshot matches current Git SoT",
    )
    parser.add_argument("--pickup", action="store_true", help="Check current sources without publishing")
    parser.add_argument("--topic", help="Explicit pickup key, e.g. MC1 (requires --pickup)")
    args = parser.parse_args()
    if (args.pickup and args.verify) or (args.topic and not args.pickup):
        parser.error("Use --pickup [--topic KEY] separately from --verify")

    root = Path(args.root)
    if not root.is_dir():
        print(f"ERROR: --root does not exist: {root}", file=sys.stderr)
        return 2

    try:
        with workspace_lock(root) as local:
            return _compile(root, args, local)
    except (OSError, ValueError, RuntimeError, KeyError, TypeError, ImportError, yaml.YAMLError) as exc:
        print(f"HOLD: Cannot establish Mission Control state: {exc}", file=sys.stderr)
        return 2


def _compile(root: Path, args: argparse.Namespace, local: Path) -> int:
    if args.pickup:
        context = {}
        snapshot = _build_snapshot(root, context=context)
        return mc_pickup.report(root, snapshot, **context, topic=args.topic)
    if args.verify:
        ok, errors = _verify_mission_control(root)
        if not ok:
            print("MISSION CONTROL VERIFY FAILED:", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            return 1
        print("MISSION CONTROL VERIFY PASSED")
        return 0

    snapshot = _build_snapshot(root)
    views_dir = root / "continuity" / "views"
    views_dir.mkdir(parents=True, exist_ok=True)

    if args.format in ("json", "all"):
        replace_bytes(local, views_dir / "mission-control-snapshot.json", (json.dumps(snapshot, indent=2) + "\n").encode())
    if args.format in ("md", "all"):
        replace_bytes(local, views_dir / "board.md", render_board_md(snapshot).encode())
    if args.format in ("mermaid", "all"):
        replace_bytes(local, views_dir / "roadmap.mmd", render_roadmap_mmd(snapshot).encode())

    print(
        f"COMPILED mission control ({args.format}) -> {views_dir} "
        f"[items={snapshot['health_checks']['items_count']}, hash={snapshot['projection_hash']}]"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
