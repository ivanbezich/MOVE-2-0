#!/usr/bin/env python3
"""Deterministic R0 workspace provisioner for MOVE 2.0 sibling workspaces."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import jsonschema
import yaml

WORKSPACE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
MOVE_ROOT = Path(__file__).resolve().parent.parent


def render_template(text: str, mapping: dict[str, str]) -> str:
    for key, val in mapping.items():
        text = text.replace(f"{{{{{key}}}}}", val)
    return text


def main() -> int:
    parser = argparse.ArgumentParser(description="Provision a MOVE 2.0 user or organization workspace.")
    parser.add_argument("--type", required=True, choices=["user", "organization"], help="Workspace type")
    parser.add_argument("--id", required=True, help="Workspace slug (lowercase alphanumeric + hyphens)")
    parser.add_argument("--display-name", required=True, help="Human-readable display name")
    parser.add_argument("--dest", required=True, help="Destination directory path")
    parser.add_argument(
        "--privacy-tier",
        default="tier-1-personal-private",
        choices=["tier-0-public", "tier-1-personal-private"],
        help="Isolation privacy tier (default: tier-1-personal-private)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Validate and print plan without writing files")
    args = parser.parse_args()

    if not WORKSPACE_ID_RE.match(args.id) or args.id.startswith("org_"):
        print(f"ERROR: Invalid workspace id '{args.id}' (must match ^[a-z0-9][a-z0-9-]*$ and not start with org_)", file=sys.stderr)
        return 2

    dest = Path(args.dest)
    template_dir = MOVE_ROOT / "workspaces" / "_template"
    schema_path = MOVE_ROOT / "config" / "schema" / "workspace.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))

    roots: dict[str, str] = {
        "profile": "profile/",
        "skills": "skills/",
        "workbench_inbox": "workbench/inbox/",
        "workbench_active": "workbench/active/",
        "workbench_outputs": "workbench/outputs/",
    }
    dirs = [
        "profile/identity",
        "profile/memory",
        "skills",
        "workbench/inbox",
        "workbench/active",
        "workbench/outputs",
        "continuity/items",
        "continuity/receipts",
    ]
    if args.type == "organization":
        roots["operations"] = "operations/"
        roots["data_rooms"] = "data-rooms/"
        dirs.extend(["operations", "data-rooms"])

    workspace_data = {
        "workspace_id": args.id,
        "workspace_type": args.type,
        "display_name": args.display_name,
        "isolation_tier": args.privacy_tier,
        "profile_write": "approval_required",
        "workbench_write": "autonomous",
        "secret_env_path": "${MOVE_WORKSPACE_ENV_PATH}",
        "roots": roots,
    }
    jsonschema.validate(instance=workspace_data, schema=schema)

    mapping = {
        "WORKSPACE_ID": args.id,
        "WORKSPACE_TYPE": args.type,
        "DISPLAY_NAME": args.display_name,
        "PRIVACY_TIER": args.privacy_tier,
    }

    if args.dry_run:
        print(f"[DRY-RUN] Would provision {args.type} workspace '{args.id}' at {dest}")
        for d in dirs:
            print(f"  - mkdir {dest / d}")
        print(f"  - write {dest / 'workspace.yaml'}")
        print(f"  - write {dest / '.gitignore'}")
        print(f"  - write {dest / 'AGENTS.md'}")
        print(f"  - write {dest / 'manifest.yaml'}")
        print(f"  - write {dest / 'continuity' / 'current-state.yaml'}")
        print(f"  - write {dest / 'continuity' / 'events.jsonl'}")
        return 0

    for d in dirs:
        target_dir = dest / d
        target_dir.mkdir(parents=True, exist_ok=True)
        gitkeep = target_dir / ".gitkeep"
        if not gitkeep.exists():
            gitkeep.write_text("", encoding="utf-8")

    (dest / "workspace.yaml").write_text(
        yaml.safe_dump(workspace_data, sort_keys=False, allow_unicode=True),
        encoding="utf-8",
    )

    for rel in (".gitignore", "AGENTS.md", "manifest.yaml", "continuity/current-state.yaml", "continuity/events.jsonl"):
        src = template_dir / rel
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_template(src.read_text(encoding="utf-8"), mapping), encoding="utf-8")

    verify_script = MOVE_ROOT / "scripts" / "verify_move_contracts.py"
    res = subprocess.run(
        [sys.executable, str(verify_script), "--root", str(MOVE_ROOT), "--strict"],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        print(res.stdout, end="")
        print(res.stderr, end="", file=sys.stderr)
        return res.returncode

    print(f"PROVISIONED {args.type} workspace '{args.id}' at {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
