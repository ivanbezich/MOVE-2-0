"""Unit tests for scripts/mc_intake.py (2-Stage Intake & Continuation Gate)."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mc_intake  # noqa: E402


class McIntakeTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "continuity" / "items").mkdir(parents=True, exist_ok=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_stage1_pre_workbench_rejected(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            mc_intake.intake_item(
                root=self.root,
                item_id="OI-raw-spark",
                title="Exploratory Raw Spark",
                track="sprint",
                summary="An unshaped idea that belongs in S.E.E.D.",
                next_action="Should be rejected before creation.",
                pre_workbench=True,
                skip_compile=True,
            )
        self.assertIn("seed.py", str(ctx.exception))

    def test_stage2_ops_with_milestone_rejected(self) -> None:
        with self.assertRaises(ValueError):
            mc_intake.intake_item(
                root=self.root,
                item_id="OI-ops-bad",
                title="Ops With Milestone",
                track="ops",
                summary="Continuous ops workflow mistakenly given a milestone.",
                next_action="Remove milestone_id.",
                milestone_id="M16",
                skip_compile=True,
            )

    def test_missing_or_placeholder_summary_or_next_action_rejected(self) -> None:
        with self.assertRaises(ValueError):
            mc_intake.intake_item(
                root=self.root,
                item_id="OI-bad-summary",
                title="Missing Summary",
                track="sprint",
                summary="TBD",
                next_action="Implement the intake CLI.",
                skip_compile=True,
            )
        with self.assertRaises(ValueError):
            mc_intake.intake_item(
                root=self.root,
                item_id="OI-bad-next",
                title="Missing Next Action",
                track="sprint",
                summary="Valid plain-language summary of scope and goal.",
                next_action="TODO",
                skip_compile=True,
            )

    def test_valid_sprint_and_ops_creation(self) -> None:
        res_sprint = mc_intake.intake_item(
            root=self.root,
            item_id="OI-valid-sprint",
            title="Valid Sprint Item",
            track="sprint",
            summary="Concrete finite deliverable scheduled under M16.",
            next_action="Draft blueprint and run unit tests.",
            milestone_id="M16",
            session_id="S-138",
            skip_compile=True,
        )
        p_sprint = Path(res_sprint["item_path"])
        self.assertTrue(p_sprint.is_file())
        loaded = yaml.safe_load(p_sprint.read_text(encoding="utf-8"))
        self.assertEqual(loaded["track"], "sprint")
        self.assertEqual(loaded["milestone_id"], "M16")

        res_ops = mc_intake.intake_item(
            root=self.root,
            item_id="OI-valid-ops",
            title="Valid Operations Item",
            track="ops",
            summary="Recurring operational workflow without sprints or milestones.",
            next_action="Run weekly operational cadence check.",
            session_id="S-138",
            skip_compile=True,
        )
        self.assertTrue(Path(res_ops["item_path"]).is_file())
        events = (self.root / "continuity" / "events.jsonl").read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(events), 2)
        self.assertEqual(json.loads(events[0])["event_type"], "created")
        ops_loaded = yaml.safe_load(Path(res_ops["item_path"]).read_text(encoding="utf-8"))
        self.assertEqual(ops_loaded["domain_lead"], "cap-business-org-architect")

    def test_sizing_gate_blocks_system_wide_fast_track_without_override(self) -> None:
        with self.assertRaises(ValueError) as ctx:
            mc_intake.intake_item(
                root=self.root,
                item_id="OI-sizing-blocked",
                title="System Wide Fast Track",
                track="sprint",
                summary="Changes shared routing across every harness in MOVE.",
                next_action="Run bounded spike or governed blueprint.",
                execution_mode="fast-track",
                impact_scope="system_wide",
                skip_compile=True,
            )
        self.assertIn("Sizing Gate", str(ctx.exception))

        res = mc_intake.intake_item(
            root=self.root,
            item_id="OI-sizing-override",
            title="System Wide Fast Track Override",
            track="sprint",
            summary="Explicitly approved bounded spike with system scope.",
            next_action="Run bounded spike and benchmark outputs.",
            execution_mode="fast-track",
            impact_scope="system_wide",
            allow_system_wide_fast_track=True,
            skip_compile=True,
        )
        self.assertTrue(Path(res["item_path"]).is_file())

    def test_registry_validates_domain_lead_when_present(self) -> None:
        reg_dir = self.root / "capabilities"
        reg_dir.mkdir(parents=True, exist_ok=True)
        (reg_dir / "registry.yaml").write_text(
            yaml.safe_dump(
                {
                    "capabilities": [
                        {"id": "cap-davinci", "status": "active", "role_kind": "captain"},
                        {"id": "cap-ai-systems-engineer", "status": "active", "role_kind": "advisory"},
                    ]
                }
            ),
            encoding="utf-8",
        )
        with self.assertRaises(ValueError) as ctx:
            mc_intake.intake_item(
                root=self.root,
                item_id="OI-bad-lead",
                title="Unknown Domain Lead",
                track="sprint",
                summary="References a non-existent capability ID as lead.",
                next_action="Pick an active capability ID from registry.",
                domain_lead="cap-nonexistent",
                skip_compile=True,
            )
        self.assertIn("Role Routing Gate", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
