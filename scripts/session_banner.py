#!/usr/bin/env python3
"""MOVE session context banner — read-only deterministic report.

Prints who is speaking/leading this session, active and expired leases,
two-deck ranked next topics, routing hints, and active holds.
Zero writes; safe to run at session start and on context switch.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import html
import json
import os
import shutil
import socket
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

try:
    import winreg
except ImportError:
    winreg = None  # type: ignore[assignment]

import yaml

_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

if __package__:
    from .mission_control_storage import shared_leases_dir, shared_mc_local_dir
else:
    from mission_control_storage import shared_leases_dir, shared_mc_local_dir


DEFAULT_SESSION_TTL_SECONDS = 3600

HUD_QUICK_PROMPT_GROUPS: list[tuple[str, list[dict[str, str | None]]]] = [
    (
        "Roles",
        [
            {"label": "DAVINCI", "prompt": "Call davinci. ", "url": "http://127.0.0.1:8787/?view=artifacts&path=capabilities/skills/davinci/SKILL.md"},
            {"label": "AI Systems", "prompt": "Call ai-systems-engineer. ", "url": "http://127.0.0.1:8787/?view=artifacts&path=capabilities/skills/ai-systems-engineer/SKILL.md"},
            {"label": "Solution Arch", "prompt": "Call solution-architect. ", "url": "http://127.0.0.1:8787/?view=artifacts&path=capabilities/skills/solution-architect/SKILL.md"},
            {"label": "Business & Org", "prompt": "Call business-org-architect. ", "url": "http://127.0.0.1:8787/?view=artifacts&path=capabilities/skills/business-org-architect/SKILL.md"},
            {"label": "UX/UI", "prompt": "Call ux-ui-engineer. ", "url": "http://127.0.0.1:8787/?view=artifacts&path=capabilities/skills/ux-ui-engineer/SKILL.md"},
            {"label": "GALILEO", "prompt": "Call galileo to research: ", "url": "http://127.0.0.1:8787/?view=artifacts&path=capabilities/skills/galileo/SKILL.md"},
            {"label": "SCRIBA", "prompt": "Call scriba to truth-check and commit our touched files.", "url": "http://127.0.0.1:8787/?view=artifacts&path=capabilities/skills/scriba/SKILL.md"},
        ],
    ),
    (
        "Modules",
        [
            {"label": "Status", "prompt": "status", "url": "http://127.0.0.1:8787/?view=brief"},
            {"label": "Operations", "prompt": "Open Operations view", "url": "http://127.0.0.1:8787/?view=operations"},
            {"label": "S.E.E.D.", "prompt": "Park this idea in S.E.E.D.: ", "url": "http://127.0.0.1:8787/?view=seed"},
            {"label": "Onboard Project", "prompt": "Start project onboarding using docs/operational/onboarding-projects.md for: ", "url": "http://127.0.0.1:8787/?view=artifacts&path=docs/operational/onboarding-projects.md"},
            {"label": "Harvest", "prompt": "Run harvest on pending quarantine seals.", "url": "http://127.0.0.1:8787/?view=artifacts&path=capabilities/skills/harvest/SKILL.md"},
            {"label": "Closeout", "prompt": "Run session-closeout-sync and commit touched files via scriba.", "url": "http://127.0.0.1:8787/?view=artifacts&path=capabilities/skills/session-closeout-sync/SKILL.md"},
            {"label": "Help Menu", "prompt": "Run py -3 -B scripts/session_banner.py --help-menu and show the output.", "url": None},
        ],
    ),
    (
        "Modes",
        [
            {"label": "Express (<=2f)", "prompt": "Use Express fast-track mode: ", "url": "http://127.0.0.1:8787/?view=artifacts&path=governance/core-lifecycle.md"},
            {"label": "Hotfix", "prompt": "Use Hotfix mode for live bug: ", "url": "http://127.0.0.1:8787/?view=artifacts&path=governance/core-lifecycle.md"},
            {"label": "Takeover", "prompt": "Run DAVINCI Takeover (Spec-to-Ship) on: ", "url": "http://127.0.0.1:8787/?view=artifacts&path=governance/core-lifecycle.md"},
            {"label": "Governed", "prompt": "Use Governed C.O.R.E. lane for: ", "url": "http://127.0.0.1:8787/?view=artifacts&path=governance/core-lifecycle.md"},
        ],
    ),
]


def _build_hud_html(
    *,
    current: str,
    branch: str,
    sha: str,
    tree_badge: str,
    ui_state: str,
    dist_state: str,
    live_speaker: str,
    speaker_display: str,
    last_harness: str,
    ms_label: str,
    rev_status: str,
    live_count: int,
    stale_count: int,
    drift_count: int,
    active_leases: int,
    gates_wait: int,
    blocked_count: int,
    seals_pend: int,
    seals_total: int,
    holds: list[str],
    alerts: list[str],
    resolved_supply: str | None,
    inbox_plain: str,
    show_legend: bool,
) -> str:
    esc = lambda v: html.escape(str(v), quote=True)
    ui_cls = (
        "text-[var(--success)] border-[var(--success)]"
        if ui_state == "UP"
        else "text-[var(--error)] border-[var(--error)]"
    )
    rows_html: list[str] = [
        f'<div><span class="text-[var(--muted-foreground)] uppercase mr-2">Owner</span>'
        f'<span>speaker={esc(live_speaker)} · lead=none · last={esc(last_harness)} · ms={esc(ms_label)} · rev={esc(rev_status)}</span></div>',
        f'<div><span class="text-[var(--muted-foreground)] uppercase mr-2">Health</span>'
        f'<span>live={live_count} ({stale_count} stale, {drift_count} drift) · leases={active_leases} · gates={gates_wait} · blocked={blocked_count} · seals={seals_pend}-pend/{seals_total} · holds={len(holds)}</span></div>',
    ]
    if resolved_supply:
        rows_html.append(
            f'<div><span class="text-[var(--muted-foreground)] uppercase mr-2">Supply</span>'
            f'<span>{esc(resolved_supply)}</span></div>'
        )
    rows_html.append(
        f'<div><span class="text-[var(--muted-foreground)] uppercase mr-2">Inbox</span>'
        f'<span>{esc(inbox_plain)}</span></div>'
    )

    alerts_block = ""
    if alerts or holds:
        parts: list[str] = []
        if alerts:
            parts.append(f'<div><span class="font-semibold text-[var(--warning)]">ALERTS:</span> {esc(" · ".join(alerts))}</div>')
        if holds:
            parts.append(f'<div><span class="font-semibold text-[var(--warning)]">HOLD:</span> {esc("; ".join(holds))}</div>')
        alerts_block = (
            '<div class="border-l-2 border-[var(--warning)] pl-2.5 py-0.5 text-xs font-mono space-y-0.5">'
            + "".join(parts)
            + "</div>"
        )

    chips_block = ""
    if show_legend:
        group_rows: list[str] = []
        for group_title, items in HUD_QUICK_PROMPT_GROUPS:
            chips: list[str] = []
            for item in items:
                label = esc(item["label"] or "")
                prompt = esc(item["prompt"] or "")
                url = item.get("url")
                link_html = ""
                if url:
                    link_html = (
                        f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer" '
                        f'title="Open in Sync-Tower" aria-label="Open {label}" '
                        f'class="px-1.5 py-0.5 border-l border-[var(--card-border)] text-[var(--muted-foreground)] hover:text-[var(--link)] no-underline">↗</a>'
                    )
                chips.append(
                    '<span class="chip inline-flex items-center rounded border border-[var(--card-border)] bg-[var(--card)] text-xs font-mono transition-colors">'
                    f'<button type="button" class="copy-btn px-2 py-0.5 text-[var(--foreground)] hover:text-[var(--primary)] cursor-pointer" '
                    f'data-copy="{prompt}" title="Copy: {prompt}">'
                    f'<span class="chip-label">{label}</span></button>'
                    f"{link_html}</span>"
                )
            group_rows.append(
                '<div class="flex flex-wrap items-center gap-1.5">'
                f'<span class="text-xs font-mono uppercase text-[var(--muted-foreground)] w-16 shrink-0">{esc(group_title)}</span>'
                + "".join(chips)
                + "</div>"
            )
        chips_block = '<div class="space-y-1.5 pt-1 border-t border-[var(--card-border)]">' + "".join(group_rows) + "</div>"

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <script src="https://www.gstatic.com/antigravity/web/dev/tailwindcss.min.js"></script>
</head>
<body class="bg-transparent text-[var(--foreground)] antialiased p-0 m-0">
  <div class="py-2 space-y-2 min-w-0">
    <div class="flex flex-wrap items-center justify-between gap-x-3 gap-y-1.5 pb-2 border-b border-[var(--card-border)] text-xs font-mono">
      <div class="flex flex-wrap items-center gap-2 min-w-0">
        <span class="font-semibold text-[var(--primary)]">MOVE HUD</span>
        <span class="px-1.5 py-0.5 rounded border border-[var(--card-border)] bg-[var(--card)]">{esc(current)}</span>
        <span class="text-[var(--muted-foreground)]">{esc(branch)}@{esc(sha)} ({esc(tree_badge)})</span>
        <span class="px-1.5 py-0.5 rounded border {ui_cls}">:8787 {esc(ui_state)} · dist:{esc(dist_state)}</span>
      </div>
      <a href="http://127.0.0.1:8787" target="_blank" rel="noopener noreferrer" class="text-[var(--link)] hover:underline shrink-0">Open Sync-Tower ↗</a>
    </div>
    <div class="space-y-1 text-xs font-mono leading-snug">
      {"".join(rows_html)}
    </div>
    {alerts_block}
    {chips_block}
    <div class="pt-1 border-t border-[var(--card-border)] flex flex-wrap items-center justify-between gap-2 text-xs font-mono text-[var(--muted-foreground)]">
      <span>[Speaking: {esc(speaker_display)} · Lead: none (awaiting task) | Deck: — | Milestone: {esc(ms_label)}]</span>
      <span>Click word to copy · ↗ opens Sync-Tower</span>
    </div>
  </div>
  <script>
    (function () {{
      async function copyText(text) {{
        if (navigator.clipboard && navigator.clipboard.writeText) {{
          try {{
            await navigator.clipboard.writeText(text);
            return true;
          }} catch (e) {{}}
        }}
        var ta = document.createElement("textarea");
        ta.value = text;
        ta.readOnly = true;
        ta.style.position = "fixed";
        ta.style.top = "0";
        ta.style.left = "0";
        ta.style.opacity = "0";
        ta.style.pointerEvents = "none";
        document.body.appendChild(ta);
        try {{
          ta.focus();
          ta.select();
          ta.setSelectionRange(0, text.length);
          return document.execCommand("copy");
        }} catch (e) {{
          return false;
        }} finally {{
          document.body.removeChild(ta);
        }}
      }}
      var timers = new WeakMap();
      document.querySelectorAll(".copy-btn").forEach(function (btn) {{
        var labelEl = btn.querySelector(".chip-label");
        var orig = labelEl ? labelEl.textContent : "";
        var chip = btn.closest(".chip");
        btn.addEventListener("click", async function () {{
          var text = btn.getAttribute("data-copy") || "";
          var ok = await copyText(text);
          if (!ok || !labelEl) return;
          var prev = timers.get(btn);
          if (prev) clearTimeout(prev);
          labelEl.textContent = "✓ Copied";
          btn.classList.add("text-[var(--success)]");
          if (chip) chip.classList.add("border-[var(--success)]");
          var tid = setTimeout(function () {{
            labelEl.textContent = orig;
            btn.classList.remove("text-[var(--success)]");
            if (chip) chip.classList.remove("border-[var(--success)]");
          }}, 1500);
          timers.set(btn, tid);
        }});
      }});
    }})();
  </script>
</body>
</html>"""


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
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=_YAML_LOADER)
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
    outbox_dir = root / "staging" / "active" / "dispatch" / "outbox"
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
            lines.append(f"  ... and {len(queued_outbox) - 5} more queued in staging/active/dispatch/outbox/")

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


