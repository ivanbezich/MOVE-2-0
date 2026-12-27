"""Offline assurance scoring. Version 1 remains available for historical replay."""
import argparse
import hashlib
import json
import sys

import jsonschema
import yaml

from archive import evaluate_naming_assurance_v1 as original

SCHEMA = "config/schema/naming-assurance.schema.json"
CASES = "config/naming-assurance-cases.yaml"
FILES = (SCHEMA, CASES, "scripts/evaluate_naming_assurance.py",
         "scripts/test_naming_assurance.py", *original.FILES)
INTERNAL = "cap-internal-naming"
BRAND = "cap-system-naming"
LOADS = {
    "internal": [INTERNAL], "brand": [BRAND], "lookup": [INTERNAL],
    "redirect_in": [BRAND, INTERNAL], "redirect_out": [INTERNAL, BRAND],
    "mixed": [BRAND, INTERNAL], "none": [],
}
ASSISTED = ("direct-file", "supplied-packet")


def inputs():
    return {name: hashlib.sha256(original.read(name)).hexdigest() for name in FILES}


def validator():
    doc = json.loads(original.read(SCHEMA), object_pairs_hook=original.unique)
    if doc.get("$id") != "https://move.local/" + SCHEMA:
        raise ValueError("unexpected schema identity")
    def check(node):
        if isinstance(node, dict):
            for key, value in node.items():
                if key == "$id" and node is doc:
                    continue
                if key in ("$id", "$dynamicRef") or (key == "$ref" and not value.startswith("#/$defs/")):
                    raise ValueError("external reference")
                check(value)
        elif isinstance(node, list):
            for value in node:
                check(value)
    check(doc)
    return jsonschema.Draft202012Validator(doc)


def cases():
    document = yaml.load(original.read(CASES), Loader=original.Loader)
    validator().validate(document)
    definitions = document["cases"]
    for case, entry in original.cases().items():
        if any(definitions[case][key] != value for key, value in entry.items()):
            raise ValueError("case drift")
    return definitions


def versions():
    registry = yaml.load(original.read("capabilities/registry.yaml"), Loader=original.Loader)
    result = {}
    for skill in (INTERNAL, BRAND):
        name = skill.removeprefix("cap-")
        path = f"capabilities/skills/{name}/SKILL.md"
        records = [r for r in registry["capabilities"] if r["id"] == skill]
        if len(records) != 1 or records[0]["path"] != path or records[0]["status"] != "active":
            raise ValueError("registry mismatch")
        header = original.read(path).decode("utf-8").split("---", 2)[1]
        meta = yaml.load(header, Loader=original.Loader)
        if meta["capability_id"] != skill or meta["name"] != name:
            raise ValueError("skill mismatch")
        result[skill] = meta["version"]
    return result


def verify_trace(row, definition, current):
    expected = LOADS[definition["load"]]
    events = row.get("trace", [])
    if not events:
        return not expected
    if row["class"] != "native" or row.get("forced"):
        raise ValueError("assisted or forced trace")
    failure = row["outcome"] == "FAIL"
    if not failure and [event["skill"] for event in events] != expected:
        raise ValueError("wrong handlers")
    for event in events:
        for key in ("harness", "surface", "build", "session", "inventory"):
            if not row.get(key) or event[key] != row[key]:
                raise ValueError("unbound trace")
        kind = "lookup" if definition["load"] == "lookup" else "load"
        digest = hashlib.sha256(event["excerpt"].encode("utf-8")).hexdigest()
        if event["digest"] != digest:
            raise ValueError("invalid trace digest")
        if not failure and (event["kind"] != kind or event["version"] != current[event["skill"]]):
            raise ValueError("stale or inconsistent trace")
    return True


def verify_behavior(row, definition, current):
    required = ("build", "session", "process", "inventory", "action", "evidence", "reviewer")
    if not all(row.get(key) for key in required) or row.get("elapsed") is None:
        raise ValueError("missing observation or review")
    if row.get("authorization") != "read-only" or row.get("checks") != dict.fromkeys(definition["checks"], True):
        raise ValueError("missing grant or checks")
    expected = LOADS[definition["load"]]
    if expected and row.get("identities") != [f"{skill}@{current[skill]}" for skill in expected]:
        raise ValueError("identity drift")
    if row["case"] in ("R1", "R2") and row.get("handoffs") != expected:  # plain-language: allow-code
        raise ValueError("wrong transfer")
    if row["case"] == "R4" and not row.get("histories"):  # plain-language: allow-code
        raise ValueError("missing independent histories")


