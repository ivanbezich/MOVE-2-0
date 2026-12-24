"""Read-only identity lookup. Only a trusted caller can supply surface evidence."""
from __future__ import annotations

import argparse
import json
import re
import stat
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

import jsonschema
import yaml


INDEX = "config/trigger-aliases.yaml"
SCHEMA = "config/schema/trigger-aliases.schema.json"
REGISTRY = "capabilities/registry.yaml"
LIMIT = 1024 * 1024
SEGMENT = r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*"
SLUG = re.compile(SEGMENT, re.ASCII)
QUALIFIED = re.compile(":".join([SEGMENT] * 3), re.ASCII)
PUBLIC = "tier-0-public"
GENERIC = frozenset({"review", "audit", "check", "verify", "validate"})


class Invalid(ValueError):
    """Only constant reason codes are safe to return in diagnostics."""


def unique(pairs):
    out = {}
    for key, value in pairs:
        if not isinstance(key, str) or key == "<<" or key in out:
            raise Invalid("invalid_mapping")
        out[key] = value
    return out


class StrictLoader(yaml.SafeLoader):
    def compose_node(self, parent, index):
        if getattr(self.peek_event(), "anchor", None) is not None:
            raise Invalid("yaml_reference")
        return super().compose_node(parent, index)

    def construct_mapping(self, node, deep=False):
        return unique((self.construct_object(k), self.construct_object(v))
                      for k, v in node.value)


def parse(text):
    obj = yaml.load(text, Loader=StrictLoader)
    if not isinstance(obj, dict):
        raise Invalid("invalid_document")
    return obj


def read(root, relative, frontmatter=False):
    """Only called with fixed locations or paths derived from validated slugs."""
    path = Path(root).absolute()
    if ".." in path.parts or Path(relative).is_absolute():
        raise Invalid("unsafe_path")
    for part in ["", *relative.split("/")]:
        if part in (".", "..") or ":" in part or "\\" in part:
            raise Invalid("unsafe_path")
        path = path / part
        info = path.lstat()
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 1024:
            raise Invalid("unsafe_path")
    if not stat.S_ISREG(info.st_mode) or info.st_size > LIMIT:
        raise Invalid("invalid_source")
    with path.open("rb") as stream:
        data = stream.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise Invalid("oversized_source")
    if frontmatter:
        lines = data.splitlines()
        if not lines or lines[0].removeprefix(b"\xef\xbb\xbf") != b"---" or b"---" not in lines[1:]:
            raise Invalid("invalid_frontmatter")
        data = b"\n".join(lines[1:lines.index(b"---", 1)])
    return data.decode("utf-8-sig")


@dataclass(frozen=True)
class Identity:
    owner: str
    kind: str
    slug: str
    source_id: str
    authority: str
    state: str = "active"
    invocable: bool = False
    permissions: tuple[str, ...] = ()
    router: bool = False
    alternate_refs: tuple[str, ...] = ()

    @property
    def qualified(self):
        return f"{self.owner}:{self.kind}:{self.slug}"

    @property
    def commands(self):
        return {self.slug, self.source_id, self.qualified.replace(":", "-"),
                *(ref.replace(":", "-") for ref in self.alternate_refs)}


@dataclass(frozen=True)
class Catalog:
    records: tuple[Identity, ...]
    sources: frozenset[tuple[str, str]]


def catalog(records, sources=()):
    """Each trusted declaration may explicitly group equivalent references."""
    records = tuple(records)
    for r in records:
        if (not QUALIFIED.fullmatch(r.qualified) or not SLUG.fullmatch(r.source_id)
                or type(r.invocable) is not bool or type(r.router) is not bool
                or not isinstance(r.permissions, tuple)
                or not all(isinstance(p, str) and p for p in r.permissions)
                or not r.authority or r.state not in {"active", "inactive", "private"}
                or any(not QUALIFIED.fullmatch(x) for x in r.alternate_refs)):
            raise Invalid("invalid_identity")
    return Catalog(records, frozenset(sources) | {(r.owner, r.kind) for r in records})


