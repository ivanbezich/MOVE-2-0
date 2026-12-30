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
if str(MOVE_ROOT) not in sys.path:
    sys.path.insert(0, str(MOVE_ROOT))
COMPILE_SCRIPT = MOVE_ROOT / "scripts" / "compile_mission_control.py"
TRANSITION_SCRIPT = MOVE_ROOT / "scripts" / "mission_control_transition.py"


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
            "accountable_role": "COREpump",  # plain-language: allow-code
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

    def _claim_item(self, item_id: str, session_id: str, harness: str = "antigravity") -> subprocess.CompletedProcess[str]:
        return self._run_transition(
            "claim", "--root", str(self.tmp), "--item-id", item_id,
            "--session-id", session_id, "--harness", harness, "--ttl", "300",
        )

    def test_interrupted_commit_blocks_snapshot_then_recovers_once(self) -> None:
        self.assertEqual(self._claim_item("M99-test-item", "test-A", "cli").returncode, 0)
        args = ["transition", "--root", str(self.tmp), "--item-id", "M99-test-item",
                "--session-id", "test-A", "--harness", "cli", "--to-lane", "review",
                "--expected-version", "1", "--idempotency-key", "interrupted"]
        crash = """
import os, sys, mission_control_storage, mission_control_transition
replace = os.replace
def interrupt(src, dest):
    if dest.name == 'events.jsonl':
        os._exit(73)
    replace(src, dest)
mission_control_storage.os.replace = interrupt
sys.exit(mission_control_transition.main())
"""
        failed = subprocess.run([sys.executable, "-B", "-c", crash, *args],
                                cwd=TRANSITION_SCRIPT.parent, timeout=30)
        self.assertEqual(failed.returncode, 73)
        base = self.tmp / "continuity"
        item = base / "items/M99-test-item.yaml"
        self.assertEqual(yaml.safe_load(item.read_text())["version"], 2)
        self.assertFalse((base / "events.jsonl").read_bytes())
        blocked = self._run_compile("--format", "json")
        self.assertNotEqual(blocked.returncode, 0)
        self.assertIn("Pending Mission Control", blocked.stderr)
        for _ in range(2):
            retry = self._run_transition(*args)
            self.assertEqual(retry.returncode, 0, retry.stderr)
            self.assertIn("IDEMPOTENT_REPLAY", retry.stdout)
        self.assertEqual(yaml.safe_load(item.read_text())["version"], 2)
        self.assertEqual(json.loads((base / "events.jsonl").read_bytes())["idempotency_key"], "interrupted")
        self.assertFalse((base / ".mc-local/pending.json").exists())
        self.assertEqual(self._run_compile("--format", "json").returncode, 0)

    def test_concurrent_claims_have_one_owner(self) -> None:
        args = [sys.executable, str(TRANSITION_SCRIPT), "claim", "--root", str(self.tmp),
                "--item-id", "M99-test-item", "--session-id"]
        workers = {s: subprocess.Popen([*args, s], stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                       text=True) for s in ("test-A", "test-B")}
        results = {s: p.communicate(timeout=30) for s, p in workers.items()}
        self.assertEqual(sorted(p.returncode for p in workers.values()), [0, 1], results)
        lease = self.tmp / "continuity/leases/M99-test-item.lease.json"
        owner = json.loads(lease.read_bytes())["session_id"]
        self.assertIn("CLAIMED", results.pop(owner)[0])
        self.assertIn("LEASE_CONFLICT", results.popitem()[1][1])

    def _pickup_fixture(self):
        base = self.tmp / "continuity"
        note = self.tmp / "staging/outputs/return.md"
        note.parent.mkdir(parents=True)
        note.write_text("Original checkpoint", encoding="utf-8")
        (base / "pickup.yaml").write_text(yaml.safe_dump({
            "current": "MC1", "sources": {"MC1": "staging/outputs/return.md"},
            "holds": ["No dispatch"], "return_point": "Check evidence",
            "supersedes": "Old instructions",
        }), encoding="utf-8")
        state = base / "current-state.yaml"
        data = yaml.safe_load(state.read_bytes())
        data["approved_decisions"] = [{"id": "MC1-rule", "summary": "Original decision"}]
        state.write_text(yaml.safe_dump(data), encoding="utf-8")
        result = self._run_compile()
        self.assertEqual(result.returncode, 0, result.stderr)
        return note, state, base / "views/mission-control-snapshot.json"

    def test_pickup_separates_conversation_from_halted_technical_checkpoint(self):
        _, state, _ = self._pickup_fixture()
        data = yaml.safe_load(state.read_bytes())
        data.update(as_of_checkpoint="unrelated-onboarding.md", gate_status="HALTED",
                    permitted_next=["Revisit onboarding after authorization"])
        state.write_text(yaml.safe_dump(data), encoding="utf-8")
        self.assertEqual(self._run_compile().returncode, 0)
        result = self._run_compile("--pickup")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Technical checkpoint (separate from conversation): unrelated-onboarding.md | gate: HALTED", result.stdout)
        self.assertIn("Conversation: MC1", result.stdout)
        self.assertIn("Return point: Check evidence", result.stdout)
        self.assertNotIn("Revisit onboarding", result.stdout)
        self.assertIn("HOLD No dispatch", result.stdout)

    def test_pickup_decision_only_revision_preserves_holds(self):
        _, state, snapshot = self._pickup_fixture()
        before = snapshot.read_bytes()
        state.write_text(state.read_text().replace("Original decision", "Correction"))
        result = self._run_compile("--pickup", "--topic", "MC1")
        self.assertEqual(result.returncode, 1, result.stderr)
        for phrase in ("Recheck decisions: MC1-rule", "MC1-rule: Correction", "HOLD No dispatch",
                       "Supersedes: Old instructions"):
            self.assertIn(phrase, result.stdout)
        self.assertNotIn("Original decision", result.stdout)
        self.assertEqual(before, snapshot.read_bytes())
        self.assertEqual(self._run_compile("--verify").returncode, 1)

    def test_pickup_reports_changed_or_missing_handoff(self):
        note, _, _ = self._pickup_fixture()
        self.assertEqual(self._run_compile("--pickup").returncode, 0)
        note.write_text("Updated checkpoint")
        self.assertIn("Recheck sources: MC1", self._run_compile("--pickup").stdout)
        note.unlink()
        result = self._run_compile("--pickup")
        self.assertEqual(result.returncode, 2)
        self.assertIn("HOLD No dispatch", result.stdout)
        self.assertNotIn("Read first", result.stdout)

    def test_pickup_staged_receipt_does_not_reopen_closed_item(self):
        ref = "continuity/receipts/check.md"
        receipt = self.tmp / ref
        receipt.write_text("---\ntask_id: M99-test-item\nstatus: staged-for-execution\n---\n")
        self._write_item(lane="done", gate_status="CLOSED", reviewer_session_id="reviewer",
                         needs_ivan=False, receipt_ref=ref)
        _, _, snapshot = self._pickup_fixture()
        result = self._run_compile("--pickup")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("closure recorded, evidence incomplete", result.stdout)
        self.assertEqual(json.loads(snapshot.read_bytes())["needs_ivan_queue"], [])
        receipt.write_text("---\ntask_id: M99-test-item\nstatus: CLOSED\n---\n")
        result = self._run_compile("--pickup")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Recheck receipts: M99-test-item", result.stdout)
        self.assertNotIn("evidence incomplete", result.stdout)

    def test_validate_receipt_ref_enforces_path_and_closed_items(self):
        from scripts.mission_control_pickup import validate_receipt_ref

        ref = "continuity/receipts/multi.md"
        receipt = self.tmp / ref
        receipt.write_text(
            "---\ntask_id: parent-item\nclosed_items:\n  - M99-child\nstatus: CLOSED\n---\n",
            encoding="utf-8",
        )
        # Bare filename rejected
        _, err = validate_receipt_ref(self.tmp, "multi.md", "M99-child")
        self.assertIsNotNone(err)
        # Absolute path rejected by default, normalized when allowed
        abs_ref = str(receipt)
        _, err = validate_receipt_ref(self.tmp, abs_ref, "M99-child", allow_absolute=False)
        self.assertIn("workspace-relative", err or "")
        norm, err = validate_receipt_ref(self.tmp, abs_ref, "M99-child", allow_absolute=True)
        self.assertIsNone(err)
        self.assertEqual(norm, ref)
        # Multi-item closed_items accepted, unrelated item rejected
        norm, err = validate_receipt_ref(self.tmp, ref, "M99-child")
        self.assertIsNone(err)
        self.assertEqual(norm, ref)
        _, err = validate_receipt_ref(self.tmp, ref, "M99-unrelated")
        self.assertEqual(err, "Receipt does not identify this item.")
        # Missing CLOSED status rejected
        receipt.write_text("---\ntask_id: M99-child\n---\n", encoding="utf-8")
        _, err = validate_receipt_ref(self.tmp, ref, "M99-child")
        self.assertEqual(err, "Receipt does not record final closure.")

    def test_transition_rejects_invalid_receipt_on_close(self):
        self._write_item(
            item_id="M99-close",
            lane="review",
            phase="RENDER",
            gate_status="PENDING",
            builder_session_id="builder-1",
            reviewer_session_id="reviewer-1",
        )
        bad = self.tmp / "continuity/receipts/bad.md"
        bad.write_text("---\ntask_id: M99-other\nstatus: CLOSED\n---\n", encoding="utf-8")
        proc = subprocess.run(
            [
                sys.executable,
                str(TRANSITION_SCRIPT),
                "transition",
                "--root", str(self.tmp),
                "--item-id", "M99-close",
                "--to-lane", "done",
                "--to-phase", "EVOLVE",
                "--to-gate-status", "CLOSED",
                "--event-type", "closed",
                "--expected-version", "1",
                "--session-id", "reviewer-1",
                "--harness", "human-ivan",
                "--actor", "human-ivan",
                "--idempotency-key", "test-close-bad",
                "--receipt", "continuity/receipts/bad.md",
            ],
            capture_output=True,
            text=True,
        )
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("INVALID_RECEIPT_REF", proc.stderr)

    def test_pickup_ignores_stale_queue_even_with_copied_hash(self):
        _, _, snapshot = self._pickup_fixture()
        data = json.loads(snapshot.read_bytes())
        data["needs_ivan_queue"] = [{"item_id": "obsolete"}]
        snapshot.write_text(json.dumps(data))
        result = self._run_compile("--pickup")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Open flags: 0", result.stdout)
        self.assertIn("needs_ivan_queue", result.stdout)
        self.assertNotIn("obsolete", result.stdout)

    def test_decisions_due_are_scoped_separately_from_flags(self):
        self._write_item(needs_ivan=True)
        self._pickup_fixture()
        path = self.tmp / "continuity/pickup.yaml"
        index = yaml.safe_load(path.read_bytes())
        self.assertIn("conversation: unknown", self._run_compile("--pickup").stdout)
        for due, expected in [([], "none recorded"), (["Approve revised scope?"], "Approve revised scope?")]:
            index["decisions_due"] = due
            path.write_text(yaml.safe_dump(index), encoding="utf-8")
            self.assertEqual(self._run_compile().returncode, 0)
            check = self._run_compile("--pickup")
            self.assertEqual(check.returncode, 0, check.stderr)
            self.assertIn("Open flags: 1", check.stdout)
            self.assertIn("Decisions due for this conversation: " + expected, check.stdout)

    def test_pickup_blocks_conflicting_ledger_and_unknown_topic(self):
        self._pickup_fixture()
        self.assertEqual(self._run_compile("--pickup", "--topic", "OTHER").returncode, 2)
        (self.tmp / "continuity/events.jsonl").write_text(json.dumps({
            "item_id": "M99-test-item", "new_state": {"version": 99}
        }))
        result = self._run_compile("--pickup")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Ledger disagrees", result.stdout)

    def test_cas_mismatch_rejected(self) -> None:
        self.assertEqual(self._claim_item("M99-test-item", "reviewer-sess-002").returncode, 0)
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
        self.assertEqual(self._claim_item("M99-test-item", "reviewer-sess-002").returncode, 0)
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
        self.assertEqual(self._claim_item("M99-test-item", "builder-sess-001").returncode, 0)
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
            "k-review-self",
            "--harness",
            "antigravity",
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("SELF_REVIEW_FORBIDDEN", res.stderr)

    def test_dec06_direct_in_progress_to_done_self_review_rejected(self) -> None:
        self._write_item(
            item_id="M99-direct-done",
            lane="in-progress",
            phase="RENDER",
            gate_status="GATE_2_APPROVED",
            builder_session_id="builder-sess-001",
            reviewer_session_id=None,
        )
        self.assertEqual(self._claim_item("M99-direct-done", "builder-sess-001").returncode, 0)
        res = self._run_transition(
            "transition",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-direct-done",
            "--session-id",
            "builder-sess-001",
            "--to-lane",
            "done",
            "--expected-version",
            "1",
            "--idempotency-key",
            "k-review-direct-done",
            "--harness",
            "antigravity",
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("SELF_REVIEW_FORBIDDEN", res.stderr)

    def test_dec06_fast_track_waiver_allows_close(self) -> None:
        self._write_item(
            item_id="M99-fast-track",
            lane="review",
            phase="RENDER",
            gate_status="AWAITING_GATE_3",
            execution_mode="fast-track",
            builder_session_id="builder-sess-001",
            reviewer_session_id=None,
        )
        self.assertEqual(self._claim_item("M99-fast-track", "builder-sess-001").returncode, 0)
        res = self._run_transition(
            "transition",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-fast-track",
            "--session-id",
            "builder-sess-001",
            "--to-lane",
            "done",
            "--to-gate-status",
            "CLOSED",
            "--expected-version",
            "1",
            "--idempotency-key",
            "k-review-waiver",
            "--harness",
            "antigravity",
            "--review-waiver",
            "fast-track <=5 files, 0 Red Lines",
        )
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        updated = yaml.safe_load(
            (self.tmp / "continuity" / "items" / "M99-fast-track.yaml").read_text(encoding="utf-8")
        )
        self.assertEqual(updated["lane"], "done")
        self.assertEqual(updated["gate_status"], "CLOSED")
        self.assertEqual(updated["review_waiver"], "fast-track <=5 files, 0 Red Lines")

    def test_deprecated_dec06_waiver_cli_alias_warns(self) -> None:  # plain-language: allow-code
        self._write_item(
            item_id="M99-fast-track-legacy-cli",
            lane="review",
            phase="RENDER",
            gate_status="AWAITING_GATE_3",
            execution_mode="fast-track",
            builder_session_id="builder-sess-001",
            reviewer_session_id=None,
        )
        self.assertEqual(self._claim_item("M99-fast-track-legacy-cli", "builder-sess-001").returncode, 0)
        res = self._run_transition(
            "transition",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-fast-track-legacy-cli",
            "--session-id",
            "builder-sess-001",
            "--to-lane",
            "done",
            "--to-gate-status",
            "CLOSED",
            "--expected-version",
            "1",
            "--idempotency-key",
            "k-review-legacy-cli",
            "--harness",
            "antigravity",
            "--dec06-waiver",  # plain-language: allow-code
            "legacy alias test",
        )
        self.assertEqual(res.returncode, 0, msg=res.stderr)
        self.assertIn("DEPRECATION:", res.stderr)
        updated = yaml.safe_load(
            (self.tmp / "continuity" / "items" / "M99-fast-track-legacy-cli.yaml").read_text(encoding="utf-8")
        )
        self.assertEqual(updated["review_waiver"], "legacy alias test")

    def test_dec06_fast_track_without_waiver_still_rejected(self) -> None:
        self._write_item(
            item_id="M99-fast-track-no-waiver",
            lane="review",
            phase="RENDER",
            gate_status="AWAITING_GATE_3",
            execution_mode="fast-track",
            builder_session_id="builder-sess-001",
            reviewer_session_id=None,
        )
        self.assertEqual(self._claim_item("M99-fast-track-no-waiver", "builder-sess-001").returncode, 0)
        res = self._run_transition(
            "transition",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-fast-track-no-waiver",
            "--session-id",
            "builder-sess-001",
            "--to-lane",
            "done",
            "--to-gate-status",
            "CLOSED",
            "--expected-version",
            "1",
            "--idempotency-key",
            "k-review-no-waiver",
            "--harness",
            "antigravity",
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("SELF_REVIEW_FORBIDDEN", res.stderr)

    def test_dec06_waiver_rejected_on_governed_item(self) -> None:
        self._write_item(
            item_id="M99-governed",
            lane="review",
            phase="RENDER",
            gate_status="AWAITING_GATE_3",
            execution_mode="governed",
            builder_session_id="builder-sess-001",
            reviewer_session_id=None,
        )
        self.assertEqual(self._claim_item("M99-governed", "reviewer-sess-002").returncode, 0)
        res = self._run_transition(
            "transition",
            "--root",
            str(self.tmp),
            "--item-id",
            "M99-governed",
            "--session-id",
            "reviewer-sess-002",
            "--to-lane",
            "done",
            "--to-gate-status",
            "CLOSED",
            "--expected-version",
            "1",
            "--idempotency-key",
            "k-review-gov-waiver",
            "--harness",
            "antigravity",
            "--review-waiver",
            "attempted bypass",
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("REVIEW_WAIVER_REQUIRES_FAST_TRACK", res.stderr)

    def test_law01_unauthorized_gate_approval_rejected(self) -> None:
        self.assertEqual(self._claim_item("M99-test-item", "agent-sess-003").returncode, 0)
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

        # Authorized via human-ivan succeeds after releasing agent lease
        self.assertEqual(
            self._run_transition(
                "release", "--root", str(self.tmp), "--item-id", "M99-test-item",
                "--session-id", "agent-sess-003",
            ).returncode,
            0,
        )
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

    def test_transition_requires_active_lease_for_agents(self) -> None:
        # Agent without a claim is rejected with LEASE_REQUIRED
        no_lease = self._run_transition(
            "transition", "--root", str(self.tmp), "--item-id", "M99-test-item",
            "--session-id", "agy-sess-1", "--harness", "antigravity",
            "--to-lane", "in-progress", "--expected-version", "1",
            "--idempotency-key", "k-no-lease",
        )
        self.assertNotEqual(no_lease.returncode, 0)
        self.assertIn("LEASE_REQUIRED", no_lease.stderr)

        # Claiming as AGY lets AGY transition and blocks Hermes
        self.assertEqual(self._claim_item("M99-test-item", "agy-sess-1", "antigravity").returncode, 0)
        hermes_conflict = self._run_transition(
            "transition", "--root", str(self.tmp), "--item-id", "M99-test-item",
            "--session-id", "hermes-sess-1", "--harness", "hermes",
            "--to-lane", "in-progress", "--expected-version", "1",
            "--idempotency-key", "k-hermes-conflict",
        )
        self.assertNotEqual(hermes_conflict.returncode, 0)
        self.assertIn("LEASE_CONFLICT", hermes_conflict.stderr)

        agy_ok = self._run_transition(
            "transition", "--root", str(self.tmp), "--item-id", "M99-test-item",
            "--session-id", "agy-sess-1", "--harness", "antigravity",
            "--to-lane", "in-progress", "--expected-version", "1",
            "--idempotency-key", "k-agy-ok",
        )
        self.assertEqual(agy_ok.returncode, 0, agy_ok.stderr)

        # human-ivan is still blocked while AGY holds the lease
        ivan_conflict = self._run_transition(
            "transition", "--root", str(self.tmp), "--item-id", "M99-test-item",
            "--session-id", "ivan-sess-1", "--harness", "human-ivan",
            "--to-lane", "review", "--expected-version", "2",
            "--idempotency-key", "k-ivan-conflict",
        )
        self.assertNotEqual(ivan_conflict.returncode, 0)
        self.assertIn("LEASE_CONFLICT", ivan_conflict.stderr)

        # After release, human-ivan can transition without claiming
        self.assertEqual(
            self._run_transition(
                "release", "--root", str(self.tmp), "--item-id", "M99-test-item",
                "--session-id", "agy-sess-1",
            ).returncode,
            0,
        )
        ivan_ok = self._run_transition(
            "transition", "--root", str(self.tmp), "--item-id", "M99-test-item",
            "--session-id", "ivan-sess-1", "--harness", "human-ivan",
            "--to-lane", "review", "--expected-version", "2",
            "--idempotency-key", "k-ivan-ok",
        )
        self.assertEqual(ivan_ok.returncode, 0, ivan_ok.stderr)

    def test_pickup_surfaces_active_leases(self) -> None:
        self._pickup_fixture()
        self.assertEqual(self._claim_item("M99-test-item", "agy-sess-42", "antigravity").returncode, 0)
        self.assertEqual(self._run_compile().returncode, 0)
        pickup = self._run_compile("--pickup")
        self.assertEqual(pickup.returncode, 0, pickup.stderr)
        self.assertIn("LEASE M99-test-item: session=agy-sess-42 harness=antigravity", pickup.stdout)

        self.assertEqual(
            self._run_transition(
                "release", "--root", str(self.tmp), "--item-id", "M99-test-item",
                "--session-id", "agy-sess-42",
            ).returncode,
            0,
        )
        self.assertEqual(self._run_compile().returncode, 0)
        pickup_after = self._run_compile("--pickup")
        self.assertEqual(pickup_after.returncode, 0, pickup_after.stderr)
        self.assertNotIn("LEASE M99-test-item:", pickup_after.stdout)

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

    def test_cannot_jump_to_review_from_backlog_or_empty_conceive(self) -> None:
        self._write_item(
            item_id="OI-jump-test",
            lane="backlog",
            phase="CONCEIVE",
            gate_status="PENDING",
            builder_session_id=None,
            blueprint_ref=None,
            receipt_ref=None,
            version=1,
        )
        # Even human-ivan cannot jump directly from backlog -> review
        bad_jump = self._run_transition(
            "transition", "--root", str(self.tmp), "--item-id", "OI-jump-test",
            "--session-id", "ivan-1", "--harness", "human-ivan",
            "--to-lane", "review", "--expected-version", "1",
            "--idempotency-key", "k-bad-jump",
        )
        self.assertNotEqual(bad_jump.returncode, 0)
        self.assertIn("INVALID_REVIEW_TRANSITION", bad_jump.stderr)

        # Moving to in-progress is allowed
        ok_inprog = self._run_transition(
            "transition", "--root", str(self.tmp), "--item-id", "OI-jump-test",
            "--session-id", "ivan-1", "--harness", "human-ivan",
            "--to-lane", "in-progress", "--expected-version", "1",
            "--idempotency-key", "k-ok-inprog",
        )
        self.assertEqual(ok_inprog.returncode, 0, ok_inprog.stderr)

        # Still cannot move CONCEIVE with no output/refs into review
        bad_empty = self._run_transition(
            "transition", "--root", str(self.tmp), "--item-id", "OI-jump-test",
            "--session-id", "ivan-1", "--harness", "human-ivan",
            "--to-lane", "review", "--expected-version", "2",
            "--idempotency-key", "k-bad-empty",
        )
        self.assertNotEqual(bad_empty.returncode, 0)
        self.assertIn("REVIEW_REQUIRES_OUTPUT", bad_empty.stderr)

    def test_dep_blocked_guard_and_override(self) -> None:
        self._write_item(
            item_id="OI-dep-upstream",
            lane="backlog",
            phase="CONCEIVE",
            gate_status="PENDING",
            builder_session_id=None,
            blueprint_ref=None,
            receipt_ref=None,
            version=1,
        )
        self._write_item(
            item_id="OI-dep-downstream",
            lane="ready",
            phase="ORGANIZE",
            gate_status="GATE_1_APPROVED",
            depends_on=["OI-dep-upstream"],
            builder_session_id=None,
            blueprint_ref=None,
            receipt_ref=None,
            version=1,
        )

        # Claiming downstream while upstream is not done must fail with DEP_BLOCKED
        blocked_claim = self._run_transition(
            "claim", "--root", str(self.tmp), "--item-id", "OI-dep-downstream",
            "--session-id", "sess-d1", "--harness", "antigravity",
        )
        self.assertNotEqual(blocked_claim.returncode, 0)
        self.assertIn("DEP_BLOCKED", blocked_claim.stderr)

        # Override lets claim proceed and logs dep_override_reason
        override_claim = self._run_transition(
            "claim", "--root", str(self.tmp), "--item-id", "OI-dep-downstream",
            "--session-id", "sess-d1", "--harness", "antigravity",
            "--allow-dep-override", "prep docs only",
        )
        self.assertEqual(override_claim.returncode, 0, override_claim.stderr)
        self.assertIn("DEP_OVERRIDE", override_claim.stderr)

        # Moving downstream to in-progress without override must still fail with DEP_BLOCKED
        blocked_trans = self._run_transition(
            "transition", "--root", str(self.tmp), "--item-id", "OI-dep-downstream",
            "--session-id", "sess-d1", "--harness", "antigravity",
            "--to-lane", "in-progress", "--expected-version", "1",
            "--idempotency-key", "k-dep-blocked-trans",
        )
        self.assertNotEqual(blocked_trans.returncode, 0)
        self.assertIn("DEP_BLOCKED", blocked_trans.stderr)

        # Claiming upstream while downstream holds an active lease warns on stderr
        upstream_claim = self._run_transition(
            "claim", "--root", str(self.tmp), "--item-id", "OI-dep-upstream",
            "--session-id", "sess-u1", "--harness", "antigravity",
        )
        self.assertEqual(upstream_claim.returncode, 0, upstream_claim.stderr)
        self.assertIn("DEP_NEIGHBOR_WARNING", upstream_claim.stderr)
        self.assertIn("OI-dep-downstream", upstream_claim.stderr)

        # Once upstream is done, downstream claim succeeds cleanly with zero DEP_BLOCKED
        self._run_transition(
            "release", "--root", str(self.tmp), "--item-id", "OI-dep-downstream",
            "--session-id", "sess-d1",
        )
        self._write_item(
            item_id="OI-dep-upstream",
            lane="done",
            phase="EVOLVE",
            gate_status="CLOSED",
            version=2,
        )
        ok_claim = self._run_transition(
            "claim", "--root", str(self.tmp), "--item-id", "OI-dep-downstream",
            "--session-id", "sess-d2", "--harness", "hermes",
        )
        self.assertEqual(ok_claim.returncode, 0, ok_claim.stderr)
        self.assertNotIn("DEP_BLOCKED", ok_claim.stderr)


    def test_receipt_audit_checks_containment_and_files(self) -> None:
        receipts_dir = self.tmp / "continuity" / "receipts"
        receipts_dir.mkdir(parents=True, exist_ok=True)
        (receipts_dir / "RECEIPT_OK.md").write_text("# Receipt\nstatus: CLOSED\n", encoding="utf-8")

        # Valid relative receipt_ref and valid bare-filename fallback
        self._write_item(item_id="OI-ra-valid", lane="done", phase="EVOLVE", gate_status="CLOSED",
                         receipt_ref="continuity/receipts/RECEIPT_OK.md", version=1)
        self._write_item(item_id="OI-ra-bare", lane="done", phase="EVOLVE", gate_status="CLOSED",
                         receipt_ref="RECEIPT_OK.md", version=1)
        # Missing receipt_ref on done item
        self._write_item(item_id="OI-ra-missing", lane="done", phase="EVOLVE", gate_status="CLOSED",
                         receipt_ref=None, version=1)
        # Broken / wrong-dir / directory / traversal / absolute receipt_ref
        self._write_item(item_id="OI-ra-wrongdir", lane="done", phase="EVOLVE", gate_status="CLOSED",
                         receipt_ref="wrong/dir/RECEIPT_OK.md", version=1)
        self._write_item(item_id="OI-ra-dir", lane="done", phase="EVOLVE", gate_status="CLOSED",
                         receipt_ref="continuity/receipts", version=1)
        self._write_item(item_id="OI-ra-dot", lane="done", phase="EVOLVE", gate_status="CLOSED",
                         receipt_ref=".", version=1)
        self._write_item(item_id="OI-ra-traversal", lane="done", phase="EVOLVE", gate_status="CLOSED",
                         receipt_ref="../outside.md", version=1)
        self._write_item(item_id="OI-ra-abs", lane="done", phase="EVOLVE", gate_status="CLOSED",
                         receipt_ref=str((receipts_dir / "RECEIPT_OK.md").resolve()), version=1)
        # Non-done item without receipt_ref must be ignored
        self._write_item(item_id="OI-ra-open", lane="backlog", phase="CONCEIVE", gate_status="PENDING",
                         receipt_ref=None, version=1)

        res = self._run_compile("--format", "all")
        self.assertEqual(res.returncode, 0, res.stderr)
        snap = json.loads(
            (self.tmp / "continuity" / "views" / "mission-control-snapshot.json").read_text(encoding="utf-8")
        )
        ra = snap["receipt_audit"]
        self.assertEqual(ra["done_items_count"], 8)
        self.assertEqual(ra["missing_receipt_ref"], ["OI-ra-missing"])
        self.assertEqual(
            [r["item_id"] for r in ra["broken_receipt_ref"]],
            ["OI-ra-abs", "OI-ra-dir", "OI-ra-dot", "OI-ra-traversal", "OI-ra-wrongdir"],
        )
        self.assertIsNotNone(ra["advisory"])

        board_md = (self.tmp / "continuity" / "views" / "board.md").read_text(encoding="utf-8")
        self.assertIn("## Receipt Audit (Warning-Only)", board_md)
        self.assertIn("OI-ra-missing", board_md)
        self.assertIn("OI-ra-traversal", board_md)


if __name__ == "__main__":
    unittest.main()
