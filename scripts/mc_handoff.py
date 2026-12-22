#!/usr/bin/env python3
"""Deterministic R0 auto-numbered session handoff generator for MOVE.

Creates workbench/outputs/HANDOFF_S-XXX_<slug>.md using the everyday continuity
protocol, increments session_count in continuity/pickup.yaml while preserving
existing source links, and optionally recompiles the Mission Control snapshot.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
from pathlib import Path
import re
import subprocess
import sys
from typing import Any

import yaml


def _slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", value.strip().lower()).strip("_")
    return slug[:48] or "session"


def _git_short_sha(root: Path) -> str:
    try:
        out = subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        return out or "unknown"
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def _load_pickup(pickup_path: Path) -> dict[str, Any]:
    if not pickup_path.is_file():
        return {
            "session_count": 0,
            "current": "",
            "scope": "",
            "decisions_due": [],
            "return_point": "",
            "supersedes": "None",
            "holds": [],
            "sources": {},
        }
    data = yaml.safe_load(pickup_path.read_text(encoding="utf-8")) or {}
    if not isinstance(data, dict):
        raise ValueError(f"Invalid pickup YAML in {pickup_path}")
    if not isinstance(data.get("sources"), dict):
        data["sources"] = {}
    return data


def _next_session_number(index: dict[str, Any]) -> tuple[int, str]:
    raw = index.get("session_count", 0)
    if isinstance(raw, bool) or not isinstance(raw, int) or raw < 0:
        raise ValueError(f"Invalid session_count in pickup.yaml: {raw!r}")
    nxt = raw + 1
    return nxt, f"S-{nxt:03d}"


def _render_handoff_md(
    *,
    session_id: str,
    session_count: int,
    topic: str,
    harness: str,
    anchored_sha: str,
    created_at: str,
    workspace_label: str,
    privacy_tier: str,
    goal: str,
    decision: str,
    supersedes: str,
    checkpoint: str,
    return_point: str,
    owner: str,
    next_action: str,
    evidence: list[str],
    previous_handoff: str | None,
) -> str:
    ev_lines = "\n".join(f"  - {line}" for line in evidence) if evidence else "  - None cited."
    prev_line = f'previous_handoff: "{previous_handoff}"\n' if previous_handoff else ""
    return (
        f"---\n"
        f'session_id: "{session_id}"\n'
        f"session_count: {session_count}\n"
        f'topic: "{topic}"\n'
        f'harness: "{harness}"\n'
        f'anchored_sha: "{anchored_sha}"\n'
        f'created_at: "{created_at}"\n'
        f'privacy_tier: "{privacy_tier}"\n'
        f"{prev_line}"
        f"---\n\n"
        f"# {session_id} · {topic} · {created_at[:10]} · {workspace_label} ({privacy_tier}) · `{anchored_sha}`\n\n"
        f"- **Goal** — {goal}\n"
        f"- **Decision** — {decision}\n"
        f"- **Superseded instruction** — {supersedes}\n"
        f"- **Checkpoint** — {checkpoint}\n"
        f"- **Return point** — {return_point}\n"
        f"- **Owner** — {owner}\n"
        f"- **Next action** — {next_action}\n"
        f"- **Evidence**\n{ev_lines}\n"
    )


def create_handoff(
    *,
    root: Path,
    topic: str,
    harness: str,
    goal: str,
    decision: str,
    checkpoint: str,
    return_point: str,
    next_action: str,
    scope: str | None = None,
    supersedes: str | None = None,
    owner: str = "Ivan / next session",
    decisions_due: list[str] | None = None,
    evidence: list[str] | None = None,
    privacy_tier: str = "tier-0-public",
    compile_snapshot: bool = True,
    dry_run: bool = False,
) -> dict[str, Any]:
    root = root.resolve()
    pickup_path = root / "continuity" / "pickup.yaml"
    index = _load_pickup(pickup_path)

    next_count, session_id = _next_session_number(index)
    slug = _slugify(topic)
    rel_handoff = f"workbench/outputs/HANDOFF_{session_id}_{slug}.md"
    handoff_path = root / rel_handoff

    prev_current = index.get("current")
    prev_handoff = None
    if isinstance(prev_current, str) and prev_current in index["sources"]:
        prev_handoff = index["sources"][prev_current]

    anchored_sha = _git_short_sha(root)
    created_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    eff_supersedes = supersedes or str(index.get("supersedes") or "None")
    eff_scope = scope or topic
    eff_evidence = evidence or []

    md_text = _render_handoff_md(
        session_id=session_id,
        session_count=next_count,
        topic=topic,
        harness=harness,
        anchored_sha=anchored_sha,
        created_at=created_at,
        workspace_label=root.name,
        privacy_tier=privacy_tier,
        goal=goal,
        decision=decision,
        supersedes=eff_supersedes,
        checkpoint=checkpoint,
        return_point=return_point,
        owner=owner,
        next_action=next_action,
        evidence=eff_evidence,
        previous_handoff=prev_handoff,
    )

    topic_key = f"session-{session_id.lower()}"
    new_index = dict(index)
    new_sources = dict(index.get("sources", {}))
    new_sources[topic_key] = rel_handoff
    new_index["session_count"] = next_count
    new_index["latest_session"] = session_id
    new_index["last_harness"] = harness
    new_index["current"] = topic_key
    new_index["scope"] = eff_scope
    new_index["decisions_due"] = list(decisions_due) if decisions_due is not None else []
    new_index["return_point"] = return_point
    new_index["supersedes"] = eff_supersedes
    new_index["sources"] = new_sources

    if not dry_run:
        handoff_path.parent.mkdir(parents=True, exist_ok=True)
        handoff_path.write_text(md_text, encoding="utf-8")
        pickup_path.parent.mkdir(parents=True, exist_ok=True)
        header = "# Local reading index only. These keys do not register topics or grant authority.\n"
        yaml_body = yaml.safe_dump(new_index, sort_keys=False, allow_unicode=True)
        pickup_path.write_text(header + yaml_body, encoding="utf-8")
        if compile_snapshot:
            compiler = root / "scripts" / "compile_mission_control.py"
            if compiler.is_file():
                subprocess.check_call([sys.executable, "-B", str(compiler), "--root", str(root)])

    return {
        "session_count": next_count,
        "session_id": session_id,
        "topic_key": topic_key,
        "handoff_rel": rel_handoff,
        "handoff_path": str(handoff_path),
        "anchored_sha": anchored_sha,
        "created_at": created_at,
        "dry_run": dry_run,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Create an auto-numbered MOVE session handoff and update continuity/pickup.yaml")
    parser.add_argument("--root", default=".", help="Workspace root")
    parser.add_argument("--topic", required=True, help="Short session topic/title")
    parser.add_argument("--harness", required=True, help="Closing harness label (e.g. antigravity, codex, hermes)")
    parser.add_argument("--goal", required=True, help="What the next session should accomplish")
    parser.add_argument("--decision", required=True, help="Approved decisions and timestamps (label proposals separately)")
    parser.add_argument("--checkpoint", required=True, help="What happened and what remains open or blocked")
    parser.add_argument("--return-point", required=True, help="Exact return point for the next session")
    parser.add_argument("--next-action", required=True, help="Single permitted next step and stopping point")
    parser.add_argument("--scope", default=None, help="Optional pickup.yaml scope override")
    parser.add_argument("--supersedes", default=None, help="Optional superseded instruction note")
    parser.add_argument("--owner", default="Ivan / next session", help="Who owes the next result")
    parser.add_argument("--decision-due", action="append", dest="decisions_due", default=None, help="Decision question due (repeatable)")
    parser.add_argument("--evidence", action="append", default=None, help="Evidence link or commit ref (repeatable)")
    parser.add_argument("--privacy-tier", default="tier-0-public", help="Workspace privacy tier")
    parser.add_argument("--no-compile", action="store_true", help="Skip recompiling continuity/views snapshot")
    parser.add_argument("--dry-run", action="store_true", help="Preview without writing files")
    args = parser.parse_args(argv)

    result = create_handoff(
        root=Path(args.root),
        topic=args.topic,
        harness=args.harness,
        goal=args.goal,
        decision=args.decision,
        checkpoint=args.checkpoint,
        return_point=args.return_point,
        next_action=args.next_action,
        scope=args.scope,
        supersedes=args.supersedes,
        owner=args.owner,
        decisions_due=args.decisions_due,
        evidence=args.evidence,
        privacy_tier=args.privacy_tier,
        compile_snapshot=not args.no_compile,
        dry_run=args.dry_run,
    )
    prefix = "DRY-RUN " if result["dry_run"] else ""
    print(f"{prefix}HANDOFF {result['session_id']} -> {result['handoff_rel']} (sha={result['anchored_sha']})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
