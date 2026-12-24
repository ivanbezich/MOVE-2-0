"""Read-only MOVE naming reports. Preview is local and explicitly requested."""
from __future__ import annotations

import argparse
import io
import itertools
import json
import os
import re
import stat
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath

import jsonschema
import yaml

LIMIT = 1024 * 1024
REG = "capabilities/registry.yaml"
DOC = "docs/catalog.yaml"
VOC = "governance/internal-naming-vocabulary.yaml"
SCHEMA = "config/schema/internal-naming-vocabulary.schema.json"
SLUG = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
CODE = re.compile(r"(?<![a-z0-9])(?:dec|law)-?[0-9]+(?![a-z0-9])", re.I)
HEX = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
SKILL = re.compile(r"capabilities/skills/[^/]+/SKILL\.md")
URI = re.compile(r"config/schema/[^/]+\.schema\.json")
UNSUPPORTED = ["runtime commands", "localized labels", "jobs", "events", "datasets",
               "governance semantics", "exported symbols", "future types"]


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


class Loader(yaml.SafeLoader):
    def construct_mapping(self, node, deep=False):
        return unique((self.construct_object(k), self.construct_object(v))
                      for k, v in node.value)

    def compose_node(self, parent, index):
        if self.check_event(yaml.AliasEvent):
            raise ValueError("unexpected alias")
        return super().compose_node(parent, index)


def parse(data, *, json_input=False):
    text = data.decode("utf-8-sig")
    value = (json.loads(text, object_pairs_hook=unique) if json_input
             else yaml.load(text, Loader=Loader))
    if not isinstance(value, dict):
        raise ValueError("expected map")
    return value


def git(root, *args, data=b""):
    return subprocess.run(["git", "--no-optional-locks", "-C", str(root), *args],
                          input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          check=True).stdout


def reader(path):
    if path in (REG, DOC, VOC):
        return {REG: "registry", DOC: "catalog", VOC: "vocabulary"}[path]
    if SKILL.fullmatch(path):
        return "skill"
    if URI.fullmatch(path):
        return "schema"
    if path.startswith("scripts/") and path.endswith((".py", ".ps1")):
        return "script"
    if path.startswith("apps/sync-tower/"):
        if "/components/" in path:
            return "component"
        if "/services/" in path:
            return "service"
    return "path"


READERS = {"registry", "catalog", "skill", "schema", "vocabulary"}


@dataclass
class Snapshot:
    label: str
    files: dict = field(default_factory=dict)
    skipped: dict = field(default_factory=dict)
    issues: list = field(default_factory=list)
    records: list = field(default_factory=list)


def local_file(root, name, read):
    p = root
    for part in name.split("/"):
        if part in ("", ".", "..") or (os.name == "nt" and (":" in part or "\\" in part)):
            raise ValueError
        p = p / part
        st = p.lstat()
        if stat.S_ISLNK(st.st_mode) or getattr(st, "st_file_attributes", 0) & 1024:
            raise ValueError
    if not stat.S_ISREG(st.st_mode):
        raise ValueError
    if read:
        with p.open("rb") as stream:
            return stream.read(LIMIT + 1)


def load_blobs(root, ids, snap):
    if not ids:
        return
    request = b"".join(oid + b"\n" for oid in ids.values())
    sizes = git(root, "cat-file", "--batch-check", data=request).splitlines()
    small = {}
    for name, line in zip(ids, sizes, strict=True):
        oid, kind, size = line.split()
        if kind != b"blob" or int(size) > LIMIT:
            snap.skipped[name] = "oversized or invalid blob"
        else:
            small[name] = oid
    if not small:
        return
    stream = io.BytesIO(git(root, "cat-file", "--batch",
                           data=b"".join(x + b"\n" for x in small.values())))
    for name in small:
        size = int(stream.readline().split()[2])
        snap.files[name] = stream.read(size)
        stream.read(1)


