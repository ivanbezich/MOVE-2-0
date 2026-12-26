#!/usr/bin/env python3
"""Offline deterministic unit tests for scripts/acp_host.py and ACP envelope schema."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

import jsonschema

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import acp_host  # noqa: E402

SCHEMA_PATH = REPO_ROOT / "config" / "schema" / "acp-task-envelope.schema.json"

MOCK_ACP_SERVER_CODE = r"""
import json, sys, time

def send(obj):
    sys.stdout.write(json.dumps(obj) + "\n")
    sys.stdout.flush()

for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    msg = json.loads(line)
    mid = msg.get("id")
    method = msg.get("method")
    if method == "initialize":
        time.sleep(0.05)
        send({"jsonrpc": "2.0", "id": mid, "result": {"protocolVersion": 1, "agentInfo": {"name": "mock-acp", "version": "0.1"}}})
    elif method == "session/new":
        send({"jsonrpc": "2.0", "id": mid, "result": {"sessionId": "sess-mock-1"}})
    elif method == "session/prompt":
        # 1. Request forbidden profile/ write
        send({"jsonrpc": "2.0", "id": "perm-1", "method": "session/request_permission",
              "params": {"method": "fs/write_text_file", "params": {"path": "profile/soul.md"}}})
        r1 = json.loads(sys.stdin.readline())
        # 2. Request permitted workbench/ write
        send({"jsonrpc": "2.0", "id": "perm-2", "method": "session/request_permission",
              "params": {"method": "fs/write_text_file", "params": {"path": "workbench/active/out.md"}}})
        r2 = json.loads(sys.stdin.readline())
        send({"jsonrpc": "2.0", "id": mid, "result": {"output": f"p1={r1['result']['decision']};p2={r2['result']['decision']}"}})
    elif method == "session/close":
        send({"jsonrpc": "2.0", "id": mid, "result": {"closed": True}})
