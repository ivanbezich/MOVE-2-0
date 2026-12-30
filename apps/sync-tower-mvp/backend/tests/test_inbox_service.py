"""Unit & HTTP integration tests for Sync-Tower Unified Inbox (Slice 1)."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.config import MvpSettings  # noqa: E402
from app.inbox_service import InboxService  # noqa: E402
from app.server import SyncTowerMvpServer  # noqa: E402


class SyncTowerInboxTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "continuity" / "views").mkdir(parents=True)
        (self.root / "staging" / "inbox" / "nested").mkdir(parents=True)
        (self.root / "staging" / "inbox" / "ai-bus" / "tier0" / "drop-t0").mkdir(parents=True)
        (self.root / "staging" / "inbox" / "ai-bus" / "tier1" / "drop-t1-secret").mkdir(parents=True)

        # Staging inbox files (one markdown with heading, one nested yaml, one disallowed .env)
        (self.root / "staging" / "inbox" / "SPARK_sample.md").write_text(
            "# Sample Spark Heading\n\nBody text.\n",
            encoding="utf-8",
        )
        (self.root / "staging" / "inbox" / "nested" / "candidate.yaml").write_text(
            "id: candidate-1\n",
            encoding="utf-8",
        )
        (self.root / "staging" / "inbox" / ".env").write_text(
            "SECRET_KEY=do-not-expose\n",
            encoding="utf-8",
        )

        # AI Bus status + tier0/tier1 staged receipts
        staging_root = self.root / "staging" / "inbox" / "ai-bus"
        (self.root / "continuity" / "views" / "ai-bus-intake-status.json").write_text(
            json.dumps(
                {
                    "status": "ok",
                    "checked_at": "2026-12-28T20:00:00Z",
                    "transport": "gdrive",
                    "staging_root": str(staging_root),
                    "pending_remote_known": True,
                    "cached": False,
                    "pending_remote": {"tier0": 1, "tier1": 0, "total": 1},
                    "staged": {"vetted_clean": 1, "needs_stamp": 1, "quarantined": 0, "other_status": 0, "total": 2},
                }
            ),
            encoding="utf-8",
        )
        (staging_root / "tier0" / "drop-t0" / "INTAKE_RECEIPT.yaml").write_text(
            "drop_id: drop-t0\nlane: tier0\nremote_name: public-package.zip\nvetting_status: clean\napproval_status: approved\nviolations: []\n",
            encoding="utf-8",
        )
        (staging_root / "tier1" / "drop-t1-secret" / "INTAKE_RECEIPT.yaml").write_text(
            "drop_id: secret-client-name\nlane: tier1\nremote_name: private-tax-doc.pdf\nvetting_status: clean\napproval_status: pending\nviolations: []\n",
            encoding="utf-8",
        )

        settings = MvpSettings(
            move_root=self.root,
            engine_root=self.root,
            app_root=BACKEND_ROOT.parent,
            frontend_dist=self.root / "dist",
            host="127.0.0.1",
            port=0,
        )
        self.server = SyncTowerMvpServer(settings)
        self.port = self.server.server_address[1]
        self._thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self._thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.server.server_close()
        self._tmp.cleanup()

    def test_get_inbox_aggregates_local_tier0_and_redacts_tier1(self) -> None:
        with urlopen(f"http://127.0.0.1:{self.port}/api/inbox", timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            self.assertEqual(resp.headers.get("Cache-Control"), "no-store")
            payload = json.loads(resp.read().decode("utf-8"))

        self.assertEqual(payload["privacy_mode"], "tier-0-local-only")
        self.assertEqual(payload["email_bridge"]["status"], "unconfigured")
        self.assertEqual(payload["whatsapp_bridge"]["status"], "unconfigured")
        self.assertEqual(payload["pickup_tray"]["status"], "unconfigured")

        # Staging inbox: includes .md and nested .yaml, excludes .env
        wb_items = payload["staging_inbox"]["items"]
        wb_paths = {item["path"] for item in wb_items}
        self.assertIn("staging/inbox/SPARK_sample.md", wb_paths)
        self.assertIn("staging/inbox/nested/candidate.yaml", wb_paths)
        self.assertNotIn("staging/inbox/.env", wb_paths)

        spark = next(item for item in wb_items if item["name"] == "SPARK_sample.md")
        self.assertEqual(spark["title"], "Sample Spark Heading")

        # AI Bus: Tier-1 drop_id & remote_name remain redacted
        receipts = payload["ai_bus"]["receipts"]
        tier1 = next(r for r in receipts if r["lane"] == "tier1")
        self.assertEqual(tier1["drop_id"], "tier1-redacted")
        self.assertEqual(tier1["remote_name"], "[redacted-tier1]")
        self.assertNotIn("secret-client-name", json.dumps(payload))
        self.assertNotIn("private-tax-doc", json.dumps(payload))

    def test_oracle_intake_scrubs_pii_caches_in_ram_and_handles_errors(self) -> None:
        InboxService.clear_cache()
        mock_state = {"auth_fail": False, "conflict": False}

        class MockOracleHandler(BaseHTTPRequestHandler):
            def log_message(self, fmt, *args):
                pass

            def do_GET(self):
                if mock_state["auth_fail"]:
                    self.send_response(401)
                    self.end_headers()
                    self.wfile.write(b'{"error":"unauthorized"}')
                    return
                payload = {
                    "ok": True,
                    "email_bridge": {
                        "status": "ok",
                        "last_poll_at": "2026-12-28T20:00:00Z",
                        "actionable_count": 1,
                        "drafts_this_hour": 1,
                        "recent_summaries": [
                            {
                                "id": "eml-1-aaa11111",
                                "timestamp": "2026-12-28T20:00:00Z",
                                "category": "actionable",
                                "project_slug": "alpha",
                                "sender_domain": "client.org",
                                "subject_redacted": "Email alice@client.org",
                                "summary": "Call +1 555 888 9999",
                                "draft_ready": True,
                                "owner_verified": False,
                            }
                        ],
                    },
                    "whatsapp_bridge": {
                        "status": "ok",
                        "connection_state": "connected",
                        "stale_command_count": 0,
                        "unread_routed_count": 1,
                        "recent_drops_summary": [
                            {
                                "id": "w1",
                                "timestamp": "2026-12-28T20:01:00Z",
                                "project_slug": "alpha",
                                "category": "@davinci",
                                "summary": "Ping 15551234567@s.whatsapp.net",
                            }
                        ],
                    },
                    "pickup_tray": {
                        "status": "ok",
                        "queued_count": 1,
                        "items": [
                            {
                                "pickup_id": "eml-1-aaa11111",
                                "source": "email-bridge",
                                "command": "@hermes",
                                "project_slug": "alpha",
                                "title_redacted": "Task",
                                "instruction_preview": "Check alice@client.org",
                                "created_at": "2026-12-28T20:00:00Z",
                                "status": "queued",
                            }
                        ],
                    },
                }
                body = json.dumps(payload).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_POST(self):
                if mock_state["conflict"]:
                    body = b'{"ok":false,"error":"Conflict"}'
                    self.send_response(409)
                else:
                    body = b'{"ok":true,"item":{"pickup_id":"eml-1-aaa11111","status":"claimed"}}'
                    self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        oracle = HTTPServer(("127.0.0.1", 0), MockOracleHandler)
        oracle_port = oracle.server_address[1]
        oracle_thread = threading.Thread(target=oracle.serve_forever, daemon=True)
        oracle_thread.start()

        prev_url = os.environ.get("COMMS_HUB_BASE_URL")
        os.environ["COMMS_HUB_BASE_URL"] = f"http://127.0.0.1:{oracle_port}"
        try:
            with urlopen(f"http://127.0.0.1:{self.port}/api/inbox?force=1", timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                self.assertEqual(resp.headers.get("Cache-Control"), "no-store")
                data = json.loads(resp.read().decode("utf-8"))

            self.assertEqual(data["privacy_mode"], "hybrid-ephemeral")
            self.assertEqual(data["email_bridge"]["status"], "ok")
            raw_json = json.dumps(data)
            self.assertNotIn("alice@client.org", raw_json)
            self.assertNotIn("15551234567", raw_json)
            self.assertNotIn("888", raw_json)

            # Transition 200 OK
            req = Request(
                f"http://127.0.0.1:{self.port}/api/inbox/pickup/eml-1-aaa11111/transition",
                data=json.dumps({"expected_status": "queued", "next_status": "claimed"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urlopen(req, timeout=5) as tresp:
                self.assertEqual(tresp.status, 200)

            # Transition 409 Conflict
            mock_state["conflict"] = True
            req2 = Request(
                f"http://127.0.0.1:{self.port}/api/inbox/pickup/eml-1-aaa11111/transition",
                data=json.dumps({"expected_status": "queued", "next_status": "claimed"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with self.assertRaises(HTTPError) as ctx:
                urlopen(req2, timeout=5)
            self.assertEqual(ctx.exception.code, 409)

            # Auth error (401 -> auth_error)
            InboxService.clear_cache()
            mock_state["auth_fail"] = True
            with urlopen(f"http://127.0.0.1:{self.port}/api/inbox?force=1", timeout=5) as aresp:
                adata = json.loads(aresp.read().decode("utf-8"))
            self.assertEqual(adata["email_bridge"]["status"], "auth_error")
        finally:
            if prev_url is None:
                os.environ.pop("COMMS_HUB_BASE_URL", None)
            else:
                os.environ["COMMS_HUB_BASE_URL"] = prev_url
            InboxService.clear_cache()
            oracle.shutdown()
            oracle.server_close()

    def _post_move(self, payload: dict) -> tuple[int, dict]:
        req = Request(
            f"http://127.0.0.1:{self.port}/api/inbox/staging/move",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_staging_move_active_archive_and_safety_guards(self) -> None:
        # Move SPARK_sample.md -> staging/active/
        status, body = self._post_move({"path": "staging/inbox/SPARK_sample.md", "destination": "active"})
        self.assertEqual(status, 200)
        self.assertTrue(body["ok"])
        self.assertEqual(body["moved_to"], "staging/active/SPARK_sample.md")
        self.assertTrue((self.root / "staging" / "active" / "SPARK_sample.md").is_file())
        self.assertFalse((self.root / "staging" / "inbox" / "SPARK_sample.md").exists())

        # Move nested/candidate.yaml -> staging/outputs/archive/ and prune empty nested/
        status2, body2 = self._post_move({"path": "staging/inbox/nested/candidate.yaml", "destination": "archive"})
        self.assertEqual(status2, 200)
        self.assertEqual(body2["moved_to"], "staging/outputs/archive/nested/candidate.yaml")
        self.assertTrue((self.root / "staging" / "outputs" / "archive" / "nested" / "candidate.yaml").is_file())
        self.assertFalse((self.root / "staging" / "inbox" / "nested").exists())

        # Conflict 409 on active, vs rename on archive
        (self.root / "staging" / "inbox" / "SPARK_sample.md").write_text("# Duplicate\n", encoding="utf-8")
        c_status, _ = self._post_move({"path": "staging/inbox/SPARK_sample.md", "destination": "active"})
        self.assertEqual(c_status, 409)

        # Archive with on_conflict=rename
        (self.root / "staging" / "outputs" / "archive" / "SPARK_sample.md").write_text("# Old\n", encoding="utf-8")
        r_status, r_body = self._post_move(
            {"path": "staging/inbox/SPARK_sample.md", "destination": "archive", "on_conflict": "rename"}
        )
        self.assertEqual(r_status, 200)
        self.assertEqual(r_body["moved_to"], "staging/outputs/archive/SPARK_sample_2.md")
        self.assertTrue((self.root / "staging" / "outputs" / "archive" / "SPARK_sample_2.md").is_file())

        # Rejections: bad destination (400), traversal (400), .env (403), missing (404), ai-bus (403)
        self.assertEqual(self._post_move({"path": "staging/inbox/x.md", "destination": "trash"})[0], 400)
        self.assertEqual(self._post_move({"path": "staging/inbox/../secret.md", "destination": "archive"})[0], 400)
        self.assertEqual(self._post_move({"path": "staging/inbox/.env", "destination": "archive"})[0], 403)
        self.assertEqual(self._post_move({"path": "staging/inbox/missing.md", "destination": "archive"})[0], 404)
        self.assertEqual(
            self._post_move({"path": "staging/inbox/ai-bus/tier0/drop-t0/INTAKE_RECEIPT.yaml", "destination": "archive"})[0],
            403,
        )

    def _post_promote(self, payload: dict) -> tuple[int, dict]:
        req = Request(
            f"http://127.0.0.1:{self.port}/api/inbox/staging/promote",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_staging_active_staleness_archive_and_promote(self) -> None:
        import time

        active_dir = self.root / "staging" / "active"
        active_dir.mkdir(parents=True, exist_ok=True)
        fresh = active_dir / "fresh_note.md"
        stale = active_dir / "stale_note.md"
        fresh.write_text("# Fresh Note\n", encoding="utf-8")
        stale.write_text("# Stale Note\n", encoding="utf-8")
        old_ts = time.time() - (8 * 86400)
        os.utime(stale, (old_ts, old_ts))

        with urlopen(f"http://127.0.0.1:{self.port}/api/inbox/staging/active", timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode("utf-8"))
        by_name = {i["name"]: i for i in data["items"]}
        self.assertFalse(by_name["fresh_note.md"]["is_stale"])
        self.assertTrue(by_name["stale_note.md"]["is_stale"])
        self.assertGreaterEqual(by_name["stale_note.md"]["age_days"], 7)

        # Archiving from staging/active/ succeeds; moving active -> active fails (400)
        self.assertEqual(self._post_move({"path": "staging/active/fresh_note.md", "destination": "active"})[0], 400)
        s_arch, b_arch = self._post_move({"path": "staging/active/fresh_note.md", "destination": "archive"})
        self.assertEqual(s_arch, 200)
        self.assertEqual(b_arch["moved_to"], "staging/outputs/archive/fresh_note.md")

        # Promote validation rejects bad OI- id and bad track (source stays untouched)
        self.assertEqual(
            self._post_promote({"path": "staging/active/stale_note.md", "item_id": "bad-id", "title": "Bad"})[0],
            400,
        )
        self.assertEqual(
            self._post_promote({"path": "staging/active/stale_note.md", "item_id": "OI-ok-id", "title": "T", "track": "nope"})[0],
            400,
        )
        self.assertTrue(stale.is_file())

        # Failed mc_intake.py leaves source file untouched
        (self.root / "scripts").mkdir(parents=True, exist_ok=True)
        (self.root / "scripts" / "mc_intake.py").write_text("import sys; sys.stderr.write('boom'); sys.exit(2)\n", encoding="utf-8")
        fail_st, _ = self._post_promote({"path": "staging/active/stale_note.md", "item_id": "OI-stale-test", "title": "Stale Test"})
        self.assertEqual(fail_st, 400)
        self.assertTrue(stale.is_file())

        # Successful mc_intake.py archives source file
        (self.root / "scripts" / "mc_intake.py").write_text("import sys; sys.exit(0)\n", encoding="utf-8")
        ok_st, ok_body = self._post_promote(
            {"path": "staging/active/stale_note.md", "item_id": "OI-stale-test", "title": "Stale Test", "track": "sprint"}
        )
        self.assertEqual(ok_st, 200)
        self.assertTrue(ok_body["ok"])
        self.assertEqual(ok_body["archived_to"], "staging/outputs/archive/stale_note.md")
        self.assertFalse(stale.exists())
        self.assertTrue((self.root / "staging" / "outputs" / "archive" / "stale_note.md").is_file())

    def test_staging_active_boundaries_security_and_inbox_promote(self) -> None:
        import time

        active_dir = self.root / "staging" / "active"
        active_dir.mkdir(parents=True, exist_ok=True)

        # Exact 6d vs 7d staleness boundary
        day6 = active_dir / "six_days.md"
        day7 = active_dir / "seven_days.md"
        day6.write_text("# Six Days\n", encoding="utf-8")
        day7.write_text("# Seven Days\n", encoding="utf-8")
        now = time.time()
        os.utime(day6, (now - 6 * 86400, now - 6 * 86400))
        os.utime(day7, (now - 7 * 86400 - 60, now - 7 * 86400 - 60))

        # Disallowed .env and depth > 3 excluded from active listing
        (active_dir / ".env").write_text("SECRET=1\n", encoding="utf-8")
        deep = active_dir / "a" / "b" / "c" / "d"
        deep.mkdir(parents=True)
        (deep / "too_deep.md").write_text("# Deep\n", encoding="utf-8")

        with urlopen(f"http://127.0.0.1:{self.port}/api/inbox/staging/active", timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        by_name = {i["name"]: i for i in data["items"]}
        self.assertFalse(by_name["six_days.md"]["is_stale"])
        self.assertTrue(by_name["seven_days.md"]["is_stale"])
        self.assertNotIn(".env", by_name)
        self.assertNotIn("too_deep.md", by_name)

        # Traversal & flag-injection rejection on promote
        for bad_payload in (
            {"path": "staging/active/../inbox/SPARK_sample.md", "item_id": "OI-good-id", "title": "T"},
            {"path": "staging/active/six_days.md", "item_id": "OI-foo --bar", "title": "T"},
            {"path": "staging/active/six_days.md", "item_id": "--help", "title": "T"},
        ):
            self.assertEqual(self._post_promote(bad_payload)[0], 400)

        # Duplicate OI-* returns 409 Conflict
        (self.root / "scripts").mkdir(parents=True, exist_ok=True)
        (self.root / "scripts" / "mc_intake.py").write_text(
            "import sys; sys.stderr.write('FileExistsError: item already exists'); sys.exit(1)\n",
            encoding="utf-8",
        )
        dup_st, _ = self._post_promote(
            {"path": "staging/active/six_days.md", "item_id": "OI-dup-item", "title": "Dup"}
        )
        self.assertEqual(dup_st, 409)
        self.assertTrue(day6.is_file())

        # Promote from staging/inbox/ succeeds and archives source
        (self.root / "scripts" / "mc_intake.py").write_text("import sys; sys.exit(0)\n", encoding="utf-8")
        in_st, in_body = self._post_promote(
            {"path": "staging/inbox/SPARK_sample.md", "item_id": "OI-inbox-spark", "title": "Inbox Spark", "track": "sprint"}
        )
        self.assertEqual(in_st, 200)
        self.assertEqual(in_body["archived_to"], "staging/outputs/archive/SPARK_sample.md")
        self.assertFalse((self.root / "staging" / "inbox" / "SPARK_sample.md").exists())
        self.assertTrue((self.root / "staging" / "outputs" / "archive" / "SPARK_sample.md").is_file())

        # Optional symlink guard check (skip if OS denies unprivileged symlinks)
        outside = self.root / "outside.md"
        outside.write_text("# Outside\n", encoding="utf-8")
        link = active_dir / "link_out.md"
        try:
            link.symlink_to(outside)
        except OSError:
            return
        self.assertEqual(self._post_move({"path": "staging/active/link_out.md", "destination": "archive"})[0], 403)


if __name__ == "__main__":
    unittest.main()
