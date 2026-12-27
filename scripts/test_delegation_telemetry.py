#!/usr/bin/env python3
"""Offline unit tests for scripts/delegation_telemetry.py and live caller wiring."""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

import yaml

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import delegation_telemetry  # noqa: E402
import mission_control_dispatch  # noqa: E402
import mission_control_handoff  # noqa: E402
from routing_maintenance import compute_telemetry_digest  # noqa: E402


class TestDelegationTelemetry(unittest.TestCase):
    def test_emit_round_trip_and_routing_maintenance_compat(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rt = Path(td)
            rec = delegation_telemetry.record_delegation_event(
                rt,
                event_id="del_test0001",
                scope="drafting",
                privacy_tier="tier-0-public",
                resource_id="local-worker",
                ms=123,
                valid=True,
                actor="wave-drafter",
                mode="parallel",
                cost_tier="local_owned",
                target="scripts/example.py",
                status="done",
                session_id="S-085",
            )
            self.assertEqual(rec["id"], "del_test0001")
            self.assertTrue(rec["valid"])
            self.assertEqual(rec["actor"], "wave-drafter")

            delegation_telemetry.record_delegation_event(
                rt,
                scope="triage",
                privacy_tier="tier-0-public",
                resource_id="free-ep",
                ms=50,
                valid=False,
                error="HTTP 429 rate limit",
                session_id="S-085",
            )

            digest = compute_telemetry_digest(rt)
            self.assertEqual(digest["telemetry_by_resource"]["local-worker"]["ok"], 1)
            self.assertEqual(digest["telemetry_by_resource"]["free-ep"]["errors_429"], 1)

    def test_check_compliance_states(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rt = Path(td)
            small = delegation_telemetry.check_delegation_compliance(rt, touched_paths=["a.py", "b.py"])
            self.assertEqual(small["status"], "not_required")
            self.assertIsNone(small["advisory"])

            missing = delegation_telemetry.check_delegation_compliance(rt, touched_paths=["a.py", "b.py", "c.py"])
            self.assertEqual(missing["status"], "advisory_missing")
            self.assertIn("0 matching delegation telemetry events", missing["advisory"])

            delegation_telemetry.record_delegation_event(
                rt,
                scope="coding",
                privacy_tier="tier-0-public",
                resource_id="worker-1",
                ms=10,
                valid=True,
                ts="2026-12-27T05:00:00Z",
                session_id="S-085",
            )
            ok = delegation_telemetry.check_delegation_compliance(
                rt,
                touched_paths=["a.py", "b.py", "c.py"],
                since_ts="2026-12-27T04:00:00Z",
                session_id="S-085",
            )
            self.assertEqual(ok["status"], "compliant")
            self.assertEqual(ok["valid_count"], 1)

            stale = delegation_telemetry.check_delegation_compliance(
                rt,
                touched_paths=["a.py", "b.py", "c.py"],
                since_ts="2026-12-27T06:00:00Z",
                session_id="S-085",
            )
            self.assertEqual(stale["status"], "advisory_missing")

    def test_dispatch_complete_emits_telemetry(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            dispatch_dir = Path(td) / "dispatch"
            tasks_dir = dispatch_dir / "tasks"
            receipts_dir = dispatch_dir / "receipts"
            worktrees_dir = dispatch_dir / "worktrees"
            for d in (dispatch_dir, tasks_dir, receipts_dir, worktrees_dir):
                d.mkdir(parents=True, exist_ok=True)

            orig = (
                mission_control_dispatch.DISPATCH_DIR,
                mission_control_dispatch.TASKS_DIR,
                mission_control_dispatch.RECEIPTS_DIR,
                mission_control_dispatch.WORKTREES_DIR,
            )
            mission_control_dispatch.DISPATCH_DIR = dispatch_dir
            mission_control_dispatch.TASKS_DIR = tasks_dir
            mission_control_dispatch.RECEIPTS_DIR = receipts_dir
            mission_control_dispatch.WORKTREES_DIR = worktrees_dir
            try:
                task_id = "task-telemetry01"
                mission_control_dispatch.save_task(
                    {
                        "task_id": task_id,
                        "source_harness": "antigravity",
                        "target_harness": "codex",
                        "tool": "shell",
                        "command": "",
                        "status": "claimed",
                        "created_at": "2026-12-27T05:00:00Z",
                        "claimed_at": "2026-12-27T05:00:01Z",
                        "claimed_by": "codex",
                        "completed_at": None,
                        "worktree": None,
                        "receipt_id": None,
                        "error": None,
                    }
                )
                rc = mission_control_dispatch.cmd_complete(
                    argparse.Namespace(task_id=task_id, reviewer="fresh-reviewer")
                )
                self.assertEqual(rc, 0)
                telemetry_file = dispatch_dir / "routing_telemetry.jsonl"
                self.assertTrue(telemetry_file.is_file())
                rec = json.loads(telemetry_file.read_text(encoding="utf-8").strip())
                self.assertEqual(rec["id"], task_id)
                self.assertEqual(rec["resource_id"], "codex")
                self.assertTrue(rec["valid"])
            finally:
                (
                    mission_control_dispatch.DISPATCH_DIR,
                    mission_control_dispatch.TASKS_DIR,
                    mission_control_dispatch.RECEIPTS_DIR,
                    mission_control_dispatch.WORKTREES_DIR,
                ) = orig

    def test_handoff_returns_delegation_compliance_without_blocking(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "continuity").mkdir(parents=True)
            (root / "workbench" / "outputs").mkdir(parents=True)
            pickup = {
                "current": "mission-control",
                "scope": "Initial",
                "decisions_due": [],
                "return_point": "Here",
                "supersedes": "None",
                "holds": [],
                "sources": {},
            }
            (root / "continuity" / "pickup.yaml").write_text(
                yaml.safe_dump(pickup, sort_keys=False), encoding="utf-8"
            )
            res = mission_control_handoff.create_handoff(
                root=root,
                topic="Telemetry check test",
                harness="antigravity",
                goal="Verify",
                decision="None",
                checkpoint="Testing",
                return_point="Return",
                next_action="Stop",
                compile_snapshot=False,
                dry_run=True,
            )
            self.assertIn("delegation_compliance", res)
            self.assertEqual(res["delegation_compliance"]["status"], "not_required")

    def test_handoff_loads_session_started_at_with_explicit_start_sha(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "continuity" / ".mc-local").mkdir(parents=True)
            (root / "workbench" / "outputs").mkdir(parents=True)
            pickup = {
                "current": "mission-control",
                "scope": "Initial",
                "decisions_due": [],
                "return_point": "Here",
                "supersedes": "None",
                "holds": [],
                "sources": {},
            }
            (root / "continuity" / "pickup.yaml").write_text(
                yaml.safe_dump(pickup, sort_keys=False), encoding="utf-8"
            )
            (root / "continuity" / ".mc-local" / "session-start.json").write_text(
                json.dumps(
                    {
                        "start_sha": "1111111",
                        "started_at": "2026-12-27T05:30:00Z",
                    }
                ),
                encoding="utf-8",
            )
            rt = root / "workbench" / "active" / "dispatch"
            delegation_telemetry.record_delegation_event(
                rt,
                scope="coding",
                privacy_tier="tier-0-public",
                resource_id="worker-1",
                ms=10,
                valid=True,
                ts="2026-12-27T05:00:00Z",
                session_id="S-087",
            )
            with mock.patch.object(
                mission_control_handoff,
                "_git_touched_paths",
                return_value=["a.py", "b.py", "c.py"],
            ), mock.patch.object(
                mission_control_handoff,
                "default_runtime_dir",
                return_value=rt,
            ):
                res = mission_control_handoff.create_handoff(
                    root=root,
                    topic="Explicit start sha",
                    harness="antigravity",
                    goal="Verify since_ts filter",
                    decision="None",
                    checkpoint="Testing",
                    return_point="Return",
                    next_action="Stop",
                    start_sha="2222222",
                    compile_snapshot=False,
                    dry_run=True,
                )
            self.assertEqual(res["start_sha"], "2222222")
            self.assertEqual(res["delegation_compliance"]["status"], "advisory_missing")
            self.assertEqual(res["delegation_compliance"]["event_count"], 0)

    def test_dispatch_complete_emits_optional_cost_tier_and_session_id(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            dispatch_dir = Path(td) / "dispatch"
            tasks_dir = dispatch_dir / "tasks"
            receipts_dir = dispatch_dir / "receipts"
            worktrees_dir = dispatch_dir / "worktrees"
            for d in (dispatch_dir, tasks_dir, receipts_dir, worktrees_dir):
                d.mkdir(parents=True, exist_ok=True)

            orig = (
                mission_control_dispatch.DISPATCH_DIR,
                mission_control_dispatch.TASKS_DIR,
                mission_control_dispatch.RECEIPTS_DIR,
                mission_control_dispatch.WORKTREES_DIR,
            )
            mission_control_dispatch.DISPATCH_DIR = dispatch_dir
            mission_control_dispatch.TASKS_DIR = tasks_dir
            mission_control_dispatch.RECEIPTS_DIR = receipts_dir
            mission_control_dispatch.WORKTREES_DIR = worktrees_dir
            try:
                task_id = "task-telemetry02"
                mission_control_dispatch.save_task(
                    {
                        "task_id": task_id,
                        "source_harness": "antigravity",
                        "target_harness": "codex",
                        "tool": "shell",
                        "command": "",
                        "status": "claimed",
                        "created_at": "2026-12-27T05:00:00Z",
                        "claimed_at": "2026-12-27T05:00:01Z",
                        "claimed_by": "codex",
                        "completed_at": None,
                        "worktree": None,
                        "receipt_id": None,
                        "error": None,
                        "cost_tier": "local_owned",
                        "session_id": "S-087",
                    }
                )
                rc = mission_control_dispatch.cmd_complete(
                    argparse.Namespace(task_id=task_id, reviewer="fresh-reviewer")
                )
                self.assertEqual(rc, 0)
                telemetry_file = dispatch_dir / "routing_telemetry.jsonl"
                rec = json.loads(telemetry_file.read_text(encoding="utf-8").strip())
                self.assertEqual(rec["cost_tier"], "local_owned")
                self.assertEqual(rec["session_id"], "S-087")
            finally:
                (
                    mission_control_dispatch.DISPATCH_DIR,
                    mission_control_dispatch.TASKS_DIR,
                    mission_control_dispatch.RECEIPTS_DIR,
                    mission_control_dispatch.WORKTREES_DIR,
                ) = orig

    def test_dispatch_default_runtime_dir_ignores_env_when_root_explicit(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            explicit_root = Path(td) / "explicit"
            env_override = Path(td) / "global_env"
            with mock.patch.dict(os.environ, {"MOVE_DISPATCH_DIR": str(env_override)}):
                self.assertEqual(
                    mission_control_dispatch.default_runtime_dir(root=explicit_root),
                    explicit_root.resolve() / "workbench" / "active" / "dispatch",
                )
                self.assertEqual(
                    mission_control_dispatch.default_runtime_dir(),
                    env_override,
                )

    def test_telemetry_default_runtime_dir_ignores_env_when_root_explicit(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            explicit_root = Path(td) / "explicit"
            env_override = Path(td) / "global_env"
            with mock.patch.dict(os.environ, {"MOVE_DISPATCH_DIR": str(env_override)}):
                self.assertEqual(
                    delegation_telemetry.default_runtime_dir(root=explicit_root),
                    explicit_root.resolve() / "workbench" / "active" / "dispatch",
                )
                self.assertEqual(
                    delegation_telemetry.default_runtime_dir(),
                    env_override,
                )

    def test_check_compliance_flags_unjustified_paid_non_coding_event(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rt = Path(td)
            delegation_telemetry.record_delegation_event(
                rt,
                scope="bulk_synthesis",
                privacy_tier="tier-0-public",
                resource_id="paid-inline",
                ms=100,
                valid=True,
                cost_tier="paid",
            )
            res = delegation_telemetry.check_delegation_compliance(rt, touched_count=3)
            self.assertEqual(res["status"], "advisory_paid_unjustified")
            self.assertEqual(res["unjustified_paid_count"], 1)
            self.assertIn("cost_justification", res["advisory"])

            rt2 = Path(td) / "justified"
            delegation_telemetry.record_delegation_event(
                rt2,
                scope="bulk_synthesis",
                privacy_tier="tier-0-public",
                resource_id="paid-inline",
                ms=100,
                valid=True,
                cost_tier="paid",
                cost_justification="delegation_overhead_higher",
            )
            res2 = delegation_telemetry.check_delegation_compliance(rt2, touched_count=3)
            self.assertEqual(res2["status"], "compliant")
            self.assertEqual(res2["unjustified_paid_count"], 0)

    def test_check_cli_strict_exits_nonzero_on_unjustified_paid(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rt = Path(td)
            delegation_telemetry.record_delegation_event(
                rt,
                scope="triage",
                privacy_tier="tier-0-public",
                resource_id="paid-inline",
                ms=50,
                valid=True,
                cost_tier="paid",
            )
            rc_advisory = delegation_telemetry.main(
                ["check", "--runtime-dir", str(rt), "--touched-count", "3"]
            )
            rc_strict = delegation_telemetry.main(
                ["check", "--runtime-dir", str(rt), "--touched-count", "3", "--strict"]
            )
            self.assertEqual(rc_advisory, 0)
            self.assertEqual(rc_strict, 1)


if __name__ == "__main__":
    unittest.main()
