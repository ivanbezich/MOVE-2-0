#!/usr/bin/env python3
"""Unit tests for Stage 3.5 Quarantine Exit-Seal, dashboard summary, and review_waiver."""

from __future__ import annotations

import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import jsonschema
import yaml

MOVE_ROOT = Path(__file__).resolve().parent.parent
SEAL_SCHEMA_PATH = MOVE_ROOT / "config" / "schema" / "quarantine-seal.schema.json"
sys.path.insert(0, str(MOVE_ROOT / "scripts"))

import compile_mission_control  # noqa: E402
import mission_control_handoff  # noqa: E402
import mission_control_pickup  # noqa: E402
import mission_control_ranker  # noqa: E402


def _git(root: Path, *args: str) -> str:
    return subprocess.check_output(
        ["git", "-C", str(root), *args],
        stderr=subprocess.DEVNULL,
        text=True,
    ).strip()


class TestMcQuarantine(unittest.TestCase):
    def _seed_workspace(self, root: Path, *, with_git: bool = False) -> None:
        (root / "continuity" / "items").mkdir(parents=True)
        (root / "continuity" / "receipts").mkdir(parents=True)
        (root / "continuity" / "views").mkdir(parents=True)
        (root / "workbench" / "outputs").mkdir(parents=True)
        (root / "workbench" / "outputs" / "HANDOFF_prev.md").write_text("# prev\n", encoding="utf-8")
        (root / "continuity" / "events.jsonl").write_text("", encoding="utf-8")
        (root / "continuity" / "current-state.yaml").write_text(
            yaml.safe_dump({"as_of_checkpoint": "RECEIPT_test.md", "gate_status": "GATE_2_APPROVED"}),
            encoding="utf-8",
        )
        pickup = {
            "current": "mission-control",
            "scope": "Quarantine test scope",
            "decisions_due": [],
            "return_point": "Return point",
            "supersedes": "None",
            "holds": [],
            "sources": {"mission-control": "workbench/outputs/HANDOFF_prev.md"},
        }
        (root / "continuity" / "pickup.yaml").write_text(yaml.safe_dump(pickup, sort_keys=False), encoding="utf-8")
        if with_git:
            _git(root, "init")
            _git(root, "config", "user.email", "test@move.local")
            _git(root, "config", "user.name", "MOVE Test")
            _git(root, "add", ".")
            _git(root, "commit", "-m", "init")

    def test_init_and_seal_with_git_diff(self) -> None:
        seal_schema = json.loads(
            (MOVE_ROOT / "config" / "schema" / "quarantine-seal.schema.json").read_text(encoding="utf-8")
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_workspace(root, with_git=True)
            init_info = mission_control_handoff.init_session(root=root, harness="antigravity")
            start_file = root / "continuity" / ".mc-local" / "session-start.json"
            self.assertTrue(start_file.is_file())
            start_sha = init_info["start_sha"]

            # Make a real commit so start_sha != end_sha
            (root / "foo.txt").write_text("hello\n", encoding="utf-8")
            _git(root, "add", "foo.txt")
            _git(root, "commit", "-m", "add foo")

            res = mission_control_handoff.create_handoff(
                root=root,
                topic="Quarantine git diff test",
                harness="antigravity",
                goal="Verify seal",
                decision="None",
                checkpoint="Testing",
                return_point="Return",
                next_action="Stop",
                execution_mode="fast-track",
                candidate_paths=["workbench/inbox/CANDIDATE_1.md"],
                compile_snapshot=False,
            )
            seal_path = Path(res["seal_path"])
            self.assertTrue(seal_path.is_file())
            seal = json.loads(seal_path.read_text(encoding="utf-8"))
            jsonschema.validate(instance=seal, schema=seal_schema)
            self.assertEqual(seal["start_sha"], start_sha)
            self.assertNotEqual(seal["start_sha"], seal["end_sha"])
            self.assertEqual(seal["touched_paths"], ["foo.txt"])
            self.assertEqual(seal["execution_mode"], "fast-track")
            self.assertEqual(seal["harvest_status"], "pending_audit")
            self.assertEqual(seal["candidate_paths"], ["workbench/inbox/CANDIDATE_1.md"])

    def test_noop_session_sets_harvest_status_none_unless_candidates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_workspace(root, with_git=True)
            mission_control_handoff.init_session(root=root, harness="hermes")
            r_noop = mission_control_handoff.create_handoff(
                root=root,
                topic="Pure Q&A",
                harness="hermes",
                goal="G",
                decision="D",
                checkpoint="C",
                return_point="RP",
                next_action="NA",
                execution_mode="exploratory",
                compile_snapshot=False,
            )
            seal_noop = json.loads(Path(r_noop["seal_path"]).read_text(encoding="utf-8"))
            self.assertEqual(seal_noop["start_sha"], seal_noop["end_sha"])
            self.assertEqual(seal_noop["harvest_status"], "none")

            r_cand = mission_control_handoff.create_handoff(
                root=root,
                topic="Q&A with candidate",
                harness="hermes",
                goal="G",
                decision="D",
                checkpoint="C",
                return_point="RP",
                next_action="NA",
                candidate_paths=["workbench/inbox/note.md"],
                compile_snapshot=False,
            )
            seal_cand = json.loads(Path(r_cand["seal_path"]).read_text(encoding="utf-8"))
            self.assertEqual(seal_cand["harvest_status"], "pending_audit")

    def test_diff_only_without_candidates_is_none_and_auto_discovers_lesson(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_workspace(root, with_git=True)
            seal_schema = json.loads(SEAL_SCHEMA_PATH.read_text(encoding="utf-8"))
            mission_control_handoff.init_session(root=root, harness="antigravity")
            (root / "changed.txt").write_text("v2\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(root), "add", "changed.txt"], check=True)
            subprocess.run(["git", "-C", str(root), "commit", "-m", "change"], check=True, stdout=subprocess.DEVNULL)

            # No candidate notes and no lesson_signal -> "none" (no false pending_audit)
            r_clean = mission_control_handoff.create_handoff(
                root=root,
                topic="Routine diff without lessons",
                harness="antigravity",
                goal="G",
                decision="D",
                checkpoint="C",
                return_point="RP",
                next_action="NA",
                compile_snapshot=False,
            )
            seal_clean = json.loads(Path(r_clean["seal_path"]).read_text(encoding="utf-8"))
            jsonschema.validate(instance=seal_clean, schema=seal_schema)
            self.assertEqual(seal_clean["harvest_status"], "none")
            self.assertFalse(seal_clean["lesson_signal"])

            # Stage a lesson note in workbench/inbox/ -> auto-discovered & pending_audit
            inbox = root / "workbench" / "inbox"
            inbox.mkdir(parents=True, exist_ok=True)
            (inbox / "2026-12-29-lesson-quoting.md").write_text("trap: powershell quoting\n", encoding="utf-8")
            r_auto = mission_control_handoff.create_handoff(
                root=root,
                topic="Session with staged lesson",
                harness="antigravity",
                goal="G",
                decision="D",
                checkpoint="C",
                return_point="RP",
                next_action="NA",
                method_trace={"method": "BIND", "deviations": "none", "lesson": "quote with here-string"},
                compile_snapshot=False,
            )
            seal_auto = json.loads(Path(r_auto["seal_path"]).read_text(encoding="utf-8"))
            jsonschema.validate(instance=seal_auto, schema=seal_schema)
            self.assertEqual(seal_auto["harvest_status"], "pending_audit")
            self.assertTrue(seal_auto["lesson_signal"])
            self.assertIn("workbench/inbox/2026-12-29-lesson-quoting.md", seal_auto["candidate_paths"])
            self.assertEqual(seal_auto["method_trace"]["lesson"], "quote with here-string")

    def test_dashboard_and_pickup_quarantine_advisory_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_workspace(root, with_git=False)
            # Create 2 pending_audit seals -> no advisory
            for i in range(1, 3):
                mission_control_handoff.create_handoff(
                    root=root,
                    topic=f"Pending {i}",
                    harness="antigravity",
                    goal="G",
                    decision="D",
                    checkpoint="C",
                    return_point="RP",
                    next_action="NA",
                    harvest_status="pending_audit",
                    compile_snapshot=False,
                )
            snap2 = compile_mission_control.build_snapshot(root)
            self.assertEqual(snap2["quarantine_summary"]["pending_audit_count"], 2)
            self.assertIsNone(snap2["quarantine_summary"]["advisory"])

            # Create 3rd pending_audit seal -> advisory triggers
            mission_control_handoff.create_handoff(
                root=root,
                topic="Pending 3",
                harness="hermes",
                goal="G",
                decision="D",
                checkpoint="C",
                return_point="RP",
                next_action="NA",
                harvest_status="pending_audit",
                compile_snapshot=False,
            )
            snap3 = compile_mission_control.build_snapshot(root)
            self.assertEqual(snap3["quarantine_summary"]["pending_audit_count"], 3)
            self.assertIsNotNone(snap3["quarantine_summary"]["advisory"])

            state = yaml.safe_load((root / "continuity" / "current-state.yaml").read_text(encoding="utf-8"))
            idx = yaml.safe_load((root / "continuity" / "pickup.yaml").read_text(encoding="utf-8"))
            payload = mission_control_ranker.build_dashboard_payload(snap3, current_state=state, pickup_index=idx, top=5)
            self.assertEqual(payload["quarantine_summary"]["pending_audit_count"], 3)
            md = mission_control_ranker.render_dashboard_md(payload, top=5)
            self.assertIn("Harvest Advisory:", md)
            self.assertIn("S-001", md)

            (root / "continuity" / "views" / "mission-control-snapshot.json").write_text(
                json.dumps(snap3, indent=2), encoding="utf-8"
            )
            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = mission_control_pickup.report(root, snap3, state, idx, None)
            self.assertEqual(rc, 0)
            out = buf.getvalue()
            self.assertIn("Quarantine: 3 pending_audit", out)
            self.assertIn("ADVISORY:", out)

    def test_dec06_waiver_honored_on_closed_work_item(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_workspace(root, with_git=False)
            item = {
                "item_id": "OI-waived-test",
                "layer": "layer-1",
                "workspace_id": "move",
                "plane": "engine",
                "privacy_tier": "tier-0-public",
                "title": "Waived fast-track item",
                "lane": "done",
                "phase": "EVOLVE",
                "gate_status": "CLOSED",
                "wip_weight": 0,
                "accountable_role": "davinci",
                "needs_ivan": False,
                "builder_session_id": "S-001",
                "reviewer_session_id": "S-001",
                "dec06_waiver": "commander-approved",  # plain-language: allow-code
                "execution_mode": "fast-track",
                "blueprint_ref": None,
                "receipt_ref": None,
                "depends_on": [],
                "updated_at": "2026-12-22T00:00:00Z",
                "version": 1,
            }
            (root / "continuity" / "items" / "OI-waived-test.yaml").write_text(
                yaml.safe_dump(item, sort_keys=False), encoding="utf-8"
            )
            snap = compile_mission_control.build_snapshot(root)
            self.assertEqual(snap["health_checks"]["review_violations"], [])
            self.assertEqual(snap["health_checks"]["dec06_violations"], [])  # plain-language: allow-code

    def test_seal_falls_back_to_previous_seal_end_sha_without_init(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_workspace(root, with_git=True)
            r1 = mission_control_handoff.create_handoff(
                root=root,
                topic="First session",
                harness="antigravity",
                goal="G1",
                decision="D1",
                checkpoint="C1",
                return_point="RP1",
                next_action="NA1",
                compile_snapshot=False,
            )
            prev_end_sha = r1["end_sha"]

            (root / "docs").mkdir(parents=True, exist_ok=True)
            (root / "docs" / "committed.md").write_text("committed\n", encoding="utf-8")
            _git(root, "add", "docs/committed.md")
            _git(root, "commit", "-m", "commit without init")

            r2 = mission_control_handoff.create_handoff(
                root=root,
                topic="Second session without init",
                harness="hermes",
                goal="G2",
                decision="D2",
                checkpoint="C2",
                return_point="RP2",
                next_action="NA2",
                compile_snapshot=False,
            )
            seal2 = json.loads(Path(r2["seal_path"]).read_text(encoding="utf-8"))
            self.assertEqual(seal2["start_sha"], prev_end_sha)
            self.assertIn("docs/committed.md", seal2["touched_paths"])
            self.assertEqual(seal2["harvest_status"], "none")

    def test_seal_detects_uncommitted_tracked_and_governed_untracked_changes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs").mkdir(parents=True, exist_ok=True)
            (root / "docs" / "note.md").write_text("v1\n", encoding="utf-8")
            self._seed_workspace(root, with_git=True)

            (root / "docs" / "note.md").write_text("v2\n", encoding="utf-8")
            (root / "capabilities" / "skills" / "demo").mkdir(parents=True, exist_ok=True)
            (root / "capabilities" / "skills" / "demo" / "SKILL.md").write_text("# demo\n", encoding="utf-8")

            res = mission_control_handoff.create_handoff(
                root=root,
                topic="Uncommitted changes",
                harness="hermes",
                goal="G",
                decision="D",
                checkpoint="C",
                return_point="RP",
                next_action="NA",
                compile_snapshot=False,
            )
            seal = json.loads(Path(res["seal_path"]).read_text(encoding="utf-8"))
            self.assertEqual(seal["touched_paths"], ["capabilities/skills/demo/SKILL.md", "docs/note.md"])
            self.assertEqual(seal["harvest_status"], "none")

    def test_seal_ignores_workbench_untracked_and_continuity_bookkeeping(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._seed_workspace(root, with_git=True)

            (root / "workbench" / "active").mkdir(parents=True, exist_ok=True)
            (root / "workbench" / "active" / "scratch.md").write_text("scratch\n", encoding="utf-8")

            res = mission_control_handoff.create_handoff(
                root=root,
                topic="Scratch only",
                harness="antigravity",
                goal="G",
                decision="D",
                checkpoint="C",
                return_point="RP",
                next_action="NA",
                compile_snapshot=False,
            )
            seal = json.loads(Path(res["seal_path"]).read_text(encoding="utf-8"))
            self.assertEqual(seal["touched_paths"], [])
            self.assertEqual(seal["harvest_status"], "none")


if __name__ == "__main__":
    unittest.main()
