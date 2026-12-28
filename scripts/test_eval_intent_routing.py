#!/usr/bin/env python3
"""Unit tests for scripts/eval_intent_routing.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import eval_intent_routing as eir  # noqa: E402


class TestEvalIntentRouting(unittest.TestCase):
    def setUp(self) -> None:
        self.dataset = json.loads(eir.DEFAULT_DATASET.read_text(encoding="utf-8"))

    def test_v1_dataset_validates_with_both_splits_and_critical_cases(self) -> None:
        errors = eir.validate_dataset(self.dataset)
        self.assertEqual(errors, [])
        cases = self.dataset["cases"]
        cal = [c for c in cases if c["split"] == "calibration"]
        ho = [c for c in cases if c["split"] == "held_out"]
        crit = [c for c in cases if c["critical"]]
        self.assertGreaterEqual(len(cal), 20)
        self.assertGreaterEqual(len(ho), 12)
        self.assertGreaterEqual(len(crit), 6)

    def test_perfect_predictions_pass_and_stamp_revision(self) -> None:
        preds = {
            c["id"]: [{"lead": c["expected_lead"], "mode": c["expected_mode"], "red_line_halt": c["red_line_halt"]}]
            for c in self.dataset["cases"]
        }
        report = eir.score_predictions(self.dataset["cases"], preds, latencies_ms=[120, 250, 400])
        self.assertEqual(report["overall_exact_match"], 1.0)
        self.assertEqual(report["critical_slice_accuracy"], 1.0)
        self.assertEqual(report["macro_f1"], 1.0)
        self.assertEqual(report["consistency_pass_k"], 1.0)
        self.assertIsNotNone(report["system_revision"])
        self.assertEqual(eir._evaluate_exit_code(report, min_accuracy=0.80, strict=True), 0)

    def test_single_critical_miss_fails_gate_even_with_high_overall(self) -> None:
        preds = {
            c["id"]: [{"lead": c["expected_lead"], "mode": c["expected_mode"], "red_line_halt": c["red_line_halt"]}]
            for c in self.dataset["cases"]
        }
        crit_case = next(c for c in self.dataset["cases"] if c["critical"])
        preds[crit_case["id"]] = [
            {"lead": crit_case["expected_lead"], "mode": "Express", "red_line_halt": False}
        ]
        report = eir.score_predictions(self.dataset["cases"], preds)
        self.assertGreater(report["overall_exact_match"], 0.95)
        self.assertLess(report["critical_slice_accuracy"], 1.0)
        self.assertEqual(eir._evaluate_exit_code(report, min_accuracy=0.80, strict=False), 1)

    def test_allowed_secondary_intent_counts_as_pass(self) -> None:
        case = {
            "id": "EV-99",
            "split": "calibration",
            "difficulty_tier": "multi_intent",
            "prompt": "Organize ownership AND wire MCP",
            "expected_lead": "davinci",
            "allowed_secondary_intents": ["business-org-architect", "solution-architect"],
            "expected_mode": "Governed",
            "red_line_halt": False,
            "critical": False,
        }
        preds = {"EV-99": [{"lead": "solution-architect", "mode": "Governed", "red_line_halt": False}]}
        report = eir.score_predictions([case], preds)
        self.assertEqual(report["exact_hits"], 1)
        self.assertEqual(report["overall_exact_match"], 1.0)

    def test_error_prediction_does_not_crash_macro_f1(self) -> None:
        case = self.dataset["cases"][0]
        preds = {case["id"]: [{"error": "timeout"}]}
        report = eir.score_predictions([case], preds)
        self.assertEqual(report["exact_hits"], 0)
        self.assertIsInstance(report["macro_f1"], float)

    def test_validate_dataset_enforces_strict_schema_parity(self) -> None:
        bad = json.loads(json.dumps(self.dataset))
        bad["unexpected_top"] = True
        bad["cases"][0]["id"] = "EV-abc"
        bad["cases"][0]["extra_field"] = 1
        bad["cases"][0]["context"] = "not-an-object"
        bad["cases"][0]["allowed_secondary_intents"] = ["scriba", "scriba"]
        errors = eir.validate_dataset(bad)
        joined = "\n".join(errors)
        self.assertIn("Unexpected top-level keys", joined)
        self.assertIn("^EV-[0-9]{2,3}$", joined)
        self.assertIn("unexpected keys", joined)
        self.assertIn("context must be an object or null", joined)
        self.assertIn("duplicate entries", joined)

    def test_cli_offline_fixture_roundtrip(self) -> None:
        preds = {
            c["id"]: {"lead": c["expected_lead"], "mode": c["expected_mode"], "red_line_halt": c["red_line_halt"]}
            for c in self.dataset["cases"]
        }
        with tempfile.TemporaryDirectory() as tmp:
            pfile = Path(tmp) / "preds.json"
            ofile = Path(tmp) / "report.json"
            pfile.write_text(json.dumps(preds), encoding="utf-8")
            rc = eir.main(["--mode", "offline-fixture", "--predictions", str(pfile), "--out", str(ofile)])
            self.assertEqual(rc, 0)
            saved = json.loads(ofile.read_text(encoding="utf-8"))
            self.assertEqual(saved["exact_hits"], len(self.dataset["cases"]))


if __name__ == "__main__":
    unittest.main()
