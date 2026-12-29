#!/usr/bin/env python3
"""Unit tests for auto-numbered session handoffs (mission_control_handoff.py + mission_control_pickup.py)."""

from __future__ import annotations

import io
import json
import subprocess
from contextlib import redirect_stderr, redirect_stdout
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

    def _init_git_repo_with_three_files(self, root: Path) -> None:
        def _git(*args: str) -> None:
            subprocess.run(["git", "-C", str(root), *args], check=True, capture_output=True, text=True)

        _git("init")
        _git("config", "user.email", "test@example.com")
        _git("config", "user.name", "Test User")
        (root / "scripts").mkdir(parents=True, exist_ok=True)
        for name in ("a.py", "b.py", "c.py"):
            (root / "scripts" / name).write_text("x = 1\n", encoding="utf-8")
        _git("add", ".")
        _git("commit", "-m", "init")
        for name in ("a.py", "b.py", "c.py"):
            (root / "scripts" / name).write_text("x = 2\n", encoding="utf-8")

    def test_strict_delegation_exits_1_on_advisory_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_workspace(root)
            self._init_git_repo_with_three_files(root)
            base_args = [
                "--root", str(root),
                "--harness", "antigravity",
                "--topic", "Strict delegation check",
                "--goal", "G",
                "--decision", "D",
                "--checkpoint", "C",
                "--return-point", "RP",
                "--next-action", "NA",
                "--no-compile",
                "--no-seal",
                "--dry-run",
            ]
            # Default behavior remains advisory (exit 0)
            out_adv = io.StringIO()
            err_adv = io.StringIO()
            with redirect_stdout(out_adv), redirect_stderr(err_adv):
                rc_adv = mission_control_handoff.main(base_args)
            self.assertEqual(rc_adv, 0)
            self.assertIn("ADVISORY [delegation_compliance=advisory_missing]", out_adv.getvalue())
            self.assertEqual(err_adv.getvalue(), "")

            # --strict-delegation exits 1 with explicit stderr error
            out_strict = io.StringIO()
            err_strict = io.StringIO()
            with redirect_stdout(out_strict), redirect_stderr(err_strict):
                rc_strict = mission_control_handoff.main(base_args + ["--strict-delegation"])
            self.assertEqual(rc_strict, 1)
            self.assertIn("ERROR [delegation_compliance=advisory_missing]", err_strict.getvalue())

    def test_strict_delegation_exits_1_on_advisory_paid_unjustified(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_workspace(root)
            self._init_git_repo_with_three_files(root)
            rt = root / "workbench" / "active" / "dispatch"
            rt.mkdir(parents=True, exist_ok=True)
            event = {
                "id": "del_paid_1",
                "ts": "2026-12-27T06:00:00Z",
                "scope": "triage",
                "privacy_tier": "tier-0-public",
                "resource_id": "res-paid",
                "ms": 100,
                "valid": True,
                "cost_tier": "paid",
            }
            (rt / "routing_telemetry.jsonl").write_text(json.dumps(event) + "\n", encoding="utf-8")

            out_strict = io.StringIO()
            err_strict = io.StringIO()
            with redirect_stdout(out_strict), redirect_stderr(err_strict):
                rc = mission_control_handoff.main([
                    "--root", str(root),
                    "--harness", "antigravity",
                    "--topic", "Strict paid check",
                    "--goal", "G",
                    "--decision", "D",
                    "--checkpoint", "C",
                    "--return-point", "RP",
                    "--next-action", "NA",
                    "--no-compile",
                    "--no-seal",
                    "--dry-run",
                    "--strict-delegation",
                ])
            self.assertEqual(rc, 1)
            self.assertIn("ERROR [delegation_compliance=advisory_paid_unjustified]", err_strict.getvalue())

    def test_closeout_auto_sweep_strict_opt_in_and_collisions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_workspace(root)
            inbox = root / "workbench" / "inbox"
            (inbox / "nested").mkdir(parents=True)
            (inbox / "ai-bus").mkdir(parents=True)
            archive = root / "workbench" / "outputs" / "archive"
            archive.mkdir(parents=True, exist_ok=True)

            # Should be swept: frontmatter CLOSED, YAML promoted, JSON superseded
            (inbox / "closed_doc.md").write_text("---\nstatus: CLOSED\n---\n# Done\n", encoding="utf-8")
            (inbox / "nested" / "promoted_item.yaml").write_text("status: promoted\ntitle: P\n", encoding="utf-8")
            (inbox / "superseded_item.json").write_text(json.dumps({"status": "superseded"}), encoding="utf-8")

            # Pre-existing collision in archive
            (archive / "closed_doc.md").write_text("existing", encoding="utf-8")

            # Should NOT be swept: open, draft, no status, prose-only mention, ai-bus
            (inbox / "open_item.md").write_text("---\nstatus: open\n---\n# Open\n", encoding="utf-8")
            (inbox / "draft_item.yaml").write_text("status: draft\n", encoding="utf-8")
            (inbox / "prose_only.md").write_text("# Note\n\nstatus: CLOSED\n", encoding="utf-8")
            (inbox / "ai-bus" / "staged.json").write_text(json.dumps({"status": "closed"}), encoding="utf-8")

            # Dry-run previews without moving
            dry = mission_control_handoff.create_handoff(
                root=root,
                topic="Dry sweep",
                harness="antigravity",
                goal="G",
                decision="D",
                checkpoint="C",
                return_point="RP",
                next_action="NA",
                compile_snapshot=False,
                dry_run=True,
            )
            self.assertEqual(len(dry["swept_inbox_files"]), 3)
            self.assertTrue((inbox / "closed_doc.md").is_file())

            # no-sweep skips moving
            no_sweep = mission_control_handoff.create_handoff(
                root=root,
                topic="No sweep",
                harness="antigravity",
                goal="G",
                decision="D",
                checkpoint="C",
                return_point="RP",
                next_action="NA",
                compile_snapshot=False,
                sweep_inbox=False,
            )
            self.assertEqual(no_sweep["swept_inbox_files"], [])
            self.assertTrue((inbox / "closed_doc.md").is_file())

            # Real sweep moves only the 3 eligible files and prunes empty nested dir
            res = mission_control_handoff.create_handoff(
                root=root,
                topic="Real sweep",
                harness="antigravity",
                goal="G",
                decision="D",
                checkpoint="C",
                return_point="RP",
                next_action="NA",
                compile_snapshot=False,
            )
            self.assertEqual(len(res["swept_inbox_files"]), 3)
            self.assertFalse((inbox / "closed_doc.md").exists())
            self.assertFalse((inbox / "nested").exists())
            self.assertFalse((inbox / "superseded_item.json").exists())

            self.assertTrue((archive / "closed_doc_2.md").is_file())
            self.assertTrue((archive / "nested" / "promoted_item.yaml").is_file())
            self.assertTrue((archive / "superseded_item.json").is_file())

            self.assertTrue((inbox / "open_item.md").is_file())
            self.assertTrue((inbox / "draft_item.yaml").is_file())
            self.assertTrue((inbox / "prose_only.md").is_file())
            self.assertTrue((inbox / "ai-bus" / "staged.json").is_file())


if __name__ == "__main__":
    unittest.main()
