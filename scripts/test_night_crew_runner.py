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

    def test_default_config_initializes_all_catalog_tasks(self) -> None:
        cfg = ncr.load_config(self.tmp)
        self.assertEqual(set(cfg["tasks"].keys()), {item["task_id"] for item in ncr.CATALOG})
        self.assertEqual(len(cfg["tasks"]), 8)
        self.assertEqual(cfg["schema_version"], "2.0")
        self.assertEqual(cfg["scheduler"]["timezone"], "local")
        for t in cfg["tasks"].values():
            self.assertTrue(t["enabled"])
            self.assertEqual(t["frequency"], "daily")
            self.assertIn(t["lane"], ncr.LANE_TO_POOL)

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


    def test_save_config_validates_time_and_days(self) -> None:
        updated = ncr.save_config(
            self.tmp,
            {"quarantine-prep": {"preferred_time": "02:30", "days_of_week": ["fri", "mon"]}},
        )
        t = updated["tasks"]["quarantine-prep"]
        self.assertEqual(t["preferred_time"], "02:30")
        self.assertEqual(t["days_of_week"], ["mon", "fri"])

        with self.assertRaises(ValueError):
            ncr.save_config(self.tmp, {"quarantine-prep": {"preferred_time": "25:00"}})
        with self.assertRaises(ValueError):
            ncr.save_config(self.tmp, {"quarantine-prep": {"days_of_week": []}})
        with self.assertRaises(ValueError):
            ncr.save_config(self.tmp, {"quarantine-prep": {"days_of_week": ["funday"]}})

    def test_time_and_day_gating_in_is_task_due(self) -> None:
        # 2026-12-28 is a Monday
        mon_early = datetime(2026, 12, 28, 1, 45, 0, tzinfo=timezone.utc)
        mon_after = datetime(2026, 12, 28, 2, 30, 0, tzinfo=timezone.utc)
        tue_after = datetime(2026, 12, 29, 3, 0, 0, tzinfo=timezone.utc)
        cfg = {
            "enabled": True,
            "frequency": "daily",
            "preferred_time": "02:00",
            "days_of_week": ["mon", "wed"],
            "last_run_at": None,
        }
        self.assertFalse(ncr.is_task_due(cfg, mon_early, timezone_mode="utc"))
        self.assertTrue(ncr.is_task_due(cfg, mon_after, timezone_mode="utc"))
        self.assertFalse(ncr.is_task_due(cfg, tue_after, timezone_mode="utc"))

    def test_save_config_validates_lane_and_scheduler(self) -> None:
        updated = ncr.save_config(
            self.tmp,
            {"ollama-cooldown-batch": {"lane": "ollama_oracle", "estimated_duration_min": 30}},
            scheduler_update={"timezone": "local", "quiet_hours_start": "01:00", "quiet_hours_end": "05:00"},
        )
        self.assertEqual(updated["tasks"]["ollama-cooldown-batch"]["pool"], "oracle_cpu")
        self.assertEqual(updated["tasks"]["ollama-cooldown-batch"]["estimated_duration_min"], 30)
        self.assertEqual(updated["scheduler"]["quiet_hours_start"], "01:00")
        with self.assertRaises(ValueError):
            ncr.save_config(self.tmp, {"ollama-cooldown-batch": {"lane": "unknown_lane"}})

    def test_quarantine_prep_reads_harvest_status(self) -> None:
        for sid in ("S-201", "S-202", "S-203"):
            (self.tmp / "continuity" / "quarantine" / f"{sid}.json").write_text(
                json.dumps({"session_id": sid, "harvest_status": "pending_audit"}),
                encoding="utf-8",
            )
        rec = ncr.run_night_crew(self.tmp, force=True, task_ids=["quarantine-prep"])
        self.assertEqual(rec["results"][0]["status"], "WARN")
        self.assertIn("pending=3", rec["results"][0]["summary"])

    def test_docs_staleness_parses_catalog_report(self) -> None:
        (self.tmp / "scripts").mkdir(parents=True, exist_ok=True)
        (self.tmp / "docs").mkdir(parents=True, exist_ok=True)
        (self.tmp / "docs" / "catalog.yaml").write_text("living_system_docs: []\n", encoding="utf-8")
        (self.tmp / "scripts" / "docs_staleness.py").write_text(
            'import json, sys; print(json.dumps({"entries_checked": 4, "stale_docs": [], "unverified": [], "summary_counts": {"stale": 0, "unverified": 0, "fresh": 4}}))\n',
            encoding="utf-8",
        )
        rec = ncr.run_night_crew(self.tmp, force=True, task_ids=["docs-staleness"])
        self.assertEqual(rec["results"][0]["status"], "PASS")
        self.assertIn("checked=4 stale=0 fresh=4", rec["results"][0]["summary"])

    def test_system_audit_preflight_pass_and_warn(self) -> None:
        (self.tmp / "scripts").mkdir(parents=True, exist_ok=True)
        script = self.tmp / "scripts" / "system_audit_preflight.py"
        clean = {
            "always_on_tax": {"skill_count": 52, "descriptions_over_250_chars": []},
            "skill_parity": {"checked_skills": 52, "missing_in_agents_skills": [], "drifted_mirrors": [], "ok": True},
            "repo_hygiene": {"untracked_total": 10, "worktrees": [{}], "blueprints_referencing_legacy_sync_tower": []},
        }
        script.write_text(f"import json; print(json.dumps({clean!r}))\n", encoding="utf-8")
        rec_ok = ncr.run_night_crew(self.tmp, force=True, task_ids=["system-audit-preflight"])
        self.assertEqual(rec_ok["results"][0]["status"], "PASS")
        self.assertIn("skills=52 parity=ok desc>250=0 untracked=10 worktrees=1 legacy_bp=0", rec_ok["results"][0]["summary"])

        warn = {
            "always_on_tax": {"skill_count": 52, "descriptions_over_250_chars": ["big-skill"]},
            "skill_parity": {"checked_skills": 52, "missing_in_agents_skills": ["x"], "drifted_mirrors": [], "ok": False},
            "repo_hygiene": {"untracked_total": 20, "worktrees": [{}, {}], "blueprints_referencing_legacy_sync_tower": ["a"]},
        }
        script.write_text(f"import json; print(json.dumps({warn!r}))\n", encoding="utf-8")
        rec_warn = ncr.run_night_crew(self.tmp, force=True, task_ids=["system-audit-preflight"])
        self.assertEqual(rec_warn["results"][0]["status"], "WARN")
        self.assertIn("parity=drift(1m/0d) desc>250=1", rec_warn["results"][0]["summary"])

    def test_all_skipped_run_preserves_existing_morning_brief(self) -> None:
        t0 = datetime(2026, 12, 29, 2, 0, 0, tzinfo=timezone.utc)
        ncr.save_config(
            self.tmp,
            {item["task_id"]: {"enabled": item["task_id"] == "quarantine-prep", "frequency": "daily"} for item in ncr.CATALOG},
            now=t0,
        )
        # First run executes quarantine-prep and writes MORNING_BRIEF.md
        first = ncr.run_night_crew(self.tmp, force=False, now=t0)
        self.assertEqual(first["run_id"], "20261229-020000Z")
        b_path = ncr.brief_path(self.tmp)
        original_brief = b_path.read_text(encoding="utf-8")
        self.assertIn("20261229-020000Z", original_brief)

        # Next hourly run has 0 due tasks -> all SKIPPED; MORNING_BRIEF.md must be preserved
        t1 = datetime(2026, 12, 29, 3, 0, 0, tzinfo=timezone.utc)
        second = ncr.run_night_crew(self.tmp, force=False, now=t1)
        self.assertTrue(all(r["status"] == "SKIPPED" for r in second["results"]))
        self.assertEqual(b_path.read_text(encoding="utf-8"), original_brief)

    def test_large_json_stdout_is_not_skeletonized_for_json_tasks(self) -> None:
        (self.tmp / "scripts").mkdir(parents=True, exist_ok=True)
        (self.tmp / "docs").mkdir(parents=True, exist_ok=True)
        (self.tmp / "docs" / "catalog.yaml").write_text("living_system_docs: []\n", encoding="utf-8")
        # Emit >16 KB valid JSON for docs-staleness
        big_docs = {
            "entries_checked": 40,
            "stale_docs": [],
            "unverified": [],
            "summary_counts": {"stale": 0, "unverified": 0, "fresh": 40},
            "padding": ["x" * 600 for _ in range(35)],
        }
        (self.tmp / "scripts" / "docs_staleness.py").write_text(
            f"import json; print(json.dumps({big_docs!r}))\n",
            encoding="utf-8",
        )
        rec_docs = ncr.run_night_crew(self.tmp, force=True, task_ids=["docs-staleness"])
        self.assertEqual(rec_docs["results"][0]["status"], "PASS")
        self.assertIn("checked=40 stale=0 fresh=40", rec_docs["results"][0]["summary"])

        # Emit >16 KB valid JSON for system-audit-preflight (with WARN condition to ensure JSON parsed)
        big_preflight = {
            "always_on_tax": {"skill_count": 55, "descriptions_over_250_chars": ["big-skill"]},
            "skill_parity": {"checked_skills": 55, "missing_in_agents_skills": [], "drifted_mirrors": [], "ok": True},
            "repo_hygiene": {
                "untracked_total": 12,
                "worktrees": [{}],
                "blueprints_referencing_legacy_sync_tower": [],
                "padding": ["y" * 600 for _ in range(35)],
            },
        }
        (self.tmp / "scripts" / "system_audit_preflight.py").write_text(
            f"import json; print(json.dumps({big_preflight!r}))\n",
            encoding="utf-8",
        )
        rec_pf = ncr.run_night_crew(self.tmp, force=True, task_ids=["system-audit-preflight"])
        self.assertEqual(rec_pf["results"][0]["status"], "WARN")
        self.assertIn("skills=55 parity=ok desc>250=1", rec_pf["results"][0]["summary"])


if __name__ == "__main__":
    unittest.main()
