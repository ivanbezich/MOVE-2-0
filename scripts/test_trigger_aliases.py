"""Offline tests for the read-only resolver. All example aliases are synthetic."""
import contextlib
import io
import json
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path
from unittest.mock import patch

import yaml

import resolve_trigger_alias as r


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = r.read_schema(ROOT)
ROLE = r.Identity("move", "role", "implementation-reviewer", "role-impl",
                  "fixture", invocable=True)
ALIAS = "review-implementation"
SURFACE = r.Surface("alpha", "chat", "v1", "exact", True, True, True)


def document(*pairs):
    return {"version": "1.0.0", "aliases": [{"alias": a, "target": q} for a, q in pairs]}


def index(db, *pairs):
    return r.validate_index(document(*pairs), SCHEMA, db)


def grants(record=ROLE, surface=SURFACE, **changes):
    return replace(r.Evidence(surface.scope, record.qualified, True, True), **changes)


class ResolverTests(unittest.TestCase):
    def setUp(self):
        self.db = r.catalog([ROLE])
        self.bindings = index(self.db, (ALIAS, ROLE.qualified))

    def test_real_registry_and_empty_index(self):
        db = r.load_catalog(ROOT)
        self.assertEqual(len(db.records), 46)
        self.assertEqual(r.parse(r.read(ROOT, r.INDEX)), document())
        for item in db.records:
            for ref in (item.qualified, item.source_id, item.slug):
                self.assertEqual(r.lookup(db, ref), ("resolved", item))
        self.assertEqual(r.resolve(db, (), "/name-internal")["lookup"], "unknown")
        self.assertIn("adopt_as_authoritative", r.lookup(db, "cap-galileo")[1].permissions)
        self.assertEqual(r.lookup(db, ROLE.qualified)[0], "unsupported_source")

    def test_strict_documents(self):
        for raw in ("aliases: []\naliases: []", "key: &a value", "key: *missing",
                    "key: &a [x]\nother: *a", "'<<': x", "<<: {aliases: []}"):
            with self.subTest(raw=raw), self.assertRaises((r.Invalid, yaml.YAMLError)):
                r.parse(raw)
        for token in ("", "a_b", "A", "a\n", "/a", "a b", "a--b", "a.b", "../x", "a;run"):
            with self.assertRaises(r.Invalid):
                index(self.db, (token, ROLE.qualified))
        for bad in ("a", "a:b", "a:b:c:d", "a:b:c\n", "a::c", "move:role:missing"):
            with self.assertRaises(r.Invalid):
                index(self.db, ("x", bad))
        payload = document(("x", ROLE.qualified))
        payload["aliases"][0]["command"] = "forbidden"
        with self.assertRaises(r.Invalid):
            r.validate_index(payload, SCHEMA, self.db)

    def test_alias_uniqueness_and_reserved_names(self):
        item = replace(ROLE, alternate_refs=("old:role:reviewer",))
        db = r.catalog([item])
        for alias in (*ROLE.commands, "review"):
            with self.assertRaises(r.Invalid):
                index(db, (alias, ROLE.qualified))
        for pair in (("a", ROLE.qualified), ("b", ROLE.qualified), ("b", item.alternate_refs[0])):
            with self.assertRaises(r.Invalid):
                index(db, ("a", ROLE.qualified), pair)
        other = replace(ROLE, slug="research-reviewer", source_id="other")
        with self.assertRaises(r.Invalid):
            index(r.catalog([ROLE, other]), ("x", ROLE.qualified), ("x", other.qualified))

    def test_exact_reference_and_ambiguity(self):
        for invalid in ("//a", "review ", "/a argument", "a:b", "/../file", "a\n"):
            with self.assertRaises(r.Invalid):
                r.resolve(self.db, self.bindings, invalid)
        self.assertEqual(r.lookup(self.db, ALIAS)[0], "unknown")
        self.assertEqual(r.lookup(self.db, "implementation-review")[0], "unknown")
        other = replace(ROLE, owner="example")
        for items in ([ROLE, other], [other, ROLE]):
            db = r.catalog(items)
            for ref in (ROLE.slug, ROLE.source_id):
                self.assertEqual(r.lookup(db, ref), ("ambiguous", None))
            self.assertEqual(r.lookup(db, ROLE.qualified)[1], ROLE)
        self.assertEqual(r.lookup(r.catalog([ROLE, ROLE]), ROLE.qualified)[0], "ambiguous")

    def test_generic_requires_router(self):
        db = r.catalog([ROLE, replace(ROLE, slug="research-reviewer", source_id="two")])
        self.assertEqual(r.resolve(db, (), "/review")["lookup"], "unknown")
        router = replace(ROLE, router=True, kind="workflow", slug="review-router")
        db = r.catalog([router])
        bindings = index(db, ("review", router.qualified))
        for history, expected in ((None, "unverified"), (1, "unverified"), (False, "unverified"),
                                  (0.0, "unverified"), (0, "eligible")):
            self.assertEqual(r.resolve(db, bindings, "/review", SURFACE,
                                       grants(router, redirects=history))["exposure"], expected)

    def test_generic_canonical_commands_also_require_router(self):
        for item in (replace(ROLE, slug="review"), replace(ROLE, source_id="review")):
            db = r.catalog([item, replace(ROLE, slug="security-reviewer", source_id="second")])
            self.assertEqual(r.lookup(db, item.qualified)[0], "resolved")
            result = r.resolve(db, (), "/review", SURFACE, grants(item))
            self.assertEqual(result["lookup"], "unknown")
            self.assertNotIn("qualified", result)
            self.assertNotIn("source_id", result)
            self.assertNotEqual(result["exposure"], "eligible")

    def test_alternate_reference_cannot_hide_conflicting_owner(self):
        first = replace(ROLE, alternate_refs=("old:role:reviewer",))
        other = replace(ROLE, slug="second", source_id="second-id")
        with self.assertRaises(r.Invalid):
            index(r.catalog([first, other]), ("old-role-reviewer", other.qualified))
        conflicting = replace(other, alternate_refs=(first.qualified,))
        for records in ([first, conflicting], [conflicting, first]):
            db = r.catalog(records)
            self.assertEqual(r.lookup(db, "old:role:reviewer")[0], "ambiguous")
            with self.assertRaises(r.Invalid):
                index(db, ("example", "old:role:reviewer"))
            for ref in ("/old-role-reviewer", "/" + ALIAS, "/" + first.slug):
                result = r.resolve(db, self.bindings, ref, SURFACE, grants(first))
                self.assertEqual(result["lookup"], "ambiguous")
                self.assertEqual(result["exposure"], "collision")

    def test_only_explicit_positive_evidence_is_eligible(self):
        for key in ("allowed", "available"):
            for bogus in ("unknown", 1, 0, None):
                result = r.resolve(self.db, self.bindings, "/" + ALIAS, SURFACE, grants(**{key: bogus}))
                self.assertEqual(result["exposure"], "unverified")
        for key in ("supported", "complete", "current"):
            for bogus in ("unknown", 1, 0, None):
                surface = replace(SURFACE, **{key: bogus})
                result = r.resolve(self.db, self.bindings, "/" + ALIAS, surface, grants())
                self.assertEqual(result["exposure"], "unverified")
        for key in ("invocable", "router"):
            with self.assertRaises(r.Invalid):
                r.catalog([replace(ROLE, **{key: "unknown"})])

    def test_non_skill_targets(self):
        for kind in ("script", "workflow", "tool"):
            item = replace(ROLE, kind=kind)
            db = r.catalog([item])
            self.assertEqual(index(db, ("run-example", item.qualified))[0][1], item.qualified)
        panel = replace(ROLE, kind="panel", invocable=False)
        with self.assertRaises(r.Invalid):
            index(r.catalog([panel]), ("history", panel.qualified))
        for state, reason in (("private", "denied"), ("inactive", "inactive")):
            db = r.catalog([replace(ROLE, state=state)])
            with self.assertRaises(r.Invalid):
                index(db, ("x", ROLE.qualified))
            response = r.resolve(db, (), ROLE.qualified)
            self.assertEqual(response["lookup"], reason)
            self.assertNotIn("source_id", response)

    def test_two_surfaces_and_restart(self):
        other = replace(SURFACE, harness="beta", native=("/" + ALIAS,))
        one = r.resolve(self.db, self.bindings, "/" + ALIAS, SURFACE, grants())
        two = r.resolve(self.db, self.bindings, "/" + ALIAS, other, grants(surface=other))
        self.assertEqual(one["qualified"], two["qualified"])
        self.assertEqual((one["exposure"], two["exposure"]), ("eligible", "native_owned"))
        for surface in (None, replace(SURFACE, revision="v2"), replace(SURFACE, complete=False),
                        replace(SURFACE, current=False), replace(SURFACE, normalization="unknown"),
                        replace(SURFACE, supported=None)):
            self.assertEqual(r.resolve(self.db, self.bindings, "/" + ALIAS, surface,
                                       grants())["exposure"], "unverified")
        self.assertEqual(r.resolve(self.db, self.bindings, "/" + ALIAS, SURFACE)["exposure"], "unverified")
        restarted = replace(SURFACE, revision="v2")
        self.assertEqual(r.resolve(self.db, self.bindings, "/" + ALIAS, restarted,
                                   grants(surface=restarted))["exposure"], "eligible")

    def test_native_normalization_and_ownership(self):
        for mode, token, result in (("exact", "Key", "eligible"), ("nfc-casefold", "Key", "native_owned"),
                                    ("nfc", "\u212aey", "eligible"), ("nfc-casefold", "\u212aey", "native_owned")):
            surface = replace(SURFACE, normalization=mode, native=(token,))
            self.assertEqual(r.resolve(self.db, index(self.db, ("key", ROLE.qualified)), "/key",
                                       surface, grants())["exposure"], result)
        for owner, expected in ((ROLE.qualified, "eligible"), ("other:tool:x", "collision"), (None, "collision")):
            surface = replace(SURFACE, occupied=((ALIAS, owner),))
            self.assertEqual(r.resolve(self.db, self.bindings, "/" + ALIAS, surface,
                                       grants())["exposure"], expected)

    def test_flattening(self):
        a = r.Identity("north-tool", "role", "reviewer", "one", "fixture", invocable=True)
        b = r.Identity("north", "tool", "role-reviewer", "two", "fixture", invocable=True)
        db = r.catalog([a, b])
        for item in (a, b):
            self.assertEqual(r.lookup(db, item.qualified)[1], item)
        result = r.resolve(db, (), "/north-tool-role-reviewer", SURFACE, grants(a))
        self.assertEqual((result["lookup"], result["exposure"]), ("ambiguous", "collision"))

    def test_permissions_and_precedence(self):
        item = replace(ROLE, permissions=("read",))
        db = r.catalog([item])
        for evidence, expected in ((grants(), "unverified"), (grants(allowed=False), "denied"),
                                   (grants(target="other"), "unverified"), (grants(available=False), "unavailable"),
                                   (grants(grants=frozenset(["read"])), "eligible")):
            result = r.resolve(db, self.bindings, "/" + ALIAS, SURFACE, evidence)
            self.assertEqual(result["exposure"], expected)
        result = r.resolve(db, self.bindings, "/" + ALIAS, replace(SURFACE, native=(ALIAS,)),
                           grants(allowed=False, available=False))
        self.assertEqual(result["reasons"][:3], ["native_owned", "denied", "unavailable"])

    def test_review_changes(self):
        current = (("b", "new"), ("c", "added"))
        old = (("a", "removed"), ("b", "old"))
        self.assertEqual(r.compare_indexes(current)["history"], "unverified")
        self.assertEqual(r.compare_indexes(current, old, ["c"]), {
            "history": "supplied", "added": ["c"], "removed": ["a"],
            "retargeted": ["b"], "retired_reuse": ["c"]})


