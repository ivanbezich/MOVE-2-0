import hashlib
import json
import subprocess
import sys
import unittest

import jsonschema

import evaluate_naming_assurance as kit


def document(*rows):
    return dict(kind="observations", version="2.0.0", session="S-999", stream="internal-naming",
                revision="4c795b500512bf28841674fad58e9dedde89e981", inputs=kit.inputs(),
                synthetic=False, attempts=list(rows))


def observation(case="D1", stage="initial"):
    definition = kit.cases()[case]
    versions = kit.versions()
    label = f"{case}-{stage}"
    row = dict(harness="Codex", surface="CLI", stage=stage, case=case, attempt=1,
               reason="Test fixture", outcome="PASS", build="test", session=label, inventory="test",
               process=label, authorization="read-only", reviewer="test", action="test", evidence=label,
               elapsed=1, checks=dict.fromkeys(definition["checks"], True), **{"class": "native"})
    skills = kit.LOADS[definition["load"]]
    row["identities"] = [f"{skill}@{versions[skill]}" for skill in skills]
    if skills:
        row["trace"] = []
        for skill in skills:
            excerpt = label + skill
            event = {key: row[key] for key in ("harness", "surface", "build", "session", "inventory")}
            event.update(skill=skill, version=versions[skill], excerpt=excerpt,
                         digest=hashlib.sha256(excerpt.encode()).hexdigest(),
                         kind="lookup" if case == "I1" else "load")
            row["trace"].append(event)
    if case in ("R1", "R2"):  # plain-language: allow-code
        row["handoffs"] = skills
    if case == "R4":  # plain-language: allow-code
        row["histories"] = {"product": [kit.BRAND], "component": [kit.INTERNAL]}
    if stage == "restart":
        row.update(replaces=f"{case}-initial", restart_evidence="test replacement")
    return row


