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


def load_acl(owners: list[str] | None, acl_file: str | None) -> dict[str, object] | None:
    """Build declarative acl metadata from --owner and/or --acl-file."""
    acl: dict[str, object] = {}
    if acl_file:
        acl_path = Path(acl_file)
        raw = yaml.safe_load(acl_path.read_text(encoding="utf-8"))
        if not isinstance(raw, dict):
            raise ValueError(f"--acl-file must parse to a mapping/object: {acl_path}")
        acl.update(raw)

    if owners:
        existing_owners = list(acl.get("owners", [])) if isinstance(acl.get("owners"), list) else []
        for owner in owners:
            if owner and owner not in existing_owners:
                existing_owners.append(owner)
        acl["owners"] = existing_owners

    return acl if acl else None


def main() -> int:
    parser = argparse.ArgumentParser(description="Provision a MOVE 2.0 user or organization workspace.")
    parser.add_argument("--type", required=True, choices=["user", "organization"], help="Workspace type")
    parser.add_argument("--id", required=True, help="Workspace slug (lowercase alphanumeric + hyphens)")
    parser.add_argument("--display-name", required=True, help="Human-readable display name")
    parser.add_argument(
        "--workspace",
        "--dest",
        dest="dest",
        required=True,
        help="Destination workspace directory path (--dest is a backward-compatible alias)",
    )
    parser.add_argument(
        "--privacy-tier",
        default="tier-1-personal-private",
        choices=["tier-0-public", "tier-1-personal-private", "tier-1-org-private"],
        help="Isolation privacy tier (default: tier-1-personal-private)",
    )
    parser.add_argument(
        "--owner",
        action="append",
        default=[],
        help="Declarative ACL owner ID (repeatable)",
    )
    parser.add_argument(
        "--acl-file",
        default=None,
        help="Optional JSON/YAML file containing declarative acl (owners, members, roles)",
    )
    parser.add_argument(
        "--register-descriptor",
        action="store_true",
        help="Also write workspaces/descriptors/<id>.yaml in MOVE Common",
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

    drive_folders: dict[str, str] = {"tier0_public": "${MOVE_GDRIVE_TIER0_FOLDER_ID}"}
    if args.privacy_tier == "tier-1-org-private":
        drive_folders["tier1_org_private"] = "${MOVE_GDRIVE_TIER1_ORG_FOLDER_ID}"
    else:
        drive_folders["tier1_personal_private"] = "${MOVE_GDRIVE_TIER1_FOLDER_ID}"

    workspace_data: dict[str, object] = {
        "workspace_id": args.id,
        "workspace_type": args.type,
        "display_name": args.display_name,
        "isolation_tier": args.privacy_tier,
        "profile_write": "approval_required",
        "workbench_write": "autonomous",
        "secret_env_path": "${MOVE_WORKSPACE_ENV_PATH}",
        "roots": roots,
        "knowledge_index": {
            "drive_folders": drive_folders,
            "index_path": "workbench/active/galileo-index.json",
        },
    }
    try:
        acl_data = load_acl(args.owner, args.acl_file)
    except Exception as exc:
        print(f"ERROR: Failed to load ACL: {exc}", file=sys.stderr)
        return 2
    if acl_data is not None:
        workspace_data["acl"] = acl_data

    jsonschema.validate(instance=workspace_data, schema=schema)

    descriptor_path = MOVE_ROOT / "workspaces" / "descriptors" / f"{args.id}.yaml"
    descriptor_data = dict(workspace_data)
    descriptor_data["external_repo_path"] = dest.as_posix().rstrip("/") + "/"
    jsonschema.validate(instance=descriptor_data, schema=schema)

    mapping = {
        "WORKSPACE_ID": args.id,
        "WORKSPACE_TYPE": args.type,
        "DISPLAY_NAME": args.display_name,
        "PRIVACY_TIER": args.privacy_tier,
    }

    if args.dry_run:
        if dest.exists() and any(dest.iterdir()):
            print(f"[DRY-RUN] WARNING: Destination already populated; real run would refuse to overwrite: {dest}")
        if args.register_descriptor and descriptor_path.exists():
            print(f"[DRY-RUN] WARNING: Descriptor already exists; real run would refuse to overwrite: {descriptor_path}")
        print(f"[DRY-RUN] Would provision {args.type} workspace '{args.id}' at {dest}")
        for d in dirs:
            print(f"  - mkdir {dest / d}")
        print(f"  - write {dest / 'workspace.yaml'}")
        print(f"  - write {dest / '.gitignore'}")
        print(f"  - write {dest / 'AGENTS.md'}")
        print(f"  - write {dest / 'manifest.yaml'}")
        print(f"  - write {dest / 'continuity' / 'current-state.yaml'}")
        print(f"  - write {dest / 'continuity' / 'events.jsonl'}")
        if args.register_descriptor:
            print(f"  - write {descriptor_path}")
        return 0

    if dest.exists() and any(dest.iterdir()):
        print(
            f"ERROR: Refusing to overwrite populated workspace destination: {dest}",
            file=sys.stderr,
        )
        return 2
    if args.register_descriptor and descriptor_path.exists():
        print(
            f"ERROR: Refusing to overwrite existing workspace descriptor: {descriptor_path}",
            file=sys.stderr,
        )
        return 2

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

    if args.register_descriptor:
        descriptor_path.parent.mkdir(parents=True, exist_ok=True)
        descriptor_path.write_text(
            yaml.safe_dump(descriptor_data, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )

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
