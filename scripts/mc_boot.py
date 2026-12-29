#!/usr/bin/env python3
"""Deterministic Item-Attached Continuation Booter & Traffic Control.

Reads an item's persisted Continuation Packet (`continuity/items/<item_id>.yaml`)
and combines it with live Traffic Control checks:
- Git SHA drift since `anchored_sha` (+ recent commit subjects)
- Active parallel sessions claiming the same item
- Unfinished `depends_on` blockers
- Workspace holds from `continuity/pickup.yaml`
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

try:
    from .mission_control_handoff import list_active_sessions
except ImportError:
    from mission_control_handoff import list_active_sessions


def _git_short_sha(root: Path) -> str | None:
    try:
        res = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode == 0 and res.stdout.strip():
            return res.stdout.strip()
    except OSError:
        pass
    return None


def _git_commits_since(root: Path, anchored_sha: str | None) -> tuple[bool, int, list[str]]:
    if not anchored_sha:
        return False, 0, []
    current = _git_short_sha(root)
    if not current:
        return False, 0, []
    if current == anchored_sha or current.startswith(anchored_sha) or anchored_sha.startswith(current):
        return False, 0, []
    try:
        res = subprocess.run(
            ["git", "log", "--oneline", f"{anchored_sha}..HEAD"],
            cwd=root,
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            return True, 0, [f"anchored_sha {anchored_sha!r} not in current git history (HEAD={current})"]
        lines = [ln.strip() for ln in res.stdout.splitlines() if ln.strip()]
        return bool(lines), len(lines), lines[:5]
    except OSError:
        return False, 0, []


def _find_item_path(root: Path, item_id: str) -> Path | None:
    items_dir = root / "continuity" / "items"
    exact = items_dir / f"{item_id}.yaml"
    if exact.is_file():
        return exact
    target_lower = item_id.lower()
    if items_dir.is_dir():
        for cand in sorted(items_dir.glob("*.yaml")):
            if cand.stem.lower() == target_lower:
                return cand
    return None


def _load_role_kinds(root: Path) -> dict[str, str]:
    """Return {capability_id: role_kind} from capabilities/registry.yaml when present."""
    reg_path = root / "capabilities" / "registry.yaml"
    if not reg_path.is_file():
        return {}
    try:
        data = yaml.safe_load(reg_path.read_text(encoding="utf-8")) or {}
    except Exception:
        return {}
    out: dict[str, str] = {}
    for entry in data.get("capabilities") or []:
        if isinstance(entry, dict) and entry.get("id") and entry.get("role_kind"):
            out[str(entry["id"])] = str(entry["role_kind"])
    return out


def _load_holds(root: Path) -> list[str]:
    pickup = root / "continuity" / "pickup.yaml"
    if not pickup.is_file():
        return []
    try:
        data = yaml.safe_load(pickup.read_text(encoding="utf-8")) or {}
        holds = data.get("holds")
        if isinstance(holds, list):
            return [str(h) for h in holds if h]
    except Exception:
        pass
    return []


def build_item_boot_packet(root: Path, item_id: str) -> dict[str, Any]:
    """Build a structured, zero-drift continuation packet for a work item."""
    root = root.resolve()
    item_path = _find_item_path(root, item_id)
    if item_path is None:
        raise FileNotFoundError(f"Work item not found: {item_id}")

    item = yaml.safe_load(item_path.read_text(encoding="utf-8")) or {}
    canonical_id = str(item.get("item_id") or item_path.stem)

    current_sha = _git_short_sha(root)
    anchored_sha = item.get("anchored_sha")
    sha_drift, commits_ahead, recent_commits = _git_commits_since(root, anchored_sha)

    parallel_conflicts: list[dict[str, Any]] = []
    try:
        for rec in list_active_sessions(root, include_closed=False):
            if rec.get("corrupt"):
                continue
            live_status = rec.get("live_status") or rec.get("status")
            if live_status not in {"active", "idle"}:
                continue
            claimed = rec.get("active_items") or []
            if canonical_id in claimed:
                parallel_conflicts.append(
                    {
                        "session_id": rec.get("session_id"),
                        "harness": rec.get("harness"),
                        "live_status": live_status,
                        "worktree_path": rec.get("worktree_path"),
                    }
                )
    except Exception:
        pass

    unfinished_deps: list[dict[str, Any]] = []
    for dep_id in item.get("depends_on") or []:
        dep_path = _find_item_path(root, str(dep_id))
        if dep_path is None:
            unfinished_deps.append({"item_id": str(dep_id), "lane": "missing"})
            continue
        dep_data = yaml.safe_load(dep_path.read_text(encoding="utf-8")) or {}
        if dep_data.get("lane") != "done":
            unfinished_deps.append({"item_id": str(dep_id), "lane": dep_data.get("lane", "unknown")})

    holds = _load_holds(root)
    role_kinds = _load_role_kinds(root)
    accountable_role = item.get("accountable_role")
    domain_lead = item.get("domain_lead")

    return {
        "item_id": canonical_id,
        "title": item.get("title", ""),
        "track": item.get("track"),
        "lane": item.get("lane"),
        "phase": item.get("phase"),
        "gate_status": item.get("gate_status"),
        "priority": item.get("priority"),
        "appetite": item.get("appetite"),
        "impact_scope": item.get("impact_scope"),
        "milestone_id": item.get("milestone_id"),
        "accountable_role": accountable_role,
        "accountable_role_kind": role_kinds.get(str(accountable_role)) if accountable_role else None,
        "domain_lead": domain_lead,
        "domain_lead_kind": role_kinds.get(str(domain_lead)) if domain_lead else None,
        "execution_mode": item.get("execution_mode"),
        "summary": item.get("summary") or "",
        "next_action": item.get("next_action") or "",
        "settled_framing": item.get("settled_framing") or [],
        "open_questions": item.get("open_questions") or [],
        "artifacts": {
            "item_path": str(item_path.relative_to(root)).replace("\\", "/"),
            "blueprint_ref": item.get("blueprint_ref"),
            "handoff_ref": item.get("handoff_ref"),
            "receipt_ref": item.get("receipt_ref"),
        },
        "continuation": {
            "last_session_id": item.get("last_session_id"),
            "anchored_sha": anchored_sha,
            "updated_at": item.get("updated_at"),
        },
        "traffic_control": {
            "current_sha": current_sha,
            "sha_drift": sha_drift,
            "commits_since_anchor": commits_ahead,
            "recent_commits": recent_commits,
            "parallel_conflicts": parallel_conflicts,
            "unfinished_dependencies": unfinished_deps,
            "holds": holds,
        },
    }


def render_boot_markdown(packet: dict[str, Any]) -> str:
    """Render a copy-ready Markdown primer for starting a session on an item."""
    tc = packet["traffic_control"]
    cont = packet["continuation"]
    arts = packet["artifacts"]

    captain = packet.get("accountable_role") or "unset"
    captain_kind = packet.get("accountable_role_kind")
    domain_lead = packet.get("domain_lead") or "unset"
    domain_lead_kind = packet.get("domain_lead_kind")
    exec_mode = packet.get("execution_mode") or "unset"
    impact_scope = packet.get("impact_scope") or "unset"

    captain_label = f"`{captain}` (`{captain_kind}`)" if captain_kind else f"`{captain}`"
    lead_label = f"`{domain_lead}` (`{domain_lead_kind}`)" if domain_lead_kind else f"`{domain_lead}`"
    if domain_lead_kind == "advisory":
        lead_note = f" — `{domain_lead}` is ADVISORY ONLY (do not execute inline code edits under this role)."
    elif domain_lead != captain:
        lead_note = " (advisory/design roles do not authorize inline code edits)."
    else:
        lead_note = "."

    raw_summary = packet.get("summary")
    lines = [
        f"# Boot Primer — {packet['item_id']}",
        f"**Title:** {packet['title']}",
        (
            f"**Track:** `{packet.get('track') or 'unset'}` | **Lane:** `{packet.get('lane')}` | "
            f"**Phase:** `{packet.get('phase')}` | **Gate:** `{packet.get('gate_status')}`"
        ),
        (
            f"**Captain:** {captain_label} | **Domain Lead:** {lead_label} | "
            f"**Mode:** `{exec_mode}` | **Scope:** `{impact_scope}`"
        ),
        "",
        "## Turn-1 Entry Gate (READ-ONLY)",
        "- **STOP before editing files or running mutating commands.**",
        f"- Load Captain (`{captain}`) + Domain Lead (`{domain_lead}`) `SKILL.md` first{lead_note}",
        "- Emit `[Speaking: <harness> · Lead: ... | Deck: ... | Milestone: ...]` + the 5-Line Task-Arrival Card (method path, exact files to touch, and sizing check).",
        "- Wait for Principal approval (`Go` / `Adjust` / `Discuss First`) before writing code, changing state, or creating a worktree.",
    ]
    if exec_mode == "fast-track" and impact_scope == "system_wide":
        lines.append(
            "- **WARNING Sizing Tension:** `execution_mode: fast-track` with `impact_scope: system_wide` — confirm whether this stays a bounded SPIKE or upgrades to `governed` before editing."
        )
    lines.extend([
        "",
        "## Summary",
    ])
    if isinstance(raw_summary, dict) and raw_summary:
        for k, v in raw_summary.items():
            lines.append(f"- **{k}:** {str(v).strip()}")
    elif isinstance(raw_summary, str) and raw_summary.strip():
        lines.append(raw_summary.strip())
    else:
        lines.append("_No summary recorded._")

    lines.extend([
        "",
        "## Immediate Next Action",
        str(packet.get("next_action") or "_No next_action recorded._"),
    ])

    settled = packet.get("settled_framing") or []
    if settled:
        lines.extend(["", "## Locked Decisions & Framing"])
        for entry in settled:
            if isinstance(entry, dict):
                for k, v in entry.items():
                    lines.append(f"- **{k}:** {v}")
            else:
                lines.append(f"- {entry}")

    open_q = packet.get("open_questions") or []
    if open_q:
        lines.extend(["", "## Open Questions"])
        for q in open_q:
            lines.append(f"- {q}")

    lines.extend(["", "## Linked Artifacts"])
    lines.append(f"- Item: `{arts.get('item_path')}`")
    if arts.get("blueprint_ref"):
        lines.append(f"- Blueprint: `{arts['blueprint_ref']}`")
    if arts.get("handoff_ref"):
        lines.append(f"- Latest Handoff: `{arts['handoff_ref']}`")
    if arts.get("receipt_ref"):
        lines.append(f"- Receipt: `{arts['receipt_ref']}`")

    lines.extend(["", "## Traffic Control (Live)"])
    drift_str = (
        f"DRIFT (+{tc['commits_since_anchor']} commit(s) since `{cont.get('anchored_sha')}` -> HEAD `{tc.get('current_sha')}`)"
        if tc.get("sha_drift")
        else f"IN SYNC (`{tc.get('current_sha') or 'unknown'}`)"
    )
    lines.append(f"- Git State: {drift_str}")
    if tc.get("recent_commits"):
        for c in tc["recent_commits"]:
            lines.append(f"  - `{c}`")
    if tc.get("parallel_conflicts"):
        for conf in tc["parallel_conflicts"]:
            lines.append(
                f"- WARNING Parallel Session: `{conf['session_id']}` ({conf['harness']}, {conf['live_status']})"
            )
    else:
        lines.append("- Parallel Sessions: None claiming this item")
    if tc.get("unfinished_dependencies"):
        deps = ", ".join(f"{d['item_id']} ({d['lane']})" for d in tc["unfinished_dependencies"])
        lines.append(f"- Unfinished Dependencies: {deps}")
    if tc.get("holds"):
        for h in tc["holds"]:
            lines.append(f"- Hold: {h}")

    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MOVE 2.1 Item-Attached Continuation Booter")
    parser.add_argument("--root", default=".", help="Workspace root")
    parser.add_argument("--item", required=True, help="Work item ID (e.g. OI-artifact-slicer-ccr)")
    parser.add_argument("--format", default="md", choices=["md", "json"])
    args = parser.parse_args(argv)
    try:
        packet = build_item_boot_packet(Path(args.root), args.item)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    if args.format == "json":
        print(json.dumps(packet, indent=2, ensure_ascii=False))
    else:
        print(render_boot_markdown(packet))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
