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

if __package__:
    from .mc_storage import atomic_write_exclusive, replace_bytes, workspace_lock
else:
    from mc_storage import atomic_write_exclusive, replace_bytes, workspace_lock

HANDOFF_NUM_RE = re.compile(r"^HANDOFF_S-(\d+)(?:_|\.)")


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


def _max_existing_handoff_num(root: Path, index: dict[str, Any]) -> int:
    highest = 0
    outputs_dir = root / "workbench" / "outputs"
    if outputs_dir.is_dir():
        for path in outputs_dir.glob("HANDOFF_S-*.md"):
            match = HANDOFF_NUM_RE.match(path.name)
            if match:
                highest = max(highest, int(match.group(1)))
    for ref in index.get("sources", {}).values():
        if isinstance(ref, str):
            match = HANDOFF_NUM_RE.match(Path(ref).name)
            if match:
                highest = max(highest, int(match.group(1)))
    return highest


def _next_session_number(index: dict[str, Any], root: Path | None = None) -> tuple[int, str]:
    raw = index.get("session_count", 0)
    if isinstance(raw, bool) or not isinstance(raw, int) or raw < 0:
        raise ValueError(f"Invalid session_count in pickup.yaml: {raw!r}")
    floor = raw
    if root is not None:
        floor = max(floor, _max_existing_handoff_num(root, index))
    nxt = floor + 1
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
    stream: str = "default",
    branch: str | None = None,
    worktree_path: str | None = None,
) -> str:
    ev_lines = "\n".join(f"  - {line}" for line in evidence) if evidence else "  - None cited."
    prev_line = f'previous_handoff: "{previous_handoff}"\n' if previous_handoff else ""
    stream_line = f'stream: "{stream}"\n' if stream and stream != "default" else ""
    branch_line = f'branch: "{branch}"\n' if branch else ""
    worktree_line = f'worktree_path: "{worktree_path}"\n' if worktree_path else ""
    return (
        f"---\n"
        f'session_id: "{session_id}"\n'
        f"session_count: {session_count}\n"
        f"{stream_line}"
        f'topic: "{topic}"\n'
        f'harness: "{harness}"\n'
        f'anchored_sha: "{anchored_sha}"\n'
        f"{branch_line}"
        f"{worktree_line}"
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
    stream: str = "default",
    stream_status: str = "paused",
    branch: str | None = None,
    worktree_path: str | None = None,
    compile_snapshot: bool = True,
    dry_run: bool = False,
) -> dict[str, Any]:
    root = root.resolve()
    pickup_path = root / "continuity" / "pickup.yaml"
    stream_id = (stream or "default").strip() or "default"

    def _build_and_optionally_write(state: Path | None) -> dict[str, Any]:
        index = _load_pickup(pickup_path)
        next_count, session_id = _next_session_number(index, root=root)
        slug = _slugify(topic)
        rel_handoff = f"workbench/outputs/HANDOFF_{session_id}_{slug}.md"
        handoff_path = root / rel_handoff

        existing_streams = index.get("streams")
        streams: dict[str, Any] = dict(existing_streams) if isinstance(existing_streams, dict) else {}

        prev_current = None
        if stream_id != "default" and isinstance(streams.get(stream_id), dict):
            prev_current = streams[stream_id].get("current")
        if not prev_current:
            prev_current = index.get("current")
        prev_handoff = None
        if isinstance(prev_current, str) and prev_current in index["sources"]:
            prev_handoff = index["sources"][prev_current]

        anchored_sha = _git_short_sha(root)
        created_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        stream_prev_supersedes = (
            streams.get(stream_id, {}).get("supersedes")
            if isinstance(streams.get(stream_id), dict)
            else None
        )
        eff_supersedes = supersedes or str(stream_prev_supersedes or index.get("supersedes") or "None")
        eff_scope = scope or topic
        eff_evidence = evidence or []
        eff_due = list(decisions_due) if decisions_due is not None else []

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
            stream=stream_id,
            branch=branch,
            worktree_path=worktree_path,
        )

        topic_key = f"session-{session_id.lower()}"
        new_index = dict(index)
        new_sources = dict(index.get("sources", {}))
        new_sources[topic_key] = rel_handoff
        new_index["session_count"] = next_count
        new_index["latest_session"] = session_id
        new_index["last_harness"] = harness
        new_index["sources"] = new_sources

        # Always preserve top-level fields for non-default streams so parallel
        # sessions never clobber the main conversation's return point.
        if stream_id == "default":
            new_index["current"] = topic_key
            new_index["scope"] = eff_scope
            new_index["decisions_due"] = eff_due
            new_index["return_point"] = return_point
            new_index["supersedes"] = eff_supersedes

        if stream_id != "default" or streams:
            stream_entry: dict[str, Any] = {
                "current": topic_key,
                "topic": topic,
                "scope": eff_scope,
                "decisions_due": eff_due,
                "return_point": return_point,
                "supersedes": eff_supersedes,
                "latest_session": session_id,
                "last_harness": harness,
                "status": stream_status,
                "updated_at": created_at,
            }
            if branch:
                stream_entry["branch"] = branch
            if worktree_path:
                stream_entry["worktree_path"] = worktree_path
            streams[stream_id] = stream_entry
            new_index["streams"] = streams

        if not dry_run:
            assert state is not None
            atomic_write_exclusive(handoff_path, md_text.encode("utf-8"))
            header = "# Local reading index only. These keys do not register topics or grant authority.\n"
            yaml_body = yaml.safe_dump(new_index, sort_keys=False, allow_unicode=True)
            replace_bytes(state, pickup_path, (header + yaml_body).encode("utf-8"))

        return {
            "session_count": next_count,
            "session_id": session_id,
            "topic_key": topic_key,
            "stream": stream_id,
            "stream_status": stream_status,
            "handoff_rel": rel_handoff,
            "handoff_path": str(handoff_path),
            "anchored_sha": anchored_sha,
            "created_at": created_at,
            "dry_run": dry_run,
        }

    if dry_run:
        return _build_and_optionally_write(None)

    with workspace_lock(root, writer=True) as state:
        result = _build_and_optionally_write(state)

    # Compile after releasing workspace_lock so compile_mission_control can
    # acquire the lock cleanly without self-deadlock on Windows msvcrt.
    if compile_snapshot:
        compiler = root / "scripts" / "compile_mission_control.py"
        if compiler.is_file():
            subprocess.check_call([sys.executable, "-B", str(compiler), "--root", str(root)])

    return result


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
    parser.add_argument("--stream", default="default", help="Logical stream ID (non-default streams never clobber top-level pickup keys)")
    parser.add_argument(
        "--stream-status",
        default="paused",
        choices=["active", "paused", "ready-to-merge", "merged", "closed"],
        help="Status recorded on the stream entry (default: paused)",
    )
    parser.add_argument("--branch", default=None, help="Optional git branch name for parallel stream tracking")
    parser.add_argument("--worktree", default=None, help="Optional git worktree path for parallel stream tracking")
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
        stream=args.stream,
        stream_status=args.stream_status,
        branch=args.branch,
        worktree_path=args.worktree,
        compile_snapshot=not args.no_compile,
        dry_run=args.dry_run,
    )
    prefix = "DRY-RUN " if result["dry_run"] else ""
    stream_suffix = f" [stream={result['stream']}]" if result["stream"] != "default" else ""
    print(f"{prefix}HANDOFF {result['session_id']} -> {result['handoff_rel']} (sha={result['anchored_sha']}){stream_suffix}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
