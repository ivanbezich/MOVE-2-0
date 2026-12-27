"""Offline regression fixtures for MOVE naming reports."""
import contextlib
import io
import json
from unittest.mock import patch
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import validate_internal_naming as n
import verify_move_contracts as verifier


ROOT = Path(__file__).resolve().parents[1]
VOCAB = n.parse((ROOT / n.VOC).read_bytes())


def inventory(*records, files=None):
    return n.scan(n.Snapshot("fixture", files or {}, records=list(records)), VOCAB)


def role(key, slug, **kwargs):
    return n.Identity("roles/" + key, key, "move", "role", slug, **kwargs)


class NamingTests(unittest.TestCase):
    def test_wrapper_preserves_contract_status(self):
        for failed in (False, True):
            for enabled in (False, True):
                args = ["verify", "--root", str(ROOT), "--strict"]
                if enabled:
                    args.append("--naming-report")
                output = io.StringIO()
                with contextlib.ExitStack() as stack:
                    stack.enter_context(patch.object(sys, "argv", args))
                    stack.enter_context(contextlib.redirect_stdout(output))
                    stack.enter_context(contextlib.redirect_stderr(output))
                    for name in list(vars(verifier)):
                        if name.startswith("check_"):
                            stack.enter_context(patch.object(verifier, name))
                    if failed:
                        verifier.check_required_files.side_effect = lambda _, errors: errors.append("fixture")
                    call = stack.enter_context(patch.object(n, "evaluate", side_effect=ValueError))
                    self.assertEqual(verifier.main(), int(failed))
                    self.assertEqual(call.called, enabled)
                    self.assertEqual("naming report unavailable" in output.getvalue(), enabled)

    def test_registry_pairing(self):
        source = "capabilities/skills/x/SKILL.md"
        item = dict(id="cap-x", name="x", path=source, status="active")
        files = {source: b"---\nname: x\ncapability_id: cap-x\n---\n",
                 n.REG: json.dumps({"capabilities": [item]}).encode()}
        first = inventory(files=files)
        self.assertEqual(first.coverage["identities"], 1)
        self.assertFalse(first.issues)
        files[n.REG] = json.dumps({"capabilities": [item, item]}).encode()
        self.assertGreater(n.compare(first, inventory(files=files))["counts"]["eligible"], 0)
        files[source] = b"---\nname: wrong\ncapability_id: cap-x\n---\n"
        self.assertTrue(inventory(files=files).issues)

    def test_specialization(self):
        roles = [role(x, x + "-reviewer") for x in ("architecture", "security", "implementation", "research")]
        self.assertFalse(inventory(*roles).findings)
        self.assertEqual(inventory(role("any", "reviewer")).findings[0][0], "N06")
        for slug in ("role-dec06-reviewer", "law-01-control", "DEC-06", "law01"):  # plain-language: allow-code
            self.assertIn("N03", {f[0] for f in inventory(role("x", slug)).findings})
        self.assertFalse(inventory(role("x", "codec06-reader")).findings)
        self.assertEqual(inventory(role("x", "Bad_Name")).findings[0][0], "N01")

    def test_multiplicity_and_order(self):
        a, b, c = (role(key, "security-reviewer") for key in "abc")
        report = n.compare(inventory(a, b), inventory(c, b, a))
        self.assertEqual(report["counts"], {"eligible": 2, "total": 3})
        self.assertEqual(report, n.compare(inventory(b, a), inventory(b, a, c)))
        self.assertEqual(n.compare(inventory(), inventory(a, b))["counts"]["eligible"], 1)
        self.assertEqual(n.compare(inventory(a), inventory(a, a))["counts"]["eligible"], 2)
        self.assertEqual(n.compare(inventory(a, b), inventory(a))["findings"][0]["change"], "removed")
        moved = n.Identity("elsewhere", a.key, a.owner, a.kind, a.slug)
        self.assertEqual(n.compare(inventory(a, b), inventory(moved, b))["counts"]["eligible"], 0)

    def test_exposure(self):
        a = n.Identity("a", "a", "north-tool", "role", "reviewer", surface="exact:cli")
        b = n.Identity("b", "b", "north", "tool", "role-reviewer", surface="exact:cli")
        self.assertEqual([f[0] for f in inventory(a, b).findings if f[0] != "N06"], ["N05"])
        self.assertFalse(any(f[0] == "N02" for f in inventory(a, b).findings))
        for surface, count in (("exact:cli", 0), ("fold:cli", 1), ("unknown", 2)):
            native = n.Identity("native", "x", "", "command", "help", "native", surface, "Help")
            alias = role("alias", "assistant", surface=surface, token="help")
            rows = n.compare(inventory(), inventory(native, alias))["findings"]
            self.assertEqual(len(rows), count)
            self.assertTrue(all("preserve native" in r["next"] for r in rows))
            if surface == "unknown":
                self.assertEqual(rows[0]["evidence"], "unverified")

    def test_paths(self):
        files = dict.fromkeys(["src/a/History.tsx", "src/b/History.tsx", "scripts/check_name.py",
                               "tests/__init__.py", "reports/DEC-06.md", "labels/Historial de sesiones",  # plain-language: allow-code
                               "future/object.xyz"])
        self.assertFalse(inventory(files=files).findings)
        files.update(dict.fromkeys(["src/a/history.tsx", "docs/AUX.txt", "docs/end.",
                                    "docs/\u00e9", "docs/e\u0301"]))
        result = inventory(files=files)
        self.assertEqual(len(result.findings), 4)
        self.assertEqual(result.coverage["paths"], len(files))
        self.assertGreater(result.coverage["readers"]["path"]["unsupported"], 0)

    def test_schema_and_bad_inputs(self):
        schema = b'{"$id":"https://example.org/DEC-06","title":"DEC-06"}'
        paths = ["config/schema/a.schema.json", "config/schema/b.schema.json"]
        report = inventory(files=dict.fromkeys(paths, schema))
        self.assertEqual([f[0] for f in report.findings], ["N02"])
        for data in (b'{"$id":"a","$id":"b"}', b"{}", b"broken"):
            self.assertTrue(inventory(files={paths[0]: data}).issues)
        self.assertTrue(inventory(files={n.REG: b"capabilities: []\ncapabilities: []"}).issues)
        self.assertTrue(inventory(files={"capabilities/skills/x/SKILL.md": b"bad"}).issues)

    def test_schema_move_and_added_participant(self):
        def schemas(names):
            return inventory(files={"config/schema/" + c + ".schema.json":
                                    b'{"$id":"https://example.org/shared"}' for c in names})
        old = schemas("bc")
        moved = n.compare(old, schemas("bd"))
        self.assertEqual(moved["counts"], {"eligible": 0, "total": 1})
        self.assertEqual(moved["findings"][0]["change"], "unchanged")
        added = n.compare(old, schemas("abc"))
        self.assertEqual(added["counts"]["eligible"], 2)
        for row in added["findings"]:
            if row["severity"] == "candidate":
                self.assertEqual(row["source"], "config/schema/a.schema.json")

    def test_new_exposure_preserves_legacy_finding(self):
        old = inventory(role("x", "law01"))
        updated = inventory(role("x", "law01", surface="exact:cli", token="check-law"))
        result = n.compare(old, updated)
        self.assertEqual(result["counts"], {"eligible": 0, "total": 1})
        self.assertEqual(result["findings"][0]["change"], "unchanged")


