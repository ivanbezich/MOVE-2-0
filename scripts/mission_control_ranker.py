#!/usr/bin/env python3
"""Deterministic R0 Hybrid Banded DAG Pending Ranker & Dashboard Renderer for MOVE."""

from __future__ import annotations

from collections import deque
from datetime import datetime, timezone
from typing import Any

PRIORITY_ORDER: dict[str, int] = {
    "P0-critical": 0,
    "P1-high": 1,
    "P2-medium": 2,
    "P3-low": 3,
}
PRIORITY_WEIGHT: dict[str, int] = {
    "P0-critical": 4,
    "P1-high": 3,
    "P2-medium": 2,
    "P3-low": 1,
}
APPETITE_BONUS: dict[str, int] = {
    "xs": 8,
    "s": 5,
    "m": 2,
    "l": 0,
    "xl": -2,
}
CONSEQUENCE_BONUS: dict[str, int] = {
    "irreversible": 6,
    "high": 4,
    "moderate": 2,
    "low": 0,
}
IMPACT_SCOPE_BONUS: dict[str, int] = {
    "local": 0,
    "cluster": 3,
    "system_wide": 6,
}

DEFAULT_PRIORITY = "P2-medium"
DEFAULT_CONSEQUENCE = "low"
DEFAULT_IMPACT_SCOPE = "local"
ACCELERATES_CAP = 16
COMPOUNDING_CAP = 24
BAND_LABELS: dict[int, str] = {
    0: "B0-pinned",
    1: "B1-critical",
    2: "B2-high",
    3: "B3-medium",
    4: "B4-low",
}


def parse_iso_optional(ts: Any) -> datetime | None:
    if not isinstance(ts, str) or not ts.strip():
        return None
    raw = ts.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


PRIORITY_ALIASES: dict[str, str] = {
    "critical": "P0-critical",
    "high": "P1-high",
    "medium": "P2-medium",
    "low": "P3-low",
}


def _normalize_priority(raw: Any) -> str:
    if isinstance(raw, str):
        if raw in PRIORITY_ORDER:
            return raw
        lowered = raw.strip().lower()
        if lowered in PRIORITY_ALIASES:
            return PRIORITY_ALIASES[lowered]
    return DEFAULT_PRIORITY


def _normalize_consequence(raw: Any) -> str:
    if isinstance(raw, str) and raw in CONSEQUENCE_BONUS:
        return raw
    return DEFAULT_CONSEQUENCE


def _normalize_appetite(raw: Any) -> str | None:
    if isinstance(raw, str) and raw in APPETITE_BONUS:
        return raw
    return None


def _normalize_impact_scope(raw: Any) -> str:
    if isinstance(raw, str) and raw in IMPACT_SCOPE_BONUS:
        return raw
    return DEFAULT_IMPACT_SCOPE


def _normalize_accelerates(raw: Any) -> list[str]:
    if not isinstance(raw, list):
        return []
    seen: set[str] = set()
    result: list[str] = []
    for entry in raw:
        if not isinstance(entry, str):
            continue
        cleaned = entry.strip()
        if not cleaned or cleaned in seen:
            continue
        seen.add(cleaned)
        result.append(cleaned)
    return result


def _normalize_pinned_rank(raw: Any) -> int | None:
    if isinstance(raw, int) and not isinstance(raw, bool) and raw >= 1:
        return raw
    return None


def _is_done(item: dict[str, Any]) -> bool:
    return str(item.get("lane", "")) == "done"


def _is_on_hold(item: dict[str, Any]) -> bool:
    if _is_done(item):
        return False
    lane = str(item.get("lane", ""))
    gate = str(item.get("gate_status", "")).upper()
    return lane == "blocked" or gate == "HALTED"


