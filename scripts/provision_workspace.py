#!/usr/bin/env python3
"""Deterministic workspace provisioner for MOVE 2.0 sibling workspaces."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

import jsonschema
import yaml

if __package__:
    from . import check_application_naming as naming
else:
    import check_application_naming as naming

WORKSPACE_ID_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
CAPABILITY_ID_RE = re.compile(r"^cap-[a-z0-9-]+$")
MOVE_ROOT = Path(__file__).resolve().parent.parent
# Public policy is packaged with the provisioner. Never load it from the
# destination, a parent workspace, a descriptor or a fallback search path.
POLICY_ROOT = Path(naming.__file__).absolute().parent.parent


def check_destination(path: Path) -> None:
    absolute = path.absolute()
    naming.require(".." not in absolute.parts, "unsafe_destination")
    for part in [*reversed(absolute.parents), absolute]:
        try:
            info = part.lstat()
        except FileNotFoundError:
            continue
        naming.check_link(info)


def render_template(text: str, mapping: dict[str, str]) -> str:
    for key, val in mapping.items():
        text = text.replace(f"{{{{{key}}}}}", val)
    return text


def get_engine_version(move_root: Path) -> str:
    manifest_path = move_root / "manifest.yaml"
    if manifest_path.is_file():
        try:
            data = yaml.safe_load(manifest_path.read_text(encoding="utf-8"))
            if isinstance(data, dict) and isinstance(data.get("move_version"), str) and data["move_version"].strip():
                return data["move_version"].strip()
        except Exception:
            pass
    return "2.1.0"


def parse_semver(version: str) -> tuple[int, int, int]:
    core = version.strip().split("-", 1)[0]
    parts = core.split(".")
    if len(parts) != 3 or not all(p.isdigit() for p in parts):
        raise ValueError(f"Invalid semver string: '{version}'")
    return (int(parts[0]), int(parts[1]), int(parts[2]))


def check_engine_compat(workspace_yaml: Path, engine_version: str) -> tuple[bool, str]:
    if not workspace_yaml.is_file():
        return False, f"Workspace manifest not found: {workspace_yaml}"
    data = yaml.safe_load(workspace_yaml.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return False, f"Invalid workspace YAML mapping: {workspace_yaml}"

    eng_tuple = parse_semver(engine_version)
    ws_eng = data.get("engine_version")
    if isinstance(ws_eng, str) and ws_eng.strip():
        ws_tuple = parse_semver(ws_eng)
        if ws_tuple[0] != eng_tuple[0]:
            return False, (
                f"Major engine_version mismatch in {workspace_yaml}: "
                f"workspace={ws_eng} vs engine={engine_version}"
            )

    min_eng = data.get("min_engine_version")
    if isinstance(min_eng, str) and min_eng.strip():
        min_tuple = parse_semver(min_eng)
        if min_tuple > eng_tuple:
            return False, (
                f"Incompatible min_engine_version in {workspace_yaml}: "
                f"requires >= {min_eng}, current engine is {engine_version}"
            )

    return True, f"COMPATIBLE: {workspace_yaml} (engine={engine_version})"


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
    parser = argparse.ArgumentParser(description="Provision a MOVE 2.1 user, project, or organization workspace.")
    parser.add_argument("--type", choices=["user", "project", "organization"], help="Workspace type")
    parser.add_argument("--id", help="Workspace slug (lowercase alphanumeric + hyphens)")
    parser.add_argument("--display-name", help="Human-readable display name")
    parser.add_argument(
        "--workspace",
        "--dest",
        dest="dest",
        help="Destination workspace directory path (--dest is a backward-compatible alias)",
    )
    parser.add_argument(
        "--check-compat",
        default=None,
        help="Check engine_version / min_engine_version compatibility for an existing workspace.yaml",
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
        help="Write descriptor <id>.yaml (into --descriptor-dir if given, else MOVE Common workspaces/descriptors/)",
    )
    parser.add_argument(
        "--descriptor-dir",
        default=None,
        help="Optional directory for private project descriptors (e.g. C:/src/users/<user>/workbench/projects)",
    )
    parser.add_argument(
        "--parent-workspace",
        default=None,
        help="Optional parent holon workspace_id for lineage metadata (grants no authority or Soul access)",
    )
    parser.add_argument(
        "--inherit-capability",
        action="append",
        default=[],
        help="Optional MOVE Common capability ID inherited by this holon (repeatable, e.g. cap-deployment-operations)",
    )
    parser.add_argument("--dry-run", action="store_true", help="Validate and print plan without writing files")
    args = parser.parse_args()

    engine_version = get_engine_version(MOVE_ROOT)
    if args.check_compat:
        ok, msg = check_engine_compat(Path(args.check_compat), engine_version)
        if ok:
            print(msg)
            return 0
        print(f"ERROR: {msg}", file=sys.stderr)
        return 1

    missing = [flag for flag, val in (("--type", args.type), ("--id", args.id), ("--display-name", args.display_name), ("--workspace/--dest", args.dest)) if not val]
    if missing:
        print(f"ERROR: Missing required provisioning arguments: {', '.join(missing)}", file=sys.stderr)
        return 2

    if not WORKSPACE_ID_RE.match(args.id) or args.id.startswith("org_"):
        print(f"ERROR: Invalid workspace id '{args.id}' (must match ^[a-z0-9][a-z0-9-]*$ and not start with org_)", file=sys.stderr)
        return 2

    if args.parent_workspace is not None:
        if not WORKSPACE_ID_RE.match(args.parent_workspace) or args.parent_workspace.startswith("org_"):
            print(
                f"ERROR: Invalid --parent-workspace '{args.parent_workspace}' (must match ^[a-z0-9][a-z0-9-]*$ and not start with org_)",
                file=sys.stderr,
            )
            return 2

    inherited_caps: list[str] = []
    for cap_id in args.inherit_capability:
        if not CAPABILITY_ID_RE.match(cap_id):
            print(
                f"ERROR: Invalid --inherit-capability '{cap_id}' (must match ^cap-[a-z0-9-]+$)",
                file=sys.stderr,
            )
            return 2
        if cap_id not in inherited_caps:
            inherited_caps.append(cap_id)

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
    elif args.type == "project":
        dirs.extend(["docs/blueprints", "continuity/sprints"])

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
        "engine_version": engine_version,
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
    if args.type in ("project", "organization"):
        workspace_data["lifecycle_milestone"] = "bootstrap"
        workspace_data["manager_charter_path"] = "SUBSYSTEM_MANAGER.md"
    if args.parent_workspace is not None:
        workspace_data["parent_workspace_id"] = args.parent_workspace
    if inherited_caps:
        workspace_data["inherited_capabilities"] = inherited_caps

    jsonschema.validate(instance=workspace_data, schema=schema)

    should_write_descriptor = bool(args.register_descriptor or args.descriptor_dir)
    if args.descriptor_dir:
        descriptor_dir = Path(args.descriptor_dir)
    else:
        descriptor_dir = MOVE_ROOT / "workspaces" / "descriptors"

    if (
        should_write_descriptor
        and args.type == "project"
        and args.privacy_tier != "tier-0-public"
        and descriptor_dir.resolve().is_relative_to(MOVE_ROOT.resolve())
    ):
        print(
            "ERROR: Data Classification & Per-Plane Isolation privacy guard: refusing to register non-public project descriptor in tier-0-public MOVE Common. "
            "Pass --descriptor-dir <USER_WORKSPACE>/workbench/projects instead.",
            file=sys.stderr,
        )
        return 2

    descriptor_path = descriptor_dir / f"{args.id}.yaml"
    descriptor_data = dict(workspace_data)
    descriptor_data["external_repo_path"] = dest.as_posix().rstrip("/") + "/"
    jsonschema.validate(instance=descriptor_data, schema=schema)

    mapping = {
        "WORKSPACE_ID": args.id,
        "WORKSPACE_TYPE": args.type,
        "DISPLAY_NAME": args.display_name,
        "PRIVACY_TIER": args.privacy_tier,
    }

    template_files = [".gitignore", "AGENTS.md", "manifest.yaml", "continuity/current-state.yaml", "continuity/events.jsonl"]
    if args.type in ("project", "organization") and (template_dir / "SUBSYSTEM_MANAGER.md").is_file():
        template_files.append("SUBSYSTEM_MANAGER.md")

    try:
        check_destination(dest)
        if should_write_descriptor:
            check_destination(descriptor_path)
        bundle = naming.prepare_bundle(POLICY_ROOT)
    except Exception:
        print("ERROR: Invalid naming bundle or unsafe provisioning path. No writes performed.", file=sys.stderr)
        return 2

    if args.dry_run:
        if dest.exists() and any(dest.iterdir()):
            print(f"[DRY-RUN] WARNING: Destination already populated; real run would refuse to overwrite: {dest}")
        if should_write_descriptor and descriptor_path.exists():
            print(f"[DRY-RUN] WARNING: Descriptor already exists; real run would refuse to overwrite: {descriptor_path}")
        print(f"[DRY-RUN] Would provision {args.type} workspace '{args.id}' at {dest}")
        for d in dirs:
            print(f"  - mkdir {dest / d}")
        print(f"  - write {dest / 'workspace.yaml'}")
        for rel in [*template_files, *bundle]:
            print(f"  - write {dest / rel}")
        if should_write_descriptor:
            print(f"  - write {descriptor_path}")
        return 0

    if dest.exists() and any(dest.iterdir()):
        print(
            f"ERROR: Refusing to overwrite populated workspace destination: {dest}",
            file=sys.stderr,
        )
        return 2
    if should_write_descriptor and descriptor_path.exists():
        print(
            f"ERROR: Refusing to overwrite existing workspace descriptor: {descriptor_path}",
            file=sys.stderr,
        )
        return 2

    # Publish the descriptor only after the complete local copy verifies.
    try:
        for rel, data in bundle.items():
            out = dest / rel
            check_destination(out)
            out.parent.mkdir(parents=True, exist_ok=True)
            with out.open("xb") as stream:
                stream.write(data)
            if naming.digest(naming.read(dest, rel)) != naming.digest(data):
                raise naming.Problem("copy_mismatch")
        naming.load_local(dest)
    except Exception:
        print(f"ERROR: Naming copy failed at {rel}. Inspect the partial destination before retrying.",
              file=sys.stderr)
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

    for rel in template_files:
        src = template_dir / rel
        out = dest / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render_template(src.read_text(encoding="utf-8"), mapping), encoding="utf-8")

    if should_write_descriptor:
        descriptor_path.parent.mkdir(parents=True, exist_ok=True)
        descriptor_path.write_text(
            yaml.safe_dump(descriptor_data, sort_keys=False, allow_unicode=True),
            encoding="utf-8",
        )

    compile_script = MOVE_ROOT / "scripts" / "compile_mission_control.py"
    if compile_script.is_file():
        comp_res = subprocess.run(
            [sys.executable, str(compile_script), "--root", str(dest), "--format", "all"],
            capture_output=True,
            text=True,
            check=False,
        )
        if comp_res.returncode != 0:
            print(comp_res.stdout, end="")
            print(comp_res.stderr, end="", file=sys.stderr)
            return comp_res.returncode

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
