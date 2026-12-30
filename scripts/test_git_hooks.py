#!/usr/bin/env python3
"""Unit tests for scripts/install_git_hooks.py."""

from __future__ import annotations

import io
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import install_git_hooks  # noqa: E402

REPO_ROOT = Path(__file__).resolve().parent.parent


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
        _git(self.repo, "commit", "-m", "init\n\nAgent: test\nItem: OI-test")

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
        self.assertTrue(any("PrivateVault" in e for e in errs))

        manifest.write_text("mode: public-engine\n", encoding="utf-8")
        ok2, errs2 = install_git_hooks.check_pre_push(self.repo)
        self.assertTrue(ok2, errs2)

    def _seed_deployment_gate_fixture(self) -> None:
        (self.repo / "scripts").mkdir(parents=True, exist_ok=True)
        (self.repo / "config").mkdir(parents=True, exist_ok=True)
        shutil.copy2(REPO_ROOT / "scripts" / "deployment_gate.py", self.repo / "scripts" / "deployment_gate.py")
        shutil.copy2(REPO_ROOT / "scripts" / "delegation_telemetry.py", self.repo / "scripts" / "delegation_telemetry.py")
        (self.repo / "scripts" / "verify_move_contracts.py").write_text(
            "import sys; sys.exit(0)\n", encoding="utf-8"
        )
        dep_map = {
            "schema_version": "1.0",
            "edges": [
                {
                    "id": "demo-edge",
                    "producer_paths": ["config/producer.yaml"],
                    "keywords": ["demo_key"],
                    "consumers": [{"path": "scripts/consumer.py", "reason": "Reads demo_key"}],
                }
            ],
        }
        (self.repo / "config" / "dependency-map.yaml").write_text(yaml.safe_dump(dep_map), encoding="utf-8")
        (self.repo / "config" / "producer.yaml").write_text("demo_key: 1\n", encoding="utf-8")
        (self.repo / "scripts" / "consumer.py").write_text("# demo_key\n", encoding="utf-8")
        _git(self.repo, "add", ".")
        _git(self.repo, "commit", "-m", "seed deployment gate fixture\n\nAgent: test\nItem: OI-test")

    def test_pre_commit_warns_only_for_deployment_gate_impact(self) -> None:
        self._seed_deployment_gate_fixture()
        (self.repo / "config" / "producer.yaml").write_text("demo_key: 2\n", encoding="utf-8")
        _git(self.repo, "add", "config/producer.yaml")
        stderr_buf = io.StringIO()
        with redirect_stderr(stderr_buf):
            ok, errs = install_git_hooks.check_pre_commit(self.repo)
        self.assertTrue(ok, errs)
        self.assertIn("WARN:", stderr_buf.getvalue())
        self.assertIn("scripts/consumer.py", stderr_buf.getvalue())

    def test_pre_push_blocks_unreviewed_deployment_gate_consumer_and_allows_ack(self) -> None:
        self._seed_deployment_gate_fixture()
        (self.repo / "config" / "producer.yaml").write_text("demo_key: 2\n", encoding="utf-8")
        _git(self.repo, "add", "config/producer.yaml")
        _git(self.repo, "commit", "-m", "change producer without consumer\n\nAgent: test\nItem: OI-test")
        ok, errs = install_git_hooks.check_pre_push(self.repo)
        self.assertFalse(ok)
        self.assertTrue(any("DeploymentGate" in e and "scripts/consumer.py" in e for e in errs), errs)

        _git(self.repo, "commit", "--amend", "-m", "change producer\n\nAck-Consumer: scripts/consumer.py\nAgent: test\nItem: OI-test")
        ok2, errs2 = install_git_hooks.check_pre_push(self.repo)
        self.assertTrue(ok2, errs2)

    def test_pre_commit_blocks_utf8_bom(self) -> None:
        bom_file = self.repo / "seal.json"
        bom_file.write_bytes(b"\xef\xbb\xbf{\"ok\": true}\n")
        _git(self.repo, "add", "seal.json")
        ok, errs = install_git_hooks.check_pre_commit(self.repo)
        self.assertFalse(ok)
        self.assertTrue(any("[UTF8-BOM]" in e for e in errs), errs)

        bom_file.write_bytes(b"{\"ok\": true}\n")
        _git(self.repo, "add", "seal.json")
        ok2, errs2 = install_git_hooks.check_pre_commit(self.repo)
        self.assertTrue(ok2, errs2)

    def test_pre_push_blocks_missing_scriba_trailers(self) -> None:
        note = self.repo / "note.txt"
        note.write_text("hi\n", encoding="utf-8")
        _git(self.repo, "add", "note.txt")
        _git(self.repo, "commit", "-m", "commit without trailers")
        ok, errs = install_git_hooks.check_pre_push(self.repo)
        self.assertFalse(ok)
        self.assertTrue(any("[SCRIBA]" in e and "Agent:" in e and "Item:" in e for e in errs), errs)

        _git(self.repo, "commit", "--amend", "-m", "commit with trailers\n\nAgent: test\nItem: OI-test")
        ok2, errs2 = install_git_hooks.check_pre_push(self.repo)
        self.assertTrue(ok2, errs2)

    def test_pre_commit_blocks_ledger_mismatch(self) -> None:
        items_dir = self.repo / "continuity" / "items"
        scripts_dir = self.repo / "scripts"
        items_dir.mkdir(parents=True, exist_ok=True)
        scripts_dir.mkdir(parents=True, exist_ok=True)
        (self.repo / "continuity" / "events.jsonl").write_text("", encoding="utf-8")
        item_file = items_dir / "OI-demo.yaml"
        item_file.write_text("item_id: OI-demo\n", encoding="utf-8")
        compiler = scripts_dir / "compile_mission_control.py"
        compiler.write_text(
            "import sys\nprint('Ledger mismatch: OI-demo missing event', file=sys.stderr)\nsys.exit(1)\n",
            encoding="utf-8",
        )
        _git(self.repo, "add", "continuity/items/OI-demo.yaml")
        ok, errs = install_git_hooks.check_pre_commit(self.repo)
        self.assertFalse(ok)
        self.assertTrue(any("[LedgerParity]" in e and "Ledger mismatch" in e for e in errs), errs)

        compiler.write_text("import sys\nsys.exit(0)\n", encoding="utf-8")
        ok2, errs2 = install_git_hooks.check_pre_commit(self.repo)
        self.assertTrue(ok2, errs2)

    def test_pre_commit_blocks_behavioral_smoke_failure_and_passes_when_fixed(self) -> None:
        self._seed_deployment_gate_fixture()
        smoke = self.repo / "scripts" / "test_holon_lifecycle_smoke.py"
        smoke.write_text("import sys; print('boom'); sys.exit(1)\n", encoding="utf-8")
        (self.repo / "scripts" / "consumer.py").write_text("# changed behavior\n", encoding="utf-8")
        _git(self.repo, "add", "scripts/consumer.py")

        ok, errs = install_git_hooks.check_pre_commit(self.repo)
        self.assertFalse(ok)
        self.assertTrue(any("[DeploymentGate]" in e and "[SmokeTest]" in e for e in errs), errs)

        smoke.write_text("import sys; sys.exit(0)\n", encoding="utf-8")
        ok2, errs2 = install_git_hooks.check_pre_commit(self.repo)
        self.assertTrue(ok2, errs2)


if __name__ == "__main__":
    unittest.main()
