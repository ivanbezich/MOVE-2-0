#!/usr/bin/env python3
"""Unit and CLI integration tests for MOVE Hybrid Banded DAG Pending Ranker & Dashboard."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

import yaml

MOVE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(MOVE_ROOT / "scripts"))

import mission_control_ranker  # noqa: E402

COMPILE_SCRIPT = MOVE_ROOT / "scripts" / "compile_mission_control.py"


def _make_item(item_id: str, **overrides: object) -> dict[str, object]:
    base: dict[str, object] = {
        "item_id": item_id,
        "layer": "layer-1",
        "workspace_id": "test-project",
        "plane": "personal",
        "privacy_tier": "tier-0-public",
        "title": f"Title for {item_id}",
        "lane": "backlog",
        "phase": "CONCEIVE",
        "gate_status": "PENDING",
        "wip_weight": 0,
        "priority": "P2-medium",
        "accountable_role": "davinci",
        "needs_ivan": False,
        "builder_session_id": None,
        "reviewer_session_id": None,
        "blueprint_ref": None,
        "receipt_ref": None,
        "depends_on": [],
        "updated_at": "2026-12-15T00:00:00Z",
        "version": 1,
    }
    base.update(overrides)
    return base


class TestMcRankerCore(unittest.TestCase):
    def setUp(self) -> None:
        self.as_of = datetime(2026, 12, 21, 12, 0, 0, tzinfo=timezone.utc)

    def test_downstream_priority_and_deadline_inheritance(self) -> None:
        items = [
            _make_item("OI-prereq", priority="P2-medium", lane="backlog", appetite="s"),
            _make_item(
                "OI-critical-leaf",
                priority="P0-critical",
                lane="ready",
                due_at="2026-12-24T00:00:00Z",
                depends_on=["OI-prereq"],
            ),
            _make_item("OI-standalone-high", priority="P1-high", lane="ready"),
        ]
        res = mission_control_ranker.evaluate_pending_ranker(items, as_of=self.as_of)

        ranked_ids = [r["item_id"] for r in res["ranked_queue"]]
        self.assertEqual(ranked_ids, ["OI-prereq", "OI-standalone-high"])

        top = res["ranked_queue"][0]
        self.assertEqual(top["band"], 1)
        self.assertEqual(top["effective_priority"], "P0-critical")
        self.assertEqual(top["inherited_from"], ["OI-critical-leaf"])
        self.assertEqual(top["effective_due_at"], "2026-12-24T00:00:00Z")
        self.assertEqual(top["due_inherited_from"], ["OI-critical-leaf"])
        self.assertEqual(top["unblocks_direct"], 1)
        self.assertEqual(top["unblocks_transitive"], 1)

        waiting = res["waiting_on_upstream"]
        self.assertEqual(len(waiting), 1)
        self.assertEqual(waiting[0]["item_id"], "OI-critical-leaf")
        self.assertEqual(waiting[0]["blocked_by"], ["OI-prereq"])
        self.assertEqual(waiting[0]["root_unblockers"], ["OI-prereq"])
        self.assertFalse(waiting[0]["blocked_by_hold"])

    def test_zero_priority_inversion_across_bands(self) -> None:
        # Even if a P2 item unblocks 8 P3 items and is 90 days old, it stays in Band 3 behind a Band 2 P1 item.
        items = [
            _make_item("OI-high-solo", priority="P1-high", lane="backlog"),
            _make_item("OI-med-hub", priority="P2-medium", lane="ready", appetite="xs", updated_at="2026-09-01T00:00:00Z"),
        ]
        for idx in range(8):
            items.append(
                _make_item(f"OI-low-{idx}", priority="P3-low", lane="backlog", depends_on=["OI-med-hub"])
            )

        res = mission_control_ranker.evaluate_pending_ranker(items, as_of=self.as_of)
        ranked_ids = [r["item_id"] for r in res["ranked_queue"]]
        self.assertEqual(ranked_ids, ["OI-high-solo", "OI-med-hub"])
        self.assertEqual(res["ranked_queue"][0]["band"], 2)
        self.assertEqual(res["ranked_queue"][1]["band"], 3)
        # Stale alert is emitted without promoting band
        stale_ids = [a["item_id"] for a in res["stale_alerts"]]
        self.assertIn("OI-med-hub", stale_ids)

    def test_within_band_appetite_and_pinned_rank_override(self) -> None:
        items = [
            _make_item("OI-large", priority="P2-medium", lane="ready", appetite="xl"),
            _make_item("OI-quick", priority="medium", lane="ready", appetite="xs"),
            _make_item("OI-legacy-crit", priority="critical", lane="backlog"),
            _make_item("OI-pinned", priority="P3-low", lane="backlog", pinned_rank=1),
        ]
        res = mission_control_ranker.evaluate_pending_ranker(items, as_of=self.as_of)
        ranked_ids = [r["item_id"] for r in res["ranked_queue"]]
        self.assertEqual(ranked_ids, ["OI-pinned", "OI-legacy-crit", "OI-quick", "OI-large"])
        self.assertEqual(res["ranked_queue"][0]["band"], 0)
        self.assertEqual(res["ranked_queue"][1]["effective_priority"], "P0-critical")
        self.assertEqual(res["ranked_queue"][1]["band"], 1)

    def test_cycles_missing_refs_and_critical_holds(self) -> None:
        items = [
            _make_item("OI-cyc-a", depends_on=["OI-cyc-b"]),
            _make_item("OI-cyc-b", depends_on=["OI-cyc-a"]),
            _make_item("OI-cyc-child", priority="P1-high", depends_on=["OI-cyc-a"]),
            _make_item("OI-missing-dep", priority="P1-high", depends_on=["OI-does-not-exist"]),
            _make_item("OI-halted-up", lane="blocked", gate_status="HALTED", priority="P2-medium"),
            _make_item("OI-crit-downstream", priority="P0-critical", lane="ready", depends_on=["OI-halted-up"]),
            _make_item("OI-healthy", priority="P2-medium", lane="ready"),
        ]
        res = mission_control_ranker.evaluate_pending_ranker(items, as_of=self.as_of)

        self.assertEqual([r["item_id"] for r in res["ranked_queue"]], ["OI-healthy"])
        self.assertEqual(res["dependency_health"]["cycles"], [["OI-cyc-a", "OI-cyc-b"]])
        self.assertEqual(
            res["dependency_health"]["missing_refs"],
            [{"item_id": "OI-missing-dep", "missing_dep": "OI-does-not-exist"}],
        )

        crit_hold_ids = {h["item_id"] for h in res["critical_holds"]}
        self.assertIn("OI-halted-up", crit_hold_ids)  # inherited P0-critical from OI-crit-downstream
        self.assertIn("OI-crit-downstream", crit_hold_ids)
        self.assertIn("OI-missing-dep", crit_hold_ids)


class TestMissionControlDashboardCLI(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="mc_ranker_cli_"))
        (self.tmp / "config" / "schema").mkdir(parents=True)
        (self.tmp / "continuity" / "items").mkdir(parents=True)
        (self.tmp / "continuity" / "receipts").mkdir(parents=True)

        for schema_name in (
            "work-item.schema.json",
            "continuity-event.schema.json",
            "mission-control-snapshot.schema.json",
            "sprint.schema.json",
        ):
            shutil.copy2(
                MOVE_ROOT / "config" / "schema" / schema_name,
                self.tmp / "config" / "schema" / schema_name,
            )

        (self.tmp / "continuity" / "current-state.yaml").write_text(
            yaml.safe_dump(
                {
                    "schema_version": "1.0",
                    "as_of_checkpoint": "BOOTSTRAP.md",
                    "phase": "CONCEIVE",
                    "gate_status": "IN_PROGRESS",
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )
        (self.tmp / "continuity" / "events.jsonl").write_text("", encoding="utf-8")

        for item in (
            _make_item("PROJ-01-setup", priority="P2-medium", lane="ready", appetite="xs", updated_at="2026-10-01T00:00:00Z"),
            _make_item(
                "PROJ-02-launch",
                priority="P0-critical",
                lane="backlog",
                depends_on=["PROJ-01-setup"],
                due_at="2026-12-25T00:00:00Z",
                updated_at="2026-12-10T00:00:00Z",
            ),
        ):
            path = self.tmp / "continuity" / "items" / f"{item['item_id']}.yaml"
            path.write_text(yaml.safe_dump(item, sort_keys=False), encoding="utf-8")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _run_compile(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(COMPILE_SCRIPT), "--root", str(self.tmp), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_dashboard_read_only_on_bootstrapped_workspace_without_pickup(self) -> None:
        views_dir = self.tmp / "continuity" / "views"
        self.assertFalse(views_dir.exists())

        res_md = self._run_compile("--dashboard", "--as-of", "2026-12-21T12:00:00Z", "--top", "3")
        self.assertEqual(res_md.returncode, 0, res_md.stderr)
        self.assertIn("MOVE Project Dashboard (Read-Only Advisory)", res_md.stdout)
        self.assertIn("PROJ-01-setup", res_md.stdout)
        self.assertIn("PROJ-02-launch", res_md.stdout)
        self.assertFalse(views_dir.exists(), "--dashboard must never write files")

        res_json = self._run_compile(
            "--dashboard", "--dashboard-format", "json", "--as-of", "2026-12-21T12:00:00Z", "--top", "3"
        )
        self.assertEqual(res_json.returncode, 0, res_json.stderr)
        payload = json.loads(res_json.stdout)
        self.assertTrue(payload["read_only"])
        self.assertIsNone(payload["conversation"])
        self.assertEqual(payload["top_recommended"][0]["item_id"], "PROJ-01-setup")
        self.assertEqual(payload["top_recommended"][0]["effective_priority"], "P0-critical")
        self.assertEqual(len(payload["stale_alerts"]), 1)

    def test_verify_is_immune_to_clock_rollover(self) -> None:
        # Compile snapshot anchored to an earlier date; verifying today must still pass.
        res_build = self._run_compile("--format", "all", "--as-of", "2026-12-01T00:00:00Z")
        self.assertEqual(res_build.returncode, 0, res_build.stderr)

        res_verify = self._run_compile("--verify")
        self.assertEqual(res_verify.returncode, 0, res_verify.stdout + res_verify.stderr)
        self.assertIn("MISSION CONTROL VERIFY PASSED", res_verify.stdout)

    def test_expired_lease_not_masked_by_saved_compiled_at(self) -> None:
        # Create minimal pickup.yaml so --pickup can run end-to-end.
        (self.tmp / "workbench" / "outputs").mkdir(parents=True)
        (self.tmp / "workbench" / "outputs" / "HANDOFF.md").write_text("# Handoff\n", encoding="utf-8")
        (self.tmp / "continuity" / "pickup.yaml").write_text(
            yaml.safe_dump(
                {
                    "current": "main",
                    "scope": "Test scope",
                    "decisions_due": [],
                    "return_point": "Test return point",
                    "supersedes": "None",
                    "holds": [],
                    "sources": {"main": "workbench/outputs/HANDOFF.md"},
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )
        leases_dir = self.tmp / "continuity" / "leases"
        leases_dir.mkdir(parents=True)
        (leases_dir / "PROJ-01-setup.lease.json").write_text(
            json.dumps(
                {
                    "item_id": "PROJ-01-setup",
                    "session_id": "sess-1",
                    "harness": "antigravity",
                    "actor_role": "COREpump",
                    "acquired_at": "2026-12-01T10:00:00Z",
                    "expires_at": "2026-12-01T10:05:00Z",
                }
            ),
            encoding="utf-8",
        )
        # Compile snapshot while lease was still active (10:00 < 10:05).
        res_build = self._run_compile("--format", "all", "--as-of", "2026-12-01T10:00:00Z")
        self.assertEqual(res_build.returncode, 0, res_build.stderr)

        # Running --pickup after expiry (wall clock > 2026-12-01T10:05:00Z) must NOT report the lease as active.
        res_pickup = self._run_compile("--pickup")
        self.assertEqual(res_pickup.returncode, 1, res_pickup.stdout + res_pickup.stderr)
        self.assertNotIn("LEASE PROJ-01-setup:", res_pickup.stdout)
        self.assertIn("STALE or missing saved view", res_pickup.stdout)

        # --verify must also detect that active_leases / health_checks changed once the lease expired.
        res_verify = self._run_compile("--verify")
        self.assertEqual(res_verify.returncode, 1, res_verify.stdout + res_verify.stderr)
        self.assertIn("Snapshot mismatch", res_verify.stderr)


if __name__ == "__main__":
    unittest.main()
