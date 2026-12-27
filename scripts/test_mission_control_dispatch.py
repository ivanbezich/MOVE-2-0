#!/usr/bin/env python3
"""Unit tests for scripts/mission_control_dispatch.py (M13.2 Cross-Harness Dispatch Bridge)."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
MOVE_ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import mission_control_dispatch  # noqa: E402


def run_dispatch(argv: list[str]) -> subprocess.CompletedProcess:
    env = dict(os.environ)
    env["MOVE_DISPATCH_DIR"] = str(mission_control_dispatch.DISPATCH_DIR)
    return subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "mission_control_dispatch.py")] + argv,
        capture_output=True,
        text=True,
        env=env,
    )


class DispatchTempDirs(unittest.TestCase):
    """Base class that redirects dispatch storage to a temp directory."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self._tmp.name)
        self.dispatch_dir = self.tmp_path / "dispatch"
        self.tasks_dir = self.dispatch_dir / "tasks"
        self.receipts_dir = self.dispatch_dir / "receipts"
        self.worktrees_dir = self.dispatch_dir / "worktrees"
        for d in (self.dispatch_dir, self.tasks_dir, self.receipts_dir, self.worktrees_dir):
            d.mkdir(parents=True, exist_ok=True)

        self._orig_dirs = (
            mission_control_dispatch.DISPATCH_DIR,
            mission_control_dispatch.TASKS_DIR,
            mission_control_dispatch.RECEIPTS_DIR,
            mission_control_dispatch.WORKTREES_DIR,
        )
        mission_control_dispatch.DISPATCH_DIR = self.dispatch_dir
        mission_control_dispatch.TASKS_DIR = self.tasks_dir
        mission_control_dispatch.RECEIPTS_DIR = self.receipts_dir
        mission_control_dispatch.WORKTREES_DIR = self.worktrees_dir

    def tearDown(self) -> None:
        (
            mission_control_dispatch.DISPATCH_DIR,
            mission_control_dispatch.TASKS_DIR,
            mission_control_dispatch.RECEIPTS_DIR,
            mission_control_dispatch.WORKTREES_DIR,
        ) = self._orig_dirs
        self._tmp.cleanup()

    def load_task(self, task_id: str) -> dict:
        path = self.tasks_dir / f"{task_id}.json"
        self.assertTrue(path.is_file(), f"task file missing: {path}")
        return json.loads(path.read_text(encoding="utf-8"))

    def load_receipt(self, receipt_id: str) -> dict:
        path = self.receipts_dir / f"{receipt_id}.json"
        self.assertTrue(path.is_file(), f"receipt file missing: {path}")
        return json.loads(path.read_text(encoding="utf-8"))


