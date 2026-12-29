"""Unit tests for scripts/night_crew_runner.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import night_crew_runner as ncr  # noqa: E402


class TestNightCrewRunner(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="move-night-crew-"))
        (self.tmp / "continuity" / "quarantine").mkdir(parents=True, exist_ok=True)
        (self.tmp / "workbench" / "outputs").mkdir(parents=True, exist_ok=True)

    def test_default_config_initializes_all_five_catalog_tasks(self) -> None:
        cfg = ncr.load_config(self.tmp)
        self.assertEqual(set(cfg["tasks"].keys()), {item["task_id"] for item in ncr.CATALOG})
        self.assertEqual(len(cfg["tasks"]), 5)
        for t in cfg["tasks"].values():
            self.assertTrue(t["enabled"])
            self.assertEqual(t["frequency"], "daily")

    def test_save_config_rejects_unknown_task_and_invalid_frequency(self) -> None:
        with self.assertRaises(ValueError):
            ncr.save_config(self.tmp, {"rm-rf": {"enabled": True}})
        with self.assertRaises(ValueError):
            ncr.save_config(self.tmp, {"quarantine-prep": {"frequency": "every_minute"}})

    def test_cadence_due_evaluation(self) -> None:
        now = datetime(2026, 12, 28, 12, 0, 0, tzinfo=timezone.utc)
        self.assertTrue(ncr.is_task_due({"enabled": True, "frequency": "daily", "last_run_at": None}, now))
        self.assertFalse(ncr.is_task_due({"enabled": True, "frequency": "manual", "last_run_at": None}, now))
        self.assertFalse(ncr.is_task_due({"enabled": False, "frequency": "every_6h", "last_run_at": None}, now))

        five_h_ago = (now - timedelta(hours=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        seven_h_ago = (now - timedelta(hours=7)).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.assertFalse(ncr.is_task_due({"enabled": True, "frequency": "every_6h", "last_run_at": five_h_ago}, now))
        self.assertTrue(ncr.is_task_due({"enabled": True, "frequency": "every_6h", "last_run_at": seven_h_ago}, now))

    def test_run_writes_morning_brief_and_prunes_history_to_14(self) -> None:
        # Seed 3 pending_audit seals so quarantine-prep emits WARN
        for sid in ("S-101", "S-102", "S-103"):
            (self.tmp / "continuity" / "quarantine" / f"{sid}.json").write_text(
                json.dumps({"session_id": sid, "status": "pending_audit"}),
                encoding="utf-8",
            )
        # Seed 15 old history files
        h_dir = ncr.history_dir(self.tmp)
        h_dir.mkdir(parents=True, exist_ok=True)
        for i in range(1, 16):
            rid = f"202612{i:02d}-000000Z"
            (h_dir / f"{rid}.json").write_text(json.dumps({"run_id": rid}), encoding="utf-8")

        run_dt = datetime(2026, 12, 28, 23, 0, 0, tzinfo=timezone.utc)
        rec = ncr.run_night_crew(self.tmp, force=True, task_ids=["quarantine-prep"], now=run_dt)
        self.assertEqual(rec["overall_status"], "WARN")
        self.assertEqual(rec["results"][0]["status"], "WARN")
        self.assertIn("pending=3", rec["results"][0]["summary"])

        brief = ncr.brief_path(self.tmp)
        self.assertTrue(brief.is_file())
        brief_text = brief.read_text(encoding="utf-8")
        self.assertIn("# Morning Brief", brief_text)
        self.assertIn("Quarantine Seal Audit Prep", brief_text)

        retained = list(h_dir.glob("*.json"))
        self.assertEqual(len(retained), 14)
        self.assertTrue((h_dir / "20261228-230000Z.json").is_file())


if __name__ == "__main__":
    unittest.main()
