#!/usr/bin/env python3
"""Deterministic 2-Stage Work-Item Intake CLI for MOVE 2.1.

Enforces:
- Stage 1 (Commitment Gate): Pre-workbench ideas must go to S.E.E.D. (`seed.py new`).
- Stage 2 (Track Gate): Committed work must choose `sprint` | `runtime` | `ops`,
  rejecting `ops` items carrying `milestone_id` or `sprint_id`.
- Continuation Gate: Requires non-placeholder `summary` (>=15 chars) and `next_action` (>=10 chars).
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any

import yaml

PLACEHOLDER_VALUES = {"", "tbd", "todo", "n/a", "none", "-", "placeholder"}
VALID_TRACKS = ("sprint", "runtime", "ops")
VALID_EXECUTION_MODES = ("fast-track", "governed", "collaboration", "hotfix")
VALID_PRIORITIES = ("P0-critical", "P1-high", "P2-medium", "P3-low")
VALID_APPETITES = ("xs", "s", "m", "l", "xl")
VALID_IMPACT_SCOPES = ("local", "cluster", "system_wide")
VALID_CONSEQUENCES = ("low", "moderate", "high", "irreversible")
VALID_HARNESSES = ("antigravity", "hermes", "human-ivan", "cli", "ci", "other")


def _utc_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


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


def _validate_text(value: str, field: str, min_len: int) -> str:
    cleaned = (value or "").strip()
    if len(cleaned) < min_len or cleaned.lower() in PLACEHOLDER_VALUES:
        raise ValueError(
            f"'{field}' must be a concrete non-placeholder string (>= {min_len} chars), got {value!r}"
        )
    return cleaned


def _load_active_registry_roles(root: Path) -> dict[str, str | None] | None:
    """Return {capability_id: role_kind} for active entries, or None if no registry."""
    reg_path = root / "capabilities" / "registry.yaml"
    if not reg_path.is_file():
        return None
    try:
        data = yaml.safe_load(reg_path.read_text(encoding="utf-8")) or {}
    except Exception as exc:
        raise ValueError(f"Failed to parse capabilities/registry.yaml: {exc}") from exc
    roles: dict[str, str | None] = {}
    for entry in data.get("capabilities") or []:
        if isinstance(entry, dict) and entry.get("status") == "active" and entry.get("id"):
            roles[str(entry["id"])] = entry.get("role_kind")
    return roles


def intake_item(
    *,
    root: Path,
    item_id: str,
    title: str,
    track: str,
    summary: str,
    next_action: str,
    domain_lead: str | None = None,
    execution_mode: str = "governed",
    priority: str = "P2-medium",
    appetite: str = "m",
    impact_scope: str = "local",
    consequence_of_waiting: str = "moderate",
    milestone_id: str | None = None,
    sprint_id: str | None = None,
    workspace_id: str = "move-common",
    plane: str = "engine",
    privacy_tier: str = "tier-0-public",
    session_id: str = "S-000",
    harness: str = "cli",
    pre_workbench: bool = False,
    allow_system_wide_fast_track: bool = False,
    dry_run: bool = False,
    skip_compile: bool = False,
) -> dict[str, Any]:
    """Validate and create a schema-compliant MOVE work item."""
    if pre_workbench:
        safe_title = title.replace('"', '\\"')
        raise ValueError(
            "Stage 1 Commitment Gate: pre-workbench ideas belong in S.E.E.D., not continuity/items/. "
            f'Run: py -3 -B C:/src/seed-pipeline/scripts/seed.py --vault $env:SEED_VAULT new "{safe_title}" --note "<summary>"'
        )

    if not item_id.startswith("OI-"):
        raise ValueError(f"item_id must start with 'OI-', got {item_id!r}")
    if track not in VALID_TRACKS:
        raise ValueError(f"track must be one of {VALID_TRACKS}, got {track!r}")
    if execution_mode not in VALID_EXECUTION_MODES:
        raise ValueError(f"execution_mode must be one of {VALID_EXECUTION_MODES}, got {execution_mode!r}")
    if priority not in VALID_PRIORITIES:
        raise ValueError(f"priority must be one of {VALID_PRIORITIES}, got {priority!r}")
    if appetite not in VALID_APPETITES:
        raise ValueError(f"appetite must be one of {VALID_APPETITES}, got {appetite!r}")
    if impact_scope not in VALID_IMPACT_SCOPES:
        raise ValueError(f"impact_scope must be one of {VALID_IMPACT_SCOPES}, got {impact_scope!r}")
    if consequence_of_waiting not in VALID_CONSEQUENCES:
        raise ValueError(
            f"consequence_of_waiting must be one of {VALID_CONSEQUENCES}, got {consequence_of_waiting!r}"
        )

    if track == "ops":
        if milestone_id:
            raise ValueError("Stage 2 Track Gate: track='ops' cannot carry a milestone_id (Operations is sprint/milestone-free)")
        if sprint_id:
            raise ValueError("Stage 2 Track Gate: track='ops' cannot carry a sprint_id")

    clean_title = _validate_text(title, "title", 5)
    clean_summary = _validate_text(summary, "summary", 15)
    if execution_mode == "fast-track" and impact_scope == "system_wide" and not allow_system_wide_fast_track:
        raise ValueError(
            "Sizing Gate: execution_mode='fast-track' cannot be combined with impact_scope='system_wide' "
            "without allow_system_wide_fast_track=True (--allow-system-wide-fast-track). "
            "Use 'governed' or pass an explicit override for a bounded SPIKE."
        )

    clean_next = _validate_text(next_action, "next_action", 10)
    resolved_lead = (
        domain_lead.strip()
        if domain_lead is not None
        else ("cap-business-org-architect" if track == "ops" else "cap-ai-systems-engineer")
    )
    if not resolved_lead:
        raise ValueError("domain_lead must be non-empty")

    registry_roles = _load_active_registry_roles(root)
    if registry_roles is not None and resolved_lead not in registry_roles:
        raise ValueError(
            f"Role Routing Gate: domain_lead {resolved_lead!r} is not an active capability ID in capabilities/registry.yaml"
        )

    item_path = root / "continuity" / "items" / f"{item_id}.yaml"
    if item_path.exists():
        raise FileExistsError(f"Work item already exists: {item_path}")

    now = _utc_iso()
    sha = _git_short_sha(root)
    item_data: dict[str, Any] = {
        "item_id": item_id,
        "layer": "layer-1",
        "workspace_id": workspace_id,
        "plane": plane,
        "privacy_tier": privacy_tier,
        "title": clean_title,
        "summary": clean_summary,
        "next_action": clean_next,
        "lane": "backlog",
        "phase": "CONCEIVE",
        "gate_status": "PENDING",
        "wip_weight": 0,
        "priority": priority,
        "appetite": appetite,
        "consequence_of_waiting": consequence_of_waiting,
        "impact_scope": impact_scope,
        "track": track,
        "milestone_id": milestone_id,
        "sprint_id": sprint_id,
        "execution_mode": execution_mode,
        "accountable_role": "cap-davinci",
        "domain_lead": resolved_lead,
        "needs_ivan": False,
        "builder_session_id": None,
        "reviewer_session_id": None,
        "blueprint_ref": None,
        "receipt_ref": None,
        "last_session_id": session_id if session_id.startswith("S-") else None,
        "anchored_sha": sha,
        "handoff_ref": None,
        "depends_on": [],
        "settled_framing": [],
        "open_questions": [],
        "created_at": now,
        "updated_at": now,
        "version": 1,
        "provenance": {
            "source": "mc_intake",
            "session_id": session_id,
        },
    }

    event = {
        "event_id": f"evt-{uuid.uuid4().hex[:12]}",
        "timestamp": now,
        "item_id": item_id,
        "workspace_id": workspace_id,
        "event_type": "created",
        "expected_prior_state": None,
        "new_state": {
            "lane": "backlog",
            "phase": "CONCEIVE",
            "gate_status": "PENDING",
            "track": track,
            "version": 1,
        },
        "actor_role": "cap-davinci",
        "harness": harness if harness in VALID_HARNESSES else "cli",
        "session_id": session_id,
        "anchored_sha": sha,
        "idempotency_key": f"intake-{item_id}-{uuid.uuid4().hex[:8]}",
        "gate_authority": None,
    }

    if not dry_run:
        item_path.parent.mkdir(parents=True, exist_ok=True)
        item_path.write_text(
            yaml.safe_dump(item_data, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )
        events_path = root / "continuity" / "events.jsonl"
        events_path.parent.mkdir(parents=True, exist_ok=True)
        with events_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(event, ensure_ascii=False) + "\n")
        if not skip_compile:
            compile_script = root / "scripts" / "compile_mission_control.py"
            if compile_script.is_file():
                subprocess.run(
                    [sys.executable, "-B", str(compile_script), "--root", str(root), "--format", "all"],
                    check=True,
                )

    return {"item_path": str(item_path), "item": item_data, "event": event, "dry_run": dry_run}


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="MOVE 2.1 Deterministic 2-Stage Work-Item Intake CLI")
    parser.add_argument("--root", default=".", help="Workspace root")
    parser.add_argument("--item-id", required=True, help="Canonical item ID (must start with OI-)")
    parser.add_argument("--title", required=True, help="Concise item title")
    parser.add_argument("--track", default="sprint", choices=VALID_TRACKS, help="Dual-deck track")
    parser.add_argument("--summary", default="", help="Plain-language summary (>=15 chars)")
    parser.add_argument("--next-action", default="", help="Immediate concrete next step (>=10 chars)")
    parser.add_argument(
        "--domain-lead",
        default=None,
        help="Active capability ID from capabilities/registry.yaml (default: cap-business-org-architect for ops, cap-ai-systems-engineer otherwise)",
    )
    parser.add_argument("--execution-mode", default="governed", choices=VALID_EXECUTION_MODES)
    parser.add_argument("--priority", default="P2-medium", choices=VALID_PRIORITIES)
    parser.add_argument("--appetite", default="m", choices=VALID_APPETITES)
    parser.add_argument("--impact-scope", default="local", choices=VALID_IMPACT_SCOPES)
    parser.add_argument("--consequence-of-waiting", default="moderate", choices=VALID_CONSEQUENCES)
    parser.add_argument("--milestone-id", default=None, help="Optional milestone anchor (sprint/runtime only)")
    parser.add_argument("--sprint-id", default=None, help="Optional sprint anchor (sprint/runtime only)")
    parser.add_argument("--workspace-id", default="move-common")
    parser.add_argument("--plane", default="engine")
    parser.add_argument("--privacy-tier", default="tier-0-public")
    parser.add_argument("--session-id", default="S-000")
    parser.add_argument("--harness", default="cli")
    parser.add_argument(
        "--pre-workbench",
        action="store_true",
        help="Flag indicating un-committed / exploratory idea (rejected and routed to S.E.E.D.)",
    )
    parser.add_argument(
        "--allow-system-wide-fast-track",
        action="store_true",
        help="Explicitly allow execution_mode='fast-track' with impact_scope='system_wide' (e.g. bounded SPIKE)",
    )
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-compile", action="store_true")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        res = intake_item(
            root=Path(args.root).resolve(),
            item_id=args.item_id,
            title=args.title,
            track=args.track,
            summary=args.summary,
            next_action=args.next_action,
            domain_lead=args.domain_lead,
            execution_mode=args.execution_mode,
            priority=args.priority,
            appetite=args.appetite,
            impact_scope=args.impact_scope,
            consequence_of_waiting=args.consequence_of_waiting,
            milestone_id=args.milestone_id,
            sprint_id=args.sprint_id,
            workspace_id=args.workspace_id,
            plane=args.plane,
            privacy_tier=args.privacy_tier,
            session_id=args.session_id,
            harness=args.harness,
            pre_workbench=args.pre_workbench,
            allow_system_wide_fast_track=args.allow_system_wide_fast_track,
            dry_run=args.dry_run,
            skip_compile=args.skip_compile,
        )
    except (ValueError, FileExistsError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps({"status": "ok", "item_path": res["item_path"], "dry_run": res["dry_run"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
