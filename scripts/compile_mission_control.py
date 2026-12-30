#!/usr/bin/env python3
"""Deterministic Mission Control compiler for MOVE 2.0 (Layer 1).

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

_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


def _yaml_load(text: str) -> Any:
    return yaml.load(text, Loader=_YAML_LOADER)


def _make_validator(jsonschema_mod: Any, schema: dict[str, Any]) -> Any:
    cls = jsonschema_mod.validators.validator_for(schema)
    cls.check_schema(schema)
    return cls(schema)

if __package__:
    from . import mission_control_pickup
    from .mission_control_storage import replace_bytes, shared_leases_dir, workspace_lock
    try:
        from . import mission_control_ranker
    except ImportError:
        mission_control_ranker = None
else:
    import mission_control_pickup
    from mission_control_storage import replace_bytes, shared_leases_dir, workspace_lock
    try:
        import mission_control_ranker
    except ImportError:
        mission_control_ranker = None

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
        data = _yaml_load(path.read_text(encoding="utf-8"))
        if isinstance(data, dict):
            items.append(data)
    return items


def load_sprints(root: Path) -> list[dict[str, Any]]:
    sprints_dir = root / "continuity" / "sprints"
    if not sprints_dir.is_dir():
        return []
    sprints: list[dict[str, Any]] = []
    for path in sorted(sprints_dir.glob("*.yaml")):
        data = _yaml_load(path.read_text(encoding="utf-8"))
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
    leases_dir = shared_leases_dir(root)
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


def load_quarantine_seals(root: Path) -> list[dict[str, Any]]:
    q_dir = root / "continuity" / "quarantine"
    if not q_dir.is_dir():
        return []
    seals: list[dict[str, Any]] = []
    for path in sorted(q_dir.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                seals.append(data)
        except Exception:
            continue
    return seals


def compute_projection_hash(
    items: list[dict[str, Any]],
    events: list[dict[str, Any]],
    current_state: dict[str, Any],
    receipts: list[str],
    active_leases: list[dict[str, Any]],
    sprints: list[dict[str, Any]] | None = None,
    pickup: dict[str, Any] | None = None,
    quarantine_seals: list[dict[str, Any]] | None = None,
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
    if quarantine_seals:
        canonical["quarantine_seals"] = quarantine_seals
    blob = json.dumps(canonical, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:16]


def build_snapshot(root: Path, now: datetime | None = None) -> dict[str, Any]:
    with workspace_lock(root):
        return _build_snapshot(root, now)


def _parse_optional_utc(ts: Any) -> datetime | None:
    if not isinstance(ts, str) or not ts.strip():
        return None
    try:
        dt = parse_iso(ts.strip())
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _build_snapshot(
    root: Path,
    now: datetime | None = None,
    *,
    ranking_as_of: datetime | None = None,
    context=None,
    _preloaded: tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]] | None = None,
) -> dict[str, Any]:
    now_dt = now or datetime.now(timezone.utc)
    if now_dt.tzinfo is None:
        now_dt = now_dt.replace(tzinfo=timezone.utc)
    ranking_dt = ranking_as_of or now_dt
    if _preloaded is not None:
        items, sprints, events, seals = _preloaded
    else:
        items = load_items(root)
        sprints = load_sprints(root)
        events = load_events(root)
        seals = load_quarantine_seals(root)
    active_leases, stale_leases = load_leases(root, now_dt)

    state_path = root / "continuity" / "current-state.yaml"
    current_state: dict[str, Any] = {}
    if state_path.is_file():
        loaded = _yaml_load(state_path.read_text(encoding="utf-8"))
        if isinstance(loaded, dict):
            current_state = loaded

    receipts_dir = root / "continuity" / "receipts"
    receipts = sorted(p.name for p in receipts_dir.glob("RECEIPT_*.md")) if receipts_dir.is_dir() else []

    wip_summary: dict[str, int] = {lane: 0 for lane in LANES}
    track_summary: dict[str, int] = {"ops": 0, "sprint": 0, "runtime": 0, "unassigned": 0}
    review_violations: list[str] = []
    needs_ivan_queue: list[dict[str, Any]] = []
    ops_total = 0
    ops_active_wip = 0
    ops_backlog = 0
    ops_blocked = 0
    ops_done = 0
    ops_aging_over_14d: list[dict[str, Any]] = []

    for item in items:
        track = item.get("track")
        if track in ("ops", "sprint", "runtime"):
            track_summary[str(track)] += 1
        else:
            track_summary["unassigned"] += 1
        lane = str(item.get("lane", "backlog"))
        if track == "ops":
            ops_total += 1
            if lane in ("in-progress", "review"):
                ops_active_wip += 1
            elif lane in ("backlog", "ready"):
                ops_backlog += 1
            elif lane == "blocked":
                ops_blocked += 1
            elif lane == "done":
                ops_done += 1
            if lane != "done":
                ts_raw = item.get("updated_at") or item.get("created_at")
                if isinstance(ts_raw, str) and ts_raw.strip():
                    try:
                        ts_dt = datetime.fromisoformat(ts_raw.strip().replace("Z", "+00:00"))
                        if ts_dt.tzinfo is None:
                            ts_dt = ts_dt.replace(tzinfo=timezone.utc)
                        age_days = max(0, (now_dt - ts_dt).days)
                        if age_days > 14:
                            ops_aging_over_14d.append(
                                {
                                    "item_id": str(item.get("item_id", "")),
                                    "title": str(item.get("title", "")),
                                    "lane": lane,
                                    "age_days": age_days,
                                }
                            )
                    except ValueError:
                        pass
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
        has_waiver = bool(item.get("review_waiver") or item.get("dec06_waiver"))  # plain-language: allow-code
        if str(item.get("gate_status", "")).upper() == "CLOSED" and not has_waiver:
            b_id = item.get("builder_session_id")
            r_id = item.get("reviewer_session_id")
            if not b_id or not r_id or b_id == r_id:
                review_violations.append(str(item.get("item_id")))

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

    pending_seals = [str(s["session_id"]) for s in seals if s.get("harvest_status") == "pending_audit" and s.get("session_id")]
    quarantine_summary: dict[str, Any] = {
        "total_seals": len(seals),
        "pending_audit_count": len(pending_seals),
        "pending_sessions": pending_seals,
        "advisory": (
            f"Harvest backlog advisory: {len(pending_seals)} session seals pending audit (>= 3). Run cap-harvest."
            if len(pending_seals) >= 3
            else None
        ),
    }

    root_resolved = root.resolve()
    done_items = [it for it in items if str(it.get("lane", "")).lower() == "done"]
    missing_receipt_ref: list[str] = []
    broken_receipt_ref: list[dict[str, str]] = []
    for it in done_items:
        item_id = str(it.get("item_id", ""))
        ref = str(it.get("receipt_ref") or "").strip()
        if not ref:
            missing_receipt_ref.append(item_id)
            continue
        raw_posix = ref.replace("\\", "/")
        ref_path = Path(raw_posix)
        is_abs = ref_path.is_absolute() or (len(raw_posix) >= 2 and raw_posix[1] == ":")
        if is_abs:
            broken_receipt_ref.append({"item_id": item_id, "receipt_ref": ref})
            continue
        candidate = (root_resolved / ref_path).resolve()
        in_root = candidate.is_relative_to(root_resolved)
        found = in_root and candidate.is_file()
        if not found and ref_path.parent == Path(".") and ref_path.name not in ("", ".", ".."):
            alt_candidate = (receipts_dir / ref_path.name).resolve()
            found = alt_candidate.is_relative_to(root_resolved) and alt_candidate.is_file()
        if not found:
            broken_receipt_ref.append({"item_id": item_id, "receipt_ref": ref})
    missing_receipt_ref.sort()
    broken_receipt_ref.sort(key=lambda r: r["item_id"])
    receipt_audit: dict[str, Any] = {
        "done_items_count": len(done_items),
        "missing_receipt_ref_count": len(missing_receipt_ref),
        "missing_receipt_ref": missing_receipt_ref,
        "broken_receipt_ref_count": len(broken_receipt_ref),
        "broken_receipt_ref": broken_receipt_ref,
        "advisory": (
            f"Receipt audit warning: {len(missing_receipt_ref)} done item(s) missing receipt_ref, "
            f"{len(broken_receipt_ref)} broken receipt_ref link(s)."
            if (missing_receipt_ref or broken_receipt_ref)
            else None
        ),
    }

    pickup, index = mission_control_pickup.pickup_inputs(root, current_state, items, events)
    if context is not None:
        context.update(state=current_state, index=index)
    projection_hash = compute_projection_hash(items, events, current_state, receipts, active_leases,
                                              sprints=sprints, pickup=pickup,
                                              quarantine_seals=seals or None)

    ops_completion_ratio = round(ops_done / ops_total, 3) if ops_total > 0 else 0.0
    if ops_total == 0 or (ops_active_wip == 0 and ops_backlog == 0 and ops_blocked == 0):
        ops_health_status = "idle"
    elif ops_blocked > 0 or len(ops_aging_over_14d) > 0:
        ops_health_status = "attention"
    elif ops_active_wip > 3:
        ops_health_status = "watch"
    else:
        ops_health_status = "healthy"

    operations_glidepath: dict[str, Any] = {
        "total_ops": ops_total,
        "active_wip": ops_active_wip,
        "backlog_count": ops_backlog,
        "blocked_count": ops_blocked,
        "done_count": ops_done,
        "completion_ratio": ops_completion_ratio,
        "aging_over_14d": ops_aging_over_14d,
        "health_status": ops_health_status,
    }

    snapshot: dict[str, Any] = {
        "schema_version": "1.0",
        "compiled_at": now_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source_repo": str(root.resolve()),
        "anchored_sha": get_anchored_sha(root),
        "projection_hash": projection_hash,
        "pickup": pickup,
        "wip_limits": dict(DEFAULT_WIP_LIMITS),
        "wip_summary": wip_summary,
        "track_summary": track_summary,
        "operations_glidepath": operations_glidepath,
        "wip_warnings": wip_warnings,
        "items": items,
        "sprints": sprints,
        "needs_ivan_queue": needs_ivan_queue,
        "active_leases": active_leases,
        "quarantine_summary": quarantine_summary,
        "receipt_audit": receipt_audit,
        "health_checks": {
            "items_count": len(items),
            "events_count": len(events),
            "review_violations": review_violations,
            "dec06_violations": review_violations,  # plain-language: allow-code (deprecated 1-cycle alias)
            "stale_leases": stale_leases,
        },
    }
    if mission_control_ranker is not None:
        snapshot["ranking"] = mission_control_ranker.evaluate_pending_ranker(items, as_of=ranking_dt)
    return snapshot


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

    receipt_audit = snapshot.get("receipt_audit") or {}
    if receipt_audit.get("missing_receipt_ref") or receipt_audit.get("broken_receipt_ref"):
        lines.append("## Receipt Audit (Warning-Only)")
        if receipt_audit.get("missing_receipt_ref"):
            ids = ", ".join(f"`{i}`" for i in receipt_audit["missing_receipt_ref"])
            lines.append(f"- **MISSING `receipt_ref` ({len(receipt_audit['missing_receipt_ref'])}):** {ids}")
        for br in receipt_audit.get("broken_receipt_ref", []):
            lines.append(f"- **BROKEN `receipt_ref`:** `{br['item_id']}` -> `{br['receipt_ref']}`")
        lines.append("")

    if snapshot["needs_ivan_queue"]:
        lines.append("## Needs Ivan Queue")
        for q in snapshot["needs_ivan_queue"]:
            lines.append(f"- `{q['item_id']}` ({q['lane']} / `{q['gate_status']}`): {q['title']}")
        lines.append("")

    ranking = snapshot.get("ranking") or {}
    dep_health = ranking.get("dependency_health") or {}
    if dep_health.get("cycles") or dep_health.get("missing_refs") or ranking.get("critical_holds"):
        lines.append("## Dependency Health & Critical Holds")
        for cyc in dep_health.get("cycles", []):
            lines.append(f"- **CYCLE:** `{' -> '.join(cyc)}`")
        for ref in dep_health.get("missing_refs", []):
            lines.append(f"- **MISSING DEP:** `{ref['item_id']}` -> `{ref['missing_dep']}`")
        for ch in ranking.get("critical_holds", []):
            lines.append(f"- **CRITICAL HOLD:** `{ch['item_id']}` ({ch['effective_priority']}) — {ch['reason']}")
        lines.append("")

    ranked_queue = ranking.get("ranked_queue") or []
    if ranked_queue:
        lines.append("## Recommended Next (Top 5 Actionable)")
        for rec in ranked_queue[:5]:
            reasons_txt = "; ".join(rec.get("reasons", []))
            lines.append(
                f"{rec['rank']}. **`{rec['item_id']}`** [`{rec['band_label']}` | `{rec['effective_priority']}` | score={rec['leverage_score']}] "
                f"— {rec['title']} ({reasons_txt})"
            )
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

    work_item_validator = _make_validator(jsonschema, work_item_schema)
    event_validator = _make_validator(jsonschema, event_schema)
    snapshot_validator = _make_validator(jsonschema, snapshot_schema)

    items = load_items(root)
    for item in items:
        try:
            work_item_validator.validate(item)
        except jsonschema.ValidationError as exc:
            errors.append(f"Item '{item.get('item_id')}' schema invalid: {exc.message}")
        if item.get("sprint_id") and item.get("track") in ("ops", "runtime"):
            errors.append(
                f"Item '{item.get('item_id')}' has sprint_id '{item.get('sprint_id')}' on track '{item.get('track')}'"
            )

    policy_schema_path = schema_dir / "governance-policy.schema.json"
    policy_path = root / "config" / "governance-policy.yaml"
    if policy_schema_path.is_file() and policy_path.is_file():
        policy_schema = json.loads(policy_schema_path.read_text(encoding="utf-8"))
        try:
            policy_data = _yaml_load(policy_path.read_text(encoding="utf-8"))
            _make_validator(jsonschema, policy_schema).validate(policy_data)
        except (yaml.YAMLError, jsonschema.ValidationError) as exc:
            errors.append(f"Governance policy invalid: {getattr(exc, 'message', exc)}")

    events = load_events(root)
    for evt in events:
        try:
            event_validator.validate(evt)
        except jsonschema.ValidationError as exc:
            errors.append(f"Event '{evt.get('event_id')}' schema invalid: {exc.message}")

    sprints = load_sprints(root)
    sprint_schema_path = schema_dir / "sprint.schema.json"
    if sprint_schema_path.is_file():
        sprint_schema = json.loads(sprint_schema_path.read_text(encoding="utf-8"))
        sprint_validator = _make_validator(jsonschema, sprint_schema)
        for sprint in sprints:
            try:
                sprint_validator.validate(sprint)
            except jsonschema.ValidationError as exc:
                errors.append(f"Sprint '{sprint.get('sprint_id')}' schema invalid: {exc.message}")

    seals: list[dict[str, Any]] = []
    seal_schema_path = schema_dir / "quarantine-seal.schema.json"
    if seal_schema_path.is_file():
        seal_schema = json.loads(seal_schema_path.read_text(encoding="utf-8"))
        seal_validator = _make_validator(jsonschema, seal_schema)
        q_dir = root / "continuity" / "quarantine"
        if q_dir.is_dir():
            for seal_path in sorted(q_dir.glob("*.json")):
                try:
                    seal_data = json.loads(seal_path.read_text(encoding="utf-8"))
                    seal_validator.validate(seal_data)
                    if isinstance(seal_data, dict):
                        seals.append(seal_data)
                except (ValueError, jsonschema.ValidationError) as exc:
                    errors.append(f"Quarantine seal '{seal_path.name}' invalid: {getattr(exc, 'message', exc)}")
    else:
        seals = load_quarantine_seals(root)

    snapshot_path = root / "continuity" / "views" / "mission-control-snapshot.json"
    if not snapshot_path.is_file():
        errors.append(f"Missing compiled snapshot: {snapshot_path}")
        return False, errors

    existing_snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    try:
        snapshot_validator.validate(existing_snapshot)
    except jsonschema.ValidationError as exc:
        errors.append(f"Snapshot schema invalid: {exc.message}")

    saved_as_of = _parse_optional_utc(existing_snapshot.get("compiled_at"))
    fresh_snapshot = _build_snapshot(root, ranking_as_of=saved_as_of, _preloaded=(items, sprints, events, seals))
    changed = mission_control_pickup.differences(existing_snapshot, fresh_snapshot)
    if changed:
        errors.append(f"Snapshot mismatch in fields: {', '.join(changed)}")
    if fresh_snapshot["pickup"]["ledger_conflicts"]:
        errors.append(f"Ledger mismatch: {fresh_snapshot['pickup']['ledger_conflicts']}")

    violations = fresh_snapshot["health_checks"].get("review_violations")
    if violations is None:
        violations = fresh_snapshot["health_checks"].get("dec06_violations", [])  # plain-language: allow-code
    if violations:
        errors.append(f"Independent Implementation Review violations: {violations}")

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
    parser.add_argument(
        "--dashboard",
        action="store_true",
        help="Render a read-only on-screen project dashboard with ranked next topics (never writes files)",
    )
    parser.add_argument(
        "--dashboard-format",
        default="md",
        choices=["md", "json"],
        help="Output format for --dashboard (default: md)",
    )
    parser.add_argument(
        "--top",
        type=int,
        default=5,
        help="Maximum number of ranked recommendations to show in --dashboard (default: 5)",
    )
    parser.add_argument(
        "--as-of",
        help="Optional ISO-8601 UTC timestamp for deterministic ranking/dashboard evaluation",
    )
    args = parser.parse_args()
    modes = sum(bool(flag) for flag in (args.pickup, args.verify, args.dashboard))
    if modes > 1 or (args.topic and not args.pickup):
        parser.error("Use --pickup [--topic KEY], --verify, and --dashboard separately")
    if args.top < 0:
        parser.error("--top must be >= 0")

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
    as_of_dt: datetime | None = None
    if args.as_of:
        as_of_dt = _parse_optional_utc(args.as_of)
        if as_of_dt is None:
            print(f"ERROR: invalid --as-of timestamp: {args.as_of}", file=sys.stderr)
            return 2

    if args.pickup:
        context: dict[str, Any] = {}
        saved_as_of = _parse_optional_utc(mission_control_pickup.saved_compiled_at(root))
        snapshot = _build_snapshot(root, now=as_of_dt, ranking_as_of=as_of_dt or saved_as_of, context=context)
        return mission_control_pickup.report(root, snapshot, **context, topic=args.topic)
    if args.dashboard:
        if mission_control_ranker is None:
            print("ERROR: mission_control_ranker.py is required for --dashboard", file=sys.stderr)
            return 2
        context = {}
        snapshot = _build_snapshot(root, now=as_of_dt, context=context)
        payload = mission_control_ranker.build_dashboard_payload(
            snapshot,
            current_state=context.get("state") or {},
            pickup_index=context.get("index") or {},
            top=args.top,
        )
        if args.dashboard_format == "json":
            print(json.dumps(payload, indent=2))
        else:
            print(mission_control_ranker.render_dashboard_md(payload, top=args.top), end="")
        return 0
    if args.verify:
        ok, errors = _verify_mission_control(root)
        if not ok:
            print("MISSION CONTROL VERIFY FAILED:", file=sys.stderr)
            for err in errors:
                print(f"  - {err}", file=sys.stderr)
            return 1
        print("MISSION CONTROL VERIFY PASSED")
        return 0

    snapshot = _build_snapshot(root, now=as_of_dt)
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