class LocalFiles(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.assertNotIn(ROOT, self.root.resolve().parents)
        self.entry = dict(id="actual-id", name="demo", status="active", privacy_tier=r.PUBLIC,
                          path="capabilities/skills/demo/SKILL.md")
        self.write(r.SCHEMA, (ROOT / r.SCHEMA).read_text(encoding="utf-8"))
        self.write(r.INDEX, json.dumps(document(("example", "move:skill:demo"))))
        self.write(r.REGISTRY, json.dumps({"capabilities": [self.entry]}))
        self.write(self.entry["path"], "---\nname: demo\ncapability_id: actual-id\nprivacy_tier: tier-0-public\n---\n")

    def write(self, path, data):
        dest = self.root / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(data, encoding="utf-8")

    def cli(self, code, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
            exit_code = r.main(["--root", str(self.root), "--format", "json", *args])
        self.assertEqual(exit_code, code, out.getvalue())
        self.assertNotIn("PRIVATE_SENTINEL", out.getvalue())
        return json.loads(out.getvalue())

    def test_cli_no_side_effects(self):
        def contents():
            return {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        before = contents()
        with patch("subprocess.Popen", side_effect=AssertionError) as process, \
                patch("socket.socket", side_effect=AssertionError) as network, \
                patch("runpy.run_path", side_effect=AssertionError) as run:
            self.assertEqual(self.cli(0, "check")["aliases"], 1)
            for ref in ("actual-id", "move:skill:demo", "demo"):
                self.assertEqual(self.cli(0, "resolve", ref)["source_id"], "actual-id")
            self.assertEqual(self.cli(1, "resolve", "/example")["exposure"], "unverified")
            self.assertEqual(self.cli(1, "resolve", "/example"), self.cli(1, "resolve", "/example"))
            self.cli(1, "resolve", "/unknown")
            self.cli(2, "resolve", "/example PRIVATE_SENTINEL")
            self.cli(2, "check", "--allow", "PRIVATE_SENTINEL")
            for mock in (process, network, run):
                mock.assert_not_called()
        self.assertEqual(before, contents())

    def test_invalid_index_preserves_direct_lookup(self):
        self.write(r.INDEX, "aliases: []\naliases: PRIVATE_SENTINEL")
        self.cli(2, "check")
        self.cli(2, "resolve", "/example")
        self.assertEqual(self.cli(0, "resolve", "demo")["index"], "invalid")

    def test_bad_source(self):
        for change in ({"path": "../PRIVATE_SENTINEL"}, {"id": "mismatch"}, {"privacy_tier": "private"}):
            self.write(r.REGISTRY, json.dumps({"capabilities": [dict(self.entry, **change)]}))
            self.cli(2, "resolve", "demo")
        self.write(r.REGISTRY, "x" * (r.LIMIT + 1))
        self.cli(2, "check")
        (self.root / r.REGISTRY).unlink()
        self.assertEqual(self.cli(2, "check")["error"], "missing_source")

    def test_schema_references_rejected(self):
        self.write(r.SCHEMA, '{"$ref":"https://example.invalid/PRIVATE_SENTINEL"}')
        self.cli(2, "check")


if __name__ == "__main__":
    unittest.main()
