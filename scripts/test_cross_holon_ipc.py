#!/usr/bin/env python3
"""Unit tests for Cross-Holon engine_version compatibility and upgrade-request IPC schema."""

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
sys.path.insert(0, str(Path(__file__).resolve().parent))
import provision_workspace  # noqa: E402


class TestCrossHolonIPC(unittest.TestCase):
    def test_provision_stamps_engine_version_and_check_compat(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            dest = tmp_path / "projects" / "ipc-demo"
            desc_dir = tmp_path / "descriptors"
            res = subprocess.run(
                [
                    sys.executable,
                    str(MOVE_ROOT / "scripts" / "provision_workspace.py"),
                    "--type",
                    "project",
                    "--id",
                    "ipc-demo",
                    "--display-name",
                    "IPC Demo",
                    "--workspace",
                    str(dest),
                    "--descriptor-dir",
                    str(desc_dir),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, res.stderr)

            ws_data = yaml.safe_load((dest / "workspace.yaml").read_text(encoding="utf-8"))
            desc_data = yaml.safe_load((desc_dir / "ipc-demo.yaml").read_text(encoding="utf-8"))
            expected_ver = provision_workspace.get_engine_version(MOVE_ROOT)
            self.assertEqual(ws_data.get("engine_version"), expected_ver)
            self.assertEqual(desc_data.get("engine_version"), expected_ver)

            ok, _ = provision_workspace.check_engine_compat(dest / "workspace.yaml", expected_ver)
            self.assertTrue(ok)

            # Incompatible min_engine_version
            ws_data["min_engine_version"] = "2.9.0"
            (dest / "workspace.yaml").write_text(yaml.safe_dump(ws_data, sort_keys=False), encoding="utf-8")
            compat_res = subprocess.run(
                [
                    sys.executable,
                    str(MOVE_ROOT / "scripts" / "provision_workspace.py"),
                    "--check-compat",
                    str(dest / "workspace.yaml"),
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(compat_res.returncode, 1)
            self.assertIn("Incompatible min_engine_version", compat_res.stderr)

            # Major version mismatch
            ws_data.pop("min_engine_version", None)
            ws_data["engine_version"] = "3.0.0"
            (dest / "workspace.yaml").write_text(yaml.safe_dump(ws_data, sort_keys=False), encoding="utf-8")
            ok_major, msg_major = provision_workspace.check_engine_compat(dest / "workspace.yaml", "2.1.0")
            self.assertFalse(ok_major)
            self.assertIn("Major engine_version mismatch", msg_major)

    def test_upgrade_request_schema(self) -> None:
        schema_path = MOVE_ROOT / "config" / "schema" / "upgrade-request.schema.json"
        schema = json.loads(schema_path.read_text(encoding="utf-8"))

        valid_req = {
            "request_id": "UPG-20261223-001",
            "source_workspace_id": "opusmorph",
            "source_engine_version": "2.1.0",
            "target_engine_version": "2.2.0",
            "category": "schema_migration",
            "rationale": "Adopt new workspace ACL role bindings from MOVE 2.2.",
            "risk_tier": "medium",
            "status": "proposed",
            "created_at": "2026-12-23T04:15:00Z",
            "evidence_refs": ["continuity/receipts/RECEIPT_M11.md"],
            "target_plane": "organization",
        }
        jsonschema.validate(instance=valid_req, schema=schema)

        invalid_req = dict(valid_req)
        invalid_req["category"] = "unknown_category"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=invalid_req, schema=schema)

        missing_req = dict(valid_req)
        missing_req.pop("rationale")
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=missing_req, schema=schema)


if __name__ == "__main__":
    unittest.main()