def _find_cycles(dep_graph: dict[str, list[str]]) -> tuple[list[list[str]], set[str]]:
    """Tarjan SCC to find all cycles (size > 1 or self-loop) deterministically."""
    index_counter = 0
    indices: dict[str, int] = {}
    lowlink: dict[str, int] = {}
    stack: list[str] = []
    on_stack: set[str] = set()
    cycles: list[list[str]] = []

    def strongconnect(node: str) -> None:
        nonlocal index_counter
        indices[node] = index_counter
        lowlink[node] = index_counter
        index_counter += 1
        stack.append(node)
        on_stack.add(node)

        for dep in dep_graph.get(node, []):
            if dep not in dep_graph:
                continue
            if dep not in indices:
                strongconnect(dep)
                lowlink[node] = min(lowlink[node], lowlink[dep])
            elif dep in on_stack:
                lowlink[node] = min(lowlink[node], indices[dep])

        if lowlink[node] == indices[node]:
            scc: list[str] = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                scc.append(w)
                if w == node:
                    break
            if len(scc) > 1 or (len(scc) == 1 and node in dep_graph.get(node, [])):
                cycles.append(sorted(scc))

    for node in sorted(dep_graph):
        if node not in indices:
            strongconnect(node)

    cycles.sort()
    cycle_nodes = {n for comp in cycles for n in comp}
    return cycles, cycle_nodes


