#!/usr/bin/env python3
"""Unit & regression tests for scripts/deployment_gate.py."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import deployment_gate as dg  # noqa: E402


def _git(cwd: Path, *args: str) -> None:
    res = subprocess.run(
        ["git", "-C", str(cwd), *args],
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} failed: {res.stderr}")


def _init_temp_repo(root: Path) -> None:
    _git(root, "init")
    _git(root, "config", "user.email", "test@example.com")
    _git(root, "config", "user.name", "Test User")
    (root / "config").mkdir(parents=True, exist_ok=True)
    (root / "scripts").mkdir(parents=True, exist_ok=True)
    (root / "apps" / "sync-tower").mkdir(parents=True, exist_ok=True)

    dep_map = {
        "schema_version": "1.0",
        "live_probe": {
            "url": "http://127.0.0.1:8787/api/health",
            "timeout_seconds": 1,
            "trigger_paths": ["apps/sync-tower/**"],
        },
        "advisory_scan_paths": ["scripts"],
        "edges": [
            {
                "id": "schema-edge",
                "producer_paths": ["config/producer.yaml"],
                "keywords": ["special_field"],
                "consumers": [
                    {"path": "scripts/consumer.py", "reason": "Reads special_field"},
                ],
            }
        ],
    }
    (root / "config" / "dependency-map.yaml").write_text(yaml.safe_dump(dep_map), encoding="utf-8")
    (root / "config" / "producer.yaml").write_text("special_field: 1\n", encoding="utf-8")
    (root / "scripts" / "consumer.py").write_text("# reads special_field\n", encoding="utf-8")
    (root / "scripts" / "unmapped.py").write_text("# also mentions special_field\n", encoding="utf-8")
    # Minimal passing contract checker stub
    (root / "scripts" / "verify_move_contracts.py").write_text(
        "import sys; sys.exit(0)\n", encoding="utf-8"
    )
    _git(root, "add", ".")
    _git(root, "commit", "-m", "initial")


class TestDeploymentGate(unittest.TestCase):
    def test_invalid_manifest_returns_2(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            code, report = dg.run_gate(root, root / "missing.yaml", mode="gate3")
            self.assertEqual(code, 2)
            self.assertFalse(report["passed"])

    def test_skip_contracts_forbidden_in_gate3(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            code, report = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="gate3", skip_contracts=True
            )
            self.assertEqual(code, 2)
            self.assertFalse(report["passed"])

    def test_pre_commit_warns_only_on_missing_consumer(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            (root / "config" / "producer.yaml").write_text("special_field: 2\n", encoding="utf-8")
            _git(root, "add", "config/producer.yaml")
            code, report = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="pre-commit", skip_contracts=True
            )
            self.assertEqual(code, 0)
            self.assertTrue(report["passed"])
            self.assertTrue(any("scripts/consumer.py" in w for w in report["warnings"]))
            self.assertTrue(any("scripts/unmapped.py" in w for w in report["warnings"]))

    def test_pre_push_blocks_missing_consumer_and_ack_clears_it(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            (root / "config" / "producer.yaml").write_text("special_field: 2\n", encoding="utf-8")
            _git(root, "add", "config/producer.yaml")
            _git(root, "commit", "-m", "update producer without consumer")

            code, report = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="pre-push", base_ref="HEAD~1", head_ref="HEAD"
            )
            self.assertEqual(code, 1)
            self.assertTrue(any("scripts/consumer.py" in f for f in report["blocking_failures"]))

            # Explicit --ack clears the blocking hit
            code_ack, report_ack = dg.run_gate(
                root,
                root / "config/dependency-map.yaml",
                mode="pre-push",
                base_ref="HEAD~1",
                head_ref="HEAD",
                acks=["scripts/consumer.py"],
            )
            self.assertEqual(code_ack, 0)
            self.assertTrue(report_ack["passed"])
            self.assertEqual(len(report_ack["checks"]["impact_sweep"]["acked_consumers"]), 1)

    def test_commit_trailer_ack_clears_missing_consumer(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            (root / "config" / "producer.yaml").write_text("special_field: 3\n", encoding="utf-8")
            _git(root, "add", "config/producer.yaml")
            _git(root, "commit", "-m", "update producer\n\nAck-Consumer: scripts/consumer.py")

            code, report = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="pre-push", base_ref="HEAD~1", head_ref="HEAD"
            )
            self.assertEqual(code, 0)
            self.assertTrue(report["passed"])

    def test_multi_commit_ack_trailer_honored_without_explicit_refs(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            td_path = Path(td)
            origin = td_path / "origin.git"
            root = td_path / "work"
            origin.mkdir()
            root.mkdir()
            _git(origin, "init", "--bare")
            _init_temp_repo(root)
            _git(root, "remote", "add", "origin", str(origin))
            branch_res = subprocess.run(
                ["git", "-C", str(root), "rev-parse", "--abbrev-ref", "HEAD"],
                capture_output=True,
                text=True,
                check=True,
            )
            branch = branch_res.stdout.strip()
            _git(root, "push", "-u", "origin", branch)

            # Commit 1 touches producer WITH Ack-Consumer trailer
            (root / "config" / "producer.yaml").write_text("special_field: 4\n", encoding="utf-8")
            _git(root, "add", "config/producer.yaml")
            _git(root, "commit", "-m", "update producer\n\nAck-Consumer: scripts/consumer.py")

            # Commit 2 is an unrelated follow-up commit WITHOUT the trailer (becomes HEAD)
            (root / "NOTES.md").write_text("follow-up\n", encoding="utf-8")
            _git(root, "add", "NOTES.md")
            _git(root, "commit", "-m", "add notes")

            code, report = dg.run_gate(root, root / "config/dependency-map.yaml", mode="pre-push")
            self.assertEqual(code, 0, report["blocking_failures"])
            self.assertTrue(report["passed"])
            self.assertEqual(report["diff_range"], f"origin/{branch}..HEAD")
            self.assertEqual(len(report["checks"]["impact_sweep"]["acked_consumers"]), 1)

    def test_conditional_live_probe_triggers_on_app_path(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            (root / "apps" / "sync-tower" / "app.py").write_text("x = 1\n", encoding="utf-8")
            _git(root, "add", "apps/sync-tower/app.py")
            _git(root, "commit", "-m", "touch sync tower")

            code_fail, rep_fail = dg.run_gate(
                root,
                root / "config/dependency-map.yaml",
                mode="gate3",
                base_ref="HEAD~1",
                head_ref="HEAD",
                http_probe_fn=lambda url, t: (False, "Connection refused"),
            )
            self.assertEqual(code_fail, 1)
            self.assertEqual(rep_fail["checks"]["live_probe"]["status"], "fail")

            code_ok, rep_ok = dg.run_gate(
                root,
                root / "config/dependency-map.yaml",
                mode="gate3",
                base_ref="HEAD~1",
                head_ref="HEAD",
                http_probe_fn=lambda url, t: (True, "HTTP 200 OK"),
            )
            self.assertEqual(code_ok, 0)
            self.assertEqual(rep_ok["checks"]["live_probe"]["status"], "pass")

    def test_stale_views_fail_without_fix_and_pass_with_fix(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            flag_file = root / "compiled.flag"
            compiler = root / "scripts" / "compile_mission_control.py"
            compiler.write_text(
                "import sys\n"
                "from pathlib import Path\n"
                f"flag = Path(r'{flag_file}')\n"
                "if '--verify' in sys.argv:\n"
                "    sys.exit(0 if flag.exists() else 1)\n"
                "flag.write_text('ok', encoding='utf-8')\n"
                "sys.exit(0)\n",
                encoding="utf-8",
            )
            _git(root, "add", "scripts/compile_mission_control.py")
            _git(root, "commit", "-m", "add stub compiler\n\nASE-Review: test\nReviewer: test-reviewer")

            code_stale, rep_stale = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="gate3", base_ref="HEAD~1", head_ref="HEAD"
            )
            self.assertEqual(code_stale, 1)
            self.assertEqual(rep_stale["checks"]["views_freshness"]["status"], "fail")

            code_fixed, rep_fixed = dg.run_gate(
                root,
                root / "config/dependency-map.yaml",
                mode="gate3",
                base_ref="HEAD~1",
                head_ref="HEAD",
                fix_views=True,
            )
            self.assertEqual(code_fixed, 0)
            self.assertEqual(rep_fixed["checks"]["views_freshness"]["status"], "fixed")

    def test_replay_41148c3_catches_missed_consumers_from_8be2c13(self) -> None:
        """Regression spike: verify gate flags the exact 4 consumers fixed in 8be2c13."""
        dep_map = REPO_ROOT / "config" / "dependency-map.yaml"
        code, report = dg.run_gate(
            REPO_ROOT,
            dep_map,
            mode="gate3",
            base_ref="41148c3~1",
            head_ref="41148c3",
            http_probe_fn=lambda url, t: (True, "mocked"),
        )
        self.assertEqual(code, 1)
        missing = {m["consumer"] for m in report["checks"]["impact_sweep"]["missing_consumers"]}
        for expected in (
            "scripts/session_banner.py",
            "scripts/mission_control_handoff.py",
            "config/schema/quarantine-seal.schema.json",
            "capabilities/skills/harvest/SKILL.md",
        ):
            self.assertIn(expected, missing)

    def test_delegation_telemetry_skipped_when_file_missing(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            for name in ("a.txt", "b.txt", "c.txt"):
                (root / name).write_text("ok\n", encoding="utf-8")
            _git(root, "add", "a.txt", "b.txt", "c.txt")
            _git(root, "commit", "-m", "add three files")

            code, report = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="pre-push", base_ref="HEAD~1", head_ref="HEAD"
            )
            self.assertEqual(code, 0)
            self.assertTrue(report["passed"])
            dt = report["checks"]["delegation_telemetry"]
            self.assertEqual(dt["status"], "skipped_no_file")
            self.assertTrue(dt["telemetry_path"].endswith("routing_telemetry.jsonl"))

    def test_delegation_telemetry_blocks_on_advisory_paid_unjustified(self) -> None:
        import json

        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            for name in ("a.txt", "b.txt", "c.txt"):
                (root / name).write_text("ok\n", encoding="utf-8")
            _git(root, "add", "a.txt", "b.txt", "c.txt")
            _git(root, "commit", "-m", "add three files")

            rt = root / "staging" / "active" / "dispatch"
            rt.mkdir(parents=True, exist_ok=True)
            event = {
                "id": "del_test1",
                "ts": "2026-12-27T06:00:00Z",
                "scope": "drafting",
                "privacy_tier": "tier-0-public",
                "resource_id": "res-paid",
                "ms": 120,
                "valid": True,
                "cost_tier": "paid",
            }
            (rt / "routing_telemetry.jsonl").write_text(json.dumps(event) + "\n", encoding="utf-8")

            code, report = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="gate3", base_ref="HEAD~1", head_ref="HEAD"
            )
            self.assertEqual(code, 1)
            self.assertFalse(report["passed"])
            self.assertEqual(report["checks"]["delegation_telemetry"]["status"], "advisory_paid_unjustified")
            self.assertTrue(
                any(f.startswith("[DelegationTelemetry]") for f in report["blocking_failures"])
            )

    def test_delegation_telemetry_warns_only_on_advisory_missing(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            for name in ("a.txt", "b.txt", "c.txt"):
                (root / name).write_text("ok\n", encoding="utf-8")
            _git(root, "add", "a.txt", "b.txt", "c.txt")
            _git(root, "commit", "-m", "add three files")

            rt = root / "staging" / "active" / "dispatch"
            rt.mkdir(parents=True, exist_ok=True)
            # Empty telemetry file -> file exists, 0 matching events -> advisory_missing (non-blocking)
            (rt / "routing_telemetry.jsonl").write_text("", encoding="utf-8")

            code, report = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="pre-push", base_ref="HEAD~1", head_ref="HEAD"
            )
            self.assertEqual(code, 0)
            self.assertTrue(report["passed"])
            self.assertEqual(report["checks"]["delegation_telemetry"]["status"], "advisory_missing")
            self.assertTrue(any(w.startswith("[DelegationTelemetry]") for w in report["warnings"]))
            self.assertFalse(
                any(f.startswith("[DelegationTelemetry]") for f in report["blocking_failures"])
            )

    def test_comma_separated_ack_trailer_clears_multiple_consumers(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            (root / "scripts" / "consumer_b.py").write_text("special_field = 1\n", encoding="utf-8")
            dep_path = root / "config" / "dependency-map.yaml"
            dep_data = yaml.safe_load(dep_path.read_text(encoding="utf-8"))
            dep_data["edges"][0]["consumers"].append(
                {"path": "scripts/consumer_b.py", "reason": "Second consumer"}
            )
            dep_path.write_text(yaml.safe_dump(dep_data), encoding="utf-8")
            _git(root, "add", "scripts/consumer_b.py", "config/dependency-map.yaml")
            _git(root, "commit", "-m", "add second consumer")

            (root / "config" / "producer.yaml").write_text("special_field: 5\n", encoding="utf-8")
            _git(root, "add", "config/producer.yaml")
            _git(root, "commit", "-m", "update producer\n\nAck-Consumer: scripts/consumer.py, scripts/consumer_b.py")

            code, report = dg.run_gate(
                root, dep_path, mode="pre-push", base_ref="HEAD~1", head_ref="HEAD"
            )
            self.assertEqual(code, 0, report["blocking_failures"])
            self.assertEqual(len(report["checks"]["impact_sweep"]["acked_consumers"]), 2)

    def test_pre_commit_includes_deleted_files(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            _git(root, "rm", "config/producer.yaml")
            files, label, err = dg.get_changed_files(root, "pre-commit")
            self.assertIsNone(err)
            self.assertEqual(label, "staged")
            self.assertIn("config/producer.yaml", files)

    def test_skill_invariants_no_retired_rules(self) -> None:
        repo_root = Path(__file__).resolve().parent.parent
        skills = repo_root / "capabilities" / "skills"
        galileo = (skills / "galileo" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("ground candidate lessons/claims against the session seal's `git diff", galileo)
        self.assertIn("method_trace", galileo)

        davinci = (skills / "davinci" / "SKILL.md").read_text(encoding="utf-8")
        for cli in ("mc_boot.py", "mc_intake.py", "mc_move.py", "lesson_store.py"):
            self.assertIn(cli, davinci)

        scriba = (skills / "scriba" / "SKILL.md").read_text(encoding="utf-8")
        for trailer in ("Agent", "Item", "Ack-Consumer"):
            self.assertIn(trailer, scriba)

        evaluator = (skills / "system-evaluator" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn("lesson_store.py validate", evaluator)

    def test_new_behavioral_file_warns_pre_commit_and_blocks_pre_push(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            (root / "scripts" / "brand_new_tool.py").write_text("print('hi')\n", encoding="utf-8")
            _git(root, "add", "scripts/brand_new_tool.py")

            # pre-commit warns only
            code_pc, rep_pc = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="pre-commit", skip_contracts=True
            )
            self.assertEqual(code_pc, 0)
            self.assertEqual(rep_pc["checks"]["behavioral_addition_gate"]["status"], "warn")
            self.assertTrue(any("[BehavioralAdd:L-013]" in w for w in rep_pc["warnings"]))

            # pre-push blocks without ASE-Review + Reviewer (or Waiver)
            _git(root, "commit", "-m", "add new tool without review trailers")
            code_pp, rep_pp = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="pre-push", base_ref="HEAD~1", head_ref="HEAD"
            )
            self.assertEqual(code_pp, 1)
            self.assertEqual(rep_pp["checks"]["behavioral_addition_gate"]["status"], "fail")
            self.assertTrue(any("[BehavioralAdd:L-013]" in f for f in rep_pp["blocking_failures"]))

    def test_new_behavioral_file_passes_with_trailers_or_waiver(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            (root / "scripts" / "reviewed_tool.py").write_text("print('ok')\n", encoding="utf-8")
            _git(root, "add", "scripts/reviewed_tool.py")
            _git(
                root,
                "commit",
                "-m",
                "add reviewed tool\n\nASE-Review: S-162\nReviewer: rev-fresh-01",
            )
            code_ok, rep_ok = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="pre-push", base_ref="HEAD~1", head_ref="HEAD"
            )
            self.assertEqual(code_ok, 0, rep_ok["blocking_failures"])
            self.assertEqual(rep_ok["checks"]["behavioral_addition_gate"]["status"], "pass")

            # Waiver also clears
            (root / "governance").mkdir(exist_ok=True)
            (root / "governance" / "new_policy.md").write_text("# Policy\n", encoding="utf-8")
            _git(root, "add", "governance/new_policy.md")
            _git(root, "commit", "-m", "add policy\n\nWaiver: principal-approved-fast-track")
            code_w, rep_w = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="pre-push", base_ref="HEAD~1", head_ref="HEAD"
            )
            self.assertEqual(code_w, 0, rep_w["blocking_failures"])
            self.assertEqual(rep_w["checks"]["behavioral_addition_gate"]["status"], "waived")

    def test_quick_fix_and_new_test_skip_behavioral_gate(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            (root / "scripts" / "consumer.py").write_text("# quick bugfix patch\n", encoding="utf-8")
            (root / "scripts" / "test_new_check.py").write_text("# new unit test\n", encoding="utf-8")
            _git(root, "add", "scripts/consumer.py", "scripts/test_new_check.py")
            _git(root, "commit", "-m", "quick patch and new test")
            code, rep = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="pre-push", base_ref="HEAD~1", head_ref="HEAD"
            )
            self.assertEqual(code, 0, rep["blocking_failures"])
            self.assertEqual(rep["checks"]["behavioral_addition_gate"]["status"], "not_triggered")

    def test_empty_trailer_newline_cannot_bypass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            (root / "scripts" / "Sneaky.py").write_text("x = 1\n", encoding="utf-8")
            _git(root, "add", "scripts/Sneaky.py")
            _git(
                root,
                "commit",
                "-m",
                "add sneaky\n\nWaiver:\nSigned-off-by: Alice\nASE-Review:\nReviewer: bob",
            )
            code, rep = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="pre-push", base_ref="HEAD~1", head_ref="HEAD"
            )
            self.assertEqual(code, 1)
            self.assertEqual(rep["checks"]["behavioral_addition_gate"]["status"], "fail")
            v = rep["checks"]["behavioral_addition_gate"]["violations"][0]
            self.assertIn("ASE-Review", v["missing_trailers"])

    def test_multi_commit_range_does_not_conflate_trailers(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            # Commit 1 adds unreviewed script with NO trailers
            (root / "scripts" / "unreviewed.py").write_text("x = 1\n", encoding="utf-8")
            _git(root, "add", "scripts/unreviewed.py")
            _git(root, "commit", "-m", "add unreviewed script")
            # Commit 2 adds unrelated doc WITH full trailers
            (root / "NOTES.md").write_text("ok\n", encoding="utf-8")
            _git(root, "add", "NOTES.md")
            _git(root, "commit", "-m", "unrelated\n\nASE-Review: S-162\nReviewer: rev-02")

            code, rep = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="pre-push", base_ref="HEAD~2", head_ref="HEAD"
            )
            self.assertEqual(code, 1)
            self.assertEqual(rep["checks"]["behavioral_addition_gate"]["status"], "fail")
            self.assertTrue(
                any("scripts/unreviewed.py" in f for f in rep["blocking_failures"])
            )

    def test_rename_from_non_behavioral_path_triggers_gate(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            (root / "staging").mkdir(exist_ok=True)
            (root / "staging" / "draft.py").write_text("def run(): return 1\n", encoding="utf-8")
            _git(root, "add", "staging/draft.py")
            _git(root, "commit", "-m", "add staging draft")
            _git(root, "mv", "staging/draft.py", "scripts/promoted.py")
            _git(root, "commit", "-m", "promote draft into scripts without review")

            code, rep = dg.run_gate(
                root, root / "config/dependency-map.yaml", mode="pre-push", base_ref="HEAD~1", head_ref="HEAD"
            )
            self.assertEqual(code, 1)
            self.assertTrue(any("scripts/promoted.py" in f for f in rep["blocking_failures"]))

    def test_nested_test_file_not_flagged_as_behavioral(self) -> None:
        self.assertFalse(dg.is_behavioral_addition("scripts/sub/test_helper.py"))
        self.assertFalse(dg.is_behavioral_addition("scripts/TEST_upper.py"))
        self.assertTrue(dg.is_behavioral_addition("capabilities/skills/foo/scripts/run.py"))
        self.assertTrue(dg.is_behavioral_addition("scripts/launch.ps1"))
        self.assertTrue(dg.is_behavioral_addition("governance/rules.yaml"))

    def test_pre_commit_enforce_behavioral_blocks_on_smoke_and_contracts(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            smoke = root / "scripts" / "test_holon_lifecycle_smoke.py"
            smoke.write_text("import sys; print('smoke fail'); sys.exit(1)\n", encoding="utf-8")
            (root / "scripts" / "consumer.py").write_text("# updated\n", encoding="utf-8")
            _git(root, "add", "scripts/consumer.py")

            code, rep = dg.run_gate(
                root,
                root / "config/dependency-map.yaml",
                mode="pre-commit",
                enforce_behavioral=True,
            )
            self.assertEqual(code, 1)
            self.assertEqual(rep["checks"]["contracts"]["status"], "pass")
            self.assertEqual(rep["checks"]["smoke_tests"]["status"], "fail")
            self.assertTrue(any("[SmokeTest]" in f for f in rep["blocking_failures"]))

            smoke.write_text("import sys; print('smoke ok'); sys.exit(0)\n", encoding="utf-8")
            code_ok, rep_ok = dg.run_gate(
                root,
                root / "config/dependency-map.yaml",
                mode="pre-commit",
                enforce_behavioral=True,
            )
            self.assertEqual(code_ok, 0, rep_ok["blocking_failures"])
            self.assertEqual(rep_ok["checks"]["smoke_tests"]["status"], "pass")

    def test_pre_commit_enforce_behavioral_skips_heavy_checks_on_doc_only(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            _init_temp_repo(root)
            (root / "scripts" / "test_holon_lifecycle_smoke.py").write_text(
                "import sys; sys.exit(1)\n", encoding="utf-8"
            )
            (root / "README.md").write_text("# docs only\n", encoding="utf-8")
            _git(root, "add", "README.md")

            code, rep = dg.run_gate(
                root,
                root / "config/dependency-map.yaml",
                mode="pre-commit",
                enforce_behavioral=True,
            )
            self.assertEqual(code, 0, rep["blocking_failures"])
            self.assertEqual(rep["checks"]["contracts"]["status"], "skipped_pre_commit")
            self.assertEqual(rep["checks"]["smoke_tests"]["status"], "skipped")


if __name__ == "__main__":
    unittest.main()
