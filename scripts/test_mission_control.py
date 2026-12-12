#!/usr/bin/env python3
"""Unit tests for MOVE 2.0 Mission Control compiler and transition CLI."""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

MOVE_ROOT = Path(__file__).resolve().parent.parent
COMPILE_SCRIPT = MOVE_ROOT / "scripts" / "compile_mission_control.py"
TRANSITION_SCRIPT = MOVE_ROOT / "scripts" / "mc_transition.py"


class TestMissionControl(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="mc_test_"))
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
                    "as_of_checkpoint": "test-checkpoint.md",
                    "phase": "RENDER",
                    "gate_status": "GATE_2_APPROVED",
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )
        (self.tmp / "continuity" / "events.jsonl").write_text("", encoding="utf-8")

        self._write_item(
            item_id="M99-test-item",
            lane="review",
            phase="RENDER",
            gate_status="AWAITING_GATE_3",
            wip_weight=1,
            builder_session_id="builder-sess-001",
            reviewer_session_id=None,
            version=1,
        )

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _write_item(self, **overrides: object) -> None:
        item = {
            "item_id": "M99-test-item",
            "layer": "layer-1",
            "workspace_id": "move-common",
            "plane": "engine",
            "privacy_tier": "tier-0-public",
            "title": "Test Item",
            "lane": "in-progress",
            "phase": "RENDER",
            "gate_status": "GATE_2_APPROVED",
            "wip_weight": 1,
            "accountable_role": "COREpump",
            "needs_ivan": False,
            "builder_session_id": "builder-sess-001",
            "reviewer_session_id": None,
            "blueprint_ref": "docs/blueprints/BLUEPRINT_M99.md",
            "receipt_ref": None,
            "depends_on": [],
            "updated_at": "2026-12-12T12:00:00Z",
            "version": 1,
        }
        item.update(overrides)
        path = self.tmp / "continuity" / "items" / f"{item['item_id']}.yaml"
        path.write_text(yaml.safe_dump(item, sort_keys=False), encoding="utf-8")

    def _run_transition(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(TRANSITION_SCRIPT), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def _run_compile(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(COMPILE_SCRIPT), "--root", str(self.tmp), *args],
            capture_output=True,
            text=True,
            check=False,
        )

    def test_cas_mismatch_rejected(self) -> None:
        res = self._run_transition(
            "transition",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-test-item",
            "--session-id",
            "reviewer-sess-002",
            "--to-lane",
            "in-progress",
            "--expected-version",
            "99",
            "--idempotency-key",
            "k-cas-1",
            "--harness",
            "antigravity",
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("CAS_MISMATCH", res.stderr)

    def test_idempotency_key_replay_noop(self) -> None:
        res1 = self._run_transition(
            "transition",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-test-item",
            "--session-id",
            "reviewer-sess-002",
            "--to-lane",
            "in-progress",
            "--expected-version",
            "1",
            "--idempotency-key",
            "k-replay-1",
            "--harness",
            "antigravity",
        )
        self.assertEqual(res1.returncode, 0, res1.stderr)

        # Replay with same idempotency-key even with stale expected-version must succeed as no-op
        res2 = self._run_transition(
            "transition",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-test-item",
            "--session-id",
            "reviewer-sess-002",
            "--to-lane",
            "in-progress",
            "--expected-version",
            "1",
            "--idempotency-key",
            "k-replay-1",
            "--harness",
            "antigravity",
        )
        self.assertEqual(res2.returncode, 0, res2.stderr)
        self.assertIn("IDEMPOTENT_REPLAY", res2.stdout)

        events = [
            line for line in (self.tmp / "continuity" / "events.jsonl").read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
        self.assertEqual(len(events), 1)

    def test_dec06_self_review_rejected(self) -> None:
        res = self._run_transition(
            "transition",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-test-item",
            "--session-id",
            "builder-sess-001",
            "--to-lane",
            "done",
            "--to-gate-status",
            "CLOSED",
            "--expected-version",
            "1",
            "--idempotency-key",
            "k-dec06-self",
            "--harness",
            "antigravity",
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("DEC_06_SELF_REVIEW_FORBIDDEN", res.stderr)

    def test_law01_unauthorized_gate_approval_rejected(self) -> None:
        res = self._run_transition(
            "transition",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-test-item",
            "--session-id",
            "agent-sess-003",
            "--to-lane",
            "in-progress",
            "--to-gate-status",
            "GATE_3_APPROVED",
            "--event-type",
            "gate_approved",
            "--expected-version",
            "1",
            "--idempotency-key",
            "k-law01-unauth",
            "--harness",
            "antigravity",
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("LAW_01_GATE_AUTHORITY_REQUIRED", res.stderr)

        # Authorized via human-ivan succeeds
        res_ok = self._run_transition(
            "transition",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-test-item",
            "--session-id",
            "ivan-sess",
            "--to-lane",
            "in-progress",
            "--to-gate-status",
            "GATE_3_APPROVED",
            "--event-type",
            "gate_approved",
            "--expected-version",
            "1",
            "--idempotency-key",
            "k-law01-auth",
            "--harness",
            "human-ivan",
        )
        self.assertEqual(res_ok.returncode, 0, res_ok.stderr)

    def test_lease_conflict_blocks_other_session(self) -> None:
        claim1 = self._run_transition(
            "claim",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-test-item",
            "--session-id",
            "sess-a",
            "--ttl",
            "300",
        )
        self.assertEqual(claim1.returncode, 0, claim1.stderr)

        claim2 = self._run_transition(
            "claim",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-test-item",
            "--session-id",
            "sess-b",
            "--ttl",
            "300",
        )
        self.assertNotEqual(claim2.returncode, 0)
        self.assertIn("LEASE_CONFLICT", claim2.stderr)

        trans_b = self._run_transition(
            "transition",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-test-item",
            "--session-id",
            "sess-b",
            "--to-lane",
            "in-progress",
            "--expected-version",
            "1",
            "--idempotency-key",
            "k-lease-b",
            "--harness",
            "antigravity",
        )
        self.assertNotEqual(trans_b.returncode, 0)
        self.assertIn("LEASE_CONFLICT", trans_b.stderr)

        rel = self._run_transition(
            "release",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-test-item",
            "--session-id",
            "sess-a",
        )
        self.assertEqual(rel.returncode, 0, rel.stderr)

    def test_soft_wip_warning_emitted_without_blocking(self) -> None:
        for i in range(1, 5):
            self._write_item(
                item_id=f"M9{i}-wip-item",
                lane="in-progress",
                phase="RENDER",
                gate_status="GATE_2_APPROVED",
                wip_weight=1,
                version=1,
            )

        res = self._run_compile("--format", "all")
        self.assertEqual(res.returncode, 0, res.stderr)

        snapshot = json.loads(
            (self.tmp / "continuity" / "views" / "mission-control-snapshot.json").read_text(encoding="utf-8")
        )
        self.assertEqual(snapshot["wip_summary"]["in-progress"], 4)
        self.assertTrue(
            any(w["lane"] == "in-progress" and w["current_wip"] == 4 for w in snapshot["wip_warnings"]),
            f"Expected soft wip_warning for in-progress, got: {snapshot['wip_warnings']}",
        )

        verify_res = self._run_compile("--verify")
        self.assertEqual(verify_res.returncode, 0, verify_res.stderr)

    def test_sprints_optional_and_hash_backwards_compatible(self) -> None:
        # Compile with no sprints directory -> sprints == [] and hash matches baseline
        res1 = self._run_compile("--format", "json")
        self.assertEqual(res1.returncode, 0, res1.stderr)
        snap_path = self.tmp / "continuity" / "views" / "mission-control-snapshot.json"
        snap1 = json.loads(snap_path.read_text(encoding="utf-8"))
        self.assertEqual(snap1["sprints"], [])
        hash_without_sprints = snap1["projection_hash"]

        # Create empty continuity/sprints/ -> hash must remain identical
        sprints_dir = self.tmp / "continuity" / "sprints"
        sprints_dir.mkdir(parents=True, exist_ok=True)
        res2 = self._run_compile("--format", "json")
        self.assertEqual(res2.returncode, 0, res2.stderr)
        snap2 = json.loads(snap_path.read_text(encoding="utf-8"))
        self.assertEqual(snap2["projection_hash"], hash_without_sprints)

        # Add valid sprint YAML and optional sprint_id on work item
        (sprints_dir / "SPRINT-2026-W50.yaml").write_text(
            yaml.safe_dump(
                {
                    "sprint_id": "SPRINT-2026-W50",
                    "title": "Visualizer MVP",
                    "goal": "Ship localhost visualizer",
                    "status": "active",
                    "start_date": "2026-12-07",
                    "end_date": "2026-12-20",
                    "workspace_id": "move-common",
                },
                sort_keys=False,
            ),
            encoding="utf-8",
        )
        self._write_item(
            item_id="M99-test-item",
            lane="review",
            phase="RENDER",
            gate_status="AWAITING_GATE_3",
            wip_weight=1,
            builder_session_id="builder-sess-001",
            reviewer_session_id=None,
            sprint_id="SPRINT-2026-W50",
            version=1,
        )
        res3 = self._run_compile("--format", "all")
        self.assertEqual(res3.returncode, 0, res3.stderr)
        snap3 = json.loads(snap_path.read_text(encoding="utf-8"))
        self.assertEqual(len(snap3["sprints"]), 1)
        self.assertEqual(snap3["sprints"][0]["sprint_id"], "SPRINT-2026-W50")
        self.assertEqual(snap3["items"][0]["sprint_id"], "SPRINT-2026-W50")
        self.assertNotEqual(snap3["projection_hash"], hash_without_sprints)

        verify_ok = self._run_compile("--verify")
        self.assertEqual(verify_ok.returncode, 0, verify_ok.stderr)

        # Invalid sprint YAML must fail --verify
        (sprints_dir / "BAD-SPRINT.yaml").write_text(
            yaml.safe_dump({"sprint_id": "BAD-SPRINT", "status": "unknown"}, sort_keys=False),
            encoding="utf-8",
        )
        verify_bad = self._run_compile("--verify")
        self.assertNotEqual(verify_bad.returncode, 0)
        self.assertIn("Sprint 'BAD-SPRINT' schema invalid", verify_bad.stderr)

    def test_execution_hints_optional_and_validated(self) -> None:
        hints = {
            "strength": "standard",
            "locality": "remote_private_tunneled",
            "scheduling": "cooldown_preferred",
            "autonomy": "report_only",
            "required_capabilities": ["shell", "git_worktree"],
        }
        self._write_item(
            item_id="M98-hints-item",
            privacy_tier="tier-1-org-private",
            lane="ready",
            phase="RENDER",
            gate_status="GATE_2_APPROVED",
            wip_weight=0,
            needs_ivan=False,
            execution_hints=hints,
            version=1,
        )
        res = self._run_compile("--format", "all")
        self.assertEqual(res.returncode, 0, res.stderr)
        snap = json.loads(
            (self.tmp / "continuity" / "views" / "mission-control-snapshot.json").read_text(encoding="utf-8")
        )
        hinted = next(it for it in snap["items"] if it["item_id"] == "M98-hints-item")
        self.assertEqual(hinted["privacy_tier"], "tier-1-org-private")
        self.assertEqual(hinted["execution_hints"], hints)

        verify_ok = self._run_compile("--verify")
        self.assertEqual(verify_ok.returncode, 0, verify_ok.stderr)

        # Concrete harness/model keys inside execution_hints must fail schema validation
        self._write_item(
            item_id="M98-hints-item",
            execution_hints={"suggested_harness": "hermes", "suggested_model": "qwen3:8b"},
            version=1,
        )
        verify_bad = self._run_compile("--verify")
        self.assertNotEqual(verify_bad.returncode, 0)


if __name__ == "__main__":
    unittest.main()