def evaluate_pending_ranker(
    items: list[dict[str, Any]],
    *,
    as_of: datetime,
    imminent_days: int = 7,
    stale_days: int = 30,
) -> dict[str, Any]:
    """Compute deterministic Hybrid Banded DAG ranking and dependency diagnostics."""
    as_of_utc = as_of.astimezone(timezone.utc) if as_of.tzinfo else as_of.replace(tzinfo=timezone.utc)
    item_by_id: dict[str, dict[str, Any]] = {
        str(item["item_id"]): item for item in items if isinstance(item, dict) and item.get("item_id")
    }
    all_ids = sorted(item_by_id)

    dep_graph: dict[str, list[str]] = {}
    rev_graph: dict[str, list[str]] = {iid: [] for iid in all_ids}
    missing_refs: list[dict[str, str]] = []
    accelerates_warnings: list[dict[str, str]] = []
    valid_accelerates_by_id: dict[str, list[str]] = {}

    for iid in all_ids:
        raw_deps = item_by_id[iid].get("depends_on") or []
        deps = list(dict.fromkeys(str(dep) for dep in raw_deps))
        for dep_id in deps:
            if dep_id in item_by_id:
                rev_graph[dep_id].append(iid)
            else:
                missing_refs.append({"item_id": iid, "missing_dep": dep_id})
        dep_graph[iid] = deps

        dep_set = set(deps)
        raw_accel = _normalize_accelerates(item_by_id[iid].get("accelerates"))
        valid_accel: list[str] = []
        for tid in raw_accel:
            if tid in dep_set:
                continue
            if tid == iid:
                accelerates_warnings.append(
                    {"item_id": iid, "target_id": tid, "issue": "self_loop"}
                )
                continue
            if tid not in item_by_id:
                accelerates_warnings.append(
                    {"item_id": iid, "target_id": tid, "issue": "missing_ref"}
                )
                continue
            valid_accel.append(tid)
        valid_accelerates_by_id[iid] = sorted(valid_accel)

    for iid in all_ids:
        rev_graph[iid].sort()
    missing_refs.sort(key=lambda r: (r["item_id"], r["missing_dep"]))
    accelerates_warnings.sort(key=lambda r: (r["item_id"], r["target_id"], r["issue"]))

    cycles, cycle_nodes = _find_cycles(dep_graph)

    # Any node that reaches a cycle node via depends_on is cycle-affected.
    cycle_affected: set[str] = set(cycle_nodes)
    q_cyc: deque[str] = deque(sorted(cycle_nodes))
    while q_cyc:
        cur = q_cyc.popleft()
        for dependent in rev_graph.get(cur, []):
            if dependent not in cycle_affected:
                cycle_affected.add(dependent)
                q_cyc.append(dependent)

    # Precompute downstream inheritance for every non-done item.
    downstream_info: dict[str, dict[str, Any]] = {}
    for iid in all_ids:
        item = item_by_id[iid]
        own_prio = _normalize_priority(item.get("priority"))
        own_due_raw = item.get("due_at") if isinstance(item.get("due_at"), str) else None
        own_due_dt = parse_iso_optional(own_due_raw)

        direct_down = [v for v in rev_graph[iid] if not _is_done(item_by_id[v])]
        visited: set[str] = set()
        queue: deque[str] = deque(direct_down)
        while queue:
            nxt = queue.popleft()
            if nxt == iid or nxt in visited:
                continue
            visited.add(nxt)
            for child in rev_graph.get(nxt, []):
                if child != iid and child not in visited and not _is_done(item_by_id[child]):
                    queue.append(child)

        trans_down = sorted(visited)
        best_prio = own_prio
        for v in trans_down:
            v_prio = _normalize_priority(item_by_id[v].get("priority"))
            if PRIORITY_ORDER[v_prio] < PRIORITY_ORDER[best_prio]:
                best_prio = v_prio

        if PRIORITY_ORDER[best_prio] < PRIORITY_ORDER[own_prio]:
            inherited_from = [
                v for v in trans_down if _normalize_priority(item_by_id[v].get("priority")) == best_prio
            ]
        else:
            inherited_from = []

        best_due_dt = own_due_dt
        best_due_raw = own_due_raw if own_due_dt is not None else None
        due_inherited_from: list[str] = []
        for v in trans_down:
            v_due_raw = item_by_id[v].get("due_at")
            v_due_dt = parse_iso_optional(v_due_raw)
            if v_due_dt is None:
                continue
            if best_due_dt is None or v_due_dt < best_due_dt:
                best_due_dt = v_due_dt
                best_due_raw = str(v_due_raw)
                due_inherited_from = [v]
            elif v_due_dt == best_due_dt and (own_due_dt is None or v_due_dt < own_due_dt):
                due_inherited_from.append(v)

        if own_due_dt is not None and best_due_dt == own_due_dt:
            due_inherited_from = []
        else:
            due_inherited_from.sort()

        weighted_impact = sum(PRIORITY_WEIGHT[_normalize_priority(item_by_id[v].get("priority"))] for v in trans_down)

        downstream_info[iid] = {
            "own_priority": own_prio,
            "effective_priority": best_prio,
            "inherited_from": inherited_from,
            "effective_due_at": best_due_raw,
            "effective_due_dt": best_due_dt,
            "due_inherited_from": due_inherited_from,
            "unblocks_direct": len(direct_down),
            "unblocks_transitive": len(trans_down),
            "downstream_weighted_impact": weighted_impact,
        }

    actionable_ids: set[str] = set()
    waiting_ids: list[str] = []
    on_hold_ids: set[str] = set()

    for iid in all_ids:
        item = item_by_id[iid]
        if _is_done(item):
            continue
        if _is_on_hold(item):
            on_hold_ids.add(iid)
            continue
        lane = str(item.get("lane", "backlog"))
        if lane not in ("ready", "backlog"):
            continue
        if iid in cycle_affected:
            continue
        unfinished_deps = [
            dep for dep in dep_graph[iid] if dep not in item_by_id or not _is_done(item_by_id[dep])
        ]
        if not unfinished_deps:
            actionable_ids.add(iid)
        else:
            waiting_ids.append(iid)

    # Score and sort actionable items into ranked_queue.
    scored_entries: list[tuple[tuple[Any, ...], dict[str, Any]]] = []
    for iid in sorted(actionable_ids):
        item = item_by_id[iid]
        dinfo = downstream_info[iid]
        lane = str(item.get("lane", "backlog"))
        gate = str(item.get("gate_status", ""))
        appetite = _normalize_appetite(item.get("appetite"))
        consequence = _normalize_consequence(item.get("consequence_of_waiting"))
        pinned_rank = _normalize_pinned_rank(item.get("pinned_rank"))
        eff_prio = dinfo["effective_priority"]
        eff_due_dt = dinfo["effective_due_dt"]
        eff_due_at = dinfo["effective_due_at"]

        due_delta_days: float | None = None
        if eff_due_dt is not None:
            due_delta_days = (eff_due_dt - as_of_utc).total_seconds() / 86400.0

        if pinned_rank is not None:
            band = 0
        elif (
            eff_prio == "P0-critical"
            or consequence == "irreversible"
            or (due_delta_days is not None and due_delta_days <= imminent_days)
        ):
            band = 1
        elif eff_prio == "P1-high" or consequence == "high":
            band = 2
        elif eff_prio == "P2-medium":
            band = 3
        else:
            band = 4

        downstream_pts = min(dinfo["downstream_weighted_impact"] * 5, 50) + min(dinfo["unblocks_direct"] * 3, 15)
        appetite_pts = APPETITE_BONUS.get(appetite, 0) if appetite else 0
        readiness_pts = (6 if lane == "ready" else 0) + (4 if gate.startswith("AWAITING_GATE_") else 0)
        consequence_pts = CONSEQUENCE_BONUS.get(consequence, 0)
        if due_delta_days is None:
            due_pts = 0
        elif due_delta_days < 0:
            due_pts = 12
        elif due_delta_days <= 3:
            due_pts = 8
        elif due_delta_days <= 7:
            due_pts = 5
        elif due_delta_days <= 14:
            due_pts = 2
        else:
            due_pts = 0

        impact_scope = _normalize_impact_scope(item.get("impact_scope"))
        valid_accelerates = valid_accelerates_by_id[iid]
        scope_pts = IMPACT_SCOPE_BONUS[impact_scope]
        raw_accel_pts = 0
        for target_id in valid_accelerates:
            target_item = item_by_id[target_id]
            if not _is_done(target_item) and not _is_on_hold(target_item):
                raw_accel_pts += PRIORITY_WEIGHT[_normalize_priority(target_item.get("priority"))] * 2
        accelerates_pts = min(raw_accel_pts, ACCELERATES_CAP)
        compounding_pts = min(scope_pts + accelerates_pts, COMPOUNDING_CAP)

        leverage_score = (
            downstream_pts + appetite_pts + readiness_pts + consequence_pts + due_pts + compounding_pts
        )

        reasons: list[str] = []
        if pinned_rank is not None:
            reasons.append(f"pinned_rank={pinned_rank}")
        if dinfo["inherited_from"]:
            reasons.append(
                f"effective={eff_prio} (inherited from {', '.join(dinfo['inherited_from'])})"
            )
        else:
            reasons.append(f"priority={eff_prio}")
        if eff_due_at:
            due_label = f"due={eff_due_at}"
            if dinfo["due_inherited_from"]:
                due_label += f" (from {', '.join(dinfo['due_inherited_from'])})"
            reasons.append(due_label)
        if dinfo["unblocks_transitive"] > 0:
            reasons.append(
                f"unblocks={dinfo['unblocks_direct']} direct / {dinfo['unblocks_transitive']} total"
            )
        if appetite:
            reasons.append(f"appetite={appetite}")
        if consequence != "low":
            reasons.append(f"consequence={consequence}")
        if impact_scope != "local":
            reasons.append(f"scope={impact_scope}")
        if accelerates_pts > 0:
            reasons.append(f"accelerates={len(valid_accelerates)} (+{accelerates_pts})")
        lane_reason = f"lane={lane}"
        if gate.startswith("AWAITING_GATE_"):
            lane_reason += f" ({gate})"
        reasons.append(lane_reason)

        updated_at = str(item.get("updated_at") or "")
        sort_key = (
            band,
            pinned_rank if pinned_rank is not None else 10**9,
            -leverage_score,
            -dinfo["unblocks_transitive"],
            -compounding_pts,
            updated_at,
            iid,
        )
        entry = {
            "item_id": iid,
            "title": str(item.get("title", "")),
            "lane": lane,
            "phase": str(item.get("phase", "")),
            "gate_status": gate,
            "band": band,
            "band_label": BAND_LABELS[band],
            "pinned_rank": pinned_rank,
            "priority": dinfo["own_priority"],
            "effective_priority": eff_prio,
            "inherited_from": dinfo["inherited_from"],
            "effective_due_at": eff_due_at,
            "due_inherited_from": dinfo["due_inherited_from"],
            "appetite": appetite,
            "consequence_of_waiting": consequence,
            "impact_scope": impact_scope,
            "accelerates": valid_accelerates,
            "compounding_pts": compounding_pts,
            "unblocks_direct": dinfo["unblocks_direct"],
            "unblocks_transitive": dinfo["unblocks_transitive"],
            "leverage_score": leverage_score,
            "reasons": reasons,
        }
        scored_entries.append((sort_key, entry))

    scored_entries.sort(key=lambda pair: pair[0])
    ranked_queue: list[dict[str, Any]] = []
    for idx, (_, entry) in enumerate(scored_entries, start=1):
        ranked_queue.append({"rank": idx, **entry})

    # Build waiting_on_upstream entries with root_unblockers and hold detection.
    waiting_on_upstream: list[dict[str, Any]] = []
    waiting_blocked_by_hold: dict[str, list[str]] = {}
    for iid in sorted(waiting_ids):
        item = item_by_id[iid]
        dinfo = downstream_info[iid]
        direct_unfinished = [
            dep for dep in dep_graph[iid] if dep not in item_by_id or not _is_done(item_by_id[dep])
        ]

        seen_anc: set[str] = set()
        q_anc: deque[str] = deque(direct_unfinished)
        root_unblockers: set[str] = set()
        hold_blockers: set[str] = set()
        while q_anc:
            anc = q_anc.popleft()
            if anc in seen_anc:
                continue
            seen_anc.add(anc)
            if anc not in item_by_id:
                hold_blockers.add(f"missing:{anc}")
                continue
            if _is_done(item_by_id[anc]):
                continue
            if anc in on_hold_ids or anc in cycle_affected:
                hold_blockers.add(anc)
            if anc in actionable_ids:
                root_unblockers.add(anc)
            for parent_dep in dep_graph.get(anc, []):
                if parent_dep not in seen_anc:
                    q_anc.append(parent_dep)

        blocked_by_hold = len(hold_blockers) > 0
        if blocked_by_hold:
            waiting_blocked_by_hold[iid] = sorted(hold_blockers)

        waiting_on_upstream.append(
            {
                "item_id": iid,
                "title": str(item.get("title", "")),
                "lane": str(item.get("lane", "backlog")),
                "priority": dinfo["own_priority"],
                "effective_priority": dinfo["effective_priority"],
                "blocked_by": direct_unfinished,
                "root_unblockers": sorted(root_unblockers),
                "blocked_by_hold": blocked_by_hold,
            }
        )

    waiting_on_upstream.sort(
        key=lambda w: (PRIORITY_ORDER[w["effective_priority"]], w["item_id"])
    )

    # Build critical_holds for high-priority/pinned items that are held or blocked by a hold.
    critical_holds: list[dict[str, Any]] = []
    for iid in all_ids:
        item = item_by_id[iid]
        if _is_done(item):
            continue
        dinfo = downstream_info[iid]
        eff_prio = dinfo["effective_priority"]
        pinned_rank = _normalize_pinned_rank(item.get("pinned_rank"))
        is_high_stakes = pinned_rank is not None or eff_prio in ("P0-critical", "P1-high")
        if not is_high_stakes:
            continue
        if iid in on_hold_ids:
            critical_holds.append(
                {
                    "item_id": iid,
                    "title": str(item.get("title", "")),
                    "lane": str(item.get("lane", "")),
                    "gate_status": str(item.get("gate_status", "")),
                    "effective_priority": eff_prio,
                    "reason": "Item is directly on hold (blocked/HALTED).",
                }
            )
        elif iid in waiting_blocked_by_hold:
            critical_holds.append(
                {
                    "item_id": iid,
                    "title": str(item.get("title", "")),
                    "lane": str(item.get("lane", "")),
                    "gate_status": str(item.get("gate_status", "")),
                    "effective_priority": eff_prio,
                    "reason": "Blocked upstream by held/missing dependency: "
                    + ", ".join(waiting_blocked_by_hold[iid]),
                }
            )

    # Anti-starvation alerts (advisory only; never promotes band).
    stale_alerts: list[dict[str, Any]] = []
    for iid in sorted(actionable_ids | set(waiting_ids)):
        item = item_by_id[iid]
        updated_dt = parse_iso_optional(item.get("updated_at"))
        if updated_dt is None:
            continue
        age_days = (as_of_utc - updated_dt).days
        if age_days >= stale_days:
            stale_alerts.append(
                {
                    "item_id": iid,
                    "title": str(item.get("title", "")),
                    "lane": str(item.get("lane", "backlog")),
                    "priority": _normalize_priority(item.get("priority")),
                    "age_days": age_days,
                    "suggested_action": "re-prioritize, shrink, or park in S.E.E.D.",
                }
            )
    stale_alerts.sort(key=lambda a: (-a["age_days"], a["item_id"]))

    return {
        "as_of": as_of_utc.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ranked_queue": ranked_queue,
        "waiting_on_upstream": waiting_on_upstream,
        "critical_holds": critical_holds,
        "stale_alerts": stale_alerts,
        "dependency_health": {
            "cycles": cycles,
            "missing_refs": missing_refs,
            "accelerates_warnings": accelerates_warnings,
        },
    }


