#!/usr/bin/env python3
"""Unit tests for scripts/provision_workspace.py."""

from __future__ import annotations

import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import jsonschema
import yaml

SCRIPTS_DIR = Path(__file__).resolve().parent
MOVE_ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import provision_workspace  # noqa: E402


class TestProvisionWorkspace(unittest.TestCase):
    """Isolated tempfile tests for workspace provisioning."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)
        self.fake_move_root = self.tmp_path / "move"
        (self.fake_move_root / "config" / "schema").mkdir(parents=True)
        (self.fake_move_root / "workspaces" / "descriptors").mkdir(parents=True)

        shutil.copy2(
            MOVE_ROOT / "config" / "schema" / "workspace.schema.json",
            self.fake_move_root / "config" / "schema" / "workspace.schema.json",
        )
        shutil.copytree(
            MOVE_ROOT / "workspaces" / "_template",
            self.fake_move_root / "workspaces" / "_template",
        )
        self.schema = json.loads(
            (self.fake_move_root / "config" / "schema" / "workspace.schema.json").read_text(encoding="utf-8")
        )

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _run_main(self, argv: list[str]) -> int:
        completed = mock.Mock(returncode=0, stdout="", stderr="")
        with (
            mock.patch.object(provision_workspace, "MOVE_ROOT", self.fake_move_root),
            mock.patch.object(provision_workspace.subprocess, "run", return_value=completed),
            mock.patch.object(sys, "argv", ["provision_workspace.py", *argv]),
        ):
            return provision_workspace.main()

    def test_user_provisioning_with_dest_alias(self) -> None:
        dest = self.tmp_path / "users" / "alice-dev"
        rc = self._run_main([
            "--type", "user",
            "--id", "alice-dev",
            "--display-name", "Alice Dev",
            "--dest", str(dest),
            "--privacy-tier", "tier-1-personal-private",
        ])
        self.assertEqual(rc, 0)
        ws = yaml.safe_load((dest / "workspace.yaml").read_text(encoding="utf-8"))
        jsonschema.validate(instance=ws, schema=self.schema)
        self.assertEqual(ws["isolation_tier"], "tier-1-personal-private")
        self.assertEqual(
            ws["knowledge_index"]["drive_folders"],
            {
                "tier0_public": "${MOVE_GDRIVE_TIER0_FOLDER_ID}",
                "tier1_personal_private": "${MOVE_GDRIVE_TIER1_FOLDER_ID}",
            },
        )
        self.assertEqual(ws["knowledge_index"]["index_path"], "workbench/active/galileo-index.json")
        self.assertTrue((dest / "profile" / "identity" / ".gitkeep").is_file())
        self.assertTrue((dest / "profile" / "memory" / ".gitkeep").is_file())
        self.assertTrue((dest / "continuity" / "receipts" / ".gitkeep").is_file())

    def test_org_provisioning_tier1_org_private_acl_and_descriptor(self) -> None:
        dest = self.tmp_path / "organizations" / "acme-org"
        acl_file = self.tmp_path / "acl.json"
        acl_file.write_text(
            json.dumps({
                "owners": ["ivan-bezich"],
                "members": ["ops-lead"],
                "roles": {"vp": ["ops-lead"]},
            }),
            encoding="utf-8",
        )
        rc = self._run_main([
            "--type", "organization",
            "--id", "acme-org",
            "--display-name", "Acme Org",
            "--workspace", str(dest),
            "--privacy-tier", "tier-1-org-private",
            "--owner", "co-owner",
            "--acl-file", str(acl_file),
            "--register-descriptor",
        ])
        self.assertEqual(rc, 0)
        ws = yaml.safe_load((dest / "workspace.yaml").read_text(encoding="utf-8"))
        jsonschema.validate(instance=ws, schema=self.schema)
        self.assertEqual(ws["isolation_tier"], "tier-1-org-private")
        self.assertEqual(ws["acl"]["owners"], ["ivan-bezich", "co-owner"])
        self.assertEqual(ws["acl"]["members"], ["ops-lead"])
        self.assertEqual(ws["acl"]["roles"], {"vp": ["ops-lead"]})
        self.assertEqual(
            ws["knowledge_index"]["drive_folders"],
            {
                "tier0_public": "${MOVE_GDRIVE_TIER0_FOLDER_ID}",
                "tier1_org_private": "${MOVE_GDRIVE_TIER1_ORG_FOLDER_ID}",
            },
        )
        self.assertTrue((dest / "operations" / ".gitkeep").is_file())
        self.assertTrue((dest / "data-rooms" / ".gitkeep").is_file())

        desc_path = self.fake_move_root / "workspaces" / "descriptors" / "acme-org.yaml"
        self.assertTrue(desc_path.is_file())
        desc = yaml.safe_load(desc_path.read_text(encoding="utf-8"))
        jsonschema.validate(instance=desc, schema=self.schema)
        self.assertTrue(desc["external_repo_path"].endswith("/"))

    def test_dry_run_writes_nothing(self) -> None:
        dest = self.tmp_path / "organizations" / "dry-org"
        rc = self._run_main([
            "--type", "organization",
            "--id", "dry-org",
            "--display-name", "Dry Org",
            "--workspace", str(dest),
            "--privacy-tier", "tier-1-org-private",
            "--owner", "ivan-bezich",
            "--register-descriptor",
            "--dry-run",
        ])
        self.assertEqual(rc, 0)
        self.assertFalse(dest.exists())
        self.assertFalse((self.fake_move_root / "workspaces" / "descriptors" / "dry-org.yaml").exists())

    def test_rerun_refuses_to_overwrite_populated_workspace_and_descriptor(self) -> None:
        dest = self.tmp_path / "users" / "bob-existing"
        argv = [
            "--type", "user",
            "--id", "bob-existing",
            "--display-name", "Bob Existing",
            "--dest", str(dest),
            "--privacy-tier", "tier-1-personal-private",
            "--register-descriptor",
        ]
        self.assertEqual(self._run_main(argv), 0)

        state_path = dest / "continuity" / "current-state.yaml"
        events_path = dest / "continuity" / "events.jsonl"
        agents_path = dest / "AGENTS.md"
        desc_path = self.fake_move_root / "workspaces" / "descriptors" / "bob-existing.yaml"

        state_path.write_text("custom_state: preserved\n", encoding="utf-8")
        events_path.write_text('{"event":"keep"}\n', encoding="utf-8")
        agents_path.write_text("# Custom AGENTS\n", encoding="utf-8")
        desc_before = desc_path.read_text(encoding="utf-8")

        # Rerun must fail closed (rc=2) without modifying any existing files
        self.assertEqual(self._run_main(argv), 2)
        self.assertEqual(state_path.read_text(encoding="utf-8"), "custom_state: preserved\n")
        self.assertEqual(events_path.read_text(encoding="utf-8"), '{"event":"keep"}\n')
        self.assertEqual(agents_path.read_text(encoding="utf-8"), "# Custom AGENTS\n")
        self.assertEqual(desc_path.read_text(encoding="utf-8"), desc_before)

        # Fresh destination with an already-existing descriptor must also fail closed
        dest2 = self.tmp_path / "users" / "bob-new-path"
        argv2 = [
            "--type", "user",
            "--id", "bob-existing",
            "--display-name", "Bob Existing",
            "--dest", str(dest2),
            "--privacy-tier", "tier-1-personal-private",
            "--register-descriptor",
        ]
        self.assertEqual(self._run_main(argv2), 2)
        self.assertFalse(dest2.exists())

    def test_project_provisioning_stamps_subsystem_manager_and_enforces_law06_private_descriptor(self) -> None:
        dest = self.tmp_path / "projects" / "demo-project"
        # Attempting to register a tier-1-personal-private project into MOVE Common must fail closed (Data Classification & Per-Plane Isolation)
        bad_rc = self._run_main([
            "--type", "project",
            "--id", "demo-project",
            "--display-name", "Demo Personal Project",
            "--workspace", str(dest),
            "--privacy-tier", "tier-1-personal-private",
            "--register-descriptor",
        ])
        self.assertEqual(bad_rc, 2)
        self.assertFalse(dest.exists())

        # Explicitly passing a --descriptor-dir inside MOVE_ROOT must also fail closed (Data Classification & Per-Plane Isolation)
        bypass_rc = self._run_main([
            "--type", "project",
            "--id", "demo-project",
            "--display-name", "Demo Personal Project",
            "--workspace", str(dest),
            "--privacy-tier", "tier-1-personal-private",
            "--descriptor-dir", str(self.fake_move_root / "workspaces" / "descriptors"),
        ])
        self.assertEqual(bypass_rc, 2)
        self.assertFalse(dest.exists())

        # Registering into a private user descriptor directory succeeds
        private_desc_dir = self.tmp_path / "users" / "alice-dev" / "workbench" / "projects"
        ok_rc = self._run_main([
            "--type", "project",
            "--id", "demo-project",
            "--display-name", "Demo Personal Project",
            "--workspace", str(dest),
            "--privacy-tier", "tier-1-personal-private",
            "--descriptor-dir", str(private_desc_dir),
        ])
        self.assertEqual(ok_rc, 0)
        ws = yaml.safe_load((dest / "workspace.yaml").read_text(encoding="utf-8"))
        jsonschema.validate(instance=ws, schema=self.schema)
        self.assertEqual(ws["workspace_type"], "project")
        self.assertEqual(ws["lifecycle_milestone"], "bootstrap")
        self.assertEqual(ws["manager_charter_path"], "SUBSYSTEM_MANAGER.md")
        self.assertTrue((dest / "SUBSYSTEM_MANAGER.md").is_file())
        self.assertIn("Demo Personal Project", (dest / "SUBSYSTEM_MANAGER.md").read_text(encoding="utf-8"))
        self.assertTrue((dest / "docs" / "blueprints" / ".gitkeep").is_file())
        self.assertTrue((dest / "continuity" / "sprints" / ".gitkeep").is_file())
        self.assertTrue((private_desc_dir / "demo-project.yaml").is_file())
        self.assertFalse((self.fake_move_root / "workspaces" / "descriptors" / "demo-project.yaml").exists())


if __name__ == "__main__":
    unittest.main()
