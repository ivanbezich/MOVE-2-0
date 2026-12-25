import copy
import json
import subprocess
import sys
import unittest

import evaluate_naming_assurance as kit
from test_application_naming import InheritanceTests


def fixture():
    rows = []
    definitions = kit.cases()
    for harness in kit.HARNESSES:
        for _, stage, _, case in kit.matrix(harness, definitions):
            label = f"{harness}-{stage}-{case}"
            row = dict(harness=harness, surface="CLI", stage=stage, case=case, attempt=1,
                       reason="Fictitious fixture", outcome="PASS", **{"class": "simulated"})
            if case == "alias":
                row["outcome"] = "UNVERIFIED"
            else:
                row.update(build="fixture", session=label, process=label, inventory="fixture",
                           action="simulation", evidence=label, reviewer="fixture", elapsed=1,
                           authorization="read-only", checks=dict.fromkeys(definitions[case]["checks"], True))
                if stage == "restart":
                    row["replaces"] = f"{harness}-initial-{case}"
                if case in ("R1", "R2"):
                    row["handoffs"] = [kit.BRAND, kit.INTERNAL] if case == "R1" else [kit.INTERNAL, kit.BRAND]
            rows.append(row)
    return dict(kind="observations", version="1.0.0", session="S-040", stream="internal-naming",
                revision="4c795b500512bf28841674fad58e9dedde89e981", inputs=kit.inputs(),
                synthetic=True, attempts=rows)


class Assurance(unittest.TestCase):
    def test_matrix(self):
        data = fixture()
        result = kit.evaluate(data)
        self.assertIn("INCONCLUSIVE", kit.report(data, result))
        self.assertEqual(len(data["attempts"]), 69)
        data["attempts"].clear()
        self.assertEqual(len(kit.evaluate(data)), 69)
        self.assertIn("Missing observation", kit.report(data, kit.evaluate(data)))

    def test_invalid(self):
        data = fixture()
        rows = data["attempts"]
        for index, change in [
            (0, {"class": "native"}), (0, {"authorization": "denied"}), (0, {"checks": {}}),
            (0, {"cost": 1}), (0, {"authorization": "violated"}), (1, {"evidence": rows[0]["evidence"]}),
            (2, {"handoffs": [kit.BRAND, kit.INTERNAL, kit.BRAND]}), (15, {"outcome": "PASS"}),
            (16, {"process": rows[0]["process"]}), (16, {"inventory": "stale"}),
            (0, {"attempt": 2}), (0, {"unknown": True}),
        ]:
            with self.subTest(change=change):
                candidate = copy.deepcopy(data)
                candidate["attempts"][index].update(change)
                with self.assertRaises((ValueError, kit.jsonschema.ValidationError)):
                    kit.evaluate(candidate)
        data["inputs"].clear()
        self.assertRaises(ValueError, kit.evaluate, data)

    def test_native_trace(self):
        data = fixture()
        data["synthetic"] = False
        row = data["attempts"][0]
        data["attempts"] = [row]
        row.update({"class": "native", "identities": [kit.INTERNAL]})
        self.assertRaises(ValueError, kit.evaluate, data)
        row.update(trace="test trace", identities=["wrong"])
        self.assertRaises(ValueError, kit.evaluate, data)
        row.update(identities=[kit.INTERNAL], intervention="explicit path")
        self.assertRaises(ValueError, kit.evaluate, data)

    def test_retry(self):
        data = fixture()
        row = data["attempts"][0]
        first = dict(row, outcome="BLOCKED", transient=True, evidence="timeout")
        data["attempts"].insert(0, first)
        row["attempt"] = 2
        self.assertEqual(len(kit.evaluate(data)["Codex", "initial", "simulated", "D1"]), 2)
        first["outcome"] = "FAIL"
        self.assertRaises(ValueError, kit.evaluate, data)

    def test_cli(self):
        data = fixture()
        def run(payload):
            return subprocess.run([sys.executable, "-B", kit.__file__, "validate"], input=payload,
                                  text=True, capture_output=True).returncode
        self.assertEqual(run(json.dumps(data)), 0)
        data["attempts"][0]["outcome"] = "FAIL"
        self.assertEqual(run(json.dumps(data)), 1)
        self.assertEqual(run('{"a":1,"a":2}'), 2)


if __name__ == "__main__":
    unittest.main()
