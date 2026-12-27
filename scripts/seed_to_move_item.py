#!/usr/bin/env python3
"""Deterministic S.E.E.D. Promotion Brief -> MOVE 2.1 Work-Item YAML Adapter.

Python 3.11+ stdlib only (zero third-party deps, zero LLM calls).
Converts a promoted S.E.E.D. brief (`PROMOTION_BRIEF_SEED-*.md`) into a
`work-item.schema.json`-compatible draft YAML for MOVE Mission Control or Operations.
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from pathlib import Path
from typing import Any

PRIORITY_MAP = {
    "high": "P1-high",
    "medium": "P2-medium",
    "low": "P3-low",
}

VALID_APPETITES = {"xs", "s", "m", "l", "xl"}


def _extract_backtick_field(text: str, label: str) -> str:
    m = re.search(rf"\*\*{re.escape(label)}:\*\*\s*`([^`]*)`", text)
    return m.group(1).strip() if m else ""


def _extract_yaml_scalar(text: str, key: str) -> str:
    m = re.search(rf'^\s*{re.escape(key)}:\s*"?([^"\r\n#]+)"?', text, flags=re.MULTILINE)
    return m.group(1).strip() if m else ""


def parse_promotion_brief(brief_path: Path) -> dict[str, Any]:
    text = brief_path.read_text(encoding="utf-8")
    m_title = re.search(r"^#\s+Promotion Brief\s+—\s+(SEED-\d+):\s+(.+?)\s*$", text, flags=re.MULTILINE)
    if not m_title:
        raise ValueError(f"Could not parse '# Promotion Brief — SEED-NNN: <title>' in {brief_path}")
    seed_id = m_title.group(1).strip()
    title = m_title.group(2).strip()

    privacy_tier = _extract_yaml_scalar(text, "privacy_tier") or "tier-1-personal-private"
    work_mode = (_extract_backtick_field(text, "Work Mode") or "project").lower()
    horizon = _extract_backtick_field(text, "Horizon")
    roadmap_ref = _extract_backtick_field(text, "Roadmap Ref")
    appetite = (_extract_backtick_field(text, "Appetite") or "").lower()
    priority_raw = (_extract_backtick_field(text, "Priority") or "medium").lower()
    kind = _extract_backtick_field(text, "Kind")
    target_holon = _extract_backtick_field(text, "Target Holon")

    return {
        "seed_id": seed_id,
        "title": title,
        "privacy_tier": privacy_tier,
        "work_mode": work_mode if work_mode in {"project", "continuous"} else "project",
        "horizon": "" if horizon in {"", "-"} else horizon,
        "roadmap_ref": "" if roadmap_ref in {"", "-"} else roadmap_ref,
        "appetite": appetite if appetite in VALID_APPETITES else None,
        "priority": PRIORITY_MAP.get(priority_raw, "P2-medium"),
        "kind": kind,
        "target_holon": target_holon,
    }


def _yaml_quote(value: str) -> str:
    escaped = value.replace("'", "''")
    return f"'{escaped}'"


def render_work_item_yaml(
    parsed: dict[str, Any],
    item_id: str,
    workspace_id: str,
    workspace_privacy: str,
    plane: str,
    domain_lead: str,
) -> str:
    now_iso = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    track = "ops" if parsed["work_mode"] == "continuous" else "sprint"
    roadmap_ref = parsed["roadmap_ref"]
    milestone_id = roadmap_ref if re.match(r"^M\d+", roadmap_ref) else None
    glidepath_ref = roadmap_ref if (roadmap_ref and not milestone_id) else None

    lines = [
        f"item_id: {item_id}",
        "layer: layer-1",
        f"workspace_id: {workspace_id}",
        f"plane: {plane}",
        f"privacy_tier: {workspace_privacy}",
        f"priority: {parsed['priority']}",
    ]
    if parsed["appetite"]:
        lines.append(f"appetite: {parsed['appetite']}")
    lines.extend(
        [
            f"title: {_yaml_quote(parsed['title'])}",
            "lane: backlog",
            "phase: ORGANIZE",
            "gate_status: GATE_1_APPROVED",
            "wip_weight: 0",
            "accountable_role: davinci",
            f"domain_lead: {domain_lead}",
            f"track: {track}",
        ]
    )
    if milestone_id:
        lines.append(f"milestone_id: {milestone_id}")
    if glidepath_ref:
        lines.append(f"glidepath_ref: {_yaml_quote(glidepath_ref)}")
    lines.extend(
        [
            "execution_mode: governed",
            "needs_ivan: false",
            "builder_session_id: null",
            "reviewer_session_id: null",
            "blueprint_ref: null",
            "receipt_ref: null",
            "depends_on: []",
            "settled_framing:",
            f"- {_yaml_quote('Promoted from S.E.E.D. ' + parsed['seed_id'] + ' (work_mode=' + parsed['work_mode'] + ', horizon=' + (parsed['horizon'] or 'unset') + ').')}",
            "provenance:",
            f"  source: {_yaml_quote('seed:' + parsed['seed_id'])}",
            f"updated_at: {_yaml_quote(now_iso)}",
            "version: 1",
            "",
        ]
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="seed_to_move_item",
        description="Convert a promoted S.E.E.D. brief into a MOVE 2.1 work-item YAML.",
    )
    p.add_argument("--brief", required=True, help="Path to PROMOTION_BRIEF_SEED-*.md")
    p.add_argument("--item-id", required=True, help="Target MOVE item ID (e.g., OI-my-feature)")
    p.add_argument("--workspace-id", default="move-common", help="Target workspace ID")
    p.add_argument(
        "--workspace-privacy",
        default="tier-0-public",
        choices=["tier-0-public", "tier-1-personal-private", "tier-1-org-private"],
        help="Target workspace privacy tier (fail-closed if brief is tier-1-* and workspace is tier-0-public)",
    )
    p.add_argument("--plane", default="engine", choices=["engine", "personal", "organization"])
    p.add_argument("--domain-lead", default="cap-ai-systems-engineer")
    p.add_argument("--out", default="", help="Output YAML path (defaults to stdout when omitted or --dry-run)")
    p.add_argument("--dry-run", action="store_true", help="Print rendered YAML without writing to disk")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    brief_path = Path(args.brief).resolve()
    if not brief_path.exists():
        print(f"ERROR: Promotion brief not found: {brief_path}", file=sys.stderr)
        return 1
    try:
        parsed = parse_promotion_brief(brief_path)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    if parsed["privacy_tier"].startswith("tier-1-") and args.workspace_privacy == "tier-0-public":
        print(
            f"ERROR: PRIVACY BOUNDARY BLOCKED — brief {parsed['seed_id']} is '{parsed['privacy_tier']}' "
            "and cannot be promoted into a 'tier-0-public' workspace without explicit sanitization.",
            file=sys.stderr,
        )
        return 1

    rendered = render_work_item_yaml(
        parsed=parsed,
        item_id=args.item_id,
        workspace_id=args.workspace_id,
        workspace_privacy=args.workspace_privacy,
        plane=args.plane,
        domain_lead=args.domain_lead,
    )
    if args.dry_run or not args.out:
        print(rendered, end="")
        return 0

    out_path = Path(args.out).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(rendered, encoding="utf-8")
    print(f"Wrote MOVE work item draft: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