def _git_tree_status(root: Path) -> dict[str, Any]:
    """Return branch, short SHA, dirty file count, and ahead commit count via one git call."""
    branch = "detached"
    sha = "unknown"
    dirty_count = 0
    ahead = 0
    try:
        out = subprocess.check_output(
            ["git", "-C", str(root), "status", "--porcelain=v2", "--branch"],
            stderr=subprocess.DEVNULL,
            text=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return {"branch": branch, "sha": sha, "dirty_count": dirty_count, "ahead": ahead}

    for line in out.splitlines():
        if not line:
            continue
        if line.startswith("# "):
            if line.startswith("# branch.oid "):
                oid = line[len("# branch.oid ") :].strip()
                if oid and oid != "(initial)":
                    sha = oid[:7]
            elif line.startswith("# branch.head "):
                head = line[len("# branch.head ") :].strip()
                if head and head != "(detached)":
                    branch = head
            elif line.startswith("# branch.ab "):
                parts = line[len("# branch.ab ") :].split()
                if parts and parts[0].startswith("+") and parts[0][1:].isdigit():
                    ahead = int(parts[0][1:])
        else:
            dirty_count += 1
    return {"branch": branch, "sha": sha, "dirty_count": dirty_count, "ahead": ahead}


def _sync_tower_status(root: Path, port: int = 8787) -> tuple[str, str]:
    """Check whether Sync-Tower loopback port is listening and whether frontend/dist is fresh."""
    ui_state = "DOWN"
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=0.25):
            ui_state = "UP"
    except OSError:
        ui_state = "DOWN"

    frontend_dir = root / "apps" / "sync-tower-mvp" / "frontend"
    if not frontend_dir.is_dir():
        return ui_state, "n/a"
    dist_index = frontend_dir / "dist" / "index.html"
    if not dist_index.is_file():
        return ui_state, "missing"
    try:
        dist_mtime = dist_index.stat().st_mtime
    except OSError:
        return ui_state, "missing"

    latest_src = 0.0
    for sub in ("src", "public"):
        sub_dir = frontend_dir / sub
        if not sub_dir.is_dir():
            continue
        for path in sub_dir.rglob("*"):
            if path.is_file():
                try:
                    mtime = path.stat().st_mtime
                    if mtime > latest_src:
                        latest_src = mtime
                except OSError:
                    continue
    return ui_state, ("STALE" if latest_src > dist_mtime else "fresh")