class TestEnqueueClaimComplete(DispatchTempDirs):
    """Full enqueue -> claim -> complete lifecycle with Independent Implementation Review receipt."""

    def test_enqueue_creates_pending_task(self) -> None:
        res = run_dispatch(
            ["enqueue", "--source", "hermes", "--target", "antigravity", "--tool", "shell", "--arg", "echo hello"]
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        task_id = data["task_id"]
        task = self.load_task(task_id)
        self.assertEqual(task["status"], "pending")
        self.assertEqual(task["source_harness"], "hermes")
        self.assertEqual(task["target_harness"], "antigravity")
        self.assertEqual(task["tool"], "shell")
        self.assertEqual(task["command"], "echo hello")
        self.assertIsNone(task["receipt_id"])

    def test_claim_transitions_pending_to_claimed(self) -> None:
        enq = run_dispatch(
            ["enqueue", "--source", "hermes", "--target", "antigravity", "--tool", "shell", "--arg", "echo x"]
        )
        task_id = json.loads(enq.stdout)["task_id"]

        res = run_dispatch(["claim", "--task-id", task_id, "--target", "antigravity"])
        self.assertEqual(res.returncode, 0, res.stderr)
        task = self.load_task(task_id)
        self.assertEqual(task["status"], "claimed")
        self.assertEqual(task["claimed_by"], "antigravity")
        self.assertIsNotNone(task["claimed_at"])

    def test_complete_generates_dec06_receipt(self) -> None:
        enq = run_dispatch(
            ["enqueue", "--source", "hermes", "--target", "antigravity", "--tool", "shell", "--arg", "echo done"]
        )
        task_id = json.loads(enq.stdout)["task_id"]
        run_dispatch(["claim", "--task-id", task_id, "--target", "antigravity"])

        res = run_dispatch(["complete", "--task-id", task_id, "--reviewer", "ivan"])
        self.assertEqual(res.returncode, 0, res.stderr)
        receipt = json.loads(res.stdout)

        # Independent Implementation Review fields
        self.assertIn("receipt_id", receipt)
        self.assertEqual(receipt["task_id"], task_id)
        self.assertEqual(receipt["builder_harness"], "antigravity")
        self.assertEqual(receipt["reviewer"], "ivan")
        self.assertEqual(receipt["status"], "approved")
        self.assertIsNotNone(receipt["reviewed_at"])

        # Task updated with receipt
        task = self.load_task(task_id)
        self.assertEqual(task["status"], "completed")
        self.assertEqual(task["receipt_id"], receipt["receipt_id"])
        self.assertEqual(task["stdout"].strip(), "done")
        self.assertEqual(task["exit_code"], 0)

    def test_complete_reviewer_equals_builder_is_review_violation(self) -> None:
        enq = run_dispatch(
            ["enqueue", "--source", "hermes", "--target", "antigravity", "--tool", "shell", "--arg", "echo x"]
        )
        task_id = json.loads(enq.stdout)["task_id"]
        run_dispatch(["claim", "--task-id", task_id, "--target", "antigravity"])

        res = run_dispatch(["complete", "--task-id", task_id, "--reviewer", "antigravity"])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("INDEPENDENT_REVIEW_VIOLATION", res.stderr)

    def test_complete_pending_task_fails(self) -> None:
        enq = run_dispatch(
            ["enqueue", "--source", "hermes", "--target", "antigravity", "--tool", "shell", "--arg", "echo x"]
        )
        task_id = json.loads(enq.stdout)["task_id"]
        # No claim — still pending
        res = run_dispatch(["complete", "--task-id", task_id, "--reviewer", "ivan"])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("TASK_NOT_CLAIMABLE", res.stderr)

    def test_claim_non_pending_task_fails(self) -> None:
        enq = run_dispatch(
            ["enqueue", "--source", "hermes", "--target", "antigravity", "--tool", "shell", "--arg", "echo x"]
        )
        task_id = json.loads(enq.stdout)["task_id"]
        run_dispatch(["claim", "--task-id", task_id, "--target", "antigravity"])
        run_dispatch(["complete", "--task-id", task_id, "--reviewer", "ivan"])

        res = run_dispatch(["claim", "--task-id", task_id, "--target", "antigravity"])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("TASK_NOT_PENDING", res.stderr)

    def test_target_mismatch_on_claim_fails(self) -> None:
        enq = run_dispatch(
            ["enqueue", "--source", "hermes", "--target", "antigravity", "--tool", "shell", "--arg", "echo x"]
        )
        task_id = json.loads(enq.stdout)["task_id"]
        res = run_dispatch(["claim", "--task-id", task_id, "--target", "hermes"])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("TARGET_MISMATCH", res.stderr)


class TestListReceiptStatus(DispatchTempDirs):
    """List, receipt, and status subcommands."""

    def test_list_returns_enqueued_tasks(self) -> None:
        run_dispatch(
            ["enqueue", "--source", "hermes", "--target", "antigravity", "--tool", "shell", "--arg", "echo a"]
        )
        run_dispatch(
            ["enqueue", "--source", "antigravity", "--target", "hermes", "--tool", "shell", "--arg", "echo b"]
        )
        res = run_dispatch(["list"])
        self.assertEqual(res.returncode, 0, res.stderr)
        tasks = json.loads(res.stdout)
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0]["status"], "pending")

    def test_list_filters_by_status(self) -> None:
        run_dispatch(
            ["enqueue", "--source", "hermes", "--target", "antigravity", "--tool", "shell", "--arg", "echo a"]
        )
        res = run_dispatch(["list", "--status", "completed"])
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertEqual(json.loads(res.stdout), [])

    def test_status_returns_task_state(self) -> None:
        enq = run_dispatch(
            ["enqueue", "--source", "hermes", "--target", "antigravity", "--tool", "shell", "--arg", "echo a"]
        )
        task_id = json.loads(enq.stdout)["task_id"]
        res = run_dispatch(["status", "--task-id", task_id])
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["task_id"], task_id)
        self.assertEqual(data["status"], "pending")

    def test_receipt_returns_dec06_receipt(self) -> None:
        enq = run_dispatch(
            ["enqueue", "--source", "hermes", "--target", "antigravity", "--tool", "shell", "--arg", "echo receipt"]
        )
        task_id = json.loads(enq.stdout)["task_id"]
        run_dispatch(["claim", "--task-id", task_id, "--target", "antigravity"])
        run_dispatch(["complete", "--task-id", task_id, "--reviewer", "ivan"])

        res = run_dispatch(["receipt", "--task-id", task_id])
        self.assertEqual(res.returncode, 0, res.stderr)
        receipt = json.loads(res.stdout)
        self.assertEqual(receipt["task_id"], task_id)
        self.assertEqual(receipt["builder_harness"], "antigravity")
        self.assertEqual(receipt["reviewer"], "ivan")

    def test_task_not_found(self) -> None:
        res = run_dispatch(["status", "--task-id", "task-doesnotexist"])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("TASK_NOT_FOUND", res.stderr)

    def test_receipt_for_uncompleted_task_fails(self) -> None:
        enq = run_dispatch(
            ["enqueue", "--source", "hermes", "--target", "antigravity", "--tool", "shell", "--arg", "echo x"]
        )
        task_id = json.loads(enq.stdout)["task_id"]
        res = run_dispatch(["receipt", "--task-id", task_id])
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("NO_RECEIPT", res.stderr)


