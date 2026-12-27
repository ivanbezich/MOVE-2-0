#!/usr/bin/env python3
"""Unit tests for M12.1 holon inheritance schema fields and Data Classification & Per-Plane Isolation org isolation."""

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


class TestHolonInheritance(unittest.TestCase):
    """Verify lineage schema fields, CLI flags, and Data Classification & Per-Plane Isolation zero-Soul isolation."""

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

    def test_lineage_fields_stamp_and_validate(self) -> None:
        dest = self.tmp_path / "organizations" / "child-org"
        rc = self._run_main([
            "--type", "organization",
            "--id", "child-org",
            "--display-name", "Child Org",
            "--workspace", str(dest),
            "--privacy-tier", "tier-1-org-private",
            "--owner", "ivan-bezich",
            "--parent-workspace", "move-infra",
            "--inherit-capability", "cap-subsystem-manager",
            "--inherit-capability", "cap-deployment-operations",
            "--inherit-capability", "cap-deployment-operations",
            "--register-descriptor",
        ])
        self.assertEqual(rc, 0)

        ws = yaml.safe_load((dest / "workspace.yaml").read_text(encoding="utf-8"))
        jsonschema.validate(instance=ws, schema=self.schema)
        self.assertEqual(ws["parent_workspace_id"], "move-infra")
        self.assertEqual(ws["inherited_capabilities"], ["cap-subsystem-manager", "cap-deployment-operations"])

        desc = yaml.safe_load(
            (self.fake_move_root / "workspaces" / "descriptors" / "child-org.yaml").read_text(encoding="utf-8")
        )
        jsonschema.validate(instance=desc, schema=self.schema)
        self.assertEqual(desc["parent_workspace_id"], "move-infra")
        self.assertEqual(desc["inherited_capabilities"], ["cap-subsystem-manager", "cap-deployment-operations"])

    def test_invalid_lineage_flags_fail_closed(self) -> None:
        dest = self.tmp_path / "organizations" / "bad-org"
        rc_bad_parent = self._run_main([
            "--type", "organization",
            "--id", "bad-org",
            "--display-name", "Bad Org",
            "--workspace", str(dest),
            "--privacy-tier", "tier-1-org-private",
            "--parent-workspace", "org_invalid",
        ])
        self.assertEqual(rc_bad_parent, 2)
        self.assertFalse(dest.exists())

        rc_bad_cap = self._run_main([
            "--type", "organization",
            "--id", "bad-org",
            "--display-name", "Bad Org",
            "--workspace", str(dest),
            "--privacy-tier", "tier-1-org-private",
            "--inherit-capability", "devops",
        ])
        self.assertEqual(rc_bad_cap, 2)
        self.assertFalse(dest.exists())

    def test_org_workspace_law06_zero_soul_isolation(self) -> None:
        dest = self.tmp_path / "organizations" / "isolated-org"
        rc = self._run_main([
            "--type", "organization",
            "--id", "isolated-org",
            "--display-name", "Isolated Org",
            "--workspace", str(dest),
            "--privacy-tier", "tier-1-org-private",
            "--owner", "ivan-bezich",
        ])
        self.assertEqual(rc, 0)
        self.assertTrue((dest / "SUBSYSTEM_MANAGER.md").is_file())
        self.assertTrue((dest / "operations" / ".gitkeep").is_file())
        self.assertTrue((dest / "data-rooms" / ".gitkeep").is_file())

        ws_text = (dest / "workspace.yaml").read_text(encoding="utf-8")
        charter_text = (dest / "SUBSYSTEM_MANAGER.md").read_text(encoding="utf-8")
        self.assertNotIn("ivan-bezich/profile", ws_text)
        self.assertNotIn("tier-1-personal-private", ws_text)
        self.assertNotIn("ivan-bezich/profile", charter_text)


if __name__ == "__main__":
    unittest.main()
