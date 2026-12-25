#!/usr/bin/env python3
"""Unit tests for auto-numbered session handoffs (mission_control_handoff.py + mission_control_pickup.py)."""

from __future__ import annotations

import io
from contextlib import redirect_stdout
from pathlib import Path
import sys
import tempfile
import unittest

import yaml

MOVE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MOVE_ROOT / "scripts"))

import mission_control_handoff  # noqa: E402
import mission_control_pickup  # noqa: E402


class TestMcHandoff(unittest.TestCase):
    def _seed_workspace(self, root: Path) -> None:
        (root / "continuity").mkdir(parents=True)
        (root / "workbench" / "outputs").mkdir(parents=True)
        (root / "workbench" / "outputs" / "HANDOFF_prev.md").write_text("# prev\n", encoding="utf-8")
        pickup = {
            "current": "mission-control",
            "scope": "Initial scope",
            "decisions_due": [],
            "return_point": "Initial return point",
            "supersedes": "None",
            "holds": ["No live dispatch."],
            "sources": {"mission-control": "workbench/outputs/HANDOFF_prev.md"},
        }
        (root / "continuity" / "pickup.yaml").write_text(yaml.safe_dump(pickup, sort_keys=False), encoding="utf-8")

    def test_dry_run_does_not_write(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_workspace(root)
            res = mission_control_handoff.create_handoff(
                root=root,
                topic="Dry run test",
                harness="antigravity",
                goal="Verify dry run",
                decision="None",
                checkpoint="Testing",
                return_point="Return here",
                next_action="Stop",
                compile_snapshot=False,
                dry_run=True,
            )
            self.assertEqual(res["session_id"], "S-001")
            self.assertFalse((root / res["handoff_rel"]).exists())
            idx = yaml.safe_load((root / "continuity" / "pickup.yaml").read_text(encoding="utf-8"))
            self.assertNotIn("session_count", idx)

    def test_monotonic_increment_and_preserves_sources(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_workspace(root)
            r1 = mission_control_handoff.create_handoff(
                root=root,
                topic="First topic",
                harness="antigravity",
                goal="G1",
                decision="D1",
                checkpoint="C1",
                return_point="RP1",
                next_action="NA1",
                compile_snapshot=False,
            )
            self.assertEqual(r1["session_id"], "S-001")
            self.assertTrue((root / r1["handoff_rel"]).is_file())
            text1 = (root / r1["handoff_rel"]).read_text(encoding="utf-8")
            self.assertIn('previous_handoff: "workbench/outputs/HANDOFF_prev.md"', text1)

            r2 = mission_control_handoff.create_handoff(
                root=root,
                topic="Second topic",
                harness="hermes",
                goal="G2",
                decision="D2",
                checkpoint="C2",
                return_point="RP2",
                next_action="NA2",
                compile_snapshot=False,
            )
            self.assertEqual(r2["session_id"], "S-002")
            idx = yaml.safe_load((root / "continuity" / "pickup.yaml").read_text(encoding="utf-8"))
            self.assertEqual(idx["session_count"], 2)
            self.assertEqual(idx["latest_session"], "S-002")
            self.assertEqual(idx["last_harness"], "hermes")
            self.assertEqual(idx["current"], "session-s-002")
            self.assertIn("mission-control", idx["sources"])
            self.assertIn("session-s-001", idx["sources"])
            self.assertIn("session-s-002", idx["sources"])
            self.assertEqual(idx["holds"], ["No live dispatch."])

    def test_pickup_report_shows_session_count_when_present(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_workspace(root)
            mission_control_handoff.create_handoff(
                root=root,
                topic="Report check",
                harness="codex",
                goal="G",
                decision="D",
                checkpoint="C",
                return_point="RP",
                next_action="NA",
                compile_snapshot=False,
            )
            idx = yaml.safe_load((root / "continuity" / "pickup.yaml").read_text(encoding="utf-8"))
            snapshot = {
                "anchored_sha": "abc1234",
                "needs_ivan_queue": [],
                "items": [],
                "active_leases": [],
                "pickup": {
                    "closure_gaps": {},
                    "ledger_conflicts": [],
                    "versions": {"sources": {k: "ok" for k in idx["sources"]}, "decisions": {}, "receipts": {}},
                },
            }
            state = {"as_of_checkpoint": "RECEIPT_TEST.md", "gate_status": "CLOSED", "approved_decisions": []}
            buf = io.StringIO()
            with redirect_stdout(buf):
                mission_control_pickup.report(root, snapshot, state, idx, None)
            out = buf.getvalue()
            self.assertIn("Session: S-001 (last closed by codex) | Next: S-002", out)


if __name__ == "__main__":
    unittest.main()