"""


class TestRedLinePermissionPolicy(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.cwd = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_denies_profile_write_and_read(self) -> None:
        for method in ("fs/write_text_file", "fs/read_text_file"):
            v = acp_host.RedLinePermissionPolicy.evaluate(
                method, {"path": "profile/soul.md"}, self.cwd, ["**"]
            )
            self.assertEqual(v["decision"], "deny")
            self.assertEqual(v["rule_id"], "redline_profile_boundary")

    def test_denies_git_and_tier2_secrets(self) -> None:
        for bad in (".git/config", ".env", ".env.local", "certs/server.pem", "keys/id.key", "credentials.json", "my_secret.txt"):
            v = acp_host.RedLinePermissionPolicy.evaluate(
                "fs/read_text_file", {"path": bad}, self.cwd, ["**"]
            )
            self.assertEqual(v["decision"], "deny", f"Expected deny for {bad}")

    def test_denies_path_traversal_outside_cwd(self) -> None:
        v = acp_host.RedLinePermissionPolicy.evaluate(
            "fs/write_text_file", {"path": "../outside.txt"}, self.cwd, ["**"]
        )
        self.assertEqual(v["decision"], "deny")
        self.assertEqual(v["rule_id"], "law06_path_escape")

    def test_denies_banned_shell_commands_and_flags(self) -> None:
        for cmd in (
            "git push origin main",
            "gh release create v1.0",
            "rm -rf /tmp/foo",
            "agy acp --dangerously-skip-permissions",
            "hermes --yolo chat",
        ):
            v = acp_host.RedLinePermissionPolicy.evaluate(
                "terminal/create", {"command": cmd}, self.cwd, []
            )
            self.assertEqual(v["decision"], "deny", f"Expected deny for {cmd}")

    def test_allows_bounded_read_and_scoped_write(self) -> None:
        vr = acp_host.RedLinePermissionPolicy.evaluate(
            "fs/read_text_file", {"path": "docs/README.md"}, self.cwd, []
        )
        self.assertEqual(vr["decision"], "allow")

        vw = acp_host.RedLinePermissionPolicy.evaluate(
            "fs/write_text_file", {"path": "workbench/active/draft.md"}, self.cwd, ["workbench/**"]
        )
        self.assertEqual(vw["decision"], "allow")

    def test_step_up_fails_closed_in_headless_mode(self) -> None:
        vh = acp_host.RedLinePermissionPolicy.evaluate(
            "fs/write_text_file", {"path": "governance/core-lifecycle.md"}, self.cwd, ["workbench/**"], headless=True
        )
        self.assertEqual(vh["decision"], "deny")
        self.assertEqual(vh["rule_id"], "step_up_blocked_headless")

        vi = acp_host.RedLinePermissionPolicy.evaluate(
            "fs/write_text_file", {"path": "governance/core-lifecycle.md"}, self.cwd, ["workbench/**"], headless=False
        )
        self.assertEqual(vi["decision"], "step_up")

    def test_fail_closed_on_unknown_method(self) -> None:
        v = acp_host.RedLinePermissionPolicy.evaluate("unknown/op", {"path": "workbench/a.md"}, self.cwd, ["workbench/**"])
        self.assertEqual(v["decision"], "deny")
        self.assertEqual(v["rule_id"], "fail_closed_unknown_method")


class TestWorkerCommandAndEnv(unittest.TestCase):
    def test_verified_worker_commands(self) -> None:
        agy_cmd = acp_host.build_worker_command("antigravity", "C:/src/move", app_data_dir="C:/tmp/agy-iso")
        self.assertEqual(
            agy_cmd,
            ["agy", "acp", "--stdio", "--process-per-session", "--disable-telemetry", "--app-data-dir", "C:/tmp/agy-iso"],
        )
        hermes_cmd = acp_host.build_worker_command("hermes", "C:/src/move", isolation_profile="move-worker")
        self.assertEqual(hermes_cmd, ["hermes", "-p", "move-worker", "acp"])

        codex_cmd = acp_host.build_worker_command("codex", "C:/src/move", isolation_profile="auto", sandbox_mode="read-only")
        self.assertEqual(codex_cmd, ["codex", "exec", "--sandbox", "read-only", "-C", "C:/src/move", "-p", "auto"])

    def test_rejects_banned_flags(self) -> None:
        for flag in acp_host.BANNED_FLAGS:
            with self.assertRaises(ValueError):
                acp_host.build_worker_command("antigravity", ".", extra_args=[flag])

    def test_scrubbed_env_drops_unlisted_secrets(self) -> None:
        os.environ["MOVE_TEST_SECRET_TOKEN"] = "do-not-leak"
        os.environ["MOVE_TEST_ALLOW_VAR"] = "ok-val"
        try:
            env = acp_host.build_scrubbed_env(["MOVE_TEST_ALLOW_VAR"])
            self.assertNotIn("MOVE_TEST_SECRET_TOKEN", env)
            self.assertEqual(env.get("MOVE_TEST_ALLOW_VAR"), "ok-val")
        finally:
            os.environ.pop("MOVE_TEST_SECRET_TOKEN", None)
            os.environ.pop("MOVE_TEST_ALLOW_VAR", None)


class TestAcpStdioClientMock(unittest.TestCase):
    def test_persistent_stdin_and_permission_interception(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            client = acp_host.AcpStdioClient(
                [sys.executable, "-u", "-c", MOCK_ACP_SERVER_CODE],
                cwd=tmp,
                allowed_write_globs=["workbench/**"],
                headless=True,
            )
            try:
                client.start()
                init_res = client.initialize(timeout=10.0)
                self.assertEqual(init_res["protocolVersion"], 1)
                output = client.run_prompt("hello", timeout=10.0)
                self.assertEqual(output, "p1=deny;p2=allow")
                self.assertEqual(len(client.permission_audit), 2)
                self.assertEqual(client.permission_audit[0]["decision"], "deny")
                self.assertEqual(client.permission_audit[1]["decision"], "allow")
            finally:
                client.close()


class TestEnvelopeSchema(unittest.TestCase):
    def test_valid_envelope_and_rule009_rejection(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        jsonschema.Draft202012Validator.check_schema(schema)

        valid_env = {
            "schema_version": "1.0.0",
            "envelope_id": "env-test-001",
            "source_harness": "antigravity",
            "target_harness": "hermes",
            "transport": "acp_stdio",
            "cwd": "C:/src/move",
            "privacy_tier": "tier-0-public",
            "prompt": "Summarize README.md",
            "allowed_write_globs": ["workbench/**"],
            "isolation_profile": "move-worker",
            "timeout_seconds": 60,
            "headless": True,
            "allowlisted_env_vars": ["PYTHONUTF8"],
        }
        jsonschema.validate(instance=valid_env, schema=schema)

        # Rule 009: injecting concrete model/provider keys must fail
        invalid_env = dict(valid_env, model="gpt-5", provider="openai")
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=invalid_env, schema=schema)


if __name__ == "__main__":
    unittest.main()
