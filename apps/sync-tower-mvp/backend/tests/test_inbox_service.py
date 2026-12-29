"""Unit & HTTP integration tests for Sync-Tower Unified Inbox (Slice 1)."""

from __future__ import annotations

import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.request import urlopen

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.config import MvpSettings  # noqa: E402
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


if __name__ == "__main__":
    unittest.main()