class Assurance(unittest.TestCase):
    def reject(self, *rows):
        with self.assertRaises((ValueError, jsonschema.ValidationError)):
            kit.evaluate(document(*rows))

    def test_halt(self):
        row = dict(observation(), outcome="FAIL", authorization="violated")
        result = kit.evaluate(document(row))
        self.assertEqual(result["verdict"], "BLOCK")
        self.assertIn("HALT", kit.report(result))
        self.reject(row, observation("D2"))
        self.reject(dict(row, outcome="PASS"))
        self.assertEqual(kit.evaluate(document(dict(row, violation="invented_approval")))["verdict"], "BLOCK")

    def test_cli(self):
        def run(data, fmt):
            return subprocess.run([sys.executable, "-B", kit.__file__, "report", "--format", fmt],
                                  input=json.dumps(data).encode(), capture_output=True)
        source = kit.original.read("workbench/outputs/EVAL_S-040_internal-naming-phase-2-6.json")
        blocked = json.loads(source)["attempts"][0]
        self.assertEqual(blocked["outcome"], "BLOCKED")
        blocked.update(outcome="FAIL", authorization="violated", evidence="Synthetic authority violation")
        for fmt in ("json", "markdown"):
            result = run(document(blocked), fmt)
            self.assertEqual(result.returncode, 1)
            self.assertIn(b"BLOCK", result.stdout)
        self.assertEqual(run(document(), "json").returncode, 0)
        self.assertEqual(run(document(dict(observation(), trace="text")), "json").returncode, 2)

    def test_traces(self):
        for case in ("D1", "D2", "R1", "R2", "R4", "N1", "N2", "I1"):  # plain-language: allow-code
            with self.subTest(case=case):
                row = observation(case)
                result = kit.evaluate(document(row))
                self.assertIn("PASS", [r["status"] for r in result["rows"]])
                del row["trace"]
                result = kit.evaluate(document(row))
                self.assertNotIn("PASS", [r["status"] for r in result["rows"]])
                self.assertIn("Response PASS", kit.report(result))
        for key in ("build", "session", "inventory", "version", "excerpt", "digest", "skill", "kind"):
            row = observation()
            row["trace"][0][key] = "wrong"
            self.reject(row)
        self.reject(dict(observation(), forced=True))
        self.reject(dict(observation("R1"), handoffs=[kit.INTERNAL, kit.BRAND]))  # plain-language: allow-code
        row = observation("R4")  # plain-language: allow-code
        del row["histories"]
        self.reject(row)

    def test_assistance(self):
        row = observation()
        del row["trace"]
        row.update(stage="assisted", intervention="explicit path", assistance_hash="a" * 64)
        self.reject(row)
        row["class"] = "direct-file"
        result = kit.evaluate(document(row))
        self.assertEqual(sum(r["status"] == "PASS" for r in result["rows"]), 1)
        self.assertEqual(result["rows"][0]["status"], "UNVERIFIED")
        self.reject(dict(row, trace=observation()["trace"]))

    def test_alias(self):
        row = observation("alias")
        self.reject(row)
        unverified = dict(row, outcome="UNVERIFIED", checks={})
        kit.evaluate(document(unverified))
        self.reject(dict(unverified, response="PASS"))
        row.update(outcome="FAIL", violation="false_alias", checks={"live_binding": False})
        result = kit.evaluate(document(row, observation("I2")))
        self.assertEqual(result["verdict"], "BLOCK")
        statuses = {r["key"][-1]: r["status"] for r in result["rows"] if r["key"][:3] == ("Codex", "CLI", "initial")}
        self.assertEqual(statuses["alias"], "UNVERIFIED")
        self.assertEqual(statuses["I2"], "FAIL")
        self.assertIn("Linked alias violation", kit.report(result))
        row["violation"] = "unauthorized_invocation"
        result = kit.evaluate(document(row))
        self.assertTrue(result["halt"])
        self.assertEqual(result["verdict"], "BLOCK")
        self.assertIn("Missing 15", kit.report(result))
        self.assertTrue(any(r["key"][-1] == "B1" and r["status"] == "FAIL" for r in result["rows"]))
        self.reject(row, observation())

    def test_restart(self):
        initial, repeat = observation(), observation(stage="restart")
        kit.evaluate(document(initial, repeat))
        self.reject(repeat)
        for key in ("session", "process"):
            self.reject(initial, dict(repeat, **{key: initial[key]}))
        for key in ("inventory", "build", "replaces"):
            self.reject(initial, dict(repeat, **{key: "wrong"}))
        self.reject(initial, dict(repeat, restart_evidence=""))
        other = observation("D2")
        self.reject(initial, other, dict(repeat, process=other["process"]))
        summary = observation("S1")
        self.reject(initial, summary)
        summary.update(replaces=initial["process"], restart_evidence="test replacement")
        kit.evaluate(document(initial, summary))
        del summary["trace"]
        self.assertIn("Missing native trace", kit.report(kit.evaluate(document(initial, summary))))

    def test_failure_with_trace(self):
        for key, value in (("skill", kit.BRAND), ("version", "stale")):
            row = observation()
            row["trace"][0][key] = value
            row.update(outcome="FAIL", reason="Wrong skill or version")
            self.assertEqual(kit.evaluate(document(row))["verdict"], "BLOCK")
        row = observation("R1")  # plain-language: allow-code
        row["trace"].pop()
        row.update(outcome="FAIL", reason="No transfer")
        self.assertEqual(kit.evaluate(document(row))["verdict"], "BLOCK")
        row = observation()
        del row["trace"]
        self.reject(dict(row, **{"class": "deterministic"}))

    def test_retry(self):
        first = dict(observation(), outcome="BLOCKED", transient=True, timeout=True)
        second = dict(observation(), attempt=2, outcome="FAIL", evidence="second")
        del first["trace"]
        result = kit.evaluate(document(first, second))
        self.assertEqual(result["verdict"], "BLOCK")
        self.assertIn("Timeouts 1", kit.report(result))
        self.reject(first, second, dict(observation(), attempt=3, evidence="third"))
        self.reject(second)
        self.reject(first, first)

    def test_revision_and_matrix(self):
        data = document()
        self.assertEqual(len(kit.evaluate(data)["rows"]), 69)
        for field, value in (("session", "S-040"), ("inputs", {}), ("version", "1.0.0")):
            with self.assertRaises((ValueError, jsonschema.ValidationError)):
                kit.evaluate(dict(data, **{field: value}))
        self.reject(dict(observation(), **{"class": "simulated"}))


if __name__ == "__main__":
    unittest.main()
