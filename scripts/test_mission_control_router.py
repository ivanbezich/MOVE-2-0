#!/usr/bin/env python3
"""Unit tests for M13.3b deterministic claim-time router (mission_control_router.py + mission_control_transition.py)."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from mission_control_router import (  # noqa: E402
    evaluate_claim_route,
    evaluate_scope_route,
    format_boot_summary,
)


SAMPLE_RESOURCES = [
    {
        "resource_id": "local-ollama",
        "category": "ai_model",
        "status": "active",
        "privacy_tier": "tier-1-personal-private",
        "cost_tier": "local_owned",
        "billing_mode": "local_owned",
        "zdr_status": "zdr",
        "capabilities": ["summarize", "code", "deep_reasoning"],
        "tags": ["local_only"],
    },
    {
        "resource_id": "oracle-ollama-arm-01",
        "category": "ai_model",
        "status": "active",
        "privacy_tier": "tier-1-personal-private",
        "cost_tier": "always_free",
        "billing_mode": "always_free",
        "zdr_status": "zdr",
        "capabilities": ["summarize", "research", "deep_reasoning"],
        "tags": ["remote_private_tunneled"],
    },
    {
        "resource_id": "free-logging-cloud",
        "category": "ai_model",
        "status": "active",
        "privacy_tier": "tier-0-public",
        "cost_tier": "free",
        "billing_mode": "free",
        "zdr_status": "not-zdr",
        "capabilities": ["summarize", "deep_reasoning"],
        "tags": ["tier-1-blocked"],
    },
    {
        "resource_id": "paused-gpu",
        "category": "compute",
        "status": "paused",
        "privacy_tier": "tier-0-public",
        "cost_tier": "free",
        "billing_mode": "free",
        "zdr_status": "unknown",
        "capabilities": ["deep_reasoning"],
        "tags": [],
    },
]


class TestMcRouter(unittest.TestCase):
    def test_execute_direct_for_light_satisfied_capabilities(self) -> None:
        item = {
            "item_id": "OI-light",
            "lane": "ready",
            "needs_ivan": False,
            "privacy_tier": "tier-0-public",
            "execution_hints": {
                "strength": "light",
                "locality": "any_approved",
                "scheduling": "interactive",
                "autonomy": "draft_patch",
                "required_capabilities": ["shell"],
            },
        }
        res = evaluate_claim_route(item, SAMPLE_RESOURCES, caller_capabilities={"shell"})
        self.assertEqual(res["decision"], "execute_direct")
        self.assertTrue(res["unattended_eligible"])
        self.assertEqual(res["unmatched_capabilities"], [])

    def test_claim_and_delegate_prefers_local_then_always_free(self) -> None:
        item = {
            "item_id": "OI-deep",
            "lane": "ready",
            "needs_ivan": False,
            "privacy_tier": "tier-1-personal-private",
            "execution_hints": {
                "strength": "deep",
                "locality": "remote_private_tunneled",
                "scheduling": "cooldown_preferred",
                "autonomy": "report_only",
                "required_capabilities": ["deep_reasoning"],
            },
        }
        res = evaluate_claim_route(item, SAMPLE_RESOURCES)
        self.assertEqual(res["decision"], "claim_and_delegate")
        self.assertTrue(res["unattended_eligible"])
        ids = [r["resource_id"] for r in res["matched_resources"]]
        self.assertEqual(ids, ["local-ollama", "oracle-ollama-arm-01"])
        self.assertNotIn("free-logging-cloud", ids)
        self.assertNotIn("paused-gpu", ids)

    def test_local_only_excludes_remote_oracle(self) -> None:
        item = {
            "item_id": "OI-local",
            "lane": "ready",
            "needs_ivan": False,
            "privacy_tier": "tier-1-personal-private",
            "execution_hints": {
                "strength": "deep",
                "locality": "local_only",
                "scheduling": "cooldown_preferred",
                "autonomy": "draft_patch",
                "required_capabilities": ["deep_reasoning"],
            },
        }
        res = evaluate_claim_route(item, SAMPLE_RESOURCES)
        self.assertEqual(res["decision"], "claim_and_delegate")
        ids = [r["resource_id"] for r in res["matched_resources"]]
        self.assertEqual(ids, ["local-ollama"])

    def test_hold_for_human_when_needs_ivan_or_unmatched_caps(self) -> None:
        item_ivan = {
            "item_id": "OI-human",
            "lane": "ready",
            "needs_ivan": True,
            "privacy_tier": "tier-0-public",
            "execution_hints": {"strength": "light", "autonomy": "draft_patch"},
        }
        res_ivan = evaluate_claim_route(item_ivan, SAMPLE_RESOURCES)
        self.assertEqual(res_ivan["decision"], "hold_for_human")
        self.assertFalse(res_ivan["unattended_eligible"])

        item_missing = {
            "item_id": "OI-missing-cap",
            "lane": "ready",
            "needs_ivan": False,
            "privacy_tier": "tier-0-public",
            "execution_hints": {
                "strength": "standard",
                "autonomy": "report_only",
                "required_capabilities": ["browser"],
            },
        }
        res_missing = evaluate_claim_route(item_missing, SAMPLE_RESOURCES)
        self.assertEqual(res_missing["decision"], "hold_for_human")
        self.assertEqual(res_missing["unmatched_capabilities"], ["browser"])

    def test_cli_route_and_strict_claim(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            items_dir = root / "continuity" / "items"
            items_dir.mkdir(parents=True)
            reg_path = root / "resource-register.json"
            reg_path.write_text(
                json.dumps({"schema_version": "1.0.0", "resources": SAMPLE_RESOURCES}),
                encoding="utf-8",
            )
            (items_dir / "OI-test.yaml").write_text(
                yaml.safe_dump(
                    {
                        "item_id": "OI-test",
                        "lane": "ready",
                        "needs_ivan": False,
                        "privacy_tier": "tier-1-personal-private",
                        "execution_hints": {
                            "strength": "deep",
                            "locality": "local_only",
                            "scheduling": "cooldown_preferred",
                            "autonomy": "report_only",
                            "required_capabilities": ["deep_reasoning"],
                        },
                    }
                ),
                encoding="utf-8",
            )

            proc = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "mission_control_transition.py"),
                    "route",
                    "--root",
                    str(root),
                    "--item-id",
                    "OI-test",
                    "--resource-register",
                    str(reg_path),
                    "--json",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertEqual(payload["decision"], "claim_and_delegate")
            self.assertEqual(payload["matched_resources"][0]["resource_id"], "local-ollama")

            claim_proc = subprocess.run(
                [
                    sys.executable,
                    str(REPO_ROOT / "scripts" / "mission_control_transition.py"),
                    "claim",
                    "--root",
                    str(root),
                    "--item-id",
                    "OI-test",
                    "--session-id",
                    "sess-router-test",
                    "--resource-register",
                    str(reg_path),
                    "--strict-route",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(claim_proc.returncode, 0, claim_proc.stderr)
            lease = json.loads(
                (root / "continuity" / "leases" / "OI-test.lease.json").read_text(encoding="utf-8")
            )
            self.assertEqual(lease["route_decision"], "claim_and_delegate")
            self.assertTrue(lease["unattended_eligible"])

    def test_evaluate_scope_route_cost_waterfall_and_privacy_guard(self) -> None:
        policy = {
            "schema_version": "1.0",
            "privacy_tier": "tier-0-public",
            "default_cost_order": ["local_owned", "always_free", "free", "paid"],
            "scopes": {
                "compression": {
                    "required_capability": "summarize",
                    "min_strength": "light",
                    "allow_paid_escalation": False,
                    "inline_allowed": False,
                    "requires_delegation_receipt": True,
                },
                "coding": {
                    "required_capability": "coding_harness",
                    "min_strength": "frontier",
                    "allow_paid_escalation": True,
                    "inline_allowed": True,
                    "requires_delegation_receipt": False,
                },
            },
        }
        res_tier1 = evaluate_scope_route(
            "compression",
            privacy_tier="tier-1-personal-private",
            policy=policy,
            resources=SAMPLE_RESOURCES,
        )
        self.assertEqual(res_tier1["decision"], "delegate")
        ids = [r["resource_id"] for r in res_tier1["matched_resources"]]
        self.assertEqual(ids, ["local-ollama", "oracle-ollama-arm-01"])
        self.assertNotIn("free-logging-cloud", ids)

        res_coding = evaluate_scope_route(
            "coding",
            privacy_tier="tier-0-public",
            policy=policy,
            resources=SAMPLE_RESOURCES,
        )
        self.assertEqual(res_coding["decision"], "inline_allowed")

    def test_format_boot_summary_and_cli(self) -> None:
        sample = SAMPLE_RESOURCES + [
            {
                "resource_id": "free-saas-tool",
                "category": "tool",
                "status": "active",
                "privacy_tier": "tier-0-public",
                "cost_tier": "free",
                "billing_mode": "free",
                "capabilities": ["issue-management"],
                "tags": [],
            }
        ]
        banner = format_boot_summary(sample)
        lines = banner.splitlines()
        self.assertEqual(len(lines), 5)
        self.assertIn("local_owned=1", banner)
        self.assertIn("always_free=1", banner)
        self.assertIn("free_llm_api=1", banner)
        self.assertIn("free_other=1", banner)


if __name__ == "__main__":
    unittest.main()
