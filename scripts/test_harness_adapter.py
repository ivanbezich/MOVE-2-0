#!/usr/bin/env python3
"""Unit tests for scripts/harness_adapter.py (R0 harness/tool adapter)."""

from __future__ import annotations

import json
import subprocess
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

import harness_adapter  # noqa: E402


def run_adapter(argv: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "harness_adapter.py")] + argv,
        capture_output=True,
        text=True,
    )


class TestManifestSchema(unittest.TestCase):
    """The bundled manifests must validate against the schema."""

    def setUp(self) -> None:
        self.schema = json.loads(
            (MOVE_ROOT / "config" / "schema" / "harness-manifest.schema.json").read_text(encoding="utf-8")
        )

    def test_hermes_manifest_validates(self) -> None:
        data = yaml.safe_load(
            (MOVE_ROOT / "config" / "manifests" / "hermes.yaml").read_text(encoding="utf-8")
        )
        jsonschema.validate(instance=data, schema=self.schema)

    def test_antigravity_manifest_validates(self) -> None:
        data = yaml.safe_load(
            (MOVE_ROOT / "config" / "manifests" / "antigravity.yaml").read_text(encoding="utf-8")
        )
        jsonschema.validate(instance=data, schema=self.schema)

    def test_raw_secret_rejected(self) -> None:
        data = {
            "schema_version": "1.0.0",
            "harness": {"id": "x", "name": "X", "routing_owner": "harness"},
            "tools": [{"id": "t", "signature": "()", "exposure": "public", "requires_sandbox": True, "credential_refs": ["sk-123"]}],
            "privacy_tier": "tier-0-public",
            "updated_at": "2026-12-22T06:00:00Z",
        }
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=data, schema=self.schema)


class TestAdapterCLI(unittest.TestCase):
    """CLI-level behavior against the real bundled manifests."""

    def test_discover_hermes(self) -> None:
        res = run_adapter(["discover", "--harness", "hermes"])
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["harness"]["id"], "hermes")
        self.assertEqual(data["privacy_tier"], "tier-0-public")
        self.assertGreaterEqual(len(data["tools"]), 1)

    def test_discover_unknown_harness(self) -> None:
        res = run_adapter(["discover", "--harness", "no-such-harness"])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("MANIFEST_NOT_FOUND", res.stderr)

    def test_list_tools(self) -> None:
        res = run_adapter(["list-tools", "--harness", "antigravity"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("prompt", res.stdout)
        self.assertIn("enqueue", res.stdout)

    def test_health_check(self) -> None:
        res = run_adapter(["health-check", "--harness", "hermes"])
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["status"], "ok")
        self.assertTrue(data["manifest_present"])

    def test_register_descriptor_valid(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manifest_path = Path(tmp) / "hermes.yaml"
            manifest_path.write_text(
                (MOVE_ROOT / "config" / "manifests" / "hermes.yaml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            res = run_adapter(
                ["register-descriptor", "--harness", "hermes", "--manifest", str(manifest_path), "--register-descriptor"]
            )
            self.assertEqual(res.returncode, 0, res.stderr)
            data = json.loads(res.stdout)
            self.assertEqual(data["harness"], "hermes")
            self.assertIn("receipt_id", data)
            self.assertIn("issued_at", data)

    def test_register_descriptor_missing_guard_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manifest_path = Path(tmp) / "hermes.yaml"
            manifest_path.write_text(
                (MOVE_ROOT / "config" / "manifests" / "hermes.yaml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            res = run_adapter(
                ["register-descriptor", "--harness", "hermes", "--manifest", str(manifest_path)]
            )
            self.assertNotEqual(res.returncode, 0)

    def test_register_descriptor_harness_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            manifest_path = Path(tmp) / "hermes.yaml"
            manifest_path.write_text(
                (MOVE_ROOT / "config" / "manifests" / "antigravity.yaml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            res = run_adapter(
                ["register-descriptor", "--harness", "hermes", "--manifest", str(manifest_path), "--register-descriptor"]
            )
            self.assertNotEqual(res.returncode, 0)
            self.assertIn("does not match", res.stderr)

    def test_invoke_shell_tool(self) -> None:
        res = run_adapter(
            ["invoke-tool", "--harness", "hermes", "--tool", "shell", "--arg", "echo hello"]
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["harness"], "hermes")
        self.assertEqual(data["tool"], "shell")
        self.assertTrue(data["sandboxed"])
        self.assertEqual(data["stdout"].strip(), "hello")
        self.assertEqual(data["exit_code"], 0)

    def test_invoke_private_tool_denied(self) -> None:
        res = run_adapter(
            ["invoke-tool", "--harness", "antigravity", "--tool", "prompt"]
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("ACCESS_DENIED", res.stderr)

    def test_invoke_unknown_tool(self) -> None:
        res = run_adapter(
            ["invoke-tool", "--harness", "hermes", "--tool", "no-such-tool"]
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("TOOL_NOT_FOUND", res.stderr)


class TestAdapterModule(unittest.TestCase):
    """Direct module function tests (monkeypatched manifest dir)."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)
        self.fake_manifest_dir = self.tmp_path / "manifests"
        self.fake_manifest_dir.mkdir()
        self._orig_manifest_dir = harness_adapter.MANIFEST_DIR
        harness_adapter.MANIFEST_DIR = self.fake_manifest_dir

    def tearDown(self) -> None:
        harness_adapter.MANIFEST_DIR = self._orig_manifest_dir
        self._tmp.cleanup()

    def _write_manifest(self, harness_id: str, data: dict) -> None:
        (self.fake_manifest_dir / f"{harness_id}.yaml").write_text(
            yaml.safe_dump(data, sort_keys=False), encoding="utf-8"
        )

    def test_discover_returns_manifest(self) -> None:
        data = {
            "schema_version": "1.0.0",
            "harness": {"id": "test-h", "name": "Test", "routing_owner": "harness"},
            "tools": [{"id": "read", "signature": "(p)", "exposure": "public", "requires_sandbox": True}],
            "privacy_tier": "tier-0-public",
            "updated_at": "2026-12-22T06:00:00Z",
        }
        self._write_manifest("test-h", data)
        manifest = harness_adapter.load_manifest("test-h")
        self.assertIsNotNone(manifest)
        self.assertEqual(manifest["harness"]["id"], "test-h")

    def test_discover_missing_returns_none(self) -> None:
        self.assertIsNone(harness_adapter.load_manifest("absent-h"))


if __name__ == "__main__":
    unittest.main()