def _quarantine_seal_counts(root: Path) -> tuple[int, int]:
    """Return (pending_audit_count, total_seals) from continuity/quarantine/*.json."""
    q_dir = root / "continuity" / "quarantine"
    if not q_dir.is_dir():
        return 0, 0
    pending = 0
    total = 0
    for path in q_dir.glob("*.json"):
        data = load_json(path)
        if not isinstance(data, dict):
            continue
        total += 1
        if str(data.get("harvest_status") or "").strip() == "pending_audit":
            pending += 1
    return pending, total


def _quarantine_oldest_pending_days(root: Path, now_utc: datetime) -> int | None:
    """Return age in whole days of the oldest pending_audit seal, or None."""
    q_dir = root / "continuity" / "quarantine"
    if not q_dir.is_dir():
        return None
    oldest: datetime | None = None
    for path in q_dir.glob("*.json"):
        data = load_json(path)
        if not isinstance(data, dict):
            continue
        if str(data.get("harvest_status") or "").strip() != "pending_audit":
            continue
        ts: datetime | None = None
        raw_created = str(data.get("created_at") or "").strip()
        if raw_created:
            try:
                parsed = datetime.fromisoformat(raw_created.replace("Z", "+00:00"))
                ts = parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)
            except ValueError:
                ts = None
        if ts is None:
            try:
                ts = datetime.fromtimestamp(path.stat().st_mtime, tz=timezone.utc)
            except OSError:
                continue
        if oldest is None or ts < oldest:
            oldest = ts
    if oldest is None:
        return None
    return max(0, int((now_utc - oldest).total_seconds() // 86400))


def _revision_status(root: Path, head_sha: str | None) -> str:
    """Compare galileo-index.json system_revision against HEAD short SHA."""
    idx_path = root / "docs" / "knowledge" / "galileo-index.json"
    data = load_json(idx_path)
    if not isinstance(data, dict):
        return "n/a"
    rev = str(data.get("system_revision") or "").strip()
    if not rev:
        return "n/a"
    if not head_sha or head_sha == "unknown":
        return rev
    h = head_sha.lower()
    r = rev.lower()
    if h.startswith(r) or r.startswith(h):
        return "synced"
    return f"DRIFT({rev}!={head_sha})"


def _read_env_or_hkcu(name: str) -> str:
    """Read env var with Windows HKCU\\Environment fallback (never returns secret in logs)."""
    val = os.environ.get(name, "").strip()
    if val:
        return val
    if winreg is None:
        return ""
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
            reg_val, _ = winreg.QueryValueEx(key, name)
            return str(reg_val).strip()
    except OSError:
        return ""


def _probe_ollama_tags(url: str, timeout: float, headers: dict[str, str] | None = None) -> tuple[bool, int]:
    """Probe an Ollama /api/tags endpoint, returning (reachable, model_count)."""
    req_headers = {"User-Agent": "MOVE-Ollama-Worker/1.0", **(headers or {})}
    req = urllib.request.Request(url, headers=req_headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            if resp.status != 200:
                return False, 0
            payload = json.loads(resp.read().decode("utf-8", errors="replace"))
            models = payload.get("models") if isinstance(payload, dict) else None
            return True, len(models) if isinstance(models, list) else 0
    except (OSError, urllib.error.URLError, ValueError):
        return False, 0


def _probe_live_supply_data(root: Path, active_harness: str | None = None) -> dict[str, Any]:
    """Run bounded parallel Q1/Q2/Q3 supply probe once at startup and return structured results."""
    oracle_id = _read_env_or_hkcu("OLLAMA_ORACLE_CF_CLIENT_ID")
    oracle_sec = _read_env_or_hkcu("OLLAMA_ORACLE_CF_CLIENT_SECRET")
    oracle_hdrs = (
        {"CF-Access-Client-Id": oracle_id, "CF-Access-Client-Secret": oracle_sec}
        if oracle_id and oracle_sec
        else {}
    )
    kaggle_id = _read_env_or_hkcu("OLLAMA_KAGGLE_CF_CLIENT_ID")
    kaggle_sec = _read_env_or_hkcu("OLLAMA_KAGGLE_CF_CLIENT_SECRET")
    kaggle_hdrs = (
        {"CF-Access-Client-Id": kaggle_id, "CF-Access-Client-Secret": kaggle_sec}
        if kaggle_id and kaggle_sec
        else {}
    )

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        f_local = pool.submit(_probe_ollama_tags, "http://127.0.0.1:11434/api/tags", 1.0)
        f_oracle = pool.submit(_probe_ollama_tags, "https://oracle.opusmorph.com/api/tags", 2.0, oracle_hdrs)
        f_kaggle = pool.submit(_probe_ollama_tags, "https://kaggle.opusmorph.com/api/tags", 2.0, kaggle_hdrs)
        local_ok, local_cnt = f_local.result()
        oracle_ok, _ = f_oracle.result()
        kaggle_ok, _ = f_kaggle.result()

    norm_active = (active_harness or "").strip().lower()
    skip_bin = {"antigravity": "agy", "hermes": "hermes", "codex": "codex"}.get(norm_active, "")
    peers = [
        peer
        for peer in ("hermes", "codex", "agy")
        if peer != skip_bin and shutil.which(peer)
    ]

    bus_data = load_json(root / "continuity" / "views" / "ai-bus-intake-status.json")
    if isinstance(bus_data, dict):
        rem = bus_data.get("pending_remote") if isinstance(bus_data.get("pending_remote"), dict) else {}
        rem_total = rem.get("total") if bus_data.get("pending_remote_known") else "?"
        staged = bus_data.get("staged") if isinstance(bus_data.get("staged"), dict) else {}
        stg_total = staged.get("total", 0)
        q3_str = f"aibus(rem={rem_total} stg={stg_total})"
    else:
        q3_str = "aibus(unconfigured)"

    return {
        "local_ok": local_ok,
        "local_cnt": local_cnt,
        "oracle_ok": oracle_ok,
        "kaggle_ok": kaggle_ok,
        "peers": peers,
        "q3": q3_str,
    }


def _format_supply_line(data: dict[str, Any], *, markdown: bool) -> str:
    """Format Q1/Q2/Q3 supply data for Markdown or plain/ANSI output."""
    if markdown:
        q1_parts = [
            f"🟢 `local({data['local_cnt']})`" if data["local_ok"] else "🔴 `local`",
            "🟢 `oracle`" if data["oracle_ok"] else "🔴 `oracle`",
            "🟢 `kaggle`" if data["kaggle_ok"] else "🔴 `kaggle`",
        ]
        q2_str = " ".join(f"🟢 `{p}`" for p in data["peers"]) if data["peers"] else "`none`"
        return f"`Q1:` {' '.join(q1_parts)} · `Q2:` {q2_str} · `Q3:` `{data['q3']}`"

    q1_parts = [
        f"local({data['local_cnt']})✓" if data["local_ok"] else "local✗",
        "oracle✓" if data["oracle_ok"] else "oracle✗",
        "kaggle✓" if data["kaggle_ok"] else "kaggle✗",
    ]
    q2_str = " ".join(f"{p}✓" for p in data["peers"]) if data["peers"] else "none"
    return f"Q1: {' '.join(q1_parts)} | Q2: {q2_str} | Q3: {data['q3']}"


def _probe_live_supply(root: Path, active_harness: str | None = None) -> str:
    """Run bounded parallel Q1/Q2/Q3 supply probe once at startup and return 1 compact line."""
    return _format_supply_line(_probe_live_supply_data(root, active_harness=active_harness), markdown=False)


def _probe_inbox_state(root: Path, *, probe_external: bool = False) -> dict[str, Any]:
    """Collect inbound queues & channel status (AI Bus, staging/inbox, WhatsApp, Ollama jobs)."""
    bus_data = load_json(root / "continuity" / "views" / "ai-bus-intake-status.json")
    aibus_ok = isinstance(bus_data, dict)
    aibus_rem: Any = "?"
    aibus_stamp = 0
    aibus_quar = 0
    if isinstance(bus_data, dict):
        rem = bus_data.get("pending_remote") if isinstance(bus_data.get("pending_remote"), dict) else {}
        aibus_rem = rem.get("total", "?") if bus_data.get("pending_remote_known") else "?"
        staged = bus_data.get("staged") if isinstance(bus_data.get("staged"), dict) else {}
        aibus_stamp = int(staged.get("needs_stamp") or 0)
        aibus_quar = int(staged.get("quarantined") or 0)

    wb_dir = root / "staging" / "inbox"
    wb_count = 0
    if wb_dir.is_dir():
        wb_count = sum(1 for p in wb_dir.iterdir() if p.is_file() and not p.name.startswith("."))

    wa_state = "n/a"
    jobs_done: int | None = None
    jobs_fail: int | None = None
    if probe_external:
        wa_state = "off"
        rt_path = Path.home() / ".gemini" / "config" / "whatsapp-bridge-data" / "bridge-runtime.json"
        rt_data = load_json(rt_path)
        if isinstance(rt_data, dict) and isinstance(rt_data.get("url"), str) and rt_data["url"].strip():
            health_url = rt_data["url"].rstrip("/") + "/health"
            try:
                with urllib.request.urlopen(urllib.request.Request(health_url, method="GET"), timeout=0.5) as resp:
                    if resp.status == 200:
                        payload = json.loads(resp.read().decode("utf-8", errors="replace"))
                        raw_state = str(payload.get("status") or "").strip().lower() if isinstance(payload, dict) else ""
                        wa_state = {
                            "connected": "ok",
                            "awaiting_qr_scan": "qr",
                            "connecting": "conn",
                        }.get(raw_state, "off")
            except (OSError, urllib.error.URLError, ValueError):
                wa_state = "off"

        q_path = Path.home() / ".gemini" / "ollama-jobs" / "queue.json"
        q_data = load_json(q_path)
        if q_data is not None:
            raw_jobs = q_data.get("jobs", []) if isinstance(q_data, dict) else (q_data if isinstance(q_data, list) else [])
            jobs_done = sum(1 for j in raw_jobs if isinstance(j, dict) and j.get("status") == "done")
            jobs_fail = sum(1 for j in raw_jobs if isinstance(j, dict) and j.get("status") == "failed")

    return {
        "aibus_ok": aibus_ok,
        "aibus_rem": aibus_rem,
        "aibus_stamp": aibus_stamp,
        "aibus_quar": aibus_quar,
        "wb_count": wb_count,
        "wa": wa_state,
        "jobs_done": jobs_done,
        "jobs_fail": jobs_fail,
    }


def _format_inbox_line(inbox: dict[str, Any], queued_outbox: int, *, markdown: bool) -> str:
    """Format 1-line INBOX summary (excluding S.E.E.D., which is an incubator)."""
    aibus_txt = (
        f"aibus(rem={inbox['aibus_rem']} stamp={inbox['aibus_stamp']} quar={inbox['aibus_quar']})"
        if inbox["aibus_ok"]
        else "aibus(unconfigured)"
    )
    if markdown:
        parts = [f"`{aibus_txt}`", f"`outbox={queued_outbox}`", f"`wb={inbox['wb_count']}`"]
        wa = inbox["wa"]
        if wa != "n/a":
            dot = "🟢" if wa == "ok" else ("🟡" if wa in ("qr", "conn") else "🔴")
            parts.append(f"{dot} `wa({wa})`")
        if inbox["jobs_done"] is not None:
            parts.append(f"`jobs(done={inbox['jobs_done']} fail={inbox['jobs_fail']})`")
        return " · ".join(parts)

    parts = [aibus_txt, f"outbox={queued_outbox}", f"wb={inbox['wb_count']}"]
    if inbox["wa"] != "n/a":
        parts.append(f"wa({inbox['wa']})")
    if inbox["jobs_done"] is not None:
        parts.append(f"jobs(done={inbox['jobs_done']} fail={inbox['jobs_fail']})")
    return " · ".join(parts)


def build_help_menu() -> str:
    """Return compact CLI quick-reference for most-used commands, fast-track modes, and entry roles."""
    return "\n".join([
        "MOVE QUICK HELP · [Open Sync-Tower](http://127.0.0.1:8787)",
        "COMMANDS",
        "  /session-start           Boot session, claim S-XXX, check live supply & alerts",
        '  "status"                 On-demand weighted matrix (project-dashboard) + Sync-Tower',
        "  /aside <question>        Lightweight read-only side check without derailing thread",
        "  harvest                  Audit pending quarantine seals & capture durable lessons",
        "  session-closeout-sync    Run closeout pillars, quarantine seal, and handoff receipt",
        "  scriba                   Git SoT truth-check, commit (L1/L2), and release hygiene",
        "FAST-TRACK MODES + GOVERNED LANE",
        "  Express                  <= 2 non-contract files, <= 3 turns, 0 Red Lines (no Blueprint)",
        "  Hotfix                   Live broken flow with known root cause (rollback-first + test)",
        "  DAVINCI Takeover         Locked Spec -> pre-flight gate -> autonomous sandbox build -> Sign-Off",
        "  Governed                 Core schemas, MOVE governance, privacy/security (G1-G4 + review)",
        "ENTRY-POINT ROLES",
        "  davinci                  Cross-domain coordinator / Spec-to-Ship orchestrator",
        "  ai-systems-engineer      MOVE engine, contracts, reliability, runtime boundaries",
        "  solution-architect       Workspace/app technical design & system specs",
        "  business-org-architect   Operational ownership, SOPs, business holon workflows",
        "  ux-ui-engineer           Frontend UX/UI, design tokens, accessibility & visual QA",
        "  galileo                  Source-backed research & contradiction hunting",
        "  scriba                   Git commits, PR separation, and release certification",
        "  devops-pod               Builder-phase UI + app build + deployment-operations",
        "MODULES",
        "  S.E.E.D.                 Idea-to-concept incubator (seed.py new -> index -> promote)",
        "  Onboard Project          Tier A project onboarding chapter & descriptor setup",
        "  Onboard Business         Tier B business holon onboarding (in development)",
        "  AI Bus                   Cross-harness async postal inbox/outbox & staging",
        "  Sync-Tower               Live web cockpit (http://127.0.0.1:8787)",
        "  Harvest                  Trace-grounded learning capture from quarantine seals",
        "  WhatsApp Bridge          @AGY / /AGY channel & mobile notifications",
    ])


def _ansi(code: str, text: str) -> str:
    return f"\x1b[{code}m{text}\x1b[0m"


def build_hud(
    root: Path,
    *,
    harness: str | None = None,
    now: datetime | None = None,
    show_legend: bool = True,
    supply_line: str | None = None,
    probe_supply: bool = False,
    hud_format: str = "md",
) -> str:
    """Build compact CLI telemetry HUD for session boot (md, ansi, or plain)."""
    now_utc = now.astimezone(timezone.utc) if now else utc_now()
    pickup = load_yaml(root / "continuity" / "pickup.yaml") or {}
    current = str(pickup.get("current") or "unknown")
    last_harness = str(pickup.get("last_harness") or "unknown")
    holds = [str(h) for h in (pickup.get("holds", []) or [])]

    snapshot = load_json(root / "continuity" / "views" / "mission-control-snapshot.json") or {}
    items = [it for it in (snapshot.get("items", []) or []) if isinstance(it, dict)]
    active_milestones = _active_milestones(root, snapshot)
    ms_label = ", ".join(active_milestones) if active_milestones else "none"

    git_info = _git_tree_status(root)
    head_sha = None if git_info["sha"] == "unknown" else git_info["sha"]
    ui_state, dist_state = _sync_tower_status(root)
    seals_pend, seals_total = _quarantine_seal_counts(root)
    oldest_pend_days = _quarantine_oldest_pending_days(root, now_utc) if seals_pend > 0 else None
    rev_status = _revision_status(root, head_sha)

    live_sessions = _load_live_sessions(root, now_utc)
    stale_count = sum(1 for s in live_sessions if s.get("live_status") == "stale")
    drift_count = 0
    for s in live_sessions:
        s_sha = str(s.get("start_sha") or "").strip()
        if (
            head_sha
            and s_sha
            and s_sha not in ("?", "0000000")
            and not (head_sha.lower().startswith(s_sha.lower()) or s_sha.lower().startswith(head_sha.lower()))
        ):
            drift_count += 1

    leases_dir = shared_leases_dir(root)
    active_leases = 0
    if leases_dir.is_dir():
        for path in leases_dir.glob("*.lease.json"):
            if is_lease_active(load_json(path), now_utc):
                active_leases += 1

    gates_wait = sum(
        1
        for it in items
        if str(it.get("lane") or "") != "done"
        and str(it.get("gate_status") or "").startswith("AWAITING_")
    )
    blocked_count = sum(1 for it in items if str(it.get("lane") or "") == "blocked")
    queued_outbox = len(_load_queued_outbox(root, now_utc))
    inbox = _probe_inbox_state(root, probe_external=probe_supply)

    tree_parts: list[str] = [f"dirty:{git_info['dirty_count']}" if git_info["dirty_count"] else "clean"]
    if git_info["ahead"]:
        tree_parts.append(f"ahead:+{git_info['ahead']}")
    tree_badge = ", ".join(tree_parts)

    live_speaker = harness.strip() if harness and harness.strip() else "<active harness>"
    speaker_display = live_speaker.capitalize() if live_speaker != "<active harness>" else live_speaker

    alerts: list[str] = []
    if git_info["dirty_count"] > 0:
        alerts.append(f"uncommitted={git_info['dirty_count']}")
    if git_info["ahead"] > 0:
        alerts.append(f"unpushed=+{git_info['ahead']}")
    if seals_pend >= 3 or (oldest_pend_days is not None and oldest_pend_days >= 2):
        age_suffix = f",oldest={oldest_pend_days}d" if oldest_pend_days is not None else ""
        alerts.append(f"harvest_due={seals_pend}_seals{age_suffix}")
    if stale_count > 0:
        alerts.append(f"stale_sessions={stale_count}")
    if drift_count > 0:
        alerts.append(f"sha_drift={drift_count}")
    if gates_wait > 0:
        alerts.append(f"gates_waiting={gates_wait}")
    if dist_state == "STALE":
        alerts.append("sync_tower_dist=STALE")
    if rev_status.startswith("DRIFT"):
        alerts.append(rev_status)
    if inbox["aibus_stamp"] > 0:
        alerts.append(f"aibus_stamp={inbox['aibus_stamp']}")
    if inbox["aibus_quar"] > 0:
        alerts.append(f"aibus_quar={inbox['aibus_quar']}")
    if queued_outbox > 0:
        alerts.append(f"outbox={queued_outbox}")
    if inbox["wa"] == "qr":
        alerts.append("wa=qr")
    if inbox["jobs_fail"] and inbox["jobs_fail"] > 0:
        alerts.append(f"jobs_fail={inbox['jobs_fail']}")

    resolved_supply: str | None = supply_line.strip() if supply_line and supply_line.strip() else None
    if resolved_supply is None and probe_supply:
        supply_data = _probe_live_supply_data(root, active_harness=harness)
        resolved_supply = _format_supply_line(supply_data, markdown=(hud_format == "md"))

    inbox_md = _format_inbox_line(inbox, queued_outbox, markdown=True)
    inbox_plain = _format_inbox_line(inbox, queued_outbox, markdown=False)

    if hud_format == "html":
        return _build_hud_html(
            current=current,
            branch=git_info["branch"],
            sha=git_info["sha"],
            tree_badge=tree_badge,
            ui_state=ui_state,
            dist_state=dist_state,
            live_speaker=live_speaker,
            speaker_display=speaker_display,
            last_harness=last_harness,
            ms_label=ms_label,
            rev_status=rev_status,
            live_count=len(live_sessions),
            stale_count=stale_count,
            drift_count=drift_count,
            active_leases=active_leases,
            gates_wait=gates_wait,
            blocked_count=blocked_count,
            seals_pend=seals_pend,
            seals_total=seals_total,
            holds=holds,
            alerts=alerts,
            resolved_supply=resolved_supply,
            inbox_plain=inbox_plain,
            show_legend=show_legend,
        )

    if hud_format == "md":
        ui_dot = "🟢" if ui_state == "UP" else "🔴"
        tree_md = " · ".join(f"`{p}`" for p in tree_parts)
        lines = [
            f"**MOVE HUD** · `{current}` · `{git_info['branch']}@{git_info['sha']}` ({tree_md}) · {ui_dot} `:8787` (`dist:{dist_state}`) · [Open Sync-Tower](http://127.0.0.1:8787)  ",
            f"**OWNER** `speaker={live_speaker}` · `lead=none` · `last={last_harness}` · `ms={ms_label}` · `rev={rev_status}`",
            "",
            f"**HEALTH** `live={len(live_sessions)}` (`{stale_count} stale`, `{drift_count} drift`) · `leases={active_leases}` · `gates={gates_wait}` · `blocked={blocked_count}` · `seals={seals_pend}-pend/{seals_total}` · `holds={len(holds)}`  ",
        ]
        if resolved_supply:
            lines.append(f"**SUPPLY** {resolved_supply}  ")
        lines.append(f"**INBOX** {inbox_md}")
        if alerts or holds:
            lines.append("")
            lines.append("> [!WARNING]")
            if alerts:
                alerts_md = " · ".join(f"`{a}`" for a in alerts)
                lines.append(f"> **ALERTS:** {alerts_md}  ")
            if holds:
                lines.append(f"> **HOLD:** {'; '.join(holds)}")
        lines.append("")
        if show_legend:
            lines.append("**MODES** `Express (<=2f)` · `Hotfix (bug)` · `Takeover (spec->ship)` · `Governed (core/schema/sec)`  ")
            lines.append("**ROLES** `davinci` · `ai-systems-engineer` · `solution-architect` · `business-org-architect` · `ux-ui-engineer` · `galileo` · `scriba`  ")
            lines.append("**MODULES** [S.E.E.D.](http://127.0.0.1:8787/?view=seed) · [Onboard Project](http://127.0.0.1:8787/?view=artifacts&path=docs/operational/onboarding-projects.md) · `Onboard Business (in dev)` · `AI Bus` · [Sync-Tower](http://127.0.0.1:8787/?view=brief) · [Harvest](http://127.0.0.1:8787/?view=artifacts&path=capabilities/skills/harvest/SKILL.md) · `WhatsApp`  ")
        lines.append('**HELP** Say `"status"` for weighted matrix · [Operations](http://127.0.0.1:8787/?view=operations) · `--help-menu` for commands')
        lines.append("")
        lines.append(f"`[Speaking: {speaker_display} · Lead: none (awaiting task) | Deck: — | Milestone: {ms_label}]`")
        return "\n".join(lines)

    if hud_format == "ansi":
        copper = "1;38;2;212;132;74"
        teal = "38;2;34;211;238"
        bone = "1;38;2;244;241;234"
        warn = "38;2;229;160;90"
        danger = "1;38;2;224;108;90"
        lines = [
            f"{_ansi(copper, 'MOVE HUD')} · {_ansi(bone, current)} · {git_info['branch']}@{git_info['sha']} [{tree_badge}] · UI: :8787 {_ansi(teal if ui_state == 'UP' else danger, ui_state)} (dist:{dist_state}) · {_ansi(teal, '[Open Sync-Tower](http://127.0.0.1:8787)')}",
            f"{_ansi(copper, 'OWNER   ')} speaker={live_speaker} | lead=none (route-on-task) | last={last_harness} | ms={ms_label} | rev={rev_status}",
            "",
            f"{_ansi(copper, 'HEALTH  ')} live={len(live_sessions)}({stale_count} stale,{drift_count} drift) | leases={active_leases} | gates={gates_wait}-wait | blocked={blocked_count} | seals={seals_pend}-pend/{seals_total} | holds={len(holds)}",
        ]
        if resolved_supply:
            lines.append(f"{_ansi(copper, 'SUPPLY  ')} {resolved_supply}")
        lines.append(f"{_ansi(copper, 'INBOX   ')} {inbox_plain}")
        if alerts:
            lines.append(f"{_ansi(danger, 'ALERTS  ')} {_ansi(danger, ' · '.join(alerts))}")
        if holds:
            lines.append(f"{_ansi(warn, 'HOLD    ')} {'; '.join(holds)}")
        lines.append("")
        if show_legend:
            lines.append(f"{_ansi(copper, 'MODES   ')} Express(<=2f) · Hotfix(live bug) · Takeover(locked spec->ship) · Governed(core/schema/sec)")
            lines.append(f"{_ansi(copper, 'ROLES   ')} davinci · ai-systems-engineer · solution-architect · business-org-architect · ux-ui-engineer · galileo · scriba")
            lines.append(f"{_ansi(copper, 'MODULES ')} S.E.E.D. · Onboard Project · Onboard Business (in dev) · AI Bus · Sync-Tower · Harvest · WhatsApp")
        lines.append(f"{_ansi(copper, 'HELP    ')} \"status\" -> weighted matrix (project-dashboard) + Sync-Tower · \"--help-menu\" -> commands & actions")
        lines.append("")
        lines.append(_ansi(teal, f"[Speaking: {speaker_display} · Lead: none (awaiting task) | Deck: — | Milestone: {ms_label}]"))
        return "\n".join(lines)

    lines = [
        f"MOVE HUD · {current} · {git_info['branch']}@{git_info['sha']} [{tree_badge}] · UI: :8787 {ui_state} (dist:{dist_state}) · [Open Sync-Tower](http://127.0.0.1:8787)",
        f"OWNER    speaker={live_speaker} | lead=none (route-on-task) | last={last_harness} | ms={ms_label} | rev={rev_status}",
        "",
        f"HEALTH   live={len(live_sessions)}({stale_count} stale,{drift_count} drift) | leases={active_leases} | gates={gates_wait}-wait | blocked={blocked_count} | seals={seals_pend}-pend/{seals_total} | holds={len(holds)}",
    ]
    if resolved_supply:
        lines.append(f"SUPPLY   {resolved_supply}")
    lines.append(f"INBOX    {inbox_plain}")
    if alerts:
        lines.append(f"ALERTS   {' · '.join(alerts)}")
    if holds:
        lines.append(f"HOLD     {'; '.join(holds)}")
    lines.append("")
    if show_legend:
        lines.append("MODES    Express(<=2f) · Hotfix(live bug) · Takeover(locked spec->ship) · Governed(core/schema/sec)")
        lines.append("ROLES    davinci · ai-systems-engineer · solution-architect · business-org-architect · ux-ui-engineer · galileo · scriba")
        lines.append("MODULES  S.E.E.D. · Onboard Project · Onboard Business (in dev) · AI Bus · Sync-Tower · Harvest · WhatsApp")
    lines.append('HELP     "status" -> weighted matrix (project-dashboard) + Sync-Tower · "--help-menu" -> commands & actions')
    lines.append("")
    lines.append(f"[Speaking: {speaker_display} · Lead: none (awaiting task) | Deck: — | Milestone: {ms_label}]")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MOVE read-only session context banner")
    parser.add_argument("--root", type=Path, default=Path.cwd(), help="Workspace root path")
    parser.add_argument("--harness", type=str, default=None, help="Live active harness name (e.g. antigravity, hermes, codex)")
    parser.add_argument("--hud", action="store_true", help="Print compact CLI telemetry HUD instead of full verbose banner")
    parser.add_argument(
        "--format",
        dest="hud_format",
        choices=["auto", "md", "ansi", "plain", "html"],
        default="auto",
        help="Output format for --hud (auto: ansi on TTY, md when piped)",
    )
    parser.add_argument("--no-legend", action="store_true", help="Omit static MODES and ROLES legend lines in --hud output")
    parser.add_argument("--no-supply", action="store_true", help="Skip live Q1/Q2/Q3 endpoint probe in --hud output")
    parser.add_argument("--supply", type=str, default=None, help="Optional 1-line Q1/Q2/Q3 supply summary to embed in --hud")
    parser.add_argument("--help-menu", action="store_true", help="Print compact MOVE quick-help menu and exit")
    args = parser.parse_args(argv)
    if args.help_menu:
        print(build_help_menu())
        return 0
    if args.hud:
        resolved_fmt = ("ansi" if sys.stdout.isatty() else "md") if args.hud_format == "auto" else args.hud_format
        print(
            build_hud(
                args.root,
                harness=args.harness,
                show_legend=not args.no_legend,
                supply_line=args.supply,
                probe_supply=not args.no_supply,
                hud_format=resolved_fmt,
            )
        )
        return 0
    print(build_banner(args.root, harness=args.harness))
    return 0


if __name__ == "__main__":
    sys.exit(main())