def load_catalog(root):
    entries = parse(read(root, REGISTRY))["capabilities"]
    if not isinstance(entries, list) or not entries:
        raise Invalid("invalid_registry")
    records = []
    for entry in entries:
        if entry["privacy_tier"] != PUBLIC:
            raise Invalid("restricted_registry")
        name = entry["name"]
        expected = f"capabilities/skills/{name}/SKILL.md"
        if not SLUG.fullmatch(name) or entry["path"] != expected:
            raise Invalid("invalid_skill_path")
        meta = parse(read(root, expected, frontmatter=True))
        status = entry["status"]
        permissions = entry.get("permissions", [])
        if (meta["name"] != name or meta["capability_id"] != entry["id"]
                or meta["privacy_tier"] != PUBLIC or meta.get("status", status) != status
                or not isinstance(permissions, list)
                or not all(isinstance(x, str) and x for x in permissions)
                or sorted(meta.get("permissions", [])) != sorted(permissions)):
            raise Invalid("inconsistent_registry")
        records.append(Identity("move", "skill", name, entry["id"], REGISTRY,
                                status, True, tuple(sorted(permissions))))
    return catalog(records, {("move", "skill")})


def select(db, matches):
    if any(r.state == "private" for r in matches):
        return "denied", None
    if len(matches) != 1:
        return ("ambiguous" if matches else "unknown"), None
    record = matches[0]
    # Every route, including alternate spellings, must end at one authority.
    for other in db.records:
        if other is record:
            continue
        if (record.qualified in (other.qualified, *other.alternate_refs)
                or (record.owner, record.authority, record.source_id)
                == (other.owner, other.authority, other.source_id)):
            return "ambiguous", None
    if record.state != "active":
        return "inactive", None
    return "resolved", record


def lookup(db, reference):
    if QUALIFIED.fullmatch(reference):
        matches = [r for r in db.records if reference in (r.qualified, *r.alternate_refs)]
        if not matches and tuple(reference.split(":")[:2]) not in db.sources:
            return "unsupported_source", None
        return select(db, matches)
    if not SLUG.fullmatch(reference):
        raise Invalid("invalid_reference")
    return select(db, [r for r in db.records if reference in (r.slug, r.source_id)])


def read_schema(root):
    schema = json.loads(read(root, SCHEMA), object_pairs_hook=unique)

    def inspect(value):
        if isinstance(value, dict):
            for key, child in value.items():
                if key.startswith("$") and key not in ("$schema", "$id"):
                    raise Invalid("unsupported_schema_keyword")
                inspect(child)
        elif isinstance(value, list):
            for child in value:
                inspect(child)

    inspect(schema)
    jsonschema.Draft202012Validator.check_schema(schema)
    return schema


def validate_index(document, schema, db):
    """Return sorted (alias, canonical ID) pairs. Never load target code."""
    if not jsonschema.Draft202012Validator(schema).is_valid(document):
        raise Invalid("invalid_index")
    bindings = {}
    targets = set()
    reserved = {token for r in db.records for token in r.commands}
    for item in sorted(document["aliases"], key=lambda x: (x["alias"], x["target"])):
        alias, target = item["alias"], item["target"]
        if not SLUG.fullmatch(alias) or not QUALIFIED.fullmatch(target):
            raise Invalid("invalid_mapping")
        if alias in reserved or alias in bindings:
            raise Invalid("alias_collision")
        status, record = lookup(db, target)
        if not record:
            raise Invalid("target_" + status)
        if record.invocable is not True or (alias in GENERIC and record.router is not True):
            raise Invalid("invalid_target")
        if record.qualified in targets:
            raise Invalid("multiple_primary_aliases")
        targets.add(record.qualified)
        bindings[alias] = record.qualified
    return tuple(sorted(bindings.items()))


def compare_indexes(current, prior=None, retired=None):
    """Compare previously validated bindings without adopting any changes."""
    now = dict(current)
    old = dict(prior or ())
    return {
        "history": "unverified" if prior is None or retired is None else "supplied",
        "added": sorted(now.keys() - old.keys()) if prior is not None else [],
        "removed": sorted(old.keys() - now.keys()),
        "retargeted": sorted(k for k in old.keys() & now.keys() if old[k] != now[k]),
        "retired_reuse": sorted(now.keys() & set(retired or ())),
    }


@dataclass(frozen=True)
class Surface:
    harness: str
    name: str
    revision: str
    normalization: str = "unknown"
    complete: bool = False
    current: bool = False
    supported: bool | None = None
    native: tuple[str, ...] = ()
    # Tokens from plugins, tools and skills paired with their verified owner.
    occupied: tuple[tuple[str, str | None], ...] = ()

    @property
    def scope(self):
        return self.harness, self.name, self.revision


@dataclass(frozen=True)
class Evidence:
    scope: tuple[str, str, str]
    target: str
    available: bool | None = None
    allowed: bool | None = None
    grants: frozenset[str] = frozenset()
    redirects: int | None = None


