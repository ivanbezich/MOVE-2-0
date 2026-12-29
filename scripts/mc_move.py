#!/usr/bin/env python3
"""MOVE item transition helper — simplified one-command move/close for work items.

Wraps scripts/mission_control_transition.py with auto version detection and
idempotency key generation. Zero hardcoded model/provider; pure deterministic Python.

Usage:
  py -3 -B scripts/mc_move.py <item-id> <to-lane> [--phase <phase>] [--gate <status>]
     [--harness <antigravity|hermes|human-ivan|cli|ci|other>] [--actor <role>] [--session <sid>]
     [--receipt <path>] [--reviewer <sid>] [--needs-ivan <true|false>]
     [--allow-dep-override <reason>]

Examples:
  py -3 -B scripts/mc_move.py OI-gdrive-concept-intake-audit in-progress
  py -3 -B scripts/mc_move.py OI-future-repos ready --phase ORGANIZE
  py -3 -B scripts/mc_move.py OI-seven-layer-ai-os-concern done --gate CLOSED --reviewer hermes-S-055
"""
from __future__ import annotations

import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml


def utc_iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def load_item(root: Path, item_id: str) -> dict[str, Any] | None:
    path = root / "continuity" / "items" / f"{item_id}.yaml"
    if not path.is_file():
        return None
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def run_transition(root: Path, args: list[str]) -> int:
    script = root / "scripts" / "mission_control_transition.py"
    cmd = [sys.executable, "-B", str(script), "transition"] + args
    result = subprocess.run(cmd, cwd=str(root), capture_output=True, text=True)
    if result.stdout:
        print(result.stdout, end="")
    if result.stderr:
        print(result.stderr, end="", file=sys.stderr)
    return result.returncode


def main() -> int:
    if len(sys.argv) < 3:
        print(__doc__)
        return 2

    item_id = sys.argv[1]
    to_lane = sys.argv[2]
    valid_lanes = {"backlog", "ready", "in-progress", "review", "done", "blocked"}
    if to_lane not in valid_lanes:
        print(f"ERROR: to-lane must be one of {sorted(valid_lanes)}", file=sys.stderr)
        return 2

    root = Path.cwd()
    if not (root / "continuity" / "items").is_dir():
        print("ERROR: not in a MOVE workspace root (missing continuity/items/)", file=sys.stderr)
        return 1

    item = load_item(root, item_id)
    if item is None:
        print(f"ERROR: item not found: {item_id}", file=sys.stderr)
        return 1

    current_lane = item.get("lane", "unknown")
    current_version = int(item.get("version", 1))
    current_gate = item.get("gate_status", "unknown")

    # Parse optional flags from argv
    to_phase = None
    to_gate = None
    harness = "cli"
    actor = "davinci"
    session = None
    receipt = None
    reviewer = None
    needs_ivan = None
    allow_dep_override = None

    i = 3
    while i < len(sys.argv):
        arg = sys.argv[i]
        if arg == "--phase" and i + 1 < len(sys.argv):
            to_phase = sys.argv[i + 1]
            i += 2
        elif arg == "--gate" and i + 1 < len(sys.argv):
            to_gate = sys.argv[i + 1]
            i += 2
        elif arg == "--harness" and i + 1 < len(sys.argv):
            harness = sys.argv[i + 1]
            i += 2
        elif arg == "--actor" and i + 1 < len(sys.argv):
            actor = sys.argv[i + 1]
            i += 2
        elif arg == "--session" and i + 1 < len(sys.argv):
            session = sys.argv[i + 1]
            i += 2
        elif arg == "--receipt" and i + 1 < len(sys.argv):
            receipt = sys.argv[i + 1]
            i += 2
        elif arg == "--reviewer" and i + 1 < len(sys.argv):
            reviewer = sys.argv[i + 1]
            i += 2
        elif arg == "--needs-ivan" and i + 1 < len(sys.argv):
            needs_ivan = sys.argv[i + 1]
            i += 2
        elif arg == "--allow-dep-override" and i + 1 < len(sys.argv):
            allow_dep_override = sys.argv[i + 1]
            i += 2
        else:
            print(f"ERROR: unknown argument: {arg}", file=sys.stderr)
            return 2

    if session is None:
        session = f"{harness}-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S')}"

    # Build idempotency key: deterministic from item + target + timestamp minute
    idempotency_key = f"mc-move-{item_id}-{to_lane}-{utc_iso(datetime.now(timezone.utc))[:16]}"

    # Build args for mission_control_transition.py
    transition_args = [
        "--root", str(root),
        "--item-id", item_id,
        "--session-id", session,
        "--to-lane", to_lane,
        "--expected-version", str(current_version),
        "--idempotency-key", idempotency_key,
        "--harness", harness,
        "--actor-role", actor,
    ]
    if to_phase:
        transition_args += ["--to-phase", to_phase]
    if to_gate:
        transition_args += ["--to-gate-status", to_gate]
    if receipt:
        transition_args += ["--receipt", receipt]
    if reviewer:
        transition_args += ["--reviewer-session-id", reviewer]
    if needs_ivan:
        transition_args += ["--needs-ivan", needs_ivan]
    if allow_dep_override:
        transition_args += ["--allow-dep-override", allow_dep_override]

    print(f"MOVING {item_id}: {current_lane} (v{current_version}, {current_gate}) -> {to_lane}")
    print(f"  session: {session} | harness: {harness} | actor: {actor}")
    if to_phase:
        print(f"  phase: {to_phase}")
    if to_gate:
        print(f"  gate: {to_gate}")
    print()

    # --- Auto-claim lease for non-human harnesses (required by transition gate) ---
    if harness != "human-ivan":
        claim_cmd = [
            sys.executable, "-B",
            str(root / "scripts" / "mission_control_transition.py"), "claim",
            "--root", str(root),
            "--item-id", item_id,
            "--session-id", session,
            "--harness", harness,
            "--actor-role", actor,
        ]
        print(f"  claiming lease for {item_id}...")
        claim_result = subprocess.run(claim_cmd, cwd=str(root), capture_output=True, text=True)
        if claim_result.stdout:
            print(claim_result.stdout, end="")
        if claim_result.stderr:
            print(claim_result.stderr, end="", file=sys.stderr)
        if claim_result.returncode not in (0, 1):
            return claim_result.returncode
        elif claim_result.returncode == 1:
            print("  (lease already active or held by another session — attempting transition anyway)")
    return run_transition(root, transition_args)


if __name__ == "__main__":
    sys.exit(main())