def build_dashboard_payload(
    snapshot: dict[str, Any],
    *,
    current_state: dict[str, Any],
    pickup_index: dict[str, Any],
    top: int = 5,
) -> dict[str, Any]:
    """Build compact read-only dashboard payload for JSON or Markdown rendering."""
    ranking = snapshot.get("ranking", {})
    items = snapshot.get("items", [])
    lane_counts: dict[str, int] = {}
    held_items: list[dict[str, Any]] = []
    for item in items:
        lane = str(item.get("lane", "backlog"))
        lane_counts[lane] = lane_counts.get(lane, 0) + 1
        if _is_on_hold(item):
            held_items.append(
                {
                    "item_id": item["item_id"],
                    "lane": lane,
                    "gate_status": item.get("gate_status"),
                    "title": item.get("title", ""),
                }
            )

    ranked_queue = ranking.get("ranked_queue", [])
    return {
        "read_only": True,
        "source_repo": snapshot.get("source_repo"),
        "anchored_sha": snapshot.get("anchored_sha"),
        "as_of": ranking.get("as_of") or snapshot.get("compiled_at"),
        "technical_checkpoint": {
            "as_of_checkpoint": current_state.get("as_of_checkpoint"),
            "phase": current_state.get("phase"),
            "gate_status": current_state.get("gate_status"),
        },
        "conversation": {
            "current": pickup_index.get("current"),
            "scope": pickup_index.get("scope"),
            "return_point": pickup_index.get("return_point"),
            "holds": list(pickup_index.get("holds") or []),
            "decisions_due": list(pickup_index.get("decisions_due") or []),
        }
        if pickup_index
        else None,
        "lane_counts": lane_counts,
        "wip_summary": snapshot.get("wip_summary", {}),
        "wip_warnings": snapshot.get("wip_warnings", []),
        "held_items": held_items,
        "critical_holds": ranking.get("critical_holds", []),
        "closure_gaps": snapshot.get("pickup", {}).get("closure_gaps", {}),
        "dependency_health": ranking.get("dependency_health", {"cycles": [], "missing_refs": []}),
        "quarantine_summary": snapshot.get("quarantine_summary") or {
            "total_seals": 0,
            "pending_audit_count": 0,
            "pending_sessions": [],
            "advisory": None,
        },
        "top_recommended": ranked_queue[: max(top, 0)],
        "total_actionable": len(ranked_queue),
        "waiting_on_upstream": ranking.get("waiting_on_upstream", []),
        "stale_alerts": ranking.get("stale_alerts", []),
    }


