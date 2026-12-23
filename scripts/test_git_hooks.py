#!/usr/bin/env python3
"""Unit tests for scripts/install_git_hooks.py."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import install_git_hooks  # noqa: E402


def _git(repo: Path, *args: str) -> None:
    res = subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {res.stderr}")


class TestGitHooks(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.repo = Path(self._tmp.name)
        _git(self.repo, "init")
        _git(self.repo, "config", "user.email", "test@move.local")
        _git(self.repo, "config", "user.name", "MOVE Test")
        (self.repo / "README.md").write_text("# Test Repo\n", encoding="utf-8")
        _git(self.repo, "add", "README.md")
        _git(self.repo, "commit", "-m", "init")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_install_reinstall_and_uninstall_preserves_custom_hooks(self) -> None:
        hooks_dir = self.repo / ".git" / "hooks"
        dry_actions = install_git_hooks.install_hooks(self.repo, hooks_dir=hooks_dir, dry_run=True)
        self.assertEqual(len(dry_actions), 2)
        self.assertFalse((hooks_dir / "pre-commit").exists())

        install_git_hooks.install_hooks(self.repo, hooks_dir=hooks_dir)
        install_git_hooks.install_hooks(self.repo, hooks_dir=hooks_dir)
        self.assertIn(install_git_hooks.HOOK_MARKER, (hooks_dir / "pre-commit").read_text(encoding="utf-8"))
        self.assertIn(install_git_hooks.HOOK_MARKER, (hooks_dir / "pre-push").read_text(encoding="utf-8"))

        # Custom non-MOVE hook must not be removed by uninstall
        (hooks_dir / "pre-push").write_text("#!/bin/sh\necho custom\n", encoding="utf-8")
        install_git_hooks.uninstall_hooks(self.repo, hooks_dir=hooks_dir)
        self.assertFalse((hooks_dir / "pre-commit").exists())
        self.assertTrue((hooks_dir / "pre-push").exists())

    def test_pre_commit_blocks_secret_token(self) -> None:
        token = "gho_" + ("A" * 24)
        secret_file = self.repo / "notes.txt"
        secret_file.write_text(f"token={token}\n", encoding="utf-8")
        _git(self.repo, "add", "notes.txt")
        ok, errs = install_git_hooks.check_pre_commit(self.repo)
        self.assertFalse(ok)
        self.assertTrue(any("SecretScan" in e for e in errs))

    def test_pre_commit_profile_guard(self) -> None:
        profile_dir = self.repo / "profile"
        profile_dir.mkdir(parents=True, exist_ok=True)
        (profile_dir / "notes.md").write_text("memory\n", encoding="utf-8")
        _git(self.repo, "add", "profile/notes.md")

        old_val = os.environ.pop("MOVE_PROFILE_WRITE_APPROVED", None)
        try:
            ok, errs = install_git_hooks.check_pre_commit(self.repo)
            self.assertFalse(ok)
            self.assertTrue(any("profile_write" in e for e in errs))

            os.environ["MOVE_PROFILE_WRITE_APPROVED"] = "1"
            ok2, errs2 = install_git_hooks.check_pre_commit(self.repo)
            self.assertTrue(ok2, errs2)
        finally:
            if old_val is not None:
                os.environ["MOVE_PROFILE_WRITE_APPROVED"] = old_val
            else:
                os.environ.pop("MOVE_PROFILE_WRITE_APPROVED", None)

    def test_pre_commit_skill_line_budget(self) -> None:
        skill_dir = self.repo / "capabilities" / "skills" / "demo-skill"
        skill_dir.mkdir(parents=True, exist_ok=True)
        skill_file = skill_dir / "SKILL.md"
        skill_file.write_text("\n".join(f"line {i}" for i in range(160)) + "\n", encoding="utf-8")
        _git(self.repo, "add", "capabilities/skills/demo-skill/SKILL.md")
        ok, errs = install_git_hooks.check_pre_commit(self.repo)
        self.assertFalse(ok)
        self.assertTrue(any("SkillBudget" in e for e in errs))

        skill_file.write_text("\n".join(f"line {i}" for i in range(140)) + "\n", encoding="utf-8")
        _git(self.repo, "add", "capabilities/skills/demo-skill/SKILL.md")
        ok2, errs2 = install_git_hooks.check_pre_commit(self.repo)
        self.assertTrue(ok2, errs2)

    def test_pre_push_blocks_private_vault_and_allows_public_engine(self) -> None:
        manifest = self.repo / "manifest.yaml"
        manifest.write_text("mode: private-vault\n", encoding="utf-8")
        ok, errs = install_git_hooks.check_pre_push(self.repo)
        self.assertFalse(ok)
        self.assertTrue(any("LAW-05" in e for e in errs))

        manifest.write_text("mode: public-engine\n", encoding="utf-8")
        ok2, errs2 = install_git_hooks.check_pre_push(self.repo)
        self.assertTrue(ok2, errs2)


if __name__ == "__main__":
    unittest.main()
