#!/usr/bin/env python3
"""Unit tests for scripts/docs_staleness_checker.py — deterministic R0 staleness checker.

Uses isolated temp git repos; zero live Drive API calls; zero network.
"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

# Allow running as `python scripts/test_docs_staleness_checker.py` from repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import docs_staleness_checker  # noqa: E402
import yaml


def _run(cmd: list[str], cwd: Path) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, check=False)


class GitRepo:
    """Context-managed temp git repo with one initial commit."""

    def __init__(self) -> None:
        self.tmp = tempfile.mkdtemp(prefix="docs_staleness_test_")
        self.root = Path(self.tmp)

    def __enter__(self) -> "GitRepo":
        _run(["git", "init"], self.root)
        _run(["git", "config", "user.email", "test@test"], self.root)
        _run(["git", "config", "user.name", "Test"], self.root)
        return self

    def __exit__(self, *exc) -> None:
        import shutil

        shutil.rmtree(self.tmp, ignore_errors=True)

    def write(self, rel: str, content: str) -> None:
        p = self.root / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")

    def commit(self, message: str = "commit") -> str:
        _run(["git", "add", "-A"], self.root)
        _run(["git", "commit", "-m", message], self.root)
        return _run(["git", "rev-parse", "HEAD"], self.root).stdout.strip()


def make_catalog(root: Path, docs: list[dict], packs: list[dict] | None = None) -> Path:
    catalog = {
        "catalog_version": "1.0",
        "generated_at": "2026-12-23",
        "accountable_role": "davinci",
        "living_system_docs": docs,
        "role_packs": packs or [],
        "projection": {
            "default_public_facing_platform": "notion",
            "schema": "projection-delta.schema.json",
            "gate": "human_publish_gate",
            "direction": "unidirectional_git_to_platform",
        },
    }
    cat_path = root / "docs" / "catalog.yaml"
    cat_path.parent.mkdir(parents=True, exist_ok=True)
    cat_path.write_text(yaml.dump(catalog, sort_keys=False), encoding="utf-8")
    return cat_path


class DocsStalenessTests(unittest.TestCase):
    def run_checker(self, catalog: Path, root: Path) -> dict:
        import io

        old_argv = sys.argv
        old_stdout = sys.stdout
        sys.argv = ["docs_staleness_checker.py", "--catalog", str(catalog), "--root", str(root)]
        sys.stdout = captured = io.StringIO()
        try:
            docs_staleness_checker.main()
        except SystemExit:
            pass
        finally:
            sys.stdout = old_stdout
            sys.argv = old_argv
        return json.loads(captured.getvalue())

    def test_all_unverified_when_sha_null(self) -> None:
        with GitRepo() as root:
            root.write("docs/a.md", "hello v1")
            root.commit("init")
            cat = make_catalog(root.root, [
                {
                    "id": "doc-a", "name": "Doc A", "owner": "davinci",
                    "privacy_tier": "tier-0-public",
                    "watched_paths": ["docs/a.md"],
                    "last_verified_sha": None, "status": "active", "notes": "n",
                }
            ])
            root.commit("add catalog")
            data = self.run_checker(cat, root.root)
            self.assertEqual(data["entries_checked"], 1)
            self.assertEqual(len(data["stale_docs"]), 0)
            self.assertEqual(len(data["unverified"]), 1)
            self.assertEqual(data["summary_counts"]["unverified"], 1)

    def test_fresh_when_sha_matches(self) -> None:
        with GitRepo() as root:
            root.write("docs/a.md", "hello v1")
            root.commit("init")
            current_sha = docs_staleness_checker.entry_sha(root.root, ["docs/a.md"])
            cat = make_catalog(root.root, [
                {
                    "id": "doc-a", "name": "Doc A", "owner": "davinci",
                    "privacy_tier": "tier-0-public",
                    "watched_paths": ["docs/a.md"],
                    "last_verified_sha": current_sha, "status": "active", "notes": "n",
                }
            ])
            root.commit("add catalog")
            data = self.run_checker(cat, root.root)
            self.assertEqual(data["entries_checked"], 1)
            self.assertEqual(len(data["stale_docs"]), 0)
            self.assertEqual(len(data["unverified"]), 0)
            self.assertEqual(data["summary_counts"]["fresh"], 1)

    def test_stale_when_working_tree_changes(self) -> None:
        with GitRepo() as root:
            root.write("docs/a.md", "v1")
            root.commit("init")
            old_sha = docs_staleness_checker.entry_sha(root.root, ["docs/a.md"])
            cat = make_catalog(root.root, [
                {
                    "id": "doc-a", "name": "Doc A", "owner": "davinci",
                    "privacy_tier": "tier-0-public",
                    "watched_paths": ["docs/a.md"],
                    "last_verified_sha": old_sha, "status": "active", "notes": "n",
                }
            ])
            root.commit("add catalog")
            # Modify working tree without committing
            root.write("docs/a.md", "v2 modified")
            data = self.run_checker(cat, root.root)
            self.assertEqual(len(data["stale_docs"]), 1)
            self.assertEqual(data["stale_docs"][0]["reason"], "sha_mismatch")
            self.assertNotEqual(data["stale_docs"][0]["current_sha"], old_sha)

    def test_watched_path_missing_marks_stale(self) -> None:
        with GitRepo() as root:
            root.commit("init")
            cat = make_catalog(root.root, [
                {
                    "id": "doc-missing", "name": "Missing Doc", "owner": "davinci",
                    "privacy_tier": "tier-0-public",
                    "watched_paths": ["docs/does-not-exist.md"],
                    "last_verified_sha": "abc123", "status": "active", "notes": "n",
                }
            ])
            root.commit("add catalog")
            data = self.run_checker(cat, root.root)
            self.assertEqual(len(data["stale_docs"]), 1)
            self.assertEqual(
                data["stale_docs"][0]["reason"], "watched_path_missing_or_unreadable"
            )
            self.assertEqual(len(data["unverified"]), 0)

    def test_placeholder_role_packs_with_empty_watched_are_skipped(self) -> None:
        with GitRepo() as root:
            root.commit("init")
            cat = make_catalog(root.root, [], packs=[
                {
                    "id": "rolepack-x", "name": "Role Pack X", "owner": "security-audit",
                    "privacy_tier": "tier-0-public",
                    "watched_paths": [], "last_verified_sha": None,
                    "status": "placeholder", "notes": "placeholder",
                }
            ])
            root.commit("add catalog")
            data = self.run_checker(cat, root.root)
            self.assertEqual(data["entries_checked"], 0)
            self.assertEqual(len(data["stale_docs"]), 0)
            self.assertEqual(len(data["unverified"]), 0)


if __name__ == "__main__":
    unittest.main()
