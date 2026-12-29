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
        (self.root / "workbench" / "inbox" / "nested").mkdir(parents=True)
        (self.root / "workbench" / "inbox" / "ai-bus" / "tier0" / "drop-t0").mkdir(parents=True)
        (self.root / "workbench" / "inbox" / "ai-bus" / "tier1" / "drop-t1-secret").mkdir(parents=True)

        # Workbench inbox files (one markdown with heading, one nested yaml, one disallowed .env)
        (self.root / "workbench" / "inbox" / "SPARK_sample.md").write_text(
            "# Sample Spark Heading\n\nBody text.\n",
            encoding="utf-8",
        )
        (self.root / "workbench" / "inbox" / "nested" / "candidate.yaml").write_text(
            "id: candidate-1\n",
            encoding="utf-8",
        )
        (self.root / "workbench" / "inbox" / ".env").write_text(
            "SECRET_KEY=do-not-expose\n",
            encoding="utf-8",
        )

        # AI Bus status + tier0/tier1 staged receipts
        staging_root = self.root / "workbench" / "inbox" / "ai-bus"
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

        # Workbench inbox: includes .md and nested .yaml, excludes .env
        wb_items = payload["workbench_inbox"]["items"]
        wb_paths = {item["path"] for item in wb_items}
        self.assertIn("workbench/inbox/SPARK_sample.md", wb_paths)
        self.assertIn("workbench/inbox/nested/candidate.yaml", wb_paths)
        self.assertNotIn("workbench/inbox/.env", wb_paths)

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
            f"http://127.0.0.1:{self.port}/api/inbox/workbench/move",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read().decode("utf-8"))
        except HTTPError as exc:
            return exc.code, json.loads(exc.read().decode("utf-8"))

    def test_workbench_move_active_archive_and_safety_guards(self) -> None:
        # Move SPARK_sample.md -> workbench/active/
        status, body = self._post_move({"path": "workbench/inbox/SPARK_sample.md", "destination": "active"})
        self.assertEqual(status, 200)
        self.assertTrue(body["ok"])
        self.assertEqual(body["moved_to"], "workbench/active/SPARK_sample.md")
        self.assertTrue((self.root / "workbench" / "active" / "SPARK_sample.md").is_file())
        self.assertFalse((self.root / "workbench" / "inbox" / "SPARK_sample.md").exists())

        # Move nested/candidate.yaml -> workbench/outputs/archive/ and prune empty nested/
        status2, body2 = self._post_move({"path": "workbench/inbox/nested/candidate.yaml", "destination": "archive"})
        self.assertEqual(status2, 200)
        self.assertEqual(body2["moved_to"], "workbench/outputs/archive/nested/candidate.yaml")
        self.assertTrue((self.root / "workbench" / "outputs" / "archive" / "nested" / "candidate.yaml").is_file())
        self.assertFalse((self.root / "workbench" / "inbox" / "nested").exists())

        # Conflict 409 on active, vs rename on archive
        (self.root / "workbench" / "inbox" / "SPARK_sample.md").write_text("# Duplicate\n", encoding="utf-8")
        c_status, _ = self._post_move({"path": "workbench/inbox/SPARK_sample.md", "destination": "active"})
        self.assertEqual(c_status, 409)

        # Archive with on_conflict=rename
        (self.root / "workbench" / "outputs" / "archive" / "SPARK_sample.md").write_text("# Old\n", encoding="utf-8")
        r_status, r_body = self._post_move(
            {"path": "workbench/inbox/SPARK_sample.md", "destination": "archive", "on_conflict": "rename"}
        )
        self.assertEqual(r_status, 200)
        self.assertEqual(r_body["moved_to"], "workbench/outputs/archive/SPARK_sample_2.md")
        self.assertTrue((self.root / "workbench" / "outputs" / "archive" / "SPARK_sample_2.md").is_file())

        # Rejections: bad destination (400), traversal (400), .env (403), missing (404), ai-bus (403)
        self.assertEqual(self._post_move({"path": "workbench/inbox/x.md", "destination": "trash"})[0], 400)
        self.assertEqual(self._post_move({"path": "workbench/inbox/../secret.md", "destination": "archive"})[0], 400)
        self.assertEqual(self._post_move({"path": "workbench/inbox/.env", "destination": "archive"})[0], 403)
        self.assertEqual(self._post_move({"path": "workbench/inbox/missing.md", "destination": "archive"})[0], 404)
        self.assertEqual(
            self._post_move({"path": "workbench/inbox/ai-bus/tier0/drop-t0/INTAKE_RECEIPT.yaml", "destination": "archive"})[0],
            403,
        )


if __name__ == "__main__":
    unittest.main()