def snapshot(root, ref):
    snap = Snapshot(ref)
    modes = {}
    if ref in ("worktree", "index"):
        rows = git(root, "ls-files", "--stage", "-z")
        if ref == "worktree":
            for raw in git(root, "ls-files", "--others", "--exclude-standard", "-z").split(b"\0"):
                if raw:
                    modes[raw.decode()] = (b"100644", None)
    else:
        oid = git(root, "rev-parse", "--verify", ref + "^{commit}").strip().decode()
        if ref != "HEAD" and oid != ref:
            raise ValueError
        snap.label = oid
        rows = git(root, "ls-tree", "-rz", oid)
    for raw in rows.split(b"\0"):
        if not raw:
            continue
        meta, path = raw.split(b"\t", 1)
        name = path.decode()
        mode, second, third = meta.split()
        if ref in ("index", "worktree") and third != b"0":
            snap.issues.append([name, "unmerged index"])
            continue
        modes[name] = (mode, second if ref == "index" else third)
    ids = {}
    for name, (mode, oid) in sorted(modes.items()):
        read = reader(name) in READERS
        if not mode.startswith(b"100") or name.startswith(("continuity/.mc-local/", "node_modules/")):
            snap.skipped[name] = "excluded"
            continue
        if ref == "worktree":
            try:
                data = local_file(root, name, read)
                if data and len(data) > LIMIT:
                    snap.skipped[name] = "oversized"
                else:
                    snap.files[name] = data
            except FileNotFoundError:
                continue
            except (ValueError, OSError):
                snap.skipped[name] = "unsafe or unreadable"
        elif read:
            ids[name] = oid
        else:
            snap.files[name] = None
    load_blobs(root, ids, snap)
    return snap


@dataclass(frozen=True)
class Identity:
    source: str
    key: str
    owner: str
    kind: str
    slug: str
    namespace: str = "qualified"
    surface: str = ""
    token: str = ""
    evidence: str = "explicit"

    def stable(self):
        return (self.namespace, self.key or self.source)

    def signature(self, exposure=False):
        # URI multiplicity survives file moves. A command projection can change
        # without introducing a new canonical name or governance-code finding.
        key = self.slug if self.namespace == "schema-uri" else self.key or self.source
        identity = (self.namespace, key, self.owner, self.kind, self.slug)
        return identity + (self.surface, self.token) if exposure else identity


@dataclass
class Inventory:
    label: str
    records: list
    issues: list
    coverage: dict
    findings: list = field(default_factory=list)


def string(obj, key):
    value = obj[key]
    if not isinstance(value, str) or not value.strip():
        raise ValueError
    return value


def scan(snapshot, vocabulary):
    """Extract declarations once, keeping path coverage separate from identity counts."""
    records = list(snapshot.records)
    issues = list(snapshot.issues)
    counts = defaultdict(Counter)
    dirs, entries, paired = set(), {}, set()
    for path, reason in snapshot.skipped.items():
        counts[reader(path)]["excluded" if reason == "excluded" else "unreadable"] += 1
        if reason != "excluded" or reader(path) in READERS:
            issues.append([path, reason])
    for path, data in sorted(snapshot.files.items()):
        kind = reader(path)
        parts = PurePosixPath(path)
        dirs.update(str(p) for p in parts.parents if str(p) != ".")
        if kind not in READERS:
            counts[kind]["unsupported" if kind == "path" else "representation-only"] += 1
            continue
        try:
            if kind == "skill":
                front = data.decode("utf-8-sig").replace("\r\n", "\n")
                if not front.startswith("---\n") or "\n---\n" not in front:
                    raise ValueError
                obj = parse(front[4:].split("\n---\n", 1)[0].encode())
                entries[path] = (string(obj, "capability_id"), string(obj, "name"))
            elif kind == "schema":
                uri = string(parse(data, json_input=True), "$id")
                if not re.fullmatch(r"[A-Za-z][A-Za-z0-9+.-]*:\S+", uri):
                    raise ValueError
                records.append(Identity(path, path, "", "schema", uri, "schema-uri"))
            elif kind == "registry":
                for item in parse(data)["capabilities"]:
                    if string(item, "status") != "active":
                        continue
                    key, slug, source = (string(item, k) for k in ("id", "name", "path"))
                    records.append(Identity(source, key, "move", "skill", slug))
                    paired.add((source, key, slug))
            elif kind == "catalog":
                for item in parse(data)["living_system_docs"]:
                    key = string(item, "id")
                    records.append(Identity(path, key, "", "document", key, "catalog"))
            else:
                parse(data)
            counts[kind]["explicit"] += 1
        except (ValueError, TypeError, KeyError, yaml.YAMLError, RecursionError):
            counts[kind]["unreadable"] += 1
            issues.append([path, "invalid declaration"])
    for source, key, slug in sorted(paired):
        if entries.get(source) != (key, slug):
            issues.append([source, "unpaired registration"])
    for source, (key, slug) in entries.items():
        if (source, key, slug) not in paired:
            issues.append([source, "unpaired skill"])
    for source in sorted(dirs | set(snapshot.files)):
        path = PurePosixPath(source)
        records.append(Identity(source, source, str(path.parent), "folder" if source in dirs else "file",
                                path.name, "path", evidence="representation"))
    coverage = {"readers": dict(counts), "directories": len(dirs),
                "identities": sum(r.namespace != "path" for r in records),
                "paths": sum(sum(c.values()) for c in counts.values()),
                "unsupported_families": UNSUPPORTED}
    result = Inventory(snapshot.label, records, issues, coverage)
    check(result, vocabulary)
    return result


