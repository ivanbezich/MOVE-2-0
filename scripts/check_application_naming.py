"""Offline application naming checks. The copied script has no MOVE imports."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import unicodedata

import jsonschema
import yaml


STANDARD = "governance/internal-naming.md"
VOCAB = "governance/internal-naming-vocabulary.yaml"
VOC_SCHEMA = "config/schema/internal-naming-vocabulary.schema.json"
APP_SCHEMA = "config/schema/application-naming.schema.json"
FILES = (STANDARD, VOCAB, VOC_SCHEMA, APP_SCHEMA)
CHECKER = "naming/check_application_naming.py"
EXAMPLE = "naming/application.example.yaml"
BASELINE = "naming/baseline.json"
APP = "application-naming.yaml"
CANDIDATE = "application-naming.candidate.yaml"
LIMIT = 1024 * 1024
VERSION = re.compile(r"(?:0|[1-9][0-9]*)(?:\.(?:0|[1-9][0-9]*)){2}")
PRIVATE = {"profile", "profiles", "secrets", "credentials", "runtime", "workbench",
           "continuity", "node_modules", "private", "vault", "env", "git"}


class Problem(Exception):
    def __init__(self, reason, code=2):
        self.reason, self.code = reason, code


def require(condition, reason, code=2):
    if not condition:
        raise Problem(reason, code)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def unique(pairs):
    result = {}
    for key, value in pairs:
        require(isinstance(key, str) and key != "<<" and key not in result, "invalid_mapping")
        result[key] = value
    return result


class Loader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        require(getattr(self.peek_event(), "anchor", None) is None, "yaml_reference")
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        return unique((self.construct_object(k), self.construct_object(v)) for k, v in node.value)


def parse(data, json_file=False):
    text = data.decode("utf-8-sig")
    obj = json.loads(text, object_pairs_hook=unique) if json_file else yaml.load(text, Loader=Loader)
    require(isinstance(obj, dict), "invalid_document")
    return obj


def relative(name):
    require(isinstance(name, str) and len(name) <= 512, "unsafe_path")
    for part in name.split("/"):
        require(re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9_.-]*", part)
                and not part.endswith(".") and part.casefold() not in PRIVATE
                and not re.fullmatch(r"con|nul|prn|aux|com[1-9]|lpt[1-9]", part.split(".")[0], re.I),
                "unsafe_path")
    return PurePosixPath(name)


def check_link(info):
    require(not stat.S_ISLNK(info.st_mode) and not getattr(info, "st_file_attributes", 0) & 1024,
            "unsafe_link")


def local_root(root):
    root = Path(root).absolute()
    require(".." not in root.parts, "unsafe_root")
    for path in [*reversed(root.parents), root]:
        check_link(path.lstat())
    require(root.is_dir(), "invalid_root")
    return root


def read(root, name):
    path = root
    for part in relative(name).parts:
        path /= part
        info = path.lstat()
        check_link(info)
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_size <= LIMIT,
            "invalid_input_file")
    with path.open("rb") as stream:
        data = stream.read(LIMIT + 1)
    require(len(data) <= LIMIT, "oversized_input")
    return data


def validator(data, filename):
    schema = parse(data, True)
    require(schema.get("$id") == "https://move.local/" + filename, "schema_identity")

    def inspect(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key.startswith("$"):
                    require(key in {"$schema", "$id", "$defs"} or
                            (key == "$ref" and re.fullmatch(r"#/\$defs/[a-zA-Z0-9_-]+", child)),
                            "external_reference")
                inspect(child)
        elif isinstance(value, list):
            for item in value:
                inspect(item)

    inspect(schema)
    jsonschema.Draft202012Validator.check_schema(schema)
    return jsonschema.Draft202012Validator(schema)


def release(files, version, vocabulary_version):
    require(VERSION.fullmatch(version) and VERSION.fullmatch(vocabulary_version), "invalid_pin")
    found = re.findall(r"^\*\*Standard version ([0-9.]+)\*\*", files[STANDARD].decode("utf-8"), re.M)
    require(found == [version], "standard_drift", 1)
    vocab = parse(files[VOCAB])
    require(vocab.get("version") == vocabulary_version, "vocabulary_drift", 1)
    require(validator(files[VOC_SCHEMA], VOC_SCHEMA).is_valid(vocab), "invalid_vocabulary")
    return {"vocabulary": vocab, "validator": validator(files[APP_SCHEMA], APP_SCHEMA)}


def declaration(data, releases):
    obj = parse(data)
    pin = obj.get("standard_version")
    require(isinstance(pin, str) and VERSION.fullmatch(pin), "invalid_pin")
    require(pin in releases, "missing_release")
    selected = releases[pin]
    require(selected["validator"].is_valid(obj), "invalid_declaration")
    require(obj["vocabulary_version"] == selected["vocabulary"]["version"], "incompatible_vocabulary", 1)
    for src in obj["sources"]:
        relative(src["path"])
    require({s["type"] for s in obj["sources"]} == set(obj["coverage"]), "coverage_mismatch", 1)
    return obj


def prepare_bundle(root):
    """Preflight fixed inputs in the installed public package, before any writes."""
    root = local_root(root)
    version = "1.0.0"
    files = {p: read(root, p) for p in FILES}
    example = read(root, "workspaces/_template/" + EXAMPLE)
    vocab_version = parse(files[VOCAB])["version"]
    releases = {version: release(files, version, vocab_version)}
    sample = declaration(example, releases)
    evaluate({APP: sample}, releases)
    tools = {CHECKER: read(root, "scripts/check_application_naming.py"), EXAMPLE: example}
    require(tools[CHECKER].strip(), "empty_checker")
    compile(tools[CHECKER].decode("utf-8-sig"), CHECKER, "exec", dont_inherit=True)
    bundle = {f"naming/releases/{version}/{p}": data for p, data in files.items()}
    manifest = {"format": 1, "default_release": version,
                "files": {p: digest(data) for p, data in tools.items()},
                "releases": {version: {"vocabulary_version": vocab_version,
                                       "files": {p: digest(data) for p, data in bundle.items()}}}}
    bundle.update(tools)
    bundle[BASELINE] = (json.dumps(manifest, indent=2, sort_keys=True) + "\n").encode()
    return bundle


def verified(root, hashes, expected):
    require(set(hashes) == set(expected), "unexpected_bundle_paths")
    result = {}
    for name in sorted(expected):
        data = read(root, name)
        require(digest(data) == hashes[name], "digest_drift", 1)
        result[name] = data
    return result


def load_local(root):
    try:
        manifest = parse(read(root, BASELINE), True)
    except FileNotFoundError:
        raise Problem("legacy_unconfigured") from None
    require(manifest["format"] == 1 and type(manifest["format"]) is int, "unsupported_manifest")
    tools = verified(root, manifest["files"], (CHECKER, EXAMPLE))
    releases = {}
    for version, entry in sorted(manifest["releases"].items()):
        require(VERSION.fullmatch(version), "invalid_release")
        prefix = f"naming/releases/{version}/"
        content = verified(root, entry["files"], [prefix + p for p in FILES])
        releases[version] = release({p: content[prefix + p] for p in FILES},
                                    version, entry["vocabulary_version"])
    require(manifest["default_release"] in releases, "missing_default_release")
    declaration(tools[EXAMPLE], releases)
    return releases, manifest["default_release"]


def term_key(term):
    return unicodedata.normalize("NFKC", term).casefold().replace("-", "")


def evaluate(apps, releases):
    """Evaluate only supplied declarations, never dereference sources or parent IDs."""
    owners = {app["owner"]: path for path, app in apps.items()}
    require(len(owners) == len(apps), "duplicate_owner", 1)
    for owner in sorted(owners):
        seen = set()
        while owner:
            require(owner not in seen, "parent_cycle", 1)
            require(owner in owners, "missing_parent")
            seen.add(owner)
            owner = apps[owners[owner]].get("parent_owner")
    effective = {}
    reports = {}
    # Use host path semantics for ownership, including Windows case aliases.
    directories = {Path(p).parent: a["owner"] for p, a in apps.items()}
    require(len(directories) == len(apps), "duplicate_app_location", 1)
    for path in sorted(apps, key=lambda p: (p.count("/"), p)):
        app = apps[path]
        owner = app["owner"]
        parent = app.get("parent_owner")
        nearest = next((directories[p] for p in Path(path).parent.parents if p in directories), None)
        require(nearest == parent, "wrong_parent", 1)
        if parent:
            ancestor = apps[owners[parent]]
            require(all(ancestor[k] == app[k] for k in ("standard_version", "vocabulary_version")),
                    "parent_pin_conflict", 1)
            terms = effective[parent].copy()
        else:
            vocab = releases[app["standard_version"]]["vocabulary"]
            terms = {(group, key): value for group in ("types", "functions", "abbreviations")
                     for key, value in vocab[group].items()}
        inherited = len(terms)
        reserved = {term_key(key) for _, key in terms}
        for group, entries in sorted(app["extensions"].items()):
            for key, definition in sorted(entries.items()):
                require(term_key(key) not in reserved, "term_shadowing", 1)
                reserved.add(term_key(key))
                terms[group, key] = definition
        effective[owner] = terms
        gaps = set()
        for kind, level in app["coverage"].items():
            if ("types", kind) not in terms:
                gaps.add("unknown_type:" + kind)
            if level != "declared":
                gaps.add(level + ":" + kind)
        if app.get("shared_refs"):
            gaps.add("references_unverified")
        if len(terms) > inherited:
            gaps.add("review_local_meaning")
        reports[owner] = {"owner": owner, "parent": parent, "source": path,
                          "standard": app["standard_version"], "vocabulary": app["vocabulary_version"],
                          "inherited_terms": inherited, "local_terms": len(terms) - inherited,
                          "coverage_gaps": sorted(gaps)}
    return [reports[k] for k in sorted(reports)], effective


def compare(apps, releases, candidate, current):
    path = next((p for p in apps if Path(p) == Path(candidate[0]).with_name(APP)), None)
    require(path is not None, "missing_current_app")
    old, new = apps[path], candidate[1]
    descendants = sorted(a["owner"] for p, a in apps.items()
                         if p != path and Path(path).parent in Path(p).parent.parents)
    # Compare the proposed owner in its containing chain before checking all children.
    branch = {p: a for p, a in apps.items() if a["owner"] not in descendants}
    branch[path] = new
    _, proposed = evaluate(branch, releases)
    before, after = current[old["owner"]], proposed[new["owner"]]
    delta = {"added": after.keys() - before.keys(), "removed": before.keys() - after.keys(),
             "redefined": {k for k in before.keys() & after.keys() if before[k] != after[k]}}
    changes = {k: sorted(":".join(pair) for pair in v) for k, v in delta.items()}
    changes.update(previous_owner=old["owner"], proposed_owner=new["owner"],
                   proposed_standard=new["standard_version"], proposed_vocabulary=new["vocabulary_version"],
                   descendants=descendants, rollback="prior_declaration_and_release_present",
                   changed_fields=sorted(k for k in old.keys() | new.keys() if old.get(k) != new.get(k)))
    try:
        evaluate({**apps, path: new}, releases)
    except Problem as exc:
        changes["conflict"] = exc.reason
        return changes, exc.code
    breaking = bool(delta["removed"] or delta["redefined"] or old["owner"] != new["owner"])
    changes["decision"] = "hold_for_breaking_review" if breaking else "review_required"
    return changes, int(breaking)


def check(root, apps=(), candidate=None, common=False):
    root = local_root(root)
    if common:
        bundle = prepare_bundle(root)
        default = "1.0.0"
        releases = {default: release({p: bundle[f"naming/releases/{default}/{p}"] for p in FILES},
                                     default, parse(bundle[f"naming/releases/{default}/{VOCAB}"])["version"])}
    else:
        releases, default = load_local(root)
    declarations = {}
    for path in sorted(apps):
        require(relative(path).name == APP and path not in declarations, "invalid_app_path")
        declarations[path] = declaration(read(root, path), releases)
    reports, current = evaluate(declarations, releases)
    report = {"format": 1, "authority": "common_current_only" if common else "local_bundle",
              "default_release": default, "releases": sorted(releases), "apps": reports,
              "scope": "submitted_only", "global_uniqueness": "unverified",
              "source_contents": "unverified", "automatic_upgrade": False}
    code = 0
    if candidate is not None:
        name = relative(candidate)
        require(name.name == CANDIDATE and any(Path(p) == Path(candidate).with_name(APP) for p in declarations),
                "candidate_not_adjacent")
        proposed = declaration(read(root, candidate), releases)
        report["comparison"], code = compare(declarations, releases, (candidate, proposed), current)
    return report, code


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Problem("invalid_arguments")


def main(argv=None):
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--root", required=True)
    parser.add_argument("--common", action="store_true")
    parser.add_argument("--app", action="append", default=[])
    parser.add_argument("--candidate")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    try:
        args = parser.parse_args(argv)
        report, code = check(args.root, args.app, args.candidate, args.common)
        print(json.dumps(report, sort_keys=True, indent=2 if args.format == "text" else None))
        return code
    except Exception as exc:
        reason = exc.reason if isinstance(exc, Problem) else (
            "missing_input" if isinstance(exc, FileNotFoundError) else "invalid_input")
        print(json.dumps({"format": 1, "reason": reason, "automatic_upgrade": False}))
        return exc.code if isinstance(exc, Problem) else 2


if __name__ == "__main__":
    sys.exit(main())