def assess(token, db, bindings, status, record, surface=None, evidence=None):
    """Evaluate one slash spelling only. Eligibility never grants authority."""
    reasons = []
    if surface is None:
        surface = Surface("", "", "")
    known = surface.normalization in ("exact", "nfc", "nfc-casefold")

    def normalize(value):
        value = value.removeprefix("/")
        if surface.normalization == "nfc-casefold":
            value = value.casefold()
        if surface.normalization in ("nfc", "nfc-casefold"):
            value = unicodedata.normalize("NFC", value)
        return value

    key = normalize(token)
    target = record.qualified if record else None
    if any(normalize(name) == key for name in surface.native):
        reasons.append("native_owned")
    conflict = any(normalize(name) == key and (not owner or owner != target)
                   for name, owner in surface.occupied)
    if record:
        conflict |= any(r != record and any(normalize(c) == key for c in r.commands)
                        for r in db.records)
        conflict |= any(normalize(a) == key and q != target for a, q in bindings)
    if conflict or status == "ambiguous":
        reasons.append("collision")
    if not evidence or evidence.scope != surface.scope or evidence.target != target:
        evidence = None
    if status == "denied" or (evidence and evidence.allowed is False):
        reasons.append("denied")
    if surface.supported is False or (record and (
            record.invocable is not True or (token in GENERIC and record.router is not True))):
        reasons.append("unsupported")
    if status in ("inactive", "unknown") or (evidence and evidence.available is False):
        reasons.append("unavailable")
    if (not known or not all(isinstance(s, str) and s.strip() for s in surface.scope)
            or surface.current is not True or surface.complete is not True
            or surface.supported is not True or not record or not evidence
            or evidence.available is not True or evidence.allowed is not True
            or not isinstance(evidence.grants, frozenset)
            or not set(record.permissions).issubset(evidence.grants)
            or (record.router and (type(evidence.redirects) is not int or evidence.redirects != 0))):
        reasons.append("unverified")
    return reasons or ["eligible"]


def resolve(db, bindings, reference, surface=None, evidence=None):
    slash = reference.startswith("/")
    if slash:
        token = reference[1:]
        if not SLUG.fullmatch(token):
            raise Invalid("invalid_reference")
        mapped = dict(bindings).get(token)
        matches = [r for r in db.records if token in r.commands or r.qualified == mapped]
        status, record = select(db, matches)
        # Generic verbs address an explicit router only. A matching source ID
        # must not disclose or select a specialist on the command surface.
        if token in GENERIC and not (record and record.router is True):
            status, record = "unknown", None
        kind = "alias" if mapped else "command"
        reasons = assess(token, db, bindings, status, record, surface, evidence)
    else:
        status, record = lookup(db, reference)
        kind = "qualified" if ":" in reference else "canonical"
        reasons = ["not_requested"]
    result = {"lookup": status, "match": kind, "exposure": reasons[0], "reasons": reasons}
    if record:
        result.update(qualified=record.qualified, source_id=record.source_id,
                      permissions=list(record.permissions))
    return result


def run(root, reference=None):
    db = load_catalog(root)
    result = {"version": 1, "mode": "check" if reference is None else "resolve",
              "coverage": {"sources": ["move:skill"], "records": len(db.records),
                           "native_inventory": "unverified"}}
    try:
        bindings = validate_index(parse(read(root, INDEX)), read_schema(root), db)
        result.update(index="valid", aliases=len(bindings), history="unverified")
    except Exception:
        if reference is None or reference.startswith("/"):
            raise
        result["index"] = "invalid"
        bindings = ()
    if reference is None:
        names = [r.qualified for r in db.records]
        ids = [r.source_id for r in db.records]
        if len(set(names)) != len(names) or len(set(ids)) != len(ids):
            raise Invalid("ambiguous_catalog")
        return result, 0
    result.update(resolve(db, bindings, reference))
    success = result["lookup"] == "resolved" and result["exposure"] in ("eligible", "not_requested")
    return result, int(not success)


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Invalid("invalid_arguments")


def main(argv=None):
    parser = Parser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--root", default=".")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check")
    commands.add_parser("resolve").add_argument("reference")
    try:
        args = parser.parse_args(argv)
        result, code = run(args.root, getattr(args, "reference", None))
    except Exception as exc:
        reason = str(exc) if isinstance(exc, Invalid) else "missing_source" if isinstance(
            exc, FileNotFoundError) else "invalid_source"
        print(json.dumps({"version": 1, "error": reason}, sort_keys=True))
        return 2
    if args.format == "json":
        print(json.dumps(result, sort_keys=True))
    else:
        for key, value in sorted(result.items()):
            print(f"{key}: {json.dumps(value, sort_keys=True)}")
    return code


if __name__ == "__main__":
    sys.exit(main())