def check(inv, vocabulary):
    groups = defaultdict(list)

    def finding(rule, namespace, reason, *members, evidence="confirmed"):
        inv.findings.append((rule, namespace, reason, evidence, members))

    for r in inv.records:
        if r.namespace == "qualified":
            if not all(SLUG.fullmatch(x) for x in (r.owner, r.kind, r.slug)):
                finding("N01", r.namespace, "invalid segment", r)
            if CODE.search(r.slug):
                finding("N03", r.namespace, "governance code in slug", r)
            if r.kind not in vocabulary["types"] or r.slug.startswith(r.kind + "-") or r.slug == "reviewer":
                finding("N06", r.namespace, "check type or sibling distinction", r, evidence="potential")
            groups["N02", r.namespace, (r.owner, r.kind, r.slug)].append(r)
            if r.key:
                groups["N02", "stable-key", (r.owner, r.kind, r.key)].append(r)
        elif r.namespace in ("schema-uri", "catalog"):
            groups["N02" if r.namespace == "schema-uri" else "N06", r.namespace, r.slug].append(r)
        elif r.namespace == "path":
            norm = unicodedata.normalize("NFC", r.slug).casefold()
            groups["N04", "portable-path", (r.owner, norm)].append(r)
            if norm.endswith((" ", ".")) or re.fullmatch(r"con|prn|aux|nul|(?:com|lpt)[1-9¹²³]", norm.split(".")[0].rstrip()):
                finding("N04", "windows", "reserved path", r, evidence="potential")
            if r.kind == "folder" and norm in ("misc", "stuff", "new", "old", "final"):
                finding("N06", "path", "check folder meaning", r, evidence="potential")
        if r.surface:
            token = r.token or "-".join((r.owner, r.kind, r.slug))
            if r.surface.startswith("fold:"):
                token = unicodedata.normalize("NFC", token).casefold()
            elif not r.surface.startswith("exact:"):
                finding("N05", r.surface, "unknown inventory or normalization", r, evidence="unverified")
                continue
            groups["N05", r.surface, token].append(r)
    for (rule, space, _), members in groups.items():
        for a, b in itertools.combinations(members, 2):
            evidence = "confirmed" if rule == "N02" else "potential"
            finding(rule, space, "collision", a, b, evidence=evidence)


def fingerprint(f):
    rule, namespace, reason, evidence, members = f
    return rule, namespace, reason, evidence, tuple(sorted(m.signature(rule == "N05") for m in members))


def compare(base, target):
    """Compare multisets, not line numbers or registry ordering."""
    issues = sorted([["base", *x] for x in base.issues] + [["target", *x] for x in target.issues])
    before = Counter(r.signature() for r in base.records)
    after = Counter(r.signature() for r in target.records)
    old_keys = {r.stable() for r in base.records}
    new_keys = {r.stable() for r in target.records}
    previous_sources = {(r.signature(), r.source) for r in base.records}
    target_paths = {r.source for r in target.records if r.namespace == "path"}
    for r in base.records:
        if r.namespace == "qualified" and r.stable() not in new_keys and r.source in target_paths:
            issues.append(["target", r.source, "declaration disappeared"])
    rows = []
    for current, other, reverse in ((target, base, False), (base, target, True)):
        remaining = Counter(map(fingerprint, other.findings))
        def order(f):
            # Consume pre-existing collision pairs before new participants,
            # even if a third schema sorts before both previous paths.
            return (fingerprint(f), sum((r.signature(), r.source) not in previous_sources
                                       for r in f[-1]), sorted(r.source for r in f[-1]))
        for f in sorted(current.findings, key=order):
            rule, space, reason, evidence, members = f
            sig = fingerprint(f)
            matched = remaining[sig] > 0
            remaining[sig] -= 1
            participants = sorted(members, key=lambda r: (r.signature(), r.source))
            if reverse:
                if matched:
                    continue
                change = "removed" if any(r.stable() not in new_keys for r in members) else "resolved"
                if issues:
                    change = "uncertain"
            elif matched:
                change = "unchanged"
            else:
                changed = [r for r in participants if after[r.signature()] > before[r.signature()]]
                changed.sort(key=lambda r: (r.signature(), r.source) in previous_sources)
                if changed:
                    participants.remove(changed[0])
                    participants.insert(0, changed[0])
                change = "renamed" if changed and changed[0].stable() in old_keys else "added"
                if issues or not changed:
                    change = "uncertain"
            eligible = (rule in {"N01", "N02", "N03"} and evidence == "confirmed"
                        and change in ("added", "renamed")
                        and all(m.evidence == "explicit" for m in members))
            action = {"N04": "check platform compatibility", "N05": "preserve native commands and hold exposure",
                      "N06": "review responsibility and siblings"}.get(rule, "review the declaration and its scope")
            rows.append({"rule": rule, "namespace": space, "reason": reason, "evidence": evidence,
                         "severity": "candidate" if eligible else "advisory", "change": change,
                         "source": participants[0].source,
                         "counterpart": participants[1].source if len(participants) == 2 else None,
                         "next": action if not reverse else "verify removal or resolution"})
    rows.sort(key=lambda r: (r["rule"], r["namespace"], r["source"], r["counterpart"] or "", r["change"]))
    candidates = sum(r["severity"] == "candidate" for r in rows)
    return {"version": 1, "base": base.label, "target": target.label,
            "confidence": "incomplete" if issues else "compared",
            "coverage": {"base": base.coverage, "target": target.coverage},
            "issues": sorted(issues), "findings": rows,
            "counts": {"eligible": candidates, "total": len(rows)},
            "result": "incomplete" if issues else "findings" if rows else "no detected regressions"}