class HistoryTests(unittest.TestCase):
    def git(self, *args):
        return subprocess.check_output(["git", "-C", str(self.root), *args],
                                       stderr=subprocess.PIPE).decode().strip()

    def write(self, path, data):
        file = self.root / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data)

    def skill(self, name):
        path = "capabilities/skills/sample/SKILL.md"
        self.write(path, f"---\nname: {name}\ncapability_id: cap-sample\n---\nDEC-06".encode())
        self.write(n.REG, json.dumps({"capabilities": [
            dict(id="cap-sample", name=name, status="active", path=path)]}).encode())

    def commit(self):
        self.git("add", "--all")
        self.git("commit", "-qm", "fixture")
        return self.git("rev-parse", "HEAD")

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.assertNotIn(ROOT, self.root.parents)
        self.git("init", "-q")
        for key, value in (("user.name", "Fixture"), ("user.email", "fixture@example.invalid"),
                           ("commit.gpgsign", "false"), ("core.hooksPath", str(self.root / "no-hooks"))):
            self.git("config", key, value)
        for path in (n.SCHEMA, n.VOC):
            self.write(path, (ROOT / path).read_bytes())
        self.write(n.DOC, b"living_system_docs: []")
        self.skill("legacy-dec06")  # plain-language: allow-code
        self.base = self.commit()

    def run_report(self, code, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            result = n.main(["--root", str(self.root), "--format", "json", *args])
        self.assertEqual(result, code, out.getvalue())
        return json.loads(out.getvalue())

    def test_index_worktree(self):
        self.write("scripts/new.py", b"never execute")
        path = self.root / "capabilities/skills/sample/SKILL.md"
        path.write_bytes(path.read_bytes() + b" description")
        first = self.run_report(0, "--mode", "preview")
        self.assertEqual(first["findings"][0]["change"], "unchanged")
        self.assertEqual(first["coverage"]["target"]["paths"], first["coverage"]["base"]["paths"] + 1)
        self.skill("dec06-reviewer")  # plain-language: allow-code
        self.git("add", "capabilities")
        self.skill("security-reviewer")
        staged = self.run_report(1, "--target", "index", "--mode", "preview")
        self.assertIn("renamed", {r["change"] for r in staged["findings"]})
        self.assertEqual(self.run_report(0, "--target", "index")["counts"]["eligible"], 1)
        self.assertEqual(self.run_report(0, "--mode", "preview")["findings"][0]["change"], "resolved")
        self.assertEqual(self.run_report(0), self.run_report(0))

    def test_history(self):
        self.skill("law01-check")
        head = self.commit()
        self.run_report(1, "--base", self.base, "--target", head, "--mode", "preview")
        self.git("checkout", "-q", "--detach", self.base)
        self.write("notes.txt", b"base branch change")
        other = self.commit()
        merge = self.git("merge-base", "--all", other, head)
        self.assertEqual(merge, self.base)
        self.run_report(1, "--base", merge, "--target", head, "--mode", "preview")
        self.run_report(2, "--base", other, "--target", head)
        for bad in ("0" * 40, "f" * 40, "HEAD~1", "--help"):
            self.run_report(2, "--base=" + bad)

    def test_incomplete(self):
        self.write(n.REG, b"capabilities: []")
        self.run_report(2)
        self.write(n.REG, b"x" * (n.LIMIT + 1))
        self.run_report(2)
        self.skill("legacy-dec06")  # plain-language: allow-code
        oid = self.git("hash-object", "-w", n.REG)
        self.git("update-index", "--add", "--cacheinfo", "120000," + oid + ",alias")
        staged = self.run_report(0, "--target", "index")
        self.assertEqual(staged["coverage"]["target"]["readers"]["path"]["excluded"], 1)


if __name__ == "__main__":
    unittest.main()
