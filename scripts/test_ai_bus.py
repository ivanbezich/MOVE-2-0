#!/usr/bin/env python3
"""Unit tests for MOVE 2.0 Async AI Bus & Universal Intake Port (zero live Drive calls)."""

from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timedelta, timezone
from pathlib import Path
from unittest import mock

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import ai_bus  # noqa: E402

REPO_ROOT = SCRIPT_DIR.parent


def make_test_secret() -> str:
    """Dynamically construct a synthetic secret fixture so static scans never false-positive."""
    return "sk" + "-test-" + ("A" * 24)


class MoveAiBusTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)
        self.tier0 = self.base / "drive_tier0"
        self.tier1 = self.base / "drive_tier1"
        self.staging = self.base / "workbench" / "inbox" / "ai-bus"
        self.tier0.mkdir(parents=True)
        self.tier1.mkdir(parents=True)

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def _run_cli(self, argv: list[str]) -> tuple[int, str]:
        buf = io.StringIO()
        with redirect_stdout(buf):
            rc = ai_bus.main(argv)
        return rc, buf.getvalue()

    def test_init_and_project_creates_bus_structure_and_digests(self) -> None:
        rc, out = self._run_cli([
            "init",
            "--root", str(REPO_ROOT),
            "--transport", "local",
            "--tier0-ref", str(self.tier0),
        ])
        self.assertEqual(rc, 0, out)
        self.assertTrue((self.tier0 / "AGENTS.md").is_file())
        self.assertTrue((self.tier0 / "01_Digests" / "MOVE_CORE_DIGEST.md").is_file())
        self.assertTrue((self.tier0 / "01_Digests" / "MISSION_CONTROL_SUMMARY.md").is_file())
        self.assertTrue((self.tier0 / "02_Outbox" / "_INDEX.md").is_file())
        self.assertTrue((self.tier0 / "03_Inbox").is_dir())
        self.assertLessEqual((self.tier0 / "01_Digests" / "MOVE_CORE_DIGEST.md").stat().st_size, 65_536)

    def test_dispatch_and_claim_lifecycle(self) -> None:
        self._run_cli(["init", "--root", str(REPO_ROOT), "--transport", "local", "--tier0-ref", str(self.tier0)])

        # Secret-bearing dispatch must be blocked
        rc_sec, _ = self._run_cli([
            "dispatch",
            "--root", str(REPO_ROOT),
            "--transport", "local",
            "--tier0-ref", str(self.tier0),
            "--title", "Bad Secret Task",
            "--objective", "Should fail",
            "--prompt", f"token={make_test_secret()}",
        ])
        self.assertEqual(rc_sec, 1)

        # Valid dispatch with paste bundle
        rc_ok, out_ok = self._run_cli([
            "dispatch",
            "--root", str(REPO_ROOT),
            "--transport", "local",
            "--tier0-ref", str(self.tier0),
            "--title", "Public Cache Survey",
            "--objective", "Compare caching patterns",
            "--prompt", "List two pros and two cons.",
            "--item-id", "OI-async-ai-bus",
            "--print-paste-bundle",
        ])
        self.assertEqual(rc_ok, 0)
        self.assertIn("MOVE AI BUS PASTE BUNDLE", out_ok)

        env_files = list((self.tier0 / "02_Outbox").glob("ENV-*.md"))
        self.assertEqual(len(env_files), 1)
        env_id = env_files[0].stem

        # Claim succeeds
        rc_c1, _ = self._run_cli([
            "claim",
            "--transport", "local",
            "--tier0-ref", str(self.tier0),
            "--envelope-id", env_id,
            "--claimed-by", "chatgpt-web",
        ])
        self.assertEqual(rc_c1, 0)
        claim_file = self.tier0 / "02_Outbox" / f"{env_id}.claim.yaml"
        self.assertTrue(claim_file.is_file())

        # Duplicate active claim fails without --force
        rc_c2, _ = self._run_cli([
            "claim",
            "--transport", "local",
            "--tier0-ref", str(self.tier0),
            "--envelope-id", env_id,
            "--claimed-by", "claude-web",
        ])
        self.assertEqual(rc_c2, 1)

        # Force override succeeds
        rc_c3, _ = self._run_cli([
            "claim",
            "--transport", "local",
            "--tier0-ref", str(self.tier0),
            "--envelope-id", env_id,
            "--claimed-by", "claude-web",
            "--force",
        ])
        self.assertEqual(rc_c3, 0)

        # Expired claim allows normal re-claim
        claim_data = yaml.safe_load(claim_file.read_text(encoding="utf-8"))
        claim_data["claimed_at"] = (datetime.now(timezone.utc) - timedelta(hours=5)).strftime("%Y-%m-%dT%H:%M:%SZ")
        claim_file.write_text(yaml.safe_dump(claim_data), encoding="utf-8")
        rc_c4, _ = self._run_cli([
            "claim",
            "--transport", "local",
            "--tier0-ref", str(self.tier0),
            "--envelope-id", env_id,
            "--claimed-by", "deepseek-web",
        ])
        self.assertEqual(rc_c4, 0)

    def test_ingest_vetting_matrix_and_idempotency(self) -> None:
        self._run_cli(["init", "--root", str(REPO_ROOT), "--transport", "local", "--tier0-ref", str(self.tier0)])
        inbox0 = self.tier0 / "03_Inbox"

        # 1. Valid stamped tier0 envelope_return -> vetted_clean
        (inbox0 / "2026-12-13-claude-return.md").write_text(
            "---\n"
            "ai_bus_stamp:\n"
            "  schema_version: '1.0'\n"
            "  kind: ai_bus_stamp\n"
            "  producer: claude-web\n"
            "  created_at: '2026-12-13T10:00:00Z'\n"
            "  privacy_tier: tier-0-public\n"
            "  intake_kind: envelope_return\n"
            "  envelope_id: ENV-20261213-sample\n"
            "  summary: Clean return\n"
            "---\n# Deliverable\nLooks good.\n",
            encoding="utf-8",
        )

        # 2. Valid stamped tier1 unsolicited_asset (Brand Guide scenario) -> vetted_clean in tier1
        (self.tier1 / "ivan-brand-guide.md").write_text("# Brand Guide\nColors and voice.\n", encoding="utf-8")
        (self.tier1 / "ivan-brand-guide.md.stamp.yaml").write_text(
            "schema_version: '1.0'\n"
            "kind: ai_bus_stamp\n"
            "producer: gemini-web\n"
            "created_at: '2026-12-13T10:05:00Z'\n"
            "privacy_tier: tier-1-personal-private\n"
            "intake_kind: unsolicited_asset\n"
            "summary: Personal brand guide\n",
            encoding="utf-8",
        )

        # 3. Unstamped safe drop -> needs_stamp + .stamp.yaml.todo
        (inbox0 / "2026-12-13-unstamped-notes.md").write_text("# Notes\nJust public notes.\n", encoding="utf-8")

        # 4. Tier-1 stamp dropped in Tier-0 inbox -> quarantined (TIER_MISMATCH)
        (inbox0 / "2026-12-13-tier-leak.md").write_text(
            "---\n"
            "ai_bus_stamp:\n"
            "  schema_version: '1.0'\n"
            "  kind: ai_bus_stamp\n"
            "  producer: gemini-web\n"
            "  created_at: '2026-12-13T10:10:00Z'\n"
            "  privacy_tier: tier-1-personal-private\n"
            "  intake_kind: unsolicited_asset\n"
            "  summary: Wrong lane\n"
            "---\nPrivate stuff\n",
            encoding="utf-8",
        )

        # 5. Invalid stamp (missing envelope_id on envelope_return) -> quarantined (INVALID_STAMP)
        (inbox0 / "2026-12-13-bad-stamp.md").write_text(
            "---\n"
            "ai_bus_stamp:\n"
            "  schema_version: '1.0'\n"
            "  kind: ai_bus_stamp\n"
            "  producer: deepseek-web\n"
            "  created_at: '2026-12-13T10:12:00Z'\n"
            "  privacy_tier: tier-0-public\n"
            "  intake_kind: envelope_return\n"
            "  summary: Missing envelope id\n"
            "---\nBody\n",
            encoding="utf-8",
        )

        # 6. Blocked extension -> quarantined (BLOCKED_EXTENSION)
        (inbox0 / "payload.ps1").write_text("Write-Host 'hi'", encoding="utf-8")

        # 7. Oversized file -> quarantined (SIZE_CAP_EXCEEDED)
        (inbox0 / "huge.txt").write_text("X" * 4096, encoding="utf-8")

        # 8. Secret-bearing drop -> quarantined (SECRET_DETECTED), zero payload persisted
        secret_val = make_test_secret()
        (inbox0 / "leaked-key.md").write_text(f"# Oops\nkey={secret_val}\n", encoding="utf-8")

        # Pre-ingest intake-check should detect 8 pending remote drops
        rc_chk1, out_chk1 = self._run_cli([
            "intake-check",
            "--transport", "local",
            "--tier0-ref", str(self.tier0),
            "--tier1-ref", str(self.tier1),
            "--staging-root", str(self.staging),
            "--json",
        ])
        self.assertEqual(rc_chk1, 0)
        chk1 = json.loads(out_chk1)
        self.assertEqual(chk1["pending_remote"]["tier0"], 7)
        self.assertEqual(chk1["pending_remote"]["tier1"], 1)
        self.assertEqual(chk1["pending_remote"]["total"], 8)
        self.assertTrue(chk1["pending_remote_known"])

        # Run ingest with max-bytes=2048 so huge.txt triggers SIZE_CAP_EXCEEDED
        rc_ing, out_ing = self._run_cli([
            "ingest",
            "--transport", "local",
            "--tier0-ref", str(self.tier0),
            "--tier1-ref", str(self.tier1),
            "--staging-root", str(self.staging),
            "--max-bytes", "2048",
            "--json",
        ])
        self.assertEqual(rc_ing, 0)
        ing = json.loads(out_ing)
        self.assertEqual(ing["ingested_count"], 8)

        by_name = {item["remote_name"]: item for item in ing["ingested"]}
        self.assertEqual(by_name["2026-12-13-claude-return.md"]["vetting_status"], "vetted_clean")
        self.assertEqual(by_name["ivan-brand-guide.md"]["vetting_status"], "vetted_clean")
        self.assertEqual(by_name["ivan-brand-guide.md"]["lane"], "tier1")
        self.assertEqual(by_name["2026-12-13-unstamped-notes.md"]["vetting_status"], "needs_stamp")
        self.assertEqual(by_name["2026-12-13-tier-leak.md"]["vetting_status"], "quarantined")
        self.assertTrue(any(v.startswith("TIER_MISMATCH") for v in by_name["2026-12-13-tier-leak.md"]["violations"]))
        self.assertEqual(by_name["2026-12-13-bad-stamp.md"]["vetting_status"], "quarantined")
        self.assertTrue(any(v.startswith("INVALID_STAMP") for v in by_name["2026-12-13-bad-stamp.md"]["violations"]))
        self.assertEqual(by_name["payload.ps1"]["vetting_status"], "quarantined")
        self.assertTrue(any(v.startswith("BLOCKED_EXTENSION") for v in by_name["payload.ps1"]["violations"]))
        self.assertEqual(by_name["huge.txt"]["vetting_status"], "quarantined")
        self.assertTrue(any(v.startswith("SIZE_CAP_EXCEEDED") for v in by_name["huge.txt"]["violations"]))
        self.assertEqual(by_name["leaked-key.md"]["vetting_status"], "quarantined")
        self.assertTrue(any(v.startswith("SECRET_DETECTED") for v in by_name["leaked-key.md"]["violations"]))

        # Verify .stamp.yaml.todo created for unstamped drop and secret never persisted in staging
        todo_files = list(self.staging.rglob("2026-12-13-unstamped-notes.md.stamp.yaml.todo"))
        self.assertEqual(len(todo_files), 1)
        leaked_receipt_path = self.staging / "tier0" / by_name["leaked-key.md"]["drop_id"] / "INTAKE_RECEIPT.yaml"
        leaked_receipt = yaml.safe_load(leaked_receipt_path.read_text(encoding="utf-8"))
        self.assertIsNone(leaked_receipt["sha256"])
        self.assertIsNone(leaked_receipt["stamp"])
        self.assertFalse((leaked_receipt_path.parent / "payload").exists())
        for staged_file in self.staging.rglob("*"):
            if staged_file.is_file():
                self.assertNotIn(secret_val, staged_file.read_text(encoding="utf-8", errors="ignore"))

        # Second ingest is idempotent (0 ingested, 8 skipped)
        rc_ing2, out_ing2 = self._run_cli([
            "ingest",
            "--transport", "local",
            "--tier0-ref", str(self.tier0),
            "--tier1-ref", str(self.tier1),
            "--staging-root", str(self.staging),
            "--max-bytes", "2048",
            "--json",
        ])
        self.assertEqual(rc_ing2, 0)
        ing2 = json.loads(out_ing2)
        self.assertEqual(ing2["ingested_count"], 0)
        self.assertEqual(ing2["skipped_count"], 8)

    @mock.patch.dict("os.environ", {}, clear=True)
    def test_intake_check_allow_unconfigured(self) -> None:
        status_out = self.base / "ai-bus-intake-status.json"
        rc, out = self._run_cli([
            "intake-check",
            "--root", str(REPO_ROOT),
            "--staging-root", str(self.staging),
            "--write-status", str(status_out),
            "--allow-unconfigured",
            "--json",
        ])
        self.assertEqual(rc, 0)
        parsed = json.loads(out)
        self.assertEqual(parsed["status"], "unconfigured")
        self.assertFalse(parsed["pending_remote_known"])
        self.assertTrue(status_out.is_file())

    def test_missing_configured_inbox_is_unknown_until_recovery(self) -> None:
        status = self.base / "status.json"
        args = ["intake-check", "--write-status", str(status), "--ttl-seconds", "300",
                "--allow-unconfigured", "--json"]
        ctx = dict(transport=ai_bus.LocalTransport(), staging_root=self.staging,
                   tier0_ref=str(self.tier0), tier1_ref=str(self.tier1))
        with mock.patch.object(ai_bus, "resolve_runtime_context", return_value=ctx):
            for missing in ("tier0", "tier1"):
                with self.subTest(missing=missing):
                    result = json.loads(self._run_cli(args)[1])
                    self.assertEqual(result["status"], "error_non_blocking")
                    self.assertFalse(result["pending_remote_known"])
                    self.assertIn(missing, result["error"])
                if missing == "tier0":
                    (self.tier0 / "03_Inbox").mkdir()
                    self.tier1.rmdir()
            self.tier1.mkdir()
            recovered = json.loads(self._run_cli(args)[1])
            self.assertTrue(recovered["pending_remote_known"])
            self.assertEqual(recovered["pending_remote"]["total"], 0)
            self.assertFalse(recovered["cached"])
            del recovered["pending_remote_known"]
            status.write_text(json.dumps(recovered), encoding="utf-8")
            self.assertIsNone(ai_bus._load_cached_intake_status(status, 300))

    def test_intake_quota_exhaustion_is_unknown_and_not_cached(self) -> None:
        status = self.base / "status.json"
        args = ["intake-check", "--staging-root", str(self.staging),
                "--write-status", str(status), "--ttl-seconds", "300", "--allow-unconfigured"]
        transport = ai_bus.GDriveTransport(gdrive_bin="gdrive", max_retries=3)
        ctx = dict(transport=transport, staging_root=self.staging, tier0_ref="fixture", tier1_ref=None)
        failure = mock.Mock(returncode=1, stderr="rateLimitExceeded", stdout="")
        with mock.patch.object(ai_bus, "resolve_runtime_context", return_value=ctx), \
             mock.patch.object(ai_bus.subprocess, "run", return_value=failure) as run, \
             mock.patch.object(ai_bus.time, "sleep") as sleep:
            rc, out = self._run_cli(args)
            self.assertEqual(rc, 0)
            self.assertEqual(run.call_count, 3)
            self.assertEqual(sleep.call_args_list, [mock.call(2), mock.call(4)])
            self.assertIn("pending_remote=unknown", out)
            self.assertIn("staged=0", out)
            result = json.loads(status.read_text(encoding="utf-8"))
            self.assertEqual(result["status"], "error_non_blocking")
            self.assertFalse(result["pending_remote_known"])
            self.assertIsNone(ai_bus._load_cached_intake_status(status, 300))

    def test_gdrive_transport_mocked_behaviors(self) -> None:
        transport = ai_bus.GDriveTransport(gdrive_bin="gdrive", max_retries=2)
        calls: list[list[str]] = []

        def fake_run(cmd: list[str], **kwargs: object) -> mock.MagicMock:
            calls.append(cmd)
            res = mock.MagicMock()
            if cmd[1:3] == ["readonly", "ls"]:
                # First call triggers rate limit, second succeeds
                if len([c for c in calls if c[1:3] == ["readonly", "ls"]]) == 1:
                    res.returncode = 1
                    res.stdout = ""
                    res.stderr = "rateLimitExceeded"
                    return res
                res.returncode = 0
                res.stdout = json.dumps([
                    {
                        "id": "gdoc1",
                        "name": "Brand Guide",
                        "mimeType": "application/vnd.google-apps.document",
                        "modifiedTime": "2026-12-13T00:00:00Z",
                        "size": "1234",
                    }
                ])
                res.stderr = ""
                return res
            if cmd[1:3] == ["readonly", "export"]:
                out_path = Path(cmd[4])
                out_path.write_text("# Exported Doc\n", encoding="utf-8")
                res.returncode = 0
                res.stdout = ""
                res.stderr = ""
                return res
            if cmd[1:3] == ["mutate", "update"]:
                res.returncode = 0
                res.stdout = json.dumps({"id": "gdoc1"})
                res.stderr = ""
                return res
            res.returncode = 0
            res.stdout = json.dumps({"id": "new1"})
            res.stderr = ""
            return res

        with mock.patch("subprocess.run", side_effect=fake_run), mock.patch("time.sleep"):
            items = transport.list_folder("folder123")
            self.assertEqual(len(items), 1)
            self.assertEqual(items[0].size, 1234)

            exported = transport.download_file(items[0], self.base / "Brand Guide")
            self.assertEqual(exported.name, "Brand Guide.md")
            self.assertTrue(exported.is_file())

            # Existing name -> mutate update; new name -> mutate upload
            up1 = transport.upload_or_update(exported, "folder123", "Brand Guide")
            self.assertEqual(up1, "gdoc1")
            up2 = transport.upload_or_update(exported, "folder123", "BrandNew.md")
            self.assertEqual(up2, "new1")

        self.assertTrue(any(c[1:3] == ["readonly", "export"] and "--format" in c for c in calls))
        self.assertTrue(any(c[1:3] == ["mutate", "update"] for c in calls))
        self.assertTrue(any(c[1:3] == ["mutate", "upload"] for c in calls))

    def test_gdrive_transport_plain_text_mkdir_and_quota_project(self) -> None:
        calls: list[list[str]] = []
        mkdir_done = False

        def fake_run(cmd: list[str], **kwargs: object) -> mock.MagicMock:
            nonlocal mkdir_done
            calls.append(cmd)
            res = mock.MagicMock()
            res.returncode = 0
            res.stderr = ""
            if cmd[1:3] == ["readonly", "ls"]:
                entries = (
                    [{"id": "digests_id", "name": "01_Digests", "mimeType": ai_bus.GOOGLE_FOLDER_MIME, "modifiedTime": "2026-12-13T00:00:00Z"}]
                    if mkdir_done
                    else []
                )
                res.stdout = json.dumps(entries)
                return res
            if cmd[1:3] == ["mutate", "mkdir"]:
                mkdir_done = True
                res.stdout = "Created folder 01_Digests"
                return res
            res.stdout = "{}"
            return res

        with mock.patch.dict("os.environ", {"MOVE_GDRIVE_QUOTA_PROJECT_ID": "my-quota-proj"}), mock.patch(
            "subprocess.run", side_effect=fake_run
        ):
            transport = ai_bus.GDriveTransport(gdrive_bin="gdrive", max_retries=1)
            folder_id = transport.ensure_subfolder("parent_id", "01_Digests")

        self.assertEqual(folder_id, "digests_id")
        self.assertTrue(all("--quota_project_id" in c and "my-quota-proj" in c for c in calls))

    def test_ingest_sanitizes_traversal_names_and_rejects_malformed_or_spoofed_stamps(self) -> None:
        class MockEvilTransport:
            mode = "gdrive"

            def list_folder(self, folder_ref: str) -> list[ai_bus.RemoteItem]:
                if folder_ref == "tier0_root":
                    return [
                        ai_bus.RemoteItem("inbox0", "03_Inbox", ai_bus.GOOGLE_FOLDER_MIME, "2026-12-13T00:00:00Z", 0)
                    ]
                if folder_ref == "inbox0":
                    return [
                        ai_bus.RemoteItem("trav1", "../../escape.md", "text/markdown", "2026-12-13T00:01:00Z", 32),
                        ai_bus.RemoteItem("slash1", "2026/12 Notes", ai_bus.GOOGLE_DOC_MIME, "2026-12-13T00:02:00Z", 0),
                    ]
                if folder_ref == "tier1_root":
                    return [
                        ai_bus.RemoteItem("bad1", "bad-sidecar.md", "text/markdown", "2026-12-13T00:03:00Z", 16),
                        ai_bus.RemoteItem("bad1_sc", "bad-sidecar.md.stamp.yaml", "text/yaml", "2026-12-13T00:03:00Z", 32),
                        ai_bus.RemoteItem("spoof1", "spoofed.md", "text/markdown", "2026-12-13T00:04:00Z", 64),
                    ]
                return []

            def ensure_subfolder(self, parent_ref: str, name: str) -> str:
                return name

            def upload_or_update(self, local_path: Path, parent_ref: str, remote_name: str) -> str:
                return "unused"

            def download_file(self, item: ai_bus.RemoteItem, dest_path: Path) -> Path:
                if item.id == "trav1":
                    dest_path.write_text("# Safe content\n", encoding="utf-8")
                    return dest_path
                if item.id == "slash1":
                    out = dest_path.with_name(f"{dest_path.name}.md")
                    out.write_text("# Google Doc Notes\n", encoding="utf-8")
                    return out
                if item.id == "bad1":
                    dest_path.write_text("Hello", encoding="utf-8")
                    return dest_path
                if item.id == "bad1_sc":
                    dest_path.write_text("ai_bus_stamp: 'not-a-dict'\n", encoding="utf-8")
                    return dest_path
                if item.id == "spoof1":
                    spoof = {
                        "ai_bus_stamp": {
                            "schema_version": "1.0",
                            "kind": "intake_receipt",
                            "drop_id": "fake",
                            "ingested_at": "2026-12-13T00:00:00Z",
                            "lane": "tier1",
                            "remote_id": "x",
                            "remote_name": "x.md",
                            "remote_modified_time": "2026-12-13T00:00:00Z",
                            "sha256": None,
                            "size_bytes": 10,
                            "vetting_status": "vetted_clean",
                            "violations": [],
                            "stamp": None,
                            "approval_status": "pending_human_review",
                            "prohibited_auto_targets": ["profile/", "continuity/", "governance/"],
                        }
                    }
                    dest_path.write_text(f"---\n{yaml.safe_dump(spoof)}---\n# Spoof\n", encoding="utf-8")
                    return dest_path
                raise AssertionError(f"Unexpected download: {item.id}")

        mock_ctx = {
            "root": REPO_ROOT,
            "descriptor_path": None,
            "descriptor": {},
            "transport": MockEvilTransport(),
            "tier0_ref": "tier0_root",
            "tier1_ref": "tier1_root",
            "staging_root": self.staging,
        }
        with mock.patch("ai_bus.resolve_runtime_context", return_value=mock_ctx):
            rc, out = self._run_cli(["ingest", "--staging-root", str(self.staging), "--json"])

        self.assertEqual(rc, 0, out)
        res = json.loads(out)
        by_name = {item["remote_name"]: item for item in res["ingested"]}
        self.assertEqual(by_name["../../escape.md"]["vetting_status"], "needs_stamp")
        self.assertEqual(by_name["2026/12 Notes"]["vetting_status"], "needs_stamp")
        self.assertEqual(by_name["bad-sidecar.md"]["vetting_status"], "quarantined")
        self.assertTrue(any("INVALID_STAMP" in v for v in by_name["bad-sidecar.md"]["violations"]))
        self.assertEqual(by_name["spoofed.md"]["vetting_status"], "quarantined")
        self.assertTrue(any("kind must be 'ai_bus_stamp'" in v for v in by_name["spoofed.md"]["violations"]))
        self.assertTrue(list(self.staging.rglob("escape.md")))
        self.assertTrue(list(self.staging.rglob("2026_12 Notes.md")))

    def test_private_intake_fails_closed_without_common_fallback(self) -> None:
        fake_common = self.base / "fake_common"
        fake_common.mkdir(parents=True, exist_ok=True)

        # 1. Missing descriptor file -> exit 2
        rc, _ = self._run_cli([
            "ingest", "--root", str(fake_common),
            "--workspace-descriptor", str(self.base / "does-not-exist.yaml"),
        ])
        self.assertEqual(rc, 2)

        # 2. Non-Common descriptor missing staging_inbox_path -> exit 2 (no Common fallback)
        desc_missing = self.base / "missing_staging.yaml"
        desc_missing.write_text(
            yaml.safe_dump({
                "workspace_id": "ivan-bezich",
                "external_repo_path": str(self.base / "ivan"),
                "ai_bus": {},
            }),
            encoding="utf-8",
        )
        rc, _ = self._run_cli([
            "ingest", "--root", str(fake_common),
            "--workspace-descriptor", str(desc_missing),
        ])
        self.assertEqual(rc, 2)

        # 3. Vanished external_repo_path -> exit 2
        desc_vanished = self.base / "vanished_root.yaml"
        desc_vanished.write_text(
            yaml.safe_dump({
                "workspace_id": "ivan-bezich",
                "external_repo_path": str(self.base / "nonexistent_repo"),
                "ai_bus": {"staging_inbox_path": "workbench/inbox/ai-bus"},
            }),
            encoding="utf-8",
        )
        rc, _ = self._run_cli([
            "ingest", "--root", str(fake_common),
            "--workspace-descriptor", str(desc_vanished),
        ])
        self.assertEqual(rc, 2)

        # 4. Path traversal in staging_inbox_path -> exit 2
        ext_repo = self.base / "ext_repo"
        ext_repo.mkdir(parents=True, exist_ok=True)
        desc_escape = self.base / "escape_staging.yaml"
        desc_escape.write_text(
            yaml.safe_dump({
                "workspace_id": "ivan-bezich",
                "external_repo_path": str(ext_repo),
                "ai_bus": {"staging_inbox_path": "../../outside"},
            }),
            encoding="utf-8",
        )
        rc, _ = self._run_cli([
            "ingest", "--root", str(fake_common),
            "--workspace-descriptor", str(desc_escape),
        ])
        self.assertEqual(rc, 2)

        # 5. --lane tier1 with no descriptor or staging-root -> exit 2
        rc, _ = self._run_cli([
            "ingest", "--root", str(fake_common), "--lane", "tier1",
        ])
        self.assertEqual(rc, 2)

        # MOVE Common fake root must remain untouched
        self.assertFalse((fake_common / "workbench").exists())

    def test_intake_check_ttl_cache_and_force(self) -> None:
        status_out = self.base / "ai-bus-ttl-status.json"
        call_count = {"list": 0}
        real_transport = ai_bus.LocalTransport()

        class CountingTransport:
            mode = "local"

            def list_folder(self, folder_ref: str) -> list[ai_bus.RemoteItem]:
                call_count["list"] += 1
                return real_transport.list_folder(folder_ref)

            def ensure_subfolder(self, parent_ref: str, name: str) -> str:
                return real_transport.ensure_subfolder(parent_ref, name)

            def upload_or_update(self, local_path: Path, parent_ref: str, remote_name: str) -> str:
                return real_transport.upload_or_update(local_path, parent_ref, remote_name)

            def download_file(self, item: ai_bus.RemoteItem, dest_path: Path) -> Path:
                return real_transport.download_file(item, dest_path)

        (self.tier0 / "03_Inbox").mkdir(parents=True, exist_ok=True)
        mock_ctx = {
            "root": ai_bus.REPO_ROOT,
            "transport": CountingTransport(),
            "tier0_ref": str(self.tier0),
            "tier1_ref": str(self.tier1),
            "staging_root": self.staging,
            "lane": "all",
            "descriptor": {},
            "ai_bus_cfg": {},
        }

        with mock.patch("ai_bus.resolve_runtime_context", return_value=mock_ctx):
            # 1. First call populates cache (live check)
            rc, out1 = self._run_cli([
                "intake-check", "--write-status", str(status_out),
                "--ttl-seconds", "300", "--json",
            ])
            self.assertEqual(rc, 0)
            data1 = json.loads(out1)
            self.assertFalse(data1["cached"])
            self.assertGreater(call_count["list"], 0)
            calls_after_first = call_count["list"]

            # 2. Second call within TTL uses cache (0 transport calls)
            rc, out2 = self._run_cli([
                "intake-check", "--write-status", str(status_out),
                "--ttl-seconds", "300", "--json",
            ])
            self.assertEqual(rc, 0)
            data2 = json.loads(out2)
            self.assertTrue(data2["cached"])
            self.assertEqual(call_count["list"], calls_after_first)

            # 3. --force bypasses cache
            rc, out3 = self._run_cli([
                "intake-check", "--write-status", str(status_out),
                "--ttl-seconds", "300", "--force", "--json",
            ])
            self.assertEqual(rc, 0)
            data3 = json.loads(out3)
            self.assertFalse(data3["cached"])
            self.assertGreater(call_count["list"], calls_after_first)
            calls_after_force = call_count["list"]

            # 4. Expired checked_at bypasses cache
            cached_payload = json.loads(status_out.read_text(encoding="utf-8"))
            cached_payload["checked_at"] = "2020-01-01T00:00:00Z"
            status_out.write_text(json.dumps(cached_payload, indent=2), encoding="utf-8")
            rc, out4 = self._run_cli([
                "intake-check", "--write-status", str(status_out),
                "--ttl-seconds", "300", "--json",
            ])
            self.assertEqual(rc, 0)
            data4 = json.loads(out4)
            self.assertFalse(data4["cached"])
            self.assertGreater(call_count["list"], calls_after_force)

    def test_move_gdrive_bin_from_personal_env(self) -> None:
        dummy_bin = self.base / "custom-gdrive.cmd"
        dummy_bin.write_text("@echo off\n", encoding="utf-8")
        env_file = self.base / "personal.env"
        env_file.write_text(
            f"MOVE_AI_BUS_TIER0_FOLDER_ID=tier0_folder_123\n"
            f"MOVE_GDRIVE_BIN={dummy_bin}\n",
            encoding="utf-8",
        )
        descriptor_file = self.base / "workspace.yaml"
        descriptor_file.write_text(
            "workspace_id: move-common\n"
            "secret_env_path: \"${MOVE_PERSONAL_ENV_PATH}\"\n"
            "ai_bus:\n"
            "  tier0_bus_folder: \"${MOVE_AI_BUS_TIER0_FOLDER_ID}\"\n",
            encoding="utf-8",
        )
        args = ai_bus.argparse.Namespace(
            root=str(REPO_ROOT),
            workspace_descriptor=str(descriptor_file),
            transport="gdrive",
            staging_root=str(self.staging),
            lane="tier0",
            tier0_ref=None,
            tier1_ref=None,
        )
        with mock.patch.dict(ai_bus.os.environ, {"MOVE_PERSONAL_ENV_PATH": str(env_file)}, clear=False):
            ctx = ai_bus.resolve_runtime_context(args)
        self.assertIsInstance(ctx["transport"], ai_bus.GDriveTransport)
        self.assertEqual(ctx["transport"].gdrive_bin, str(dummy_bin))


    def test_tier1_lane_all_into_move_common_fails_closed(self) -> None:
        """Ingest --lane all into MOVE Common with tier1_ref configured must exit 2 (fail-closed)."""
        env_file = self.base / "personal.env"
        env_file.write_text(
            "MOVE_PERSONAL_GDRIVE_TIER1_INTAKE_FOLDER_ID=tier1_folder_123\n",
            encoding="utf-8",
        )
        with mock.patch.dict(
            ai_bus.os.environ,
            {"MOVE_PERSONAL_ENV_PATH": str(env_file)},
            clear=False,
        ):
            rc, out = self._run_cli([
                "ingest",
                "--root", str(REPO_ROOT),
                "--json",
            ])
        self.assertEqual(rc, 2, out)

    def test_intake_check_cache_isolation_across_workspaces(self) -> None:
        """Cached intake status for one workspace must not be reused for another."""
        status_out = self.base / "ai-bus-isolation-status.json"
        (self.tier0 / "03_Inbox").mkdir(parents=True, exist_ok=True)

        real_transport = ai_bus.LocalTransport()

        class CountingTransport:
            mode = "local"
            def __init__(self) -> None:
                self.calls = 0
            def list_folder(self, folder_ref: str) -> list[ai_bus.RemoteItem]:
                self.calls += 1
                return real_transport.list_folder(folder_ref)
            def ensure_subfolder(self, parent_ref: str, name: str) -> str:
                return real_transport.ensure_subfolder(parent_ref, name)
            def upload_or_update(self, local_path: Path, parent_ref: str, remote_name: str) -> str:
                return real_transport.upload_or_update(local_path, parent_ref, remote_name)
            def download_file(self, item: ai_bus.RemoteItem, dest_path: Path) -> Path:
                return real_transport.download_file(item, dest_path)

        transport_a = CountingTransport()
        transport_b = CountingTransport()

        ctx_a = {
            "root": REPO_ROOT, "descriptor_path": None, "descriptor": {"workspace_id": "ws-a"},
            "transport": transport_a, "tier0_ref": str(self.tier0), "tier1_ref": None,
            "staging_root": self.base / "staging-a",
        }
        ctx_b = {
            "root": REPO_ROOT, "descriptor_path": None, "descriptor": {"workspace_id": "ws-b"},
            "transport": transport_b, "tier0_ref": str(self.tier0), "tier1_ref": None,
            "staging_root": self.base / "staging-b",
        }

        with mock.patch("ai_bus.resolve_runtime_context", return_value=ctx_a):
            rc, out = self._run_cli([
                "intake-check", "--write-status", str(status_out),
                "--ttl-seconds", "300", "--json",
            ])
        self.assertEqual(rc, 0)
        data_a = json.loads(out)
        self.assertFalse(data_a["cached"])
        calls_after_a = transport_a.calls

        # Same workspace + same bindings within TTL -> cache hit (0 new transport calls)
        with mock.patch("ai_bus.resolve_runtime_context", return_value=ctx_a):
            rc, out = self._run_cli([
                "intake-check", "--write-status", str(status_out),
                "--ttl-seconds", "300", "--json",
            ])
        self.assertEqual(rc, 0)
        data_a2 = json.loads(out)
        self.assertTrue(data_a2["cached"])
        self.assertEqual(transport_a.calls, calls_after_a)

        # Different workspace -> cache miss (live check, new transport calls)
        with mock.patch("ai_bus.resolve_runtime_context", return_value=ctx_b):
            rc, out = self._run_cli([
                "intake-check", "--write-status", str(status_out),
                "--ttl-seconds", "300", "--json",
            ])
        self.assertEqual(rc, 0)
        data_b = json.loads(out)
        self.assertFalse(data_b["cached"])
        self.assertGreater(transport_b.calls, 0)

    def test_count_local_staged_reconciles_total(self) -> None:
        """staged.total must equal the sum of all status buckets, including unknown statuses."""
        self.staging.mkdir(parents=True, exist_ok=True)
        tier0_dir = self.staging / "tier0"
        tier0_dir.mkdir(parents=True, exist_ok=True)

        def write_receipt(drop_id: str, vstatus: str) -> None:
            receipt = {
                "schema_version": "1.0", "kind": "intake_receipt", "drop_id": drop_id,
                "ingested_at": "2026-12-24T00:00:00Z", "lane": "tier0",
                "remote_id": "remote-" + drop_id, "remote_name": f"{drop_id}.md",
                "remote_modified_time": "2026-12-24T00:00:00Z", "sha256": "abc",
                "size_bytes": 10, "vetting_status": vstatus, "violations": [],
                "stamp": None, "approval_status": "pending_human_review",
                "prohibited_auto_targets": ["profile/", "continuity/", "governance/"],
            }
            (tier0_dir / drop_id).mkdir(parents=True, exist_ok=True)
            (tier0_dir / drop_id / "INTAKE_RECEIPT.yaml").write_text(
                yaml.safe_dump(receipt), encoding="utf-8"
            )

        write_receipt("drop-1", "vetted_clean")
        write_receipt("drop-2", "needs_stamp")
        write_receipt("drop-3", "quarantined")
        write_receipt("drop-4", "unknown_future_status")  # not in original 3 buckets

        counts = ai_bus.count_local_staged(self.staging)
        self.assertEqual(counts["vetted_clean"], 1)
        self.assertEqual(counts["needs_stamp"], 1)
        self.assertEqual(counts["quarantined"], 1)
        self.assertEqual(counts["other_status"], 1)
        self.assertEqual(counts["total"], 4)

    def test_count_local_staged_excludes_archived_and_rejected(self) -> None:
        """Disposed receipts (archived/rejected) must not inflate active attention buckets."""
        self.staging.mkdir(parents=True, exist_ok=True)
        tier0_dir = self.staging / "tier0"
        tier0_dir.mkdir(parents=True, exist_ok=True)

        def write_receipt(drop_id: str, vstatus: str, astatus: str) -> None:
            receipt = {
                "schema_version": "1.0", "kind": "intake_receipt", "drop_id": drop_id,
                "ingested_at": "2026-12-24T00:00:00Z", "lane": "tier0",
                "remote_id": "remote-" + drop_id, "remote_name": f"{drop_id}.md",
                "remote_modified_time": "2026-12-24T00:00:00Z", "sha256": "abc",
                "size_bytes": 10, "vetting_status": vstatus, "violations": [],
                "stamp": None, "approval_status": astatus,
                "prohibited_auto_targets": ["profile/", "continuity/", "governance/"],
            }
            (tier0_dir / drop_id).mkdir(parents=True, exist_ok=True)
            (tier0_dir / drop_id / "INTAKE_RECEIPT.yaml").write_text(
                yaml.safe_dump(receipt), encoding="utf-8"
            )

        write_receipt("drop-arch", "needs_stamp", "archived")
        write_receipt("drop-rej", "quarantined", "rejected")
        write_receipt("drop-pend", "needs_stamp", "pending_human_review")
        write_receipt("drop-appr", "quarantined", "approved")

        counts = ai_bus.count_local_staged(self.staging)
        self.assertEqual(counts["vetted_clean"], 0)
        self.assertEqual(counts["needs_stamp"], 1)
        self.assertEqual(counts["quarantined"], 1)
        self.assertEqual(counts["other_status"], 2)
        self.assertEqual(counts["total"], 4)

    def test_sidecar_late_arrival_re_triggers_vetting(self) -> None:
        """A corrected .stamp.yaml sidecar must change the state_key and re-trigger vetting."""
        self._run_cli(["init", "--root", str(REPO_ROOT), "--transport", "local",
                       "--tier0-ref", str(self.tier0)])
        inbox0 = self.tier0 / "03_Inbox"

        # Drop 1: unstamped markdown -> needs_stamp
        (inbox0 / "v1-2-notes.md").write_text("# Notes v1.2\n", encoding="utf-8")

        rc_ing1, out_ing1 = self._run_cli([
            "ingest", "--transport", "local", "--tier0-ref", str(self.tier0),
            "--staging-root", str(self.staging), "--json",
        ])
        self.assertEqual(rc_ing1, 0)
        ing1 = json.loads(out_ing1)
        by_name = {i["remote_name"]: i for i in ing1["ingested"]}
        self.assertEqual(by_name["v1-2-notes.md"]["vetting_status"], "needs_stamp")
        drop_id = by_name["v1-2-notes.md"]["drop_id"]

        # Simulate sidecar arriving later with same remote modified_time
        sidecar_path = inbox0 / "v1-2-notes.md.stamp.yaml"
        sidecar_path.write_text(
            "schema_version: '1.0'\n"
            "kind: ai_bus_stamp\n"
            "producer: claude-web\n"
            "created_at: '2026-12-24T01:00:00Z'\n"
            "privacy_tier: tier-0-public\n"
            "intake_kind: envelope_return\n"
            "envelope_id: ENV-20261224-test\n"
            "summary: Stamped later\n",
            encoding="utf-8",
        )
        # Ensure sidecar mtime differs from drop mtime (Windows filesystem resolution)
        time.sleep(0.01)
        os.utime(sidecar_path, None)

        rc_ing2, out_ing2 = self._run_cli([
            "ingest", "--transport", "local", "--tier0-ref", str(self.tier0),
            "--staging-root", str(self.staging), "--json",
        ])
        self.assertEqual(rc_ing2, 0)
        ing2 = json.loads(out_ing2)
        by_name2 = {i["remote_name"]: i for i in ing2["ingested"]}
        # The sidecar changed the state_key, so this drop is re-processed, not skipped
        self.assertIn("v1-2-notes.md", by_name2)
        self.assertEqual(by_name2["v1-2-notes.md"]["vetting_status"], "vetted_clean")
        self.assertEqual(ing2["skipped_count"], 0)

    def test_ingest_duplicate_content_detected(self) -> None:
        """Two drops with identical content produce a DUPLICATE_CONTENT violation on the second."""
        self._run_cli(["init", "--root", str(REPO_ROOT), "--transport", "local",
                       "--tier0-ref", str(self.tier0)])
        inbox0 = self.tier0 / "03_Inbox"

        # Drop 1: stamped, vetted_clean
        (inbox0 / "drop-a.md").write_text(
            "---\n"
            "ai_bus_stamp:\n"
            "  schema_version: '1.0'\n"
            "  kind: ai_bus_stamp\n"
            "  producer: claude-web\n"
            "  created_at: '2026-12-24T10:00:00Z'\n"
            "  privacy_tier: tier-0-public\n"
            "  intake_kind: unsolicited_asset\n"
            "  summary: Drop A\n"
            "---\n"
            "# Same content\n",
            encoding="utf-8",
        )
        rc_ing1, out_ing1 = self._run_cli([
            "ingest", "--transport", "local", "--tier0-ref", str(self.tier0),
            "--staging-root", str(self.staging), "--json",
        ])
        self.assertEqual(rc_ing1, 0)
        ing1 = json.loads(out_ing1)
        by_name1 = {i["remote_name"]: i for i in ing1["ingested"]}
        self.assertEqual(by_name1["drop-a.md"]["vetting_status"], "vetted_clean")

        # Drop 2: byte-identical content to drop-a (same frontmatter + body), different filename
        (inbox0 / "drop-b.md").write_text(
            "---\n"
            "ai_bus_stamp:\n"
            "  schema_version: '1.0'\n"
            "  kind: ai_bus_stamp\n"
            "  producer: claude-web\n"
            "  created_at: '2026-12-24T10:00:00Z'\n"
            "  privacy_tier: tier-0-public\n"
            "  intake_kind: unsolicited_asset\n"
            "  summary: Drop A\n"
            "---\n"
            "# Same content\n",
            encoding="utf-8",
        )
        rc_ing2, out_ing2 = self._run_cli([
            "ingest", "--transport", "local", "--tier0-ref", str(self.tier0),
            "--staging-root", str(self.staging), "--json",
        ])
        self.assertEqual(rc_ing2, 0)
        ing2 = json.loads(out_ing2)
        by_name2 = {i["remote_name"]: i for i in ing2["ingested"]}
        self.assertEqual(by_name2["drop-b.md"]["vetting_status"], "vetted_clean")
        self.assertTrue(any(v.startswith("DUPLICATE_CONTENT:") for v in by_name2["drop-b.md"]["violations"]))

    def test_dispose_approve_reject_archive(self) -> None:
        """dispose subcommand transitions approval_status on a staged receipt."""
        self._run_cli(["init", "--root", str(REPO_ROOT), "--transport", "local",
                       "--tier0-ref", str(self.tier0)])
        inbox0 = self.tier0 / "03_Inbox"
        (inbox0 / "drop-dispose.md").write_text("# To dispose\n", encoding="utf-8")
        rc_ing, out_ing = self._run_cli([
            "ingest", "--transport", "local", "--tier0-ref", str(self.tier0),
            "--staging-root", str(self.staging), "--json",
        ])
        self.assertEqual(rc_ing, 0)
        ing = json.loads(out_ing)
        drop_id = ing["ingested"][0]["drop_id"]

        # Approve
        rc_d1, out_d1 = self._run_cli([
            "dispose", "--transport", "local", "--tier0-ref", str(self.tier0),
            "--staging-root", str(self.staging), "--lane", "tier0",
            "--drop-id", drop_id, "--status", "approved", "--json",
        ])
        self.assertEqual(rc_d1, 0, out_d1)
        res_d1 = json.loads(out_d1)
        self.assertEqual(res_d1["approval_status"], "approved")

        # Re-approve should fail (already not pending)
        rc_d2, _ = self._run_cli([
            "dispose", "--transport", "local", "--tier0-ref", str(self.tier0),
            "--staging-root", str(self.staging), "--lane", "tier0",
            "--drop-id", drop_id, "--status", "rejected", "--json",
        ])
        self.assertEqual(rc_d2, 2)

        # Archive with prohibited destination should fail
        rc_d3, _ = self._run_cli([
            "dispose", "--transport", "local", "--tier0-ref", str(self.tier0),
            "--staging-root", str(self.staging), "--lane", "tier0",
            "--drop-id", drop_id, "--status", "archived",
            "--disposition-dest", "profile/something", "--json",
        ])
        self.assertEqual(rc_d3, 2)

        # Archive with valid destination (need to re-ingest a fresh drop since current is approved)
        (inbox0 / "drop-archive.md").write_text("# To archive\n", encoding="utf-8")
        rc_ing2, out_ing2 = self._run_cli([
            "ingest", "--transport", "local", "--tier0-ref", str(self.tier0),
            "--staging-root", str(self.staging), "--json",
        ])
        self.assertEqual(rc_ing2, 0)
        ing2 = json.loads(out_ing2)
        drop_id2 = ing2["ingested"][0]["drop_id"]
        rc_d4, out_d4 = self._run_cli([
            "dispose", "--transport", "local", "--tier0-ref", str(self.tier0),
            "--staging-root", str(self.staging), "--lane", "tier0",
            "--drop-id", drop_id2, "--status", "archived",
            "--disposition-dest", "docs/research/archived.md",
            "--disposition-by", "ivan-bezich", "--json",
        ])
        self.assertEqual(rc_d4, 0, out_d4)
        res_d4 = json.loads(out_d4)
        self.assertEqual(res_d4["approval_status"], "archived")
        self.assertEqual(res_d4["disposition_dest"], "docs/research/archived.md")
        self.assertEqual(res_d4["disposition_by"], "ivan-bezich")

    def test_reconcile_promotes_needs_stamp_when_sidecar_arrives(self) -> None:
        """reconcile subcommand promotes needs_stamp to vetted_clean when a sidecar arrives."""
        self._run_cli(["init", "--root", str(REPO_ROOT), "--transport", "local",
                       "--tier0-ref", str(self.tier0)])
        inbox0 = self.tier0 / "03_Inbox"
        (inbox0 / "reconcile-me.md").write_text("# Needs stamp\n", encoding="utf-8")

        rc_ing, out_ing = self._run_cli([
            "ingest", "--transport", "local", "--tier0-ref", str(self.tier0),
            "--staging-root", str(self.staging), "--json",
        ])
        self.assertEqual(rc_ing, 0)
        ing = json.loads(out_ing)
        drop_id = ing["ingested"][0]["drop_id"]
        self.assertEqual(ing["ingested"][0]["vetting_status"], "needs_stamp")

        # Add sidecar
        sidecar_path = inbox0 / "reconcile-me.md.stamp.yaml"
        sidecar_path.write_text(
            "schema_version: '1.0'\n"
            "kind: ai_bus_stamp\n"
            "producer: claude-web\n"
            "created_at: '2026-12-24T02:00:00Z'\n"
            "privacy_tier: tier-0-public\n"
            "intake_kind: unsolicited_asset\n"
            "summary: Late stamp\n",
            encoding="utf-8",
        )
        import time
        time.sleep(0.01)

        rc_rcn, out_rcn = self._run_cli([
            "reconcile", "--transport", "local", "--tier0-ref", str(self.tier0),
            "--staging-root", str(self.staging), "--lane", "tier0", "--json",
        ])
        self.assertEqual(rc_rcn, 0, out_rcn)
        res_rcn = json.loads(out_rcn)
        self.assertEqual(res_rcn["reconciled"], 1)

        # Verify receipt was updated
        receipt_path = self.staging / "tier0" / drop_id / "INTAKE_RECEIPT.yaml"
        import yaml
        receipt = yaml.safe_load(receipt_path.read_text(encoding="utf-8"))
        self.assertEqual(receipt["vetting_status"], "vetted_clean")
        self.assertIsNotNone(receipt["stamp"])

    def test_intake_check_ttl_reads_default_status_cache_readonly_when_write_status_omitted(self) -> None:
        fake_root = self.base / "fake_move_root"
        default_status = fake_root / "continuity" / "views" / "ai-bus-intake-status.json"
        default_status.parent.mkdir(parents=True, exist_ok=True)
        (self.tier0 / "03_Inbox").mkdir(parents=True, exist_ok=True)
        (self.tier0 / "03_Inbox" / "drop1.md").write_text("# hi\n", encoding="utf-8")

        # First call writes status cache
        rc1, _ = self._run_cli([
            "intake-check",
            "--root", str(fake_root),
            "--transport", "local",
            "--tier0-ref", str(self.tier0),
            "--staging-root", str(self.staging),
            "--write-status", str(default_status),
            "--ttl-seconds", "300",
            "--json",
        ])
        self.assertEqual(rc1, 0)
        saved_bytes = default_status.read_bytes()

        # Second call omits --write-status; should still reuse fresh default status cache read-only without calling transport
        with mock.patch.object(ai_bus.LocalTransport, "list_folder", side_effect=AssertionError("Should not hit transport on TTL cache hit")):
            rc2, out2 = self._run_cli([
                "intake-check",
                "--root", str(fake_root),
                "--transport", "local",
                "--tier0-ref", str(self.tier0),
                "--staging-root", str(self.staging),
                "--ttl-seconds", "300",
                "--json",
            ])
        self.assertEqual(rc2, 0, out2)
        parsed2 = json.loads(out2)
        self.assertTrue(parsed2.get("cached"))
        self.assertEqual(parsed2["pending_remote"]["tier0"], 1)
        self.assertEqual(default_status.read_bytes(), saved_bytes)

if __name__ == "__main__":
    unittest.main()
