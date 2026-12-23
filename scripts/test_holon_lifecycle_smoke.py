#!/usr/bin/env python3
"""Automated non-destructive temp-holon Bootstrap -> Ongoing -> Upgrade smoke test."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import jsonschema
import yaml

MOVE_ROOT = Path(__file__).resolve().parent.parent


class TestHolonLifecycleSmoke(unittest.TestCase):
    def test_bootstrap_ongoing_upgrade_lifecycle(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            holon_dir = tmp_path / "projects" / "smoke-holon"
            desc_dir = tmp_path / "descriptors"

            # 1. Bootstrap
            boot_res = subprocess.run(
                [
                    sys.executable,
                    str(MOVE_ROOT / "scripts" / "provision_workspace.py"),
                    "--type",
                    "project",
                    "--id",
                    "smoke-holon",
                    "--display-name",
                    "Smoke Holon",
                    "--workspace",
                    str(holon_dir),
                    "--descriptor-dir",
                    str(desc_dir),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(boot_res.returncode, 0, boot_res.stderr)
            self.assertTrue((holon_dir / "workspace.yaml").is_file())
            self.assertTrue((holon_dir / "SUBSYSTEM_MANAGER.md").is_file())
            self.assertTrue((desc_dir / "smoke-holon.yaml").is_file())

            ws_data = yaml.safe_load((holon_dir / "workspace.yaml").read_text(encoding="utf-8"))
            self.assertEqual(ws_data.get("lifecycle_milestone"), "bootstrap")
            self.assertEqual(ws_data.get("engine_version"), "2.1.0")

            # 2. Ongoing
            items_dir = holon_dir / "continuity" / "items"
            items_dir.mkdir(parents=True, exist_ok=True)
            smoke_item = {
                "item_id": "OI-smoke-1",
                "layer": "layer-1",
                "workspace_id": "smoke-holon",
                "plane": "project",
                "privacy_tier": "tier-1-personal-private",
                "priority": "P2-medium",
                "title": "Smoke test ongoing item",
                "lane": "ready",
                "phase": "ORGANIZE",
                "gate_status": "PENDING",
                "wip_weight": 1,
                "accountable_role": "subsystem-manager",
                "needs_ivan": False,
                "builder_session_id": None,
                "reviewer_session_id": None,
                "blueprint_ref": None,
                "receipt_ref": None,
                "depends_on": [],
                "updated_at": "2026-12-23T04:40:00Z",
                "version": 1,
            }
            # Note: schema plane enum is engine|personal|organization
            smoke_item["plane"] = "personal"
            (items_dir / "OI-smoke-1.yaml").write_text(
                yaml.safe_dump(smoke_item, sort_keys=False), encoding="utf-8"
            )

            comp_res = subprocess.run(
                [
                    sys.executable,
                    str(MOVE_ROOT / "scripts" / "compile_mission_control.py"),
                    "--root",
                    str(holon_dir),
                    "--format",
                    "all",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(comp_res.returncode, 0, comp_res.stderr)

            snap_path = holon_dir / "continuity" / "views" / "mission-control-snapshot.json"
            self.assertTrue(snap_path.is_file())
            snap_data = json.loads(snap_path.read_text(encoding="utf-8"))
            self.assertEqual(snap_data["health_checks"]["items_count"], 1)

            ver_res = subprocess.run(
                [
                    sys.executable,
                    str(MOVE_ROOT / "scripts" / "compile_mission_control.py"),
                    "--root",
                    str(holon_dir),
                    "--verify",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(ver_res.returncode, 0, ver_res.stderr)

            # 3. Upgrade compatibility & IPC request validation
            compat_res = subprocess.run(
                [
                    sys.executable,
                    str(MOVE_ROOT / "scripts" / "provision_workspace.py"),
                    "--check-compat",
                    str(holon_dir / "workspace.yaml"),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(compat_res.returncode, 0, compat_res.stderr)

            upg_schema = json.loads(
                (MOVE_ROOT / "config" / "schema" / "upgrade-request.schema.json").read_text(
                    encoding="utf-8"
                )
            )
            upg_req = {
                "request_id": "UPG-smoke-001",
                "source_workspace_id": "smoke-holon",
                "source_engine_version": "2.1.0",
                "target_engine_version": "2.2.0",
                "category": "engine_upgrade",
                "rationale": "Smoke test upgrade escalation from subsystem-manager to davinci.",
                "risk_tier": "low",
                "status": "proposed",
                "created_at": "2026-12-23T04:40:00Z",
                "target_plane": "personal",
            }
            jsonschema.validate(instance=upg_req, schema=upg_schema)


if __name__ == "__main__":
    unittest.main()