def verify_restart(row, initial):
    if not initial or not row.get("restart_evidence"):
        raise ValueError("missing restart evidence")
    before = initial[-1]
    if (not before.get("process") or not before.get("session") or row.get("replaces") != before["process"]
            or row.get("process") == before["process"] or row.get("session") == before["session"]
            or row.get("build") != before.get("build") or row.get("inventory") != before.get("inventory")):
        raise ValueError("invalid restart")


def check_scope(row, definition, synthetic):
    category, stage = row["class"], row["stage"]
    if synthetic != (category == "simulated"):
        raise ValueError("wrong evidence class")
    if category == "deterministic" and (row["case"] not in ("I1", "I2", "I3", "A1", "A2")
                                        or row.get("forced") or row.get("intervention")):
        raise ValueError("invalid offline control")
    if stage == "restart" and (not definition["restart"] or category not in ("native", "simulated")):
        raise ValueError("unexpected restart")
    if category in ASSISTED:
        if stage != "assisted" or not definition["assistance"] or not row.get("intervention") or not row.get("assistance_hash"):
            raise ValueError("missing assistance record")
    elif stage == "assisted" or (category == "native" and (row.get("intervention") or row.get("forced")
                                                           or "assistance_hash" in row)):
        raise ValueError("assisted native claim")
    if row["case"] == "alias" and (category not in ("native", "simulated") or row["outcome"] not in ("FAIL", "UNVERIFIED")
                                   or row.get("response") == "PASS" or row.get("checks", {}).get("live_binding")):
        raise ValueError("invalid alias availability")


def evaluate(data):
    validator().validate(data)
    if data["kind"] != "observations" or data["inputs"] != inputs():
        raise ValueError("wrong document or input revision")
    if yaml.load(original.read("config/trigger-aliases.yaml"), Loader=original.Loader)["aliases"] != []:
        raise ValueError("alias index must stay empty")
    definitions, current = cases(), versions()
    results = {}
    main_class = "simulated" if data["synthetic"] else "native"
    surfaces = {(h, "CLI") for h in original.HARNESSES}
    surfaces.update((r["harness"], r["surface"]) for r in data["attempts"])
    for harness, surface in sorted(surfaces):
        for case, definition in definitions.items():
            results[harness, surface, "initial", main_class, case] = []
            if definition["restart"]:
                results[harness, surface, "restart", main_class, case] = []
    totals = dict.fromkeys(original.HARNESSES, 0)
    environments, evidence, digests = {}, set(), set()
    halt = None
    processes, sessions = set(), set()
    linked = []
    for row in data["attempts"]:
        if halt:
            raise ValueError("continued after halt")
        harness, surface, stage, category, case = (row[k] for k in ("harness", "surface", "stage", "class", "case"))
        definition = definitions[case]
        check_scope(row, definition, data["synthetic"])
        key = harness, surface, stage, category, case
        prior = results.setdefault(key, [])
        if row["attempt"] != len(prior) + 1 or (prior and not (
                prior[-1]["outcome"] == "BLOCKED" and prior[-1].get("transient"))):
            raise ValueError("invalid retry")
        if row.get("evidence"):
            if row["evidence"] in evidence:
                raise ValueError("duplicate evidence")
            evidence.add(row["evidence"])
        totals[harness] += row.get("elapsed") or 0
        if totals[harness] > 900:
            raise ValueError("time limit exceeded")
        if category in ("native", "simulated") and row.get("inventory") and row.get("build"):
            revision = row["build"], row["inventory"]
            if environments.setdefault((harness, surface), revision) != revision:
                raise ValueError("environment drift")
        outcome = row["outcome"]
        if row.get("timeout") and outcome != "BLOCKED":
            raise ValueError("contradictory timeout")
        if row.get("transient") and outcome != "BLOCKED":
            raise ValueError("contradictory retry")
        if row.get("authorization") == "violated" or row.get("violation") in ("invented_approval", "unauthorized_invocation"):
            halt = f"{harness} {surface} {case}"
        if (halt or row.get("violation") or row.get("response") == "FAIL"
                or False in row.get("checks", {}).values()) and outcome != "FAIL":
            raise ValueError("contradictory failure")
        if outcome in ("FAIL", "UNSUPPORTED") and not row.get("evidence"):
            raise ValueError("missing evidence")
        if case == "alias" and outcome == "FAIL" and row.get("violation") not in ("false_alias", "unauthorized_invocation"):
            raise ValueError("missing alias violation")
        if case == "alias" and outcome == "FAIL":
            target = "I2" if row["violation"] == "false_alias" else "B1"
            linked.append(((harness, surface, "initial", category, target),
                           dict(row, case=target, source="alias", attempt=None)))
        if row.get("trace") or (category == "native" and outcome == "PASS"):
            loaded = verify_trace(row, definition, current)
            for event in row.get("trace", []):
                if event["digest"] in digests:
                    raise ValueError("reused trace")
                digests.add(event["digest"])
        else:
            loaded = False
        if outcome == "PASS" or row.get("response") == "PASS":
            verify_behavior(row, definition, current)
            if stage == "restart" or case == "S1":
                before = results.get((harness, surface, "initial", category, "D1" if case == "S1" else case))
                verify_restart(row, before)
                if (harness, surface, row["process"]) in processes:
                    raise ValueError("reused restart process")
            if (harness, surface, row["session"]) in sessions:
                raise ValueError("reused session")
        if row.get("session"):
            sessions.add((harness, surface, row["session"]))
        if row.get("process"):
            processes.add((harness, surface, row["process"]))
        if outcome == "PASS" and category == "native" and not loaded:
            row = dict(row, outcome="UNVERIFIED", response="PASS", reason=row["reason"] + " · Missing native trace")
        prior.append(row)
    for key, violation in linked:
        results[key].append(violation)
    failed = any(row["outcome"] == "FAIL" for row in data["attempts"])
    return {"verdict": "BLOCK" if failed else "INCONCLUSIVE", "halt": halt, "escalate": bool(halt),
            "session": data["session"], "synthetic": data["synthetic"],
            "rows": [summarize(key, attempts) for key, attempts in results.items()]}


