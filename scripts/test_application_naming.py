"""Disposable tests for application naming. No real descriptors or apps."""
import contextlib
import copy
import io
import json
from pathlib import Path
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import check_application_naming as n
import provision_workspace as provision


ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = n.parse(n.read(ROOT, "workspaces/_template/" + n.EXAMPLE))


def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, sort_keys=True), encoding="utf-8")


def hashes(root):
    return {p.relative_to(root).as_posix(): n.digest(p.read_bytes())
            for p in root.rglob("*") if p.is_file()}


class Disposable(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.temp = Path(tmp.name).resolve()
        self.assertNotIn(ROOT, self.temp.parents)
        self.root = self.temp / "workspace"
        self.descriptors = self.temp / "descriptors"

    def provision(self, kind="project", extra=(), expected=0):
        args = ["provision", "--type", kind, "--id", "fixture-app", "--display-name", "Fixture",
                "--dest", str(self.root), "--descriptor-dir", str(self.descriptors), *extra]
        output = io.StringIO()
        # The existing lifecycle smoke test exercises the external verification commands.
        with patch.object(sys, "argv", args), patch.object(provision.subprocess, "run", return_value=
                subprocess.CompletedProcess([], 0)), contextlib.redirect_stdout(output), \
                contextlib.redirect_stderr(output):
            code = provision.main()
        self.assertEqual(code, expected, output.getvalue())
        return output.getvalue()

    def cli(self, code, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            result = n.main(["--root", str(self.root), "--format", "json", *args])
        self.assertEqual(code, result, out.getvalue())
        return json.loads(out.getvalue())

    def app(self, folder, owner, **values):
        name = (Path(folder) / n.APP).as_posix()
        dump(self.root / name, {**EXAMPLE, "owner": owner, "extensions": {"types": {}, "functions": {}},
                                **values})
        return name


class ProvisionTests(Disposable):
    def test_workspace_types_and_local_only_checker(self):
        expected = n.prepare_bundle(ROOT)
        for kind in ("user", "organization", "project"):
            with self.subTest(kind=kind):
                self.root = self.temp / kind
                self.descriptors = self.temp / (kind + "-descriptors")
                extra = () if kind == "user" else ("--parent-workspace", "absent", "--inherit-capability", "cap-galileo")
                self.provision(kind, extra)
                self.assertEqual(hashes(self.root / "naming"),
                                 {p[7:]: n.digest(v) for p, v in expected.items()})
                for source in (self.root / "workspace.yaml", self.descriptors / "fixture-app.yaml"):
                    self.assertNotIn("naming", source.read_text(encoding="utf-8"))
                self.assertFalse((self.root / n.APP).exists())
                self.assertEqual(self.cli(0)["apps"], [])
        # Isolated interpreter, copied script only. Deny access to the Common
        # tree and every fixture outside the one selected root.
        self.app(".", "fixture")
        guard = """
import pathlib, sys, runpy
root = pathlib.Path.cwd()
common = pathlib.Path(sys.argv.pop())
def audit(event, args):
    if event == 'open' and isinstance(args[0], str):
        path = pathlib.Path(args[0]).absolute()
        if path.is_relative_to(common) or (path.is_relative_to(root.parent) and
                not path.is_relative_to(root)) or 'profile' in path.parts:
            raise PermissionError('blocked')
sys.addaudithook(audit)
runpy.run_path('naming/check_application_naming.py', run_name='__main__')
"""
        proc = subprocess.run([sys.executable, "-P", "-B", "-c", guard, "--root", ".",
                               "--app", n.APP, "--format", "json", str(ROOT)], cwd=self.root,
                              capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
        self.assertEqual(json.loads(proc.stdout)["apps"][0]["owner"], "fixture")

    def test_dry_run_and_overwrite_refusal(self):
        out = self.provision(extra=("--dry-run",))
        for path in n.prepare_bundle(ROOT):
            self.assertIn(str(self.root / path), out)
        self.assertFalse(self.root.exists())
        self.assertFalse(self.descriptors.exists())
        self.provision()
        before = hashes(self.temp)
        self.provision(expected=2)
        self.root = self.temp / "other"
        self.provision(expected=2)
        self.assertEqual(before, hashes(self.temp))

    def test_invalid_package_and_partial_copy(self):
        with patch.object(provision, "POLICY_ROOT", self.temp):
            self.provision(expected=2)
        self.assertFalse(self.root.exists())
        original = n.read

        def broken_checker(root, name):
            if name == "scripts/check_application_naming.py":
                return b"def broken(:"
            return original(root, name)

        with patch.object(n, "read", side_effect=broken_checker):
            self.provision(expected=2)
        self.assertFalse(self.root.exists())
        self.assertFalse(self.descriptors.exists())

        def corrupt(root, name):
            data = original(root, name)
            return b"bad" if root == self.root and name == n.CHECKER else data

        with patch.object(n, "read", side_effect=corrupt):
            self.assertIn(n.CHECKER, self.provision(expected=2))
        self.assertFalse(self.descriptors.exists())
        self.provision(expected=2)

    def test_legacy(self):
        self.root.mkdir()
        dump(self.root / "workspace.yaml", {"engine_version": "2.1.0"})
        before = hashes(self.root)
        self.assertTrue(provision.check_engine_compat(self.root / "workspace.yaml", "2.1.0")[0])
        self.assertEqual(self.cli(2)["reason"], "legacy_unconfigured")
        self.assertEqual(before, hashes(self.root))


class InheritanceTests(Disposable):
    def setUp(self):
        super().setUp()
        self.provision()

    def test_scoped_extensions(self):
        parent = self.app(".", "field-notes", extensions=EXAMPLE["extensions"])
        child = self.app("apps/viewer", "viewer", parent_owner="field-notes",
                         sources=[{"type": "observation", "path": "records"}],
                         coverage={"observation": "declared"})
        other = self.app("apps/other", "other", parent_owner="field-notes")
        (self.root / "apps/viewer/components").mkdir()
        args = ["--app", child, "--app", parent, "--app", other]
        report = self.cli(0, *args)
        self.assertEqual(report, self.cli(0, "--app", parent, "--app", other, "--app", child))
        self.assertEqual([x["owner"] for x in report["apps"]], ["field-notes", "other", "viewer"])
        self.assertFalse(any("unknown_type" in g for g in report["apps"][-1]["coverage_gaps"]))
        for key in ("validator", "vali-dator", "observation", "gov"):
            self.app("apps/viewer", "viewer", parent_owner="field-notes",
                     extensions={"types": {}, "functions": {key: "Conflicting term"}})
            self.assertEqual(self.cli(1, *args)["reason"], "term_shadowing")

    def test_no_sibling_leakage(self):
        a = self.app("a", "first", extensions=EXAMPLE["extensions"])
        b = self.app("b", "second", sources=[{"type": "observation", "path": "records"}],
                     coverage={"observation": "unsupported"})
        report = self.cli(0, "--app", a, "--app", b)
        self.assertIn("unknown_type:observation", report["apps"][1]["coverage_gaps"])
        self.assertEqual(report["global_uniqueness"], "unverified")
        self.app("b", "second", extensions=EXAMPLE["extensions"])
        self.cli(0, "--app", a, "--app", b)

    def test_invalid_graph(self):
        a = self.app("a", "first")
        b = self.app("b", "first")
        args = ["--app", a, "--app", b]
        self.assertEqual(self.cli(1, *args)["reason"], "duplicate_owner")
        self.app("b", "second", parent_owner="first")
        self.assertEqual(self.cli(2, "--app", b)["reason"], "missing_parent")
        self.assertEqual(self.cli(1, *args)["reason"], "wrong_parent")
        self.app("a", "first", parent_owner="second")
        self.assertEqual(self.cli(1, *args)["reason"], "parent_cycle")

    def test_native_parent_and_candidate_paths(self):
        parent = self.app("Parent", "first")
        child = self.app("Parent/child", "second")
        if Path("Parent") == Path("parent"):
            parent = parent.lower()
        args = ["--app", parent, "--app", child]
        self.assertEqual(self.cli(1, *args)["reason"], "wrong_parent")
        self.app("Parent/child", "second", parent_owner="first")
        candidate = "Parent/" + n.CANDIDATE
        dump(self.root / candidate, n.parse((self.root / parent).read_bytes()))
        report = self.cli(0, *args, "--candidate", candidate)
        self.assertEqual(report["comparison"]["descendants"], ["second"])

    def test_unsafe_paths_and_invalid_documents(self):
        for path in ("../application-naming.yaml", "profile/application-naming.yaml",
                     ".git/application-naming.yaml", "C:/application-naming.yaml", "x\\application-naming.yaml"):
            self.cli(2, "--app", path)
        for path in ("../secret", "profile/id", "https://external.invalid", "private/source"):
            self.app(".", "test", sources=[{"type": "panel", "path": path}])
            self.cli(2, "--app", n.APP)
        for data in ("owner: a\nowner: b", "foo: &x bar", "a: *x", "!!python/object:dummy {}",
                     "owner: !secret private", "a" * (n.LIMIT + 1)):
            (self.root / n.APP).write_text(data, encoding="utf-8")
            self.cli(2, "--app", n.APP)
        for mode, attributes in ((stat.S_IFLNK, 0), (stat.S_IFDIR, 1024)):
            with self.assertRaises(n.Problem):
                n.check_link(type("Info", (), {"st_mode": mode, "st_file_attributes": attributes})())
        linked = type("Info", (), {"st_mode": stat.S_IFREG, "st_nlink": 2})()
        with patch.object(Path, "lstat", return_value=linked), self.assertRaises(n.Problem):
            n.read(self.root, n.APP)

    def test_drift_and_missing_pin(self):
        self.app(".", "app", standard_version="2.0.0")
        self.assertEqual(self.cli(2, "--app", n.APP)["reason"], "missing_release")
        self.app(".", "app", vocabulary_version="2.0.0")
        self.assertEqual(self.cli(1, "--app", n.APP)["reason"], "incompatible_vocabulary")
        (self.root / "naming/releases/1.0.0" / n.STANDARD).write_bytes(b"unexpected")
        self.assertEqual(self.cli(1)["reason"], "digest_drift")

    def test_independent_upgrade_and_rollback(self):
        manifest = n.parse((self.root / n.BASELINE).read_bytes(), True)
        old = self.root / "naming/releases/1.0.0"
        new = self.root / "naming/releases/1.1.0"
        shutil.copytree(old, new)
        policy = new / n.STANDARD
        policy.write_bytes(policy.read_bytes().replace(b"Standard version 1.0.0", b"Standard version 1.1.0"))
        manifest["releases"]["1.1.0"] = {
            "vocabulary_version": "1.0.0",
            "files": {"naming/releases/1.1.0/" + k: v for k, v in hashes(new).items()}}
        dump(self.root / n.BASELINE, manifest)
        a, b = self.app("a", "first"), self.app("b", "second")
        args = ["--app", a, "--app", b]
        before = self.cli(0, *args)
        prior = (self.root / a).read_bytes()
        baseline = hashes(self.root / "naming")
        candidate = self.root / "a" / n.CANDIDATE
        proposed = dict(n.parse(prior), standard_version="1.1.0", extensions=EXAMPLE["extensions"])
        dump(candidate, proposed)
        compare = [*args, "--candidate", "a/" + n.CANDIDATE]
        self.assertEqual(self.cli(0, *compare)["comparison"]["added"], ["types:observation"])
        self.assertEqual(self.cli(0, *args), before)
        dump(self.root / a, proposed)
        self.assertEqual([x["standard"] for x in self.cli(0, *args)["apps"]], ["1.1.0", "1.0.0"])
        changed = copy.deepcopy(proposed)
        changed["extensions"]["types"]["observation"] = "A different job"
        dump(candidate, changed)
        self.assertEqual(self.cli(1, *compare)["comparison"]["redefined"], ["types:observation"])
        dump(candidate, n.parse(prior))
        self.assertEqual(self.cli(1, *compare)["comparison"]["removed"], ["types:observation"])
        (self.root / a).write_bytes(prior)
        self.assertEqual(self.cli(0, *args), before)
        self.assertEqual(hashes(self.root / "naming"), baseline)
        child = self.app("a/child", "child", parent_owner="first")
        dump(candidate, proposed)
        result = self.cli(1, *compare, "--app", child)
        self.assertEqual(result["comparison"]["conflict"], "parent_pin_conflict")
        self.assertEqual(result["comparison"]["descendants"], ["child"])


if __name__ == "__main__":
    unittest.main()
