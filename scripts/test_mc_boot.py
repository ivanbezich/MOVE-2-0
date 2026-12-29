"""Unit tests for scripts/mc_boot.py and item-attached handoffs."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mc_boot  # noqa: E402
import mission_control_handoff  # noqa: E402


class McBootTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        subprocess.run(["git", "init"], cwd=self.root, capture_output=True, check=True)
        subprocess.run(["git", "config", "user.email", "test@example.com"], cwd=self.root, check=True)
        subprocess.run(["git", "config", "user.name", "Test User"], cwd=self.root, check=True)

        (self.root / "continuity" / "items").mkdir(parents=True, exist_ok=True)
        (self.root / "continuity" / "pickup.yaml").write_text(
            "current: session-s-001\nsession_count: 1\nsources: {}\nholds:\n  - Remote push held.\n",
            encoding="utf-8",
        )
        (self.root / "continuity" / "items" / "OI-demo.yaml").write_text(
            yaml.safe_dump(
                {
                    "item_id": "OI-demo",
                    "layer": "layer-1",
                    "workspace_id": "move-common",
                    "plane": "engine",
                    "privacy_tier": "tier-0-public",
                    "title": "Demo Continuation Item",
                    "summary": "Verify item-attached continuation booter.",
                    "next_action": "Run step 2 of the demo.",
                    "lane": "in-progress",
                    "phase": "RENDER",
                    "gate_status": "GATE_2_APPROVED",
                    "wip_weight": 1,
                    "track": "sprint",
                    "domain_lead": "cap-ai-systems-engineer",
                    "execution_mode": "governed",
                    "accountable_role": "cap-davinci",
                    "needs_ivan": False,
                    "builder_session_id": "S-001",
                    "reviewer_session_id": None,
                    "blueprint_ref": "docs/blueprints/BLUEPRINT_OI-demo.md",
                    "receipt_ref": None,
                    "depends_on": ["OI-dep"],
                    "settled_framing": ["Use deterministic scripts."],
                    "open_questions": ["Confirm edge cases."],
                    "updated_at": "2026-12-29T00:00:00Z",
                    "version": 1,
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )
        (self.root / "continuity" / "items" / "OI-dep.yaml").write_text(
            yaml.safe_dump({"item_id": "OI-dep", "lane": "backlog"}, sort_keys=False),
            encoding="utf-8",
        )
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-m", "initial commit"], cwd=self.root, capture_output=True, check=True)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_handoff_attaches_to_item_and_boot_detects_drift_and_conflict(self) -> None:
        res = mission_control_handoff.create_handoff(
            root=self.root,
            topic="demo checkpoint",
            harness="antigravity",
            goal="Save demo state",
            decision="Keep going",
            checkpoint="c1",
            return_point="main",
            next_action="Continue demo",
            item_ids=["OI-demo"],
            item_next_action="Finish Slice 2 in demo.",
            write_seal=False,
            compile_snapshot=False,
            sweep_inbox=False,
        )
        updated = yaml.safe_load((self.root / "continuity" / "items" / "OI-demo.yaml").read_text(encoding="utf-8"))
        self.assertEqual(updated["last_session_id"], res["session_id"])
        self.assertEqual(updated["anchored_sha"], res["anchored_sha"])
        self.assertEqual(updated["handoff_ref"], res["handoff_rel"])
        self.assertEqual(updated["next_action"], "Finish Slice 2 in demo.")

        # Advance git HEAD so SHA drift triggers
        (self.root / "extra.txt").write_text("hello\n", encoding="utf-8")
        subprocess.run(["git", "add", "extra.txt"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-m", "parallel commit"], cwd=self.root, capture_output=True, check=True)

        # Register an active parallel session claiming OI-demo
        mission_control_handoff.init_session(
            root=self.root,
            harness="hermes",
            active_items=["OI-demo"],
        )

        packet = mc_boot.build_item_boot_packet(self.root, "OI-demo")
        self.assertTrue(packet["traffic_control"]["sha_drift"])
        self.assertEqual(packet["traffic_control"]["commits_since_anchor"], 1)
        self.assertEqual(len(packet["traffic_control"]["parallel_conflicts"]), 1)
        self.assertEqual(packet["traffic_control"]["unfinished_dependencies"][0]["item_id"], "OI-dep")

        md = mc_boot.render_boot_markdown(packet)
        self.assertIn("# Boot Primer — OI-demo", md)
        self.assertIn("**Captain:** `cap-davinci`", md)
        self.assertIn("**Domain Lead:** `cap-ai-systems-engineer`", md)
        self.assertIn("**Mode:** `governed`", md)
        self.assertIn("## Turn-1 Entry Gate (READ-ONLY)", md)
        self.assertLess(md.index("## Turn-1 Entry Gate (READ-ONLY)"), md.index("## Immediate Next Action"))
        self.assertIn("Finish Slice 2 in demo.", md)
        self.assertIn("DRIFT (+1 commit(s)", md)
        self.assertIn("WARNING Parallel Session", md)

    def test_render_boot_markdown_warns_on_fast_track_system_wide(self) -> None:
        packet = {
            "item_id": "OI-tension",
            "title": "Sizing Tension Test",
            "track": "sprint",
            "lane": "ready",
            "phase": "ORGANIZE",
            "gate_status": "GATE_1_APPROVED",
            "accountable_role": "cap-davinci",
            "domain_lead": "cap-ai-systems-engineer",
            "execution_mode": "fast-track",
            "impact_scope": "system_wide",
            "summary": "Check warning line.",
            "next_action": "Run spike.",
            "settled_framing": [],
            "open_questions": [],
            "artifacts": {"item_path": "continuity/items/OI-tension.yaml"},
            "continuation": {"anchored_sha": "abc1234"},
            "traffic_control": {
                "current_sha": "abc1234",
                "sha_drift": False,
                "commits_since_anchor": 0,
                "recent_commits": [],
                "parallel_conflicts": [],
                "unfinished_dependencies": [],
                "holds": [],
            },
        }
        md = mc_boot.render_boot_markdown(packet)
        self.assertIn("WARNING Sizing Tension", md)
        self.assertIn("**Scope:** `system_wide`", md)

    def test_build_packet_reads_role_kind_from_registry(self) -> None:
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
        packet = mc_boot.build_item_boot_packet(self.root, "OI-demo")
        self.assertEqual(packet["accountable_role_kind"], "captain")
        self.assertEqual(packet["domain_lead_kind"], "advisory")
        md = mc_boot.render_boot_markdown(packet)
        self.assertIn("`cap-davinci` (`captain`)", md)
        self.assertIn("`cap-ai-systems-engineer` (`advisory`)", md)
        self.assertIn("ADVISORY ONLY", md)

    def test_render_boot_markdown_handles_dict_summary_and_framing(self) -> None:
        packet = {
            "item_id": "OI-dict-test",
            "title": "Dict Summary Test",
            "track": "sprint",
            "lane": "backlog",
            "phase": "CONCEIVE",
            "gate_status": "PENDING",
            "domain_lead": "cap-davinci",
            "summary": {"part_a": "First part.", "part_b": "Second part."},
            "next_action": "Proceed.",
            "settled_framing": [{"Note": "Dict framing entry."}],
            "open_questions": [],
            "artifacts": {"item_path": "continuity/items/OI-dict-test.yaml"},
            "continuation": {"anchored_sha": "abc1234"},
            "traffic_control": {
                "current_sha": "abc1234",
                "sha_drift": False,
                "commits_since_anchor": 0,
                "recent_commits": [],
                "parallel_conflicts": [],
                "unfinished_dependencies": [],
                "holds": [],
            },
        }
        md = mc_boot.render_boot_markdown(packet)
        self.assertIn("**part_a:** First part.", md)
        self.assertIn("**Note:** Dict framing entry.", md)


if __name__ == "__main__":
    unittest.main()
