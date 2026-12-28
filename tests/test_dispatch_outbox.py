"""Unit tests for dispatch outbox receipt persistence and session banner display."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parents[1] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import acp_host  # noqa: E402
import session_banner  # noqa: E402


class DispatchOutboxLifecycleTests(unittest.TestCase):
    def test_persist_envelope_result_updates_envelope_and_writes_receipt(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            outbox_dir = root / "workbench" / "active" / "dispatch" / "outbox"
            outbox_dir.mkdir(parents=True)

            cases = [
                ("ok", "completed"),
                ("timeout", "timeout"),
                ("error", "failed"),
            ]
            for idx, (receipt_status, expected_env_status) in enumerate(cases, start=1):
                env_id = f"out-test-{idx}"
                env_path = outbox_dir / f"20261228T00000{idx}Z_{env_id}.json"
                envelope = {
                    "envelope_id": env_id,
                    "message_id": env_id,
                    "cwd": str(root),
                    "target_harness": "hermes",
                    "status": "queued",
                }
                env_path.write_text(json.dumps(envelope), encoding="utf-8")
                receipt = {
                    "schema_version": "1.0.0",
                    "envelope_id": env_id,
                    "status": receipt_status,
                    "exit_code": 0 if receipt_status == "ok" else 1,
                }
                persisted = acp_host._persist_envelope_result(env_path, envelope, receipt)

                self.assertEqual(persisted["envelope_status"], expected_env_status)
                receipt_file = root / "workbench" / "active" / "dispatch" / "receipts" / f"{env_id}.json"
                self.assertTrue(receipt_file.is_file())
                receipt_data = json.loads(receipt_file.read_text(encoding="utf-8"))
                self.assertEqual(receipt_data["status"], receipt_status)
                self.assertIn("completed_at", receipt_data)

                updated_env = json.loads(env_path.read_text(encoding="utf-8"))
                self.assertEqual(updated_env["status"], expected_env_status)
                self.assertEqual(
                    updated_env["receipt_path"],
                    f"workbench/active/dispatch/receipts/{env_id}.json",
                )
                self.assertIn("updated_at", updated_env)

    def test_session_banner_shows_only_queued_outbox_envelopes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            outbox_dir = root / "workbench" / "active" / "dispatch" / "outbox"
            outbox_dir.mkdir(parents=True)
            (root / "continuity" / "views").mkdir(parents=True)

            entries = [
                {
                    "message_id": "out-queued-1",
                    "target_harness": "antigravity",
                    "quadrant": "Q2",
                    "transport": "acp_stdio",
                    "target_role": "DAVINCI",
                    "item_id": "OI-demo",
                    "created_at": "2026-12-28T04:50:00Z",
                    "status": "queued",
                },
                {
                    "message_id": "out-done-2",
                    "target_harness": "gemini-web",
                    "quadrant": "Q3",
                    "transport": "ai_bus_async",
                    "target_role": "custom",
                    "item_id": None,
                    "created_at": "2026-12-28T01:00:00Z",
                    "status": "completed",
                },
                {
                    "message_id": "out-cancel-3",
                    "target_harness": "codex",
                    "quadrant": "Q2",
                    "transport": "cli_exec",
                    "target_role": "Independent Reviewer",
                    "item_id": "OI-old",
                    "created_at": "2026-12-28T01:00:00Z",
                    "status": "cancelled",
                },
            ]
            for idx, entry in enumerate(entries, start=1):
                (outbox_dir / f"20261228T00000{idx}Z_{entry['message_id']}.json").write_text(
                    json.dumps(entry), encoding="utf-8"
                )

            now = datetime(2026, 12, 28, 5, 0, 0, tzinfo=timezone.utc)
            banner = session_banner.build_banner(root, harness="antigravity", now=now)
            self.assertIn("DISPATCH OUTBOX (queued: 1)", banner)
            self.assertIn("out-queued-1 [10m] -> antigravity (Q2/acp_stdio) role=DAVINCI item=OI-demo", banner)
            self.assertNotIn("out-done-2", banner)
            self.assertNotIn("out-cancel-3", banner)
            self.assertIn("outbox queued: 1", banner)


if __name__ == "__main__":
    unittest.main()
