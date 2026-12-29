"""Unit tests for scripts/night_crew_scheduler.py."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import night_crew_runner as ncr  # noqa: E402
import night_crew_scheduler as ncs  # noqa: E402


class TestNightCrewScheduler(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="move-night-sched-"))
        (self.tmp / "continuity").mkdir(parents=True, exist_ok=True)

    def test_staggers_same_pool_tasks_without_overlap(self) -> None:
        ncr.save_config(
            self.tmp,
            {
                "ollama-cooldown-batch": {"enabled": True, "frequency": "daily", "lane": "ollama_local", "estimated_duration_min": 20},
                "hermes-overnight-review": {"enabled": True, "frequency": "daily", "lane": "ollama_local", "estimated_duration_min": 15},
            },
        )
        preview = ncs.compute_auto_schedule(self.tmp, quiet_hours_start="00:00", quiet_hours_end="06:00", min_cooldown_gap_min=15)
        self.assertEqual(preview["conflicts"], [])
        t1 = preview["proposed_tasks"]["ollama-cooldown-batch"]["preferred_time"]
        t2 = preview["proposed_tasks"]["hermes-overnight-review"]["preferred_time"]
        self.assertEqual(t1, "00:00")
        self.assertEqual(t2, "00:35")

    def test_weekly_tasks_spread_across_days(self) -> None:
        ncr.save_config(
            self.tmp,
            {
                "contracts-strict": {"frequency": "weekly"},
                "docs-staleness": {"frequency": "weekly"},
            },
        )
        preview = ncs.compute_auto_schedule(self.tmp)
        d1 = preview["proposed_tasks"]["contracts-strict"]["days_of_week"]
        d2 = preview["proposed_tasks"]["docs-staleness"]["days_of_week"]
        self.assertEqual(len(d1), 1)
        self.assertEqual(len(d2), 1)
        self.assertNotEqual(d1[0], d2[0])

    def test_overnight_quiet_window_and_conflict_reporting(self) -> None:
        preview = ncs.compute_auto_schedule(
            self.tmp,
            quiet_hours_start="23:50",
            quiet_hours_end="00:10",
            min_cooldown_gap_min=15,
        )
        self.assertGreater(len(preview["conflicts"]), 0)

    def test_apply_persists_and_schtasks_command_format(self) -> None:
        applied = ncs.apply_auto_schedule(self.tmp)
        self.assertTrue(applied["applied"])
        cfg = ncr.load_config(self.tmp)
        self.assertEqual(cfg["tasks"]["ollama-cooldown-batch"]["preferred_time"], "00:00")
        args = ncs.build_schtasks_args(self.tmp)
        self.assertEqual(args[0], "schtasks")
        self.assertIn("MOVE_NightCrew", args)


if __name__ == "__main__":
    unittest.main()
