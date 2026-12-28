#!/usr/bin/env python3
"""MOVE session context banner — read-only deterministic report.

Prints who is speaking/leading this session, active and expired leases,
two-deck ranked next topics, routing hints, and active holds.
Zero writes; safe to run at session start and on context switch.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import yaml

if __package__:
    from .mission_control_storage import shared_leases_dir, shared_mc_local_dir
else:
    from mission_control_storage import shared_leases_dir, shared_mc_local_dir


DEFAULT_SESSION_TTL_SECONDS = 3600


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def parse_iso(ts: str) -> datetime:
    if ts.endswith("Z"):
        ts = ts[:-1] + "+00:00"
    dt = datetime.fromisoformat(ts)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def load_yaml(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else None
    except (OSError, ValueError, yaml.YAMLError):
        return None


def load_json(path: Path) -> Any:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def _git_short_sha(root: Path) -> str | None:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return out or None
    except (OSError, subprocess.CalledProcessError):
        return None


def _derive_session_live_status(rec: dict[str, Any] | None, now: datetime) -> str:
    if not rec or rec.get("corrupt"):
        return "stale"
    status = str(rec.get("status") or "").strip()
    if status == "closed":
        return "closed"
    if status == "awaiting_human":
        return "awaiting_human"
    if status != "active":
        return "stale"
    hb_raw = rec.get("heartbeat_at")
    if not isinstance(hb_raw, str) or not hb_raw.strip():
        return "stale"
    try:
        hb = parse_iso(hb_raw.strip())
    except ValueError:
        return "stale"
    try:
        ttl = int(rec.get("ttl_seconds", DEFAULT_SESSION_TTL_SECONDS))
    except (TypeError, ValueError):
        ttl = DEFAULT_SESSION_TTL_SECONDS
    return "active" if (hb + timedelta(seconds=max(0, ttl))) >= now else "stale"


def _load_live_sessions(root: Path, now: datetime) -> list[dict[str, Any]]:
    sessions_dir = shared_mc_local_dir(root) / "active-sessions"
    if not sessions_dir.is_dir():
        return []
    entries: list[dict[str, Any]] = []
    for path in sorted(sessions_dir.glob("S-*.json")):
        data = load_json(path)
        if not isinstance(data, dict):
            entries.append({
                "session_id": path.stem,
                "live_status": "stale",
                "corrupt": True,
            })
            continue
        rec = dict(data)
        rec.setdefault("session_id", path.stem)
        rec["live_status"] = _derive_session_live_status(rec, now)
        rec["corrupt"] = False
        if rec["live_status"] == "closed":
            continue
        entries.append(rec)
    return entries


def _load_queued_outbox(root: Path, now: datetime) -> list[dict[str, Any]]:
    outbox_dir = root / "workbench" / "active" / "dispatch" / "outbox"
    if not outbox_dir.is_dir():
        return []
    queued: list[dict[str, Any]] = []
    for path in sorted(outbox_dir.glob("*.json"), reverse=True):
        data = load_json(path)
        if not isinstance(data, dict):
            continue
        if str(data.get("status") or "").strip().lower() != "queued":
            continue
        rec = dict(data)
        rec.setdefault("message_id", path.stem)
        created_raw = rec.get("created_at")
        age_str = "?"
        if isinstance(created_raw, str) and created_raw.strip():
            try:
                created_dt = parse_iso(created_raw.strip())
                delta_s = max(0, int((now - created_dt).total_seconds()))
                if delta_s < 3600:
                    age_str = f"{delta_s // 60}m"
                elif delta_s < 86400:
                    age_str = f"{delta_s // 3600}h"
                else:
                    age_str = f"{delta_s // 86400}d"
            except ValueError:
                pass
        rec["_age"] = age_str
        queued.append(rec)
    return queued


def is_lease_active(lease: dict[str, Any] | None, now: datetime) -> bool:
    if not lease:
        return False
    try:
        return parse_iso(str(lease["expires_at"])) > now
    except Exception:
        return False


def _suggest_routing(item: dict[str, Any]) -> tuple[str, str, str]:
    """Return (deck_label, design_lead, speed_label) from item metadata."""
    track = item.get("track")
    plane = item.get("plane")
    workspace_id = item.get("workspace_id") or "move-common"
    execution_mode = item.get("execution_mode")

    if track == "ops" or (not track and plane == "organization"):
        deck = "Operations (ops)"
    elif track in ("sprint", "runtime") or (not track and plane == "engine"):
        deck = f"Mission Control ({track or 'sprint|runtime'})"
    else:
        deck = "Classify on intake (ops vs sprint|runtime)"

    if item.get("domain_lead"):
        design_lead = str(item["domain_lead"])
    elif track == "ops" or plane == "organization":
        design_lead = "cap-business-org-architect"
    elif plane == "engine" and workspace_id == "move-common":
        design_lead = "cap-ai-systems-engineer"
    elif plane == "personal" or workspace_id != "move-common":
        design_lead = "cap-solution-architect"
    else:
        design_lead = "cap-ai-systems-engineer"

    if execution_mode == "governed":
        speed = "Governed"
    elif execution_mode == "collaboration":
        speed = "Collaboration (interview first)"
    elif execution_mode == "fast-track":
        speed = "Standard/Hotfix"
    else:
        speed = "Governed (or Fast-Track if <=5 files, 0 Red Lines)"

    return deck, design_lead, speed


def _active_milestones(root: Path, snapshot: dict[str, Any]) -> list[str]:
    milestones: list[str] = []
    for sprint in snapshot.get("sprints", []) or []:
        if isinstance(sprint, dict) and sprint.get("status") == "active" and sprint.get("milestone_id"):
            mid = str(sprint["milestone_id"])
            if mid not in milestones:
                milestones.append(mid)
    if milestones:
        return milestones

    sprints_dir = root / "continuity" / "sprints"
    if sprints_dir.is_dir():
        for path in sorted(sprints_dir.glob("*.yaml")):
            sprint = load_yaml(path)
            if sprint and sprint.get("status") == "active" and sprint.get("milestone_id"):
                mid = str(sprint["milestone_id"])
                if mid not in milestones:
                    milestones.append(mid)
    return milestones


def build_banner(
    root: Path,
    *,
    harness: str | None = None,
    now: datetime | None = None,
) -> str:
    now_utc = now.astimezone(timezone.utc) if now else utc_now()

    # --- Session context from pickup.yaml ---
    pickup = load_yaml(root / "continuity" / "pickup.yaml") or {}
    current = pickup.get("current", "unknown")
    last_harness = pickup.get("last_harness", "unknown")
    holds = pickup.get("holds", []) or []
    decisions_due = pickup.get("decisions_due", []) or []

    # --- Snapshot ---
    snapshot = load_json(root / "continuity" / "views" / "mission-control-snapshot.json") or {}
    ranking_block = snapshot.get("ranking", {}) or {}
    items = snapshot.get("items", []) or []
    items_by_id: dict[str, dict[str, Any]] = {
        str(it["item_id"]): it for it in items if isinstance(it, dict) and it.get("item_id")
    }
    ranked_queue = ranking_block.get("ranked_queue", []) or []
    waiting_on_upstream = ranking_block.get("waiting_on_upstream", []) or []
    critical_holds = ranking_block.get("critical_holds", []) or []
    stale_alerts = ranking_block.get("stale_alerts", []) or []
    health = snapshot.get("health_checks", {}) or {}
    items_count = health.get("items_count", len(items))
    active_milestones = _active_milestones(root, snapshot)

    # --- Live Sessions (shared across linked worktrees) ---
    live_sessions = _load_live_sessions(root, now_utc)
    live_head = _git_short_sha(root)
    queued_outbox = _load_queued_outbox(root, now_utc)

    # --- Leases ---
    leases_dir = shared_leases_dir(root)
    active_leases: list[dict[str, Any]] = []
    expired_leases: list[dict[str, Any]] = []
    if leases_dir.is_dir():
        for path in sorted(leases_dir.glob("*.lease.json")):
            lease = load_json(path)
            if not isinstance(lease, dict):
                continue
            if is_lease_active(lease, now_utc):
                active_leases.append(lease)
            else:
                expired_leases.append(lease)

    # Enrich ranked_queue entries from snapshot["items"]
    enriched_queue: list[dict[str, Any]] = []
    for entry in ranked_queue:
        if not isinstance(entry, dict):
            continue
        item_id = str(entry.get("item_id", ""))
        item = items_by_id.get(item_id, {})
        merged = dict(entry)
        if merged.get("track") is None:
            merged["track"] = item.get("track")
        if merged.get("plane") is None:
            merged["plane"] = item.get("plane")
        if merged.get("milestone_id") is None:
            merged["milestone_id"] = item.get("milestone_id")
        if merged.get("workspace_id") is None:
            merged["workspace_id"] = item.get("workspace_id")
        if merged.get("domain_lead") is None:
            merged["domain_lead"] = item.get("domain_lead")
        if merged.get("execution_mode") is None:
            merged["execution_mode"] = item.get("execution_mode")
        enriched_queue.append(merged)

    # --- In-flight items (in-progress / review) across BOTH decks, weighted ---
    prio_rank = {"P0-critical": 0, "P1-high": 1, "P2-medium": 2, "P3-low": 3}
    lane_rank = {"review": 0, "in-progress": 1}
    track_weight = {"ops": 0, "sprint": 1, "runtime": 2}
    in_flight_items: list[dict[str, Any]] = []
    for item in items_by_id.values():
        lane = str(item.get("lane") or "")
        if lane not in ("in-progress", "review"):
            continue
        in_flight_items.append(item)
    in_flight_items.sort(
        key=lambda it: (
            prio_rank.get(str(it.get("priority") or "P2-medium"), 2),
            lane_rank.get(str(it.get("lane") or ""), 9),
            track_weight.get(str(it.get("track") or ""), 9),
            str(it.get("item_id") or ""),
        )
    )

    ops_blocked_items: list[dict[str, Any]] = [
        it for it in items_by_id.values()
        if str(it.get("track") or "") == "ops" and str(it.get("lane") or "") == "blocked"
    ]
    ops_blocked_items.sort(key=lambda it: (prio_rank.get(str(it.get("priority") or "P2-medium"), 2), str(it.get("item_id") or "")))

    # --- Build banner ---
    lines: list[str] = []
    lines.append("=" * 62)
    lines.append("MOVE SESSION CONTEXT  ·  read-only  ·  no writes")
    lines.append("=" * 62)

    # Lead / who is speaking
    lines.append("")
    lines.append("LEAD / RESPONSIBILITY")
    lines.append("-" * 62)
    live_speaker = harness.strip() if harness and harness.strip() else "<active harness>"
    lines.append(f"  Default speaker:        {live_speaker} (until a lead enters)")
    lines.append(f"  Last recorded harness:  {last_harness}")
    lines.append("  Default orchestrator:   none auto-bound at start (route on task: harness | specific lead | cap-davinci)")
    lines.append(f"  Active milestone(s):    {', '.join(active_milestones) if active_milestones else 'none'}")
    lines.append(f"  Current session:        {current}")
    lines.append(f"  Workspace root:         {root}")
    lines.append(f"  Anchored SHA:           {snapshot.get('anchored_sha', 'unknown')}")
    if decisions_due:
        lines.append(f"  Decisions due:          {len(decisions_due)} (not approval requests)")
    else:
        lines.append("  Decisions due:          none recorded")

    # Active sessions (live)
    lines.append("")
    lines.append("ACTIVE SESSIONS (live)")
    lines.append("-" * 62)
    if live_sessions:
        for sess in live_sessions:
            sid = sess.get("session_id", "?")
            live_status = sess.get("live_status", "stale")
            if sess.get("corrupt"):
                lines.append(f"  {sid} [{live_status}/corrupt] — unreadable JSON record")
                continue
            s_harness = sess.get("harness", "?")
            s_mode = sess.get("mode", "?")
            s_branch = sess.get("branch", "?")
            s_sha = sess.get("start_sha") or "?"
            s_lead = sess.get("active_lead") or "none"
            s_claims = sess.get("resource_claims") or []
            claims_str = ", ".join(str(c) for c in s_claims) if s_claims else "none"
            drift = ""
            if (
                live_head
                and s_sha not in ("?", "0000000")
                and not live_head.lower().startswith(str(s_sha).lower())
                and not str(s_sha).lower().startswith(live_head.lower())
            ):
                drift = f" [DRIFT: HEAD={live_head}]"
            lines.append(
                f"  {sid} [{live_status}] {s_harness} ({s_mode}) branch={s_branch} "
                f"start={s_sha}{drift} lead={s_lead} claims={claims_str}"
            )
    else:
        lines.append("  none — no live session claimed")

    # Active & expired leases
    lines.append("")
    lines.append("ACTIVE LEASES (who is working on what)")
    lines.append("-" * 62)
    if active_leases:
        for lease in active_leases:
            expires = lease.get("expires_at", "?")
            actor = lease.get("actor_role", "?")
            item = lease.get("item_id", "?")
            session = lease.get("session_id", "?")
            l_harness = lease.get("harness", "?")
            lines.append(f"  {item}: leased by {session} ({l_harness}, {actor}) until {expires}")
    else:
        lines.append("  none — no item is currently claimed")
    if expired_leases:
        exp_ids = ", ".join(str(l.get("item_id", "?")) for l in expired_leases)
        lines.append(f"  Expired lease files ({len(expired_leases)}): {exp_ids}")

    # Dispatch Outbox (queued local Sync-Tower envelopes)
    if queued_outbox:
        lines.append("")
        lines.append(f"DISPATCH OUTBOX (queued: {len(queued_outbox)})")
        lines.append("-" * 62)
        for env in queued_outbox[:5]:
            mid = env.get("message_id") or env.get("envelope_id") or "?"
            target = env.get("target_harness") or "?"
            quad = env.get("quadrant") or "?"
            transport = env.get("transport") or "?"
            role = env.get("target_role") or "?"
            item = env.get("item_id") or "none"
            age = env.get("_age") or "?"
            lines.append(
                f"  {mid} [{age}] -> {target} ({quad}/{transport}) role={role} item={item}"
            )
        if len(queued_outbox) > 5:
            lines.append(f"  ... and {len(queued_outbox) - 5} more queued in workbench/active/dispatch/outbox/")

    # --- In-flight items (in-progress / review) across Operations & Mission Control ---
    if in_flight_items:
        lines.append("")
        lines.append(f"IN-FLIGHT ITEMS ({len(in_flight_items)}: in-progress / review) — weighted")
        lines.append("-" * 62)
        for idx, it in enumerate(in_flight_items, start=1):
            iid = it.get("item_id", "?")
            lane = it.get("lane", "?")
            track = it.get("track") or "unset"
            phase = it.get("phase") or "?"
            prio = it.get("priority") or "P2-medium"
            lead = it.get("domain_lead") or it.get("accountable_role") or "unset"
            gate = it.get("gate_status") or "?"
            lines.append(f"  [{idx}] {iid}  ({lane}, {track}, {phase}/{gate}, {prio}, lead={lead})")
            t = str(it.get("title") or "")
            if t:
                lines.append(f"       {t[:85]}")

    # --- Ranked next items, split by deck ---
    lines.append("")
    lines.append("TOP RANKED NEXT TOPICS (dashboard --top 5) — two decks")
    lines.append("-" * 62)
    ops_deck = [e for e in enriched_queue if e.get("track") == "ops"]
    mc_deck = [e for e in enriched_queue if e.get("track") in ("sprint", "runtime")]
    unassigned = [e for e in enriched_queue if e.get("track") not in ("ops", "sprint", "runtime")]

    def _deck_rows(title: str, entries: list[dict[str, Any]], deck_label: str, empty_note: str = "none") -> None:
        lines.append(f"  {title} ({deck_label})")
        if entries:
            for entry in entries[:5]:
                rank = entry.get("rank", "?")
                item_id = entry.get("item_id", "?")
                band = entry.get("band_label", "?")
                lane = entry.get("lane", "?")
                priority = entry.get("effective_priority", "?")
                score = entry.get("leverage_score")
                score_str = f", score={score}" if score is not None else ""
                track = entry.get("track") or f"unset/plane:{entry.get('plane') or 'unset'}"
                lines.append(f"    [{rank}] {item_id}  ({band}, {lane}, {track}, {priority}{score_str})")
                t = str(entry.get("title", "untitled"))
                lines.append(f"         {t[:85]}")
        else:
            lines.append(f"    {empty_note}")

    ops_in_flight_cnt = sum(1 for it in in_flight_items if str(it.get("track") or "") == "ops")
    ops_empty = "none actionable"
    if ops_in_flight_cnt or ops_blocked_items:
        parts = []
        if ops_in_flight_cnt:
            parts.append(f"{ops_in_flight_cnt} in-flight above")
        if ops_blocked_items:
            parts.append(f"{len(ops_blocked_items)} blocked")
        ops_empty = f"none actionable ({', '.join(parts)})"

    _deck_rows("Operations deck — Command Center (pure Kanban)", ops_deck, "track: ops", empty_note=ops_empty)
    _deck_rows("Mission Control deck — Scrumban (sprint / runtime)", mc_deck, "track: sprint|runtime")
    if unassigned:
        _deck_rows("Unassigned (no track)", unassigned, "track: unset")

    # Stale alerts
    if stale_alerts:
        lines.append("")
        lines.append("STALE ALERTS (idle >= 30 days — re-prioritize, shrink, or park)")
        lines.append("-" * 62)
        for alert in stale_alerts[:5]:
            item_id = alert.get("item_id", "?") if isinstance(alert, dict) else alert
            age = alert.get("age_days", "?") if isinstance(alert, dict) else "?"
            lines.append(f"  {item_id}: idle {age} days")

    # Critical holds
    if critical_holds:
        lines.append("")
        lines.append("CRITICAL HOLDS (P0/P1 on hold — unblock before progressing)")
        lines.append("-" * 62)
        for hold in critical_holds[:5]:
            item_id = hold.get("item_id", "?") if isinstance(hold, dict) else hold
            lines.append(f"  {item_id}")

    # Waiting on upstream
    if waiting_on_upstream:
        lines.append("")
        lines.append("WAITING ON UPSTREAM (blocked by dependencies)")
        lines.append("-" * 62)
        for w in waiting_on_upstream[:5]:
            item_id = w.get("item_id", "?") if isinstance(w, dict) else w
            blockers = (w.get("blocked_by") or w.get("blockers") or []) if isinstance(w, dict) else []
            lines.append(f"  {item_id}: {', '.join(str(b) for b in blockers) if blockers else 'upstream not done'}")

    # Routing hints (Rule 13 + In-Session Routing Stamp)
    focus_item: dict[str, Any] = {}
    if active_leases:
        focus_id = str(active_leases[0].get("item_id", ""))
        focus_item = items_by_id.get(focus_id, {"item_id": focus_id})
    elif enriched_queue:
        focus_item = enriched_queue[0]

    lines.append("")
    lines.append("ROUTING HINTS (Rule 13 + Speaker/Routing Stamp)")
    lines.append("-" * 62)
    if focus_item:
        deck, design_lead, speed = _suggest_routing(focus_item)
        ws_id = focus_item.get("workspace_id") or "move-common"
        ms = focus_item.get("milestone_id") or (active_milestones[0] if active_milestones else "none")
        lines.append(
            f"  Focus item:             {focus_item.get('item_id', '?')} "
            f"(plane={focus_item.get('plane') or 'unset'}, track={focus_item.get('track') or 'unset'})"
        )
        lines.append(f"  Required Route (on task): {deck} | davinci+{design_lead} (read SKILL.md first; bare harness only for /aside or <=2-file typo/doc) | Speed: {speed}")
        lines.append(
            f"  Stamp (emit):           [Speaking: {live_speaker} · Lead: none (route on task) "
            f"| Deck: {deck} | Speed: {speed} | Milestone: {ms}]"
        )
    else:
        lines.append("  No active or ranked focus item found.")

    # Holds (from pickup.yaml)
    lines.append("")
    lines.append("ACTIVE HOLDS")
    lines.append("-" * 62)
    if holds:
        for hold in holds:
            lines.append(f"  - {hold}")
    else:
        lines.append("  none")

    # Inventory
    lines.append("")
    lines.append(
        f"INVENTORY: {items_count} work items tracked · leases: {len(active_leases)} active · outbox queued: {len(queued_outbox)}"
    )
    lines.append("=" * 62)
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MOVE read-only session context banner")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Workspace root path")
    parser.add_argument("--harness", type=str, default=None, help="Live active harness name (e.g. antigravity, hermes, codex)")
    args = parser.parse_args(argv)
    print(build_banner(args.root, harness=args.harness))
    return 0


if __name__ == "__main__":
    sys.exit(main())
