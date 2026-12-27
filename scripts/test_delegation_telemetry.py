#!/usr/bin/env python3
"""Offline unit tests for scripts/delegation_telemetry.py and live caller wiring."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys
import tempfile
import unittest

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


if __name__ == "__main__":
    unittest.main()