def render_dashboard_md(payload: dict[str, Any], *, top: int = 5) -> str:
    """Render compact harness-portable Markdown on-screen project dashboard."""
    tc = payload.get("technical_checkpoint") or {}
    conv = payload.get("conversation")
    lines: list[str] = [
        "# MOVE Project Dashboard (Read-Only Advisory)",
        "",
        f"- **Workspace:** `{payload.get('source_repo')}` (`{payload.get('anchored_sha')}`) | **As Of:** `{payload.get('as_of')}`",
        f"- **Technical Checkpoint:** `{tc.get('as_of_checkpoint') or 'none'}` (`{tc.get('phase') or 'unknown'}` / `{tc.get('gate_status') or 'unknown'}`)",
    ]
    if conv:
        lines.append(f"- **Active Conversation:** `{conv.get('current')}` — {conv.get('scope') or ''}")
        if conv.get("return_point"):
            lines.append(f"- **Return Point:** {conv['return_point']}")
    lines.append("")

    # Holds, warnings, and integrity checks
    holds_block: list[str] = []
    if conv:
        for hold in conv.get("holds", []):
            holds_block.append(f"- **Pickup Hold:** {hold}")
    for h in payload.get("held_items", []):
        holds_block.append(f"- **Held Item:** `{h['item_id']}` ({h['lane']} / `{h['gate_status']}`)")
    for ch in payload.get("critical_holds", []):
        holds_block.append(
            f"- **Critical Hold:** `{ch['item_id']}` ({ch['effective_priority']}) — {ch['reason']}"
        )
    for w in payload.get("wip_warnings", []):
        holds_block.append(f"- **WIP Warning:** {w['message']}")
    q_sum = payload.get("quarantine_summary") or {}
    if q_sum.get("pending_audit_count", 0) > 0:
        holds_block.append(
            f"- **Quarantine Seals:** {q_sum['pending_audit_count']} `pending_audit` "
            f"({', '.join(q_sum.get('pending_sessions') or [])})"
        )
    if q_sum.get("advisory"):
        holds_block.append(f"- **Harvest Advisory:** {q_sum['advisory']}")
    dep_health = payload.get("dependency_health") or {}
    for cyc in dep_health.get("cycles", []):
        holds_block.append(f"- **Dependency Cycle:** `{' -> '.join(cyc)}`")
    for ref in dep_health.get("missing_refs", []):
        holds_block.append(f"- **Missing Dependency Ref:** `{ref['item_id']}` depends on missing `{ref['missing_dep']}`")
    for key, gap in (payload.get("closure_gaps") or {}).items():
        holds_block.append(f"- **Closure Evidence Caveat:** `{key}` — {gap}")

    if holds_block:
        lines.append("## Holds & Health Alerts")
        lines.extend(holds_block)
        lines.append("")

    # Top ranked actionable items
    recs = payload.get("top_recommended", [])
    total_act = payload.get("total_actionable", len(recs))
    lines.append(f"## Next Recommended Topics (Top {min(top, len(recs))} of {total_act} Actionable)")
    if not recs:
        lines.append("- _No actionable pending items._")
    else:
        lines.append("| # | Band | Item | Effective Priority | Unblocks | Score | Why |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :--- |")
        for rec in recs:
            prio_txt = rec["effective_priority"]
            if rec.get("inherited_from"):
                prio_txt += f" (from {', '.join(rec['inherited_from'])})"
            unb_txt = (
                f"{rec['unblocks_direct']}/{rec['unblocks_transitive']}"
                if rec.get("unblocks_transitive")
                else "0"
            )
            why_txt = "; ".join(rec.get("reasons", [])).replace("|", "\\|")
            title_txt = str(rec["title"]).replace("|", "\\|")
            lines.append(
                f"| {rec['rank']} | `{rec['band_label']}` | **`{rec['item_id']}`** — {title_txt} "
                f"| `{prio_txt}` | {unb_txt} | {rec['leverage_score']} | {why_txt} |"
            )
    lines.append("")

    waiting = payload.get("waiting_on_upstream", [])
    if waiting:
        lines.append(f"## Waiting on Upstream ({len(waiting)})")
        for w in waiting:
            blockers = ", ".join(f"`{b}`" for b in w.get("blocked_by", []))
            roots = ", ".join(f"`{r}`" for r in w.get("root_unblockers", [])) or "none actionable"
            hold_flag = " **[BLOCKED BY HOLD]**" if w.get("blocked_by_hold") else ""
            lines.append(
                f"- **`{w['item_id']}`** (`{w['effective_priority']}`) <- waiting on {blockers} "
                f"(root unblockers: {roots}){hold_flag}"
            )
        lines.append("")

    stale = payload.get("stale_alerts", [])
    if stale:
        lines.append(f"## Stale Alerts ({len(stale)} — Advisory Only)")
        for s in stale[:5]:
            lines.append(
                f"- `{s['item_id']}` ({s['priority']}, {s['age_days']}d old in `{s['lane']}`) — {s['suggested_action']}"
            )
        if len(stale) > 5:
            lines.append(f"- _...and {len(stale) - 5} more stale item(s)._")
        lines.append("")

    lc = payload.get("lane_counts", {})
    wip = payload.get("wip_summary", {})
    lines.append("## Lane Summary")
    lines.append(
        f"- `ready`: {lc.get('ready', 0)} | `backlog`: {lc.get('backlog', 0)} | "
        f"`in-progress`: {lc.get('in-progress', 0)} (WIP={wip.get('in-progress', 0)}) | "
        f"`review`: {lc.get('review', 0)} (WIP={wip.get('review', 0)}) | "
        f"`blocked`: {lc.get('blocked', 0)} | `done`: {lc.get('done', 0)}"
    )
    lines.append("")
    lines.append("_Read-only advisory dashboard. No workspace state was modified and no authority transfers._")
    return "\n".join(lines).rstrip() + "\n"
