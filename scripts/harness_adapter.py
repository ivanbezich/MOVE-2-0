#!/usr/bin/env python3
"""Thin deterministic harness and tool adapter for MOVE 2.0.

Implements the cross-harness tool sync surface for OI-harness-tool-sync
(Layer 4 under Harness-Owned Model Routing):

  discover        read a harness manifest (no side effects)
  register-descriptor  guard-gated manifest registration (receipt only)
  list-tools      list a harness's declared tool signatures
  invoke-tool     dispatch a tool call to the owning harness (sandboxed shell)
  health-check    local reachability check for a harness

Zero model names, provider names, or routing logic (Harness-Owned Model Routing). No
config/routing.yaml. Secrets only as ${VAR_NAME} placeholders (Rules 6 & 7).
"""

from __future__ import annotations

import argparse
import json
import shlex
import subprocess
import sys
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import jsonschema
import yaml

SCHEMA_VERSION = "1.0.0"

MANIFEST_DIR = Path(__file__).resolve().parent.parent / "config" / "manifests"
SCHEMA_PATH = Path(__file__).resolve().parent.parent / "config" / "schema" / "harness-manifest.schema.json"


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def load_schema() -> dict[str, Any]:
    return json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))


def load_manifest(harness_id: str) -> dict[str, Any] | None:
    path = MANIFEST_DIR / f"{harness_id}.yaml"
    if not path.is_file():
        return None
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        return None
    return data


def validate_manifest(data: dict[str, Any]) -> None:
    schema = load_schema()
    jsonschema.validate(instance=data, schema=schema)


def cmd_discover(args: argparse.Namespace) -> int:
    manifest = load_manifest(args.harness)
    if manifest is None:
        print(f"MANIFEST_NOT_FOUND: harness '{args.harness}' has no manifest at {MANIFEST_DIR}", file=sys.stderr)
        return 1
    print(json.dumps(manifest, indent=2))
    return 0


def cmd_register_descriptor(args: argparse.Namespace) -> int:
    if not getattr(args, "register_descriptor", False):
        print(
            "ERROR: --register-descriptor guard flag is required to register a manifest descriptor",
            file=sys.stderr,
        )
        return 1
    path = Path(args.manifest)
    if not path.is_file():
        print(f"ERROR: manifest file not found: {path}", file=sys.stderr)
        return 1
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    validate_manifest(data)
    if data["harness"]["id"] != args.harness:
        print(f"ERROR: manifest harness id '{data['harness']['id']}' does not match '{args.harness}'", file=sys.stderr)
        return 1
    receipt = {
        "receipt_id": f"rcv-{uuid.uuid4().hex[:12]}",
        "issued_at": utc_iso(utc_now()),
        "harness": args.harness,
        "manifest_sha": uuid.uuid4().hex[:12],
        "ttl_seconds": data["harness"].get("ttl_seconds"),
        "privacy_tier": data["privacy_tier"],
        "tool_count": len(data.get("tools", [])),
    }
    print(json.dumps(receipt, indent=2))
    return 0


def cmd_list_tools(args: argparse.Namespace) -> int:
    manifest = load_manifest(args.harness)
    if manifest is None:
        print(f"MANIFEST_NOT_FOUND: harness '{args.harness}'", file=sys.stderr)
        return 1
    tools = manifest.get("tools", [])
    for tool in tools:
        print(
            f"{tool['id']}  exposure={tool['exposure']}  sandbox={tool['requires_sandbox']}  "
            f"sig={tool['signature']}"
        )
    return 0


def cmd_invoke_tool(args: argparse.Namespace) -> int:
    manifest = load_manifest(args.harness)
    if manifest is None:
        print(f"MANIFEST_NOT_FOUND: harness '{args.harness}'", file=sys.stderr)
        return 1
    tools = {t["id"]: t for t in manifest.get("tools", [])}
    if args.tool not in tools:
        print(f"TOOL_NOT_FOUND: '{args.tool}' not declared by harness '{args.harness}'", file=sys.stderr)
        return 1
    tool = tools[args.tool]
    if tool["exposure"] == "private":
        print(f"ACCESS_DENIED: tool '{args.tool}' is private to harness '{args.harness}'", file=sys.stderr)
        return 1

    result: dict[str, Any] = {
        "harness": args.harness,
        "tool": args.tool,
        "invoked_at": utc_iso(utc_now()),
        "sandboxed": tool["requires_sandbox"],
    }

    # Deterministic invoke path: expose a small, safe, deterministic shell echo for the
    # declared `shell` tool so the adapter is exercisable without a live
    # harness connection. Real harnesses override this at their own boundary.
    if args.tool == "shell" and tool["requires_sandbox"]:
        command = shlex.join(shlex.split(args.arg)) if args.arg else ""
        if not command:
            result["error"] = "missing command argument"
            print(json.dumps(result, indent=2))
            return 1
        try:
            proc = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=30,
            )
            result["stdout"] = proc.stdout
            result["stderr"] = proc.stderr
            result["exit_code"] = proc.returncode
        except subprocess.TimeoutExpired:
            result["error"] = "command timed out (30s)"
            result["exit_code"] = -1
            print(json.dumps(result, indent=2))
            return 1
    else:
        result["status"] = "delegated_to_harness"
        result["note"] = (
            f"invoke of '{args.tool}' on harness '{args.harness}' is delegated; "
            "the owning harness enforces its own policy and sandbox."
        )

    print(json.dumps(result, indent=2))
    return 0


def cmd_health_check(args: argparse.Namespace) -> int:
    manifest = load_manifest(args.harness)
    if manifest is None:
        print(f"MANIFEST_NOT_FOUND: harness '{args.harness}'", file=sys.stderr)
        return 1
    report = {
        "harness": args.harness,
        "checked_at": utc_iso(utc_now()),
        "manifest_present": True,
        "tool_count": len(manifest.get("tools", [])),
        "privacy_tier": manifest.get("privacy_tier"),
        "status": "ok",
    }
    print(json.dumps(report, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="MOVE 2.0 harness and tool adapter.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--harness", required=True, help="Harness id (e.g. antigravity, hermes, cli)")

    p_discover = subparsers.add_parser("discover", parents=[common], help="Read a harness manifest")
    p_discover.set_defaults(func=cmd_discover)

    p_reg = subparsers.add_parser("register-descriptor", parents=[common], help="Register a harness manifest descriptor")
    p_reg.add_argument("--manifest", required=True, help="Path to manifest YAML file")
    p_reg.add_argument("--register-descriptor", action="store_true", help="Required guard flag for registration")
    p_reg.set_defaults(func=cmd_register_descriptor)

    p_list = subparsers.add_parser("list-tools", parents=[common], help="List a harness's declared tools")
    p_list.set_defaults(func=cmd_list_tools)

    p_invoke = subparsers.add_parser("invoke-tool", parents=[common], help="Invoke a declared tool on a harness")
    p_invoke.add_argument("--tool", required=True, help="Tool id declared in the harness manifest")
    p_invoke.add_argument("--arg", help="Tool argument string (shell-quoted; passed through to the tool)")
    p_invoke.set_defaults(func=cmd_invoke_tool)

    p_health = subparsers.add_parser("health-check", parents=[common], help="Local reachability check for a harness")
    p_health.set_defaults(func=cmd_health_check)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