class TestDispatchModuleFunctions(DispatchTempDirs):
    """Direct module function tests with monkeypatched directories."""

    def test_utc_iso_format(self) -> None:
        dt = mission_control_dispatch.utc_now()
        iso = mission_control_dispatch.utc_iso(dt)
        self.assertRegex(iso, r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")

    def test_save_and_load_task_roundtrip(self) -> None:
        task = {
            "task_id": "task-test123",
            "source_harness": "hermes",
            "target_harness": "antigravity",
            "tool": "shell",
            "command": "echo hi",
            "status": "pending",
            "created_at": mission_control_dispatch.utc_iso(mission_control_dispatch.utc_now()),
            "claimed_at": None,
            "claimed_by": None,
            "completed_at": None,
            "worktree": None,
            "receipt_id": None,
            "error": None,
        }
        mission_control_dispatch.save_task(task)
        loaded = mission_control_dispatch.load_task("task-test123")
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded["task_id"], "task-test123")
        self.assertEqual(loaded["status"], "pending")

    def test_load_missing_task_returns_none(self) -> None:
        self.assertIsNone(mission_control_dispatch.load_task("task-missing"))

    def test_receipt_save_and_load_roundtrip(self) -> None:
        receipt = {
            "receipt_id": "rcv-test123",
            "task_id": "task-test123",
            "builder_harness": "antigravity",
            "reviewer": "ivan",
            "reviewed_at": mission_control_dispatch.utc_iso(mission_control_dispatch.utc_now()),
            "status": "approved",
            "worktree": None,
            "command": "echo hi",
            "stdout": "hi",
            "stderr": "",
            "exit_code": 0,
            "error": None,
        }
        mission_control_dispatch.save_receipt(receipt)
        loaded = mission_control_dispatch.load_receipt("rcv-test123")
        self.assertIsNotNone(loaded)
        self.assertEqual(loaded["receipt_id"], "rcv-test123")
        self.assertEqual(loaded["status"], "approved")


if __name__ == "__main__":
    unittest.main()