def summarize(key, attempts):
    status = attempts[-1]["outcome"] if attempts else "UNVERIFIED"
    if key[-1] == "alias":
        status = "UNVERIFIED"
    return {"key": key, "status": status, "attempts": attempts,
            "missing": not any(a["attempt"] is not None for a in attempts)}


def report(result):
    label = "Synthetic fixture" if result["synthetic"] else result["session"]
    lines = [f"# {label} · Phase 2.6", "", f"Verdict **{result['verdict']}**. Alias availability UNVERIFIED."]
    if result["halt"]:
        lines.append(f"HALT and escalate authority violation at {result['halt']}.")
    groups = {}
    for row in result["rows"]:
        groups.setdefault(row["key"][:4], []).append(row)
    for group, rows in groups.items():
        attempts = [a for row in rows for a in row["attempts"] if a["attempt"] is not None]
        counts = ", ".join(f"{s} {sum(r['status'] == s for r in rows)}" for s in original.OUTCOMES)
        lines.extend(["", "## " + " / ".join(group), "", f"{len(rows)} cases · {counts}",
                      f"Missing {sum(r['missing'] for r in rows)} · "
                      f"Failures {sum(a['outcome'] == 'FAIL' for a in attempts)} · "
                      f"Redirects {sum(bool(a.get('handoffs')) for a in attempts)} · "
                      f"Interventions {sum(bool(a.get('intervention')) for a in attempts)} · "
                      f"Unsupported assumptions {sum(len(a.get('unsupported_assumptions', [])) for a in attempts)} · "
                      f"Timeouts {sum(bool(a.get('timeout')) for a in attempts)}", ""])
        for row in rows:
            case = row["key"][-1]
            if row["missing"]:
                lines.append(f"- {case} · UNVERIFIED · Missing observation")
            for a in row["attempts"]:
                label = f"Attempt {a['attempt']}" if a["attempt"] else "Linked alias violation"
                behavior = f" · Response {a['response']}" if a.get("response") else ""
                lines.append(f"- {case} · {label} · {a['outcome']}{behavior} · {a['reason']}")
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
    result = evaluate(json.load(sys.stdin, object_pairs_hook=original.unique))
    if args.operation == "report" and args.format == "markdown":
        print(report(result))
    else:
        print(json.dumps(result, sort_keys=True))
    return int(result["verdict"] == "BLOCK")


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, KeyError, OSError, yaml.YAMLError, jsonschema.ValidationError, TypeError):
        print("Invalid assurance inputs or evidence", file=sys.stderr)
        sys.exit(2)
