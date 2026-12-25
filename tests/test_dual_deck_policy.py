#!/usr/bin/env python3
"""Unit tests for M16 Dual-Deck schemas, governance policy, and R0 engine guards."""

from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from mission_control_transition import (  # noqa: E402
    evaluate_hotfix_eligibility,
    load_governance_policy,
    validate_track_sprint_binding,
)


def _base_work_item(**overrides: object) -> dict[str, object]:
    item: dict[str, object] = {
        "item_id": "M16-TEST-01",
        "layer": "layer-1",
        "workspace_id": "move-common",
        "plane": "engine",
        "privacy_tier": "tier-0-public",
        "title": "Test Dual-Deck Work Item",
        "lane": "ready",
        "phase": "CONCEIVE",
        "gate_status": "PENDING",
        "wip_weight": 1,
        "accountable_role": "ai-systems-engineer",
        "needs_ivan": False,
        "builder_session_id": None,
        "reviewer_session_id": None,
        "blueprint_ref": None,
        "receipt_ref": None,
        "depends_on": [],
        "updated_at": "2026-12-25T16:00:00Z",
        "version": 1,
    }
    item.update(overrides)
    return item


class DualDeckPolicyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        schema_dir = ROOT / "config" / "schema"
        cls.work_item_schema = json.loads((schema_dir / "work-item.schema.json").read_text(encoding="utf-8"))
        cls.work_intent_schema = json.loads((schema_dir / "work-intent.schema.json").read_text(encoding="utf-8"))
        cls.gov_policy_schema = json.loads((schema_dir / "governance-policy.schema.json").read_text(encoding="utf-8"))

    def test_work_item_backwards_compatible_and_dual_deck_fields(self) -> None:
        legacy = _base_work_item()
        jsonschema.validate(instance=legacy, schema=self.work_item_schema)

        dual_deck = _base_work_item(
            track="ops",
            risk_tier="T1",
            linked_intent_id="INT-2026-001",
            log_ref="logs/traces/M16-TEST-01.jsonl",
            execution_mode="hotfix",
        )
        jsonschema.validate(instance=dual_deck, schema=self.work_item_schema)

        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=_base_work_item(track="invalid-deck"), schema=self.work_item_schema)

        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=_base_work_item(risk_tier="T9"), schema=self.work_item_schema)

    def test_work_intent_schema_validation(self) -> None:
        valid_intent = {
            "intent_id": "INT-2026-089",
            "source_item_id": "CC-412",
            "workspace_id": "ws_client_alpha",
            "owner_role": "subsystem-manager",
            "goal": "Synthesize Q4 competitor pricing shifts into executive brief",
            "risk_tier": "T1",
            "status": "queued",
            "created_at": "2026-12-25T16:00:00Z",
            "linked_runtime_item_id": None,
            "output_schema": "deliverables/brief_v1.schema.json",
            "upward_badge": None,
            "budget_envelope": {"max_turns": 12, "max_tokens": 65536, "max_wall_time_sec": 900},
        }
        jsonschema.validate(instance=valid_intent, schema=self.work_intent_schema)

        bad_id = dict(valid_intent, intent_id="BAD-001")
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=bad_id, schema=self.work_intent_schema)

        missing_goal = dict(valid_intent)
        del missing_goal["goal"]
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=missing_goal, schema=self.work_intent_schema)

    def test_governance_policy_yaml_conforms_to_schema(self) -> None:
        policy = load_governance_policy(ROOT)
        self.assertIsNotNone(policy)
        jsonschema.validate(instance=policy, schema=self.gov_policy_schema)

    def test_validate_track_sprint_binding(self) -> None:
        ok_legacy, err_legacy = validate_track_sprint_binding({"item_id": "A", "sprint_id": "S1"})
        self.assertTrue(ok_legacy)
        self.assertIsNone(err_legacy)

        ok_sprint, err_sprint = validate_track_sprint_binding({"item_id": "B", "track": "sprint", "sprint_id": "S1"})
        self.assertTrue(ok_sprint)
        self.assertIsNone(err_sprint)

        ok_ops, err_ops = validate_track_sprint_binding({"item_id": "C", "track": "ops", "sprint_id": "S1"})
        self.assertFalse(ok_ops)
        self.assertIn("SPRINT_TRACK_MISMATCH", err_ops or "")

        ok_rt, err_rt = validate_track_sprint_binding({"item_id": "D", "track": "runtime", "sprint_id": "S1"})
        self.assertFalse(ok_rt)
        self.assertIn("SPRINT_TRACK_MISMATCH", err_rt or "")

    def test_evaluate_hotfix_eligibility(self) -> None:
        policy = load_governance_policy(ROOT)

        ok, reasons = evaluate_hotfix_eligibility(
            ["scripts/ai_bus.py", "tests/test_ai_bus.py"],
            blocking_live_work=True,
            zero_scope_creep=True,
            policy=policy,
        )
        self.assertTrue(ok, reasons)

        # (a) >2 files
        ok_many, reasons_many = evaluate_hotfix_eligibility(
            ["a.py", "b.py", "c.py"],
            blocking_live_work=True,
            zero_scope_creep=True,
            policy=policy,
        )
        self.assertFalse(ok_many)
        self.assertTrue(any("exceeds hotfix limit" in r for r in reasons_many))

        # (b) kernel path
        ok_kernel, reasons_kernel = evaluate_hotfix_eligibility(
            ["config/schema/work-item.schema.json"],
            blocking_live_work=True,
            zero_scope_creep=True,
            policy=policy,
        )
        self.assertFalse(ok_kernel)
        self.assertTrue(any("Kernel path" in r for r in reasons_kernel))

        # (c) not blocking live work
        ok_nonblock, _ = evaluate_hotfix_eligibility(
            ["scripts/ai_bus.py"],
            blocking_live_work=False,
            zero_scope_creep=True,
            policy=policy,
        )
        self.assertFalse(ok_nonblock)

        # (d) scope creep
        ok_creep, _ = evaluate_hotfix_eligibility(
            ["scripts/ai_bus.py"],
            blocking_live_work=True,
            zero_scope_creep=False,
            policy=policy,
        )
        self.assertFalse(ok_creep)


if __name__ == "__main__":
    unittest.main()
