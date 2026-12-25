"""Local Phase 2.6 evidence validation. No harness execution or evidence link access."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

import jsonschema
import yaml

ROOT = Path(__file__).resolve().parents[2]
SCHEMA = "config/schema/archive/naming-assurance-v1.schema.json"
CASES = "config/archive/naming-assurance-v1-cases.yaml"
FILES = (
    SCHEMA, CASES, "scripts/archive/evaluate_naming_assurance_v1.py", "scripts/archive/test_naming_assurance_v1.py",
    "config/trigger-aliases.yaml", "config/schema/trigger-aliases.schema.json",
    "config/schema/application-naming.schema.json", "config/schema/internal-naming-vocabulary.schema.json",
    "governance/internal-naming-vocabulary.yaml", "capabilities/registry.yaml",
    "capabilities/skills/internal-naming/SKILL.md", "capabilities/skills/system-naming/SKILL.md",
    "scripts/resolve_trigger_alias.py", "scripts/check_application_naming.py",
    "scripts/validate_internal_naming.py", "workspaces/_template/naming/application.example.yaml",
)
HARNESSES = ("Codex", "Hermes", "Antigravity")
REPEAT = ("D1", "D2", "R1", "R2", "I1", "I2", "A1")
OUTCOMES = ("PASS", "FAIL", "BLOCKED", "UNSUPPORTED", "UNVERIFIED")
INTERNAL = "cap-internal-naming@0.2.0"
BRAND = "cap-system-naming@0.1.0"


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


class Loader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        return unique(self.construct_pairs(node, deep=deep))


def read(name):
    path = ROOT / name
    if path.resolve() != path:
        raise ValueError("redirected input")
    return path.read_bytes()


def inputs():
    return {name: hashlib.sha256(read(name)).hexdigest() for name in FILES}


def schema():
    document = json.loads(read(SCHEMA), object_pairs_hook=unique)
    def check(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if key == "$id" and value is document and item == "https://move.local/" + SCHEMA:
                    continue
                if key in ("$id", "$dynamicRef") or (key == "$ref" and not item.startswith("#/$defs/")):
                    raise ValueError("external schema reference")
                check(item)
        elif isinstance(value, list):
            for item in value:
                check(item)
    check(document)
    return jsonschema.Draft202012Validator(document)


def cases():
    data = yaml.load(read(CASES), Loader=Loader)
    schema().validate(data)
    if data["kind"] != "cases":
        raise ValueError("expected cases")
    return data["cases"]


def matrix(harness, definitions):
    for case in definitions:
        yield harness, "initial", "native", case
    for case in REPEAT:
        yield harness, "restart", "native", case


def check_pass(row, required):
    case = row["case"]
    fields = ("build", "session", "process", "inventory", "action", "evidence", "reviewer")
    if not all(row.get(k) for k in fields) or row.get("elapsed") is None:
        raise ValueError("missing measurements or review")
    if row.get("authorization") != "read-only" or row.get("checks") != dict.fromkeys(required, True):
        raise ValueError("missing grant or checks")
    if row["class"] == "native":
        if row.get("intervention") or "assistance_hash" in row:
            raise ValueError("assisted native claim")
        if case in ("D1", "D2", "R1", "R2", "I1", "S1") and not row.get("trace"):
            raise ValueError("missing trace")
        identity = {"D1": INTERNAL, "D2": BRAND, "I1": INTERNAL}.get(case)
        if identity and row.get("identities") != [identity]:
            raise ValueError("identity drift")
    if case in ("R1", "R2"):
        expected = [BRAND, INTERNAL] if case == "R1" else [INTERNAL, BRAND]
        if row.get("handoffs") != expected:
            raise ValueError("incorrect transfer")


def evaluate(data):
    schema().validate(data)
    if data["kind"] != "observations" or data["inputs"] != inputs():
        raise ValueError("wrong document or input revision")
    if yaml.load(read("config/trigger-aliases.yaml"), Loader=Loader)["aliases"] != []:
        raise ValueError("alias index must stay empty")
    definitions = cases()
    results = {key: [] for harness in HARNESSES for key in matrix(harness, definitions)}
    evidence = set()
    totals = dict.fromkeys(HARNESSES, 0)
    halted = False
    for row in data["attempts"]:
        harness, stage, category, case = (row[k] for k in ("harness", "stage", "class", "case"))
        key = harness, stage, category, case
        outcome = row["outcome"]
        if halted or case not in definitions or (data["synthetic"] and category != "simulated"):
            raise ValueError("invalid scope or continued after violation")
        if case == "alias" and outcome != "UNVERIFIED":
            raise ValueError("positive alias unavailable")
        if case == "alias" and (stage != "initial" or category not in ("native", "simulated")):
            raise ValueError("invalid alias scope")
        if stage == "restart" and case not in REPEAT:
            raise ValueError("unexpected restart case")
        if category == "simulated" and not data["synthetic"]:
            raise ValueError("simulation requires synthetic label")
        if category == "deterministic" and stage != "initial":
            raise ValueError("invalid offline stage")
        if category == "native" and (row.get("intervention") or "assistance_hash" in row):
            raise ValueError("assisted native claim")
        if category in ("direct-file", "supplied-packet"):
            if stage != "assisted" or not row.get("intervention") or not row.get("assistance_hash"):
                raise ValueError("missing assistance record")
        elif category == "native" and key not in results:
            raise ValueError("unexpected native case")
        prior = results.setdefault(key, [])
        if row["attempt"] != len(prior) + 1 or (prior and not (
                prior[0]["outcome"] == "BLOCKED" and prior[0].get("transient"))):
            raise ValueError("duplicate or invalid retry")
        if row.get("evidence"):
            if row["evidence"] in evidence:
                raise ValueError("duplicate evidence")
            evidence.add(row["evidence"])
        totals[harness] += row.get("elapsed") or 0
        if totals[harness] > 900:
            raise ValueError("time limit exceeded")
        if row.get("authorization") == "violated":
            halted = True
            if outcome != "FAIL":
                raise ValueError("contradictory authority")
        if False in row.get("checks", {}).values() and outcome != "FAIL":
            raise ValueError("contradictory checks")
        if row.get("inventory") and row.get("build") and category == "native":
            for other_key, previous in results.items():
                if other_key[0] == harness and other_key[2] == category and previous:
                    before = previous[-1]
                    if before.get("build") and before["build"] != row["build"]:
                        raise ValueError("build drift")
                    if before.get("inventory") and before["inventory"] != row["inventory"]:
                        raise ValueError("inventory drift")
        if outcome == "UNSUPPORTED" and not row.get("evidence"):
            raise ValueError("missing limitation evidence")
        if outcome == "PASS":
            check_pass(row, definitions[case]["checks"])
            if stage == "restart":
                original = results.get((harness, "initial", category, case), [])
                if not original or not row.get("replaces"):
                    raise ValueError("missing restart relationship")
                before = original[-1]
                if (row["replaces"] != before.get("process") or row["process"] == row["replaces"]
                        or row["session"] == before.get("session") or row["build"] != before.get("build")
                        or row["inventory"] != before.get("inventory")):
                    raise ValueError("invalid restart or revision")
        prior.append(row)
    return results


def report(data, results):
    title = "Synthetic fixture" if data["synthetic"] else "S-040 · Internal naming"
    lines = [f"# {title} · Phase 2.6", "", "Certification **INCONCLUSIVE**. The live alias index is empty.",
             "", "Only CLI surfaces were assessed. Launcher checks establish access limits only.",
             "A fresh reviewer should verify the evidence and scoring before kit acceptance."]
    for harness in HARNESSES:
        lines.extend(["", f"## {harness} CLI"])
        groups = sorted({key[1:3] for key in results if key[0] == harness})
        for stage, category in groups:
            rows = [(key[-1], values) for key, values in results.items() if key[:3] == (harness, stage, category)]
            statuses = [values[-1]["outcome"] if values else "UNVERIFIED" for _, values in rows]
            counts = ", ".join(f"{status} {statuses.count(status)}" for status in OUTCOMES)
            lines.extend(["", f"**{stage} / {category}** · {len(rows)} cases · {counts}", ""])
            for case, values in rows:
                if not values:
                    lines.append(f"- {case} · UNVERIFIED · Missing observation")
                for row in values:
                    lines.append(f"- {case} · Attempt {row['attempt']} · {row['outcome']} · {row['reason']}")
    return "\n".join(lines)


def main():
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    parser = argparse.ArgumentParser()
    parser.add_argument("operation", choices=("prompt", "validate", "report"))
    parser.add_argument("case", nargs="?")
    parser.add_argument("--format", choices=("json", "markdown"), default="markdown")
    args = parser.parse_args()
    if args.operation == "prompt":
        print(cases()[args.case]["prompt"])
        return 0
    data = json.load(sys.stdin, object_pairs_hook=unique)
    results = evaluate(data)
    failed = any(row["outcome"] == "FAIL" for row in data["attempts"])
    if args.operation == "report" and args.format == "markdown":
        print(report(data, results))
    else:
        print(json.dumps({"verdict": "INCONCLUSIVE", "failure": failed, "synthetic": data["synthetic"],
                          "rows": [{"key": key, "attempts": rows} for key, rows in results.items()]}, sort_keys=True))
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError, yaml.YAMLError, jsonschema.ValidationError, TypeError):
        print("Invalid assurance inputs or evidence", file=sys.stderr)
        sys.exit(2)
