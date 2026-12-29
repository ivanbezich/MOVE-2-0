#!/usr/bin/env python3
"""Offline unit tests for scripts/routing_maintenance.py (synthetic fixtures only)."""

from __future__ import annotations

import json
import sys
import tempfile
import time
import unittest
from pathlib import Path

import yaml

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

from routing_maintenance import (  # noqa: E402
    compute_sync_diff,
    compute_telemetry_digest,
    evaluate_spike_result,
    run_spike_test,
)


class TestRoutingMaintenance(unittest.TestCase):
    def test_sync_diff_detects_in_sync_and_drifted_entries(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td)
            reg_json = tmp / "resources.json"
            reg_yaml = tmp / "resource-registry.yaml"
            reg_json.write_text(
                json.dumps(
                    {
                        "resources": [
                            {
                                "resource_id": "res-a",
                                "status": "active",
                                "cost_tier": "free",
                                "zdr_status": "not-zdr",
                                "routing_endpoint": {"model": "model-v2", "priority_rank": 50},
                            },
                            {
                                "resource_id": "res-b",
                                "status": "active",
                                "cost_tier": "local_owned",
                                "zdr_status": "zdr",
                                "routing_endpoint": {"model": "local-m1", "priority_rank": 10},
                            },
                        ]
                    }
                ),
                encoding="utf-8",
            )
            reg_yaml.write_text(
                yaml.safe_dump(
                    {
                        "resources": [
                            {
                                "resource_id": "res-a",
                                "status": "active",
                                "cost_tier": "free",
                                "zdr_status": "not-zdr",
                                "routing_endpoint": {"model": "model-v1", "priority_rank": 50},
                            },
                            {
                                "resource_id": "res-b",
                                "status": "active",
                                "cost_tier": "local_owned",
                                "zdr_status": "zdr",
                                "routing_endpoint": {"model": "local-m1", "priority_rank": 10},
                            },
                        ]
                    }
                ),
                encoding="utf-8",
            )
            diff = compute_sync_diff(reg_json, reg_yaml)
            self.assertEqual(diff["in_sync_count"], 1)
            self.assertEqual(len(diff["drifted"]), 1)
            self.assertEqual(diff["drifted"][0]["resource_id"], "res-a")
            self.assertIn("routing_endpoint.model", diff["drifted"][0]["diffs"])

    def test_evaluate_spike_result_gates(self) -> None:
        ok = evaluate_spike_result(200, '```json\n{"ok": true}\n```', 1200, max_latency_ms=5000, expect_json=True)
        self.assertTrue(ok["passed"])

        slow = evaluate_spike_result(200, '{"ok": true}', 6100, max_latency_ms=5000, expect_json=True)
        self.assertFalse(slow["passed"])
        self.assertIn("latency_ms=6100>5000", slow["reasons"])

        deep_ok = evaluate_spike_result(200, '{"ok": true}', 6400, max_latency_ms=8000, expect_json=True)
        self.assertTrue(deep_ok["passed"])

        bad_json = evaluate_spike_result(200, "not-json", 400, max_latency_ms=5000, expect_json=True)
        self.assertFalse(bad_json["passed"])
        self.assertIn("invalid_json", bad_json["reasons"])

        leaked_think = evaluate_spike_result(200, "<think>x</think>ok", 400, max_latency_ms=5000)
        self.assertFalse(leaked_think["passed"])
        self.assertIn("leaked_reasoning_tags", leaked_think["reasons"])

    def test_spike_test_dry_run_selects_deep_ceiling_and_law06_block(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            reg_json = Path(td) / "resources.json"
            reg_json.write_text(
                json.dumps(
                    {
                        "resources": [
                            {
                                "resource_id": "free-deep-ep",
                                "cost_tier": "free",
                                "zdr_status": "not-zdr",
                                "tags": ["tier-1-blocked"],
                                "routing_endpoint": {
                                    "protocol": "openai",
                                    "base_url": "https://example.invalid/v1",
                                    "model": "synthetic-deep",
                                    "model_strength": "deep",
                                },
                            }
                        ]
                    }
                ),
                encoding="utf-8",
            )
            res = run_spike_test(reg_json, "free-deep-ep", latency_ms=5000, deep_latency_ms=8000, dry_run=True)
            self.assertTrue(res["passed"])
            self.assertEqual(res["max_latency_ms"], 8000)
            self.assertTrue(res["tier1_blocked"])

    def test_telemetry_digest_aggregates_errors_cooldowns_and_proposals(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rt = Path(td)
            (rt / "routing_telemetry.jsonl").write_text(
                "\n".join(
                    [
                        json.dumps({"resource_id": "ep-1", "valid": False, "error": "HTTP 404: Not Found"}),
                        json.dumps({"resource_id": "ep-1", "valid": False, "error": "HTTP 429 rate-limited"}),
                        json.dumps({"resource_id": "ep-2", "valid": True}),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            (rt / "quota_ledger.json").write_text(
                json.dumps({"ep-1": {"cooldown_until": time.time() + 120, "exhausted": False}}),
                encoding="utf-8",
            )
            (rt / "routing_proposals.yaml").write_text(
                yaml.safe_dump(
                    {
                        "pending_proposals": {
                            "ready_scope": {"validated_runs": 4, "status": "awaiting_hitl_approval"},
                            "early_scope": {"validated_runs": 2, "status": "awaiting_hitl_approval"},
                        }
                    }
                ),
                encoding="utf-8",
            )
            digest = compute_telemetry_digest(rt, min_proposal_runs=3)
            self.assertEqual(digest["telemetry_by_resource"]["ep-1"]["errors_404"], 1)
            self.assertEqual(digest["telemetry_by_resource"]["ep-1"]["errors_429"], 1)
            self.assertEqual(digest["active_cooldowns_or_exhausted"], ["ep-1"])
            self.assertEqual([p["scope"] for p in digest["proposals_ready_for_hitl"]], ["ready_scope"])

    def test_telemetry_digest_tracks_402_tokens_and_circuit_states(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            rt = Path(td)
            now = time.time()
            (rt / "routing_telemetry.jsonl").write_text(
                "\n".join(
                    [
                        json.dumps(
                            {
                                "resource_id": "ep-ok",
                                "valid": True,
                                "tokens_in": 150,
                                "tokens_out": 40,
                                "cached_tokens": 90,
                            }
                        ),
                        json.dumps(
                            {
                                "resource_id": "ep-402",
                                "valid": False,
                                "error_class": "quota",
                                "error": "Payment Required",
                            }
                        ),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )
            (rt / "quota_ledger.json").write_text(
                json.dumps(
                    {
                        "ep-402": {
                            "quota_state": {
                                "parked": True,
                                "parked_until": now + 3600,
                                "status_code": 402,
                            }
                        },
                        "ep-5xx": {
                            "circuit_state": {
                                "state": "open",
                                "opened_at": now,
                                "cooldown_secs": 120,
                            }
                        },
                    }
                ),
                encoding="utf-8",
            )
            digest = compute_telemetry_digest(rt)
            self.assertEqual(digest["telemetry_by_resource"]["ep-ok"]["tokens_in"], 150)
            self.assertEqual(digest["telemetry_by_resource"]["ep-ok"]["tokens_out"], 40)
            self.assertEqual(digest["telemetry_by_resource"]["ep-ok"]["cached_tokens"], 90)
            self.assertEqual(digest["telemetry_by_resource"]["ep-402"]["errors_402"], 1)
            self.assertEqual(digest["quota_parked"], ["ep-402"])
            self.assertEqual(digest["circuit_open"], ["ep-5xx"])


if __name__ == "__main__":
    unittest.main()