def render(report, format):
    if format == "json":
        return json.dumps(report, sort_keys=True, ensure_ascii=True)
    lines = [f"Naming {report['mode']} {report['base']} -> {report['target']}: {report['result']}",
             f"Eligible for preview: {report['counts']['eligible']}",
             "Policy changes: " + json.dumps(report["policy_changes"]),
             "Target coverage: " + json.dumps(report["coverage"]["target"], sort_keys=True)]
    for issue in report["issues"]:
        lines.append("Incomplete: " + json.dumps(issue))
    for row in report["findings"]:
        lines.append(json.dumps(row, sort_keys=True))
    return "\n".join(lines)


def evaluate(root, base="HEAD", target="worktree", mode="report"):
    root = Path(root).resolve()
    if not (base == "HEAD" or HEX.fullmatch(base)) or not (
            target in ("worktree", "index") or HEX.fullmatch(target)):
        raise ValueError
    if Path(git(root, "rev-parse", "--show-toplevel").decode().strip()).resolve() != root:
        raise ValueError
    candidate = snapshot(root, target)
    try:
        previous = snapshot(root, base)
    except (subprocess.CalledProcessError, ValueError):
        previous = Snapshot(base, issues=[["history", "base unavailable"]])
    if git(root, "rev-parse", "--is-shallow-repository").strip() == b"true":
        previous.issues.append(["history", "shallow repository"])
    if not previous.issues:
        try:
            git(root, "merge-base", "--is-ancestor", previous.label,
                candidate.label if HEX.fullmatch(target) else "HEAD")
        except subprocess.CalledProcessError:
            previous.issues.append(["history", "base is not an ancestor"])
    if git(root, "ls-files", "--unmerged", "-z"):
        candidate.issues.append(["index", "unmerged entries"])
    for snap in (previous, candidate):
        for path in (REG, DOC, VOC, SCHEMA):
            if path not in snap.files:
                snap.issues.append([path, "required source unavailable"])
    vocabulary = parse(candidate.files[VOC])
    schema = parse(candidate.files[SCHEMA], json_input=True)
    # Never resolve external references from a candidate tree.
    if any(k.startswith("$") and k not in {"$schema", "$id", "$defs", "$ref"}
           or k == "$ref" and v != "#/$defs/terms"
           for k, v in walk(schema)):
        raise ValueError
    validator = jsonschema.Draft202012Validator
    validator.check_schema(schema)
    validator(schema).validate(vocabulary)
    report = compare(scan(previous, vocabulary), scan(candidate, vocabulary))
    report["mode"] = mode
    report["policy_changes"] = [path for path in (VOC, SCHEMA)
                                if previous.files.get(path, b"").splitlines() != candidate.files[path].splitlines()]
    return report


def walk(value):
    if isinstance(value, dict):
        for key, child in value.items():
            yield key, child
            yield from walk(child)
    elif isinstance(value, list):
        for child in value:
            yield from walk(child)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default=".")
    parser.add_argument("--base", default="HEAD")
    parser.add_argument("--target", default="worktree")
    parser.add_argument("--mode", choices=("report", "preview"), default="report")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    try:
        report = evaluate(args.root, args.base, args.target, args.mode)
        print(render(report, args.format))
    except Exception as exc:
        # Do not echo inspected values, parser excerpts or subprocess output.
        print(json.dumps({"version": 1, "result": "incomplete", "error": type(exc).__name__}))
        return 2
    if report["issues"]:
        return 2
    return int(args.mode == "preview" and report["counts"]["eligible"] > 0)


if __name__ == "__main__":
    sys.exit(main())
