#!/usr/bin/env python3
"""Unit tests for scripts/artifact_slicer.py (CCR Skeletonizer & Slice Reader)."""

from __future__ import annotations

import io
import json
import os
import sys
import tempfile
import time
import unittest
from contextlib import redirect_stdout, redirect_stderr
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import artifact_slicer as slicer  # noqa: E402


def _run_cli(argv: list[str]) -> tuple[int, str, str]:
    out_buf = io.StringIO()
    err_buf = io.StringIO()
    with redirect_stdout(out_buf), redirect_stderr(err_buf):
        rc = slicer.main(argv)
    return rc, out_buf.getvalue(), err_buf.getvalue()


class TestArtifactSlicer(unittest.TestCase):
    def test_passthrough_below_threshold(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            small = ws / "small.log"
            small.write_text("INFO hello world\n", encoding="utf-8", newline="\n")
            rc, out, err = _run_cli(["skeletonize", "--input", str(small), "--workspace", str(ws)])
            self.assertEqual(rc, 0, err)
            self.assertEqual(out, "INFO hello world\n")
            self.assertFalse((ws / "workbench" / ".cache" / "raw").exists())

    def test_secret_redaction_before_caching(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            fake_key = "sk-" + "A" * 28
            fake_ghp = "ghp_" + "b" * 28
            fake_bearer = "Bearer " + "c" * 32
            payload = (
                f"key={fake_key}\ntoken={fake_ghp}\nauth={fake_bearer}\n"
                + ("INFO normal log line with payload data\n" * 600)
            )
            src = ws / "secret.log"
            src.write_text(payload, encoding="utf-8")

            rc, out, err = _run_cli(
                ["skeletonize", "--input", str(src), "--workspace", str(ws), "--json-output"]
            )
            self.assertEqual(rc, 0, err)
            meta = json.loads(out)
            self.assertTrue(meta["skeletonized"])
            self.assertGreaterEqual(meta["redacted"], 3)

            cached = (ws / meta["cache_rel"]).read_text(encoding="utf-8")
            self.assertNotIn(fake_key, cached)
            self.assertNotIn(fake_ghp, cached)
            self.assertNotIn("c" * 32, cached)
            self.assertIn("[REDACTED_SECRET]", cached)

    def test_json_array_skeleton_and_json_path_peek(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            items = [
                {"id": i, "name": f"item-{i}", "payload": "x" * 120, "status": "OK"}
                for i in range(200)
            ]
            items[77] = {"id": 77, "name": "boom", "status": "ERROR", "error": "disk full"}
            src = ws / "items.json"
            src.write_text(json.dumps(items), encoding="utf-8")

            rc, out, err = _run_cli(
                ["skeletonize", "--input", str(src), "--workspace", str(ws), "--json-output"]
            )
            self.assertEqual(rc, 0, err)
            meta = json.loads(out)
            self.assertEqual(meta["format"], "json")
            self.assertIn("count=200", meta["skeleton"])
            self.assertIn("[77]", meta["skeleton"])
            self.assertIn("disk full", meta["skeleton"])
            self.assertGreater(meta["compression_ratio"], 2.0)

            rc, out, err = _run_cli(
                [
                    "peek",
                    "--hash",
                    meta["hash"],
                    "--workspace",
                    str(ws),
                    "--json-path",
                    "$[77].error",
                ]
            )
            self.assertEqual(rc, 0, err)
            self.assertEqual(json.loads(out), "disk full")

            rc, out, err = _run_cli(
                [
                    "peek",
                    "--hash",
                    meta["hash"],
                    "--workspace",
                    str(ws),
                    "--json-path",
                    "$[0:2].name",
                ]
            )
            self.assertEqual(rc, 0, err)
            self.assertEqual(json.loads(out), ["item-0", "item-1"])

    def test_log_dedup_and_lines_grep_peek(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            lines = [f"2026-12-29T12:00:{i:02d}Z INFO Boot step {i}" for i in range(30)]
            for i in range(400):
                lines.append(f"2026-12-29T12:01:00Z INFO heartbeat tick id={i}")
            lines.append("2026-12-29T12:02:00Z ERROR Database connection refused")
            lines.append("  Traceback (most recent call last):")
            for i in range(30):
                lines.append(f"2026-12-29T12:03:{i:02d}Z INFO Shutdown step {i}")
            src = ws / "build.log"
            src.write_text("\n".join(lines), encoding="utf-8")

            rc, out, err = _run_cli(
                ["skeletonize", "--input", str(src), "--workspace", str(ws), "--json-output"]
            )
            self.assertEqual(rc, 0, err)
            meta = json.loads(out)
            self.assertEqual(meta["format"], "log")
            self.assertIn("Collapsed", meta["skeleton"])
            self.assertIn("Database connection refused", meta["skeleton"])

            rc, out, err = _run_cli(
                ["peek", "--hash", meta["hash"], "--workspace", str(ws), "--grep", "refused", "-C", "1"]
            )
            self.assertEqual(rc, 0, err)
            self.assertIn("L431: 2026-12-29T12:02:00Z ERROR Database connection refused", out)
            self.assertIn("Traceback", out)

            rc, out, err = _run_cli(
                ["peek", "--hash", meta["hash"], "--workspace", str(ws), "--lines", "1:3"]
            )
            self.assertEqual(rc, 0, err)
            self.assertIn("L1:", out)
            self.assertIn("L3:", out)
            self.assertNotIn("L4:", out)

    def test_markdown_heading_tree(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            sections = ["# Main Doc\n\nIntro line.\n"]
            for i in range(25):
                sections.append(f"## Section {i}\n\n" + ("Lorem ipsum dolor sit amet. " * 40) + "\n")
            src = ws / "extract.md"
            src.write_text("\n".join(sections), encoding="utf-8")

            rc, out, err = _run_cli(
                ["skeletonize", "--input", str(src), "--workspace", str(ws), "--json-output"]
            )
            self.assertEqual(rc, 0, err)
            meta = json.loads(out)
            self.assertEqual(meta["format"], "markdown")
            self.assertIn("Heading Tree", meta["skeleton"])
            self.assertIn("## Section 0", meta["skeleton"])

    def test_peek_rejects_path_traversal_hash(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            rc, _out, err = _run_cli(["peek", "--hash", "../../etc/passwd", "--workspace", tmp])
            self.assertEqual(rc, 2)
            self.assertIn("Invalid hash", err)

    def test_gc_respects_active_leases_and_ttl(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            raw_dir = ws / "workbench" / ".cache" / "raw"
            raw_dir.mkdir(parents=True)
            old_blob = raw_dir / "1111111111111111.dat"
            new_blob = raw_dir / "2222222222222222.dat"
            old_blob.write_bytes(b"old")
            new_blob.write_bytes(b"new")

            old_mtime = time.time() - (48 * 3600)
            os.utime(old_blob, (old_mtime, old_mtime))

            # Active lease blocks GC
            leases_dir = ws / "continuity" / "leases"
            leases_dir.mkdir(parents=True)
            future = (datetime.now(timezone.utc) + timedelta(hours=1)).isoformat()
            (leases_dir / "OI-test.lease.json").write_text(
                json.dumps({"item_id": "OI-test", "expires_at": future}), encoding="utf-8"
            )
            rc, out, err = _run_cli(["gc", "--workspace", str(ws), "--ttl-hours", "24"])
            self.assertEqual(rc, 0, err)
            res = json.loads(out)
            self.assertEqual(res["status"], "skipped")
            self.assertEqual(res["active_leases"], 1)
            self.assertTrue(old_blob.exists())

            # Expired lease allows TTL GC to prune only old_blob
            past = (datetime.now(timezone.utc) - timedelta(hours=1)).isoformat()
            (leases_dir / "OI-test.lease.json").write_text(
                json.dumps({"item_id": "OI-test", "expires_at": past}), encoding="utf-8"
            )
            rc, out, err = _run_cli(["gc", "--workspace", str(ws), "--ttl-hours", "24"])
            self.assertEqual(rc, 0, err)
            res = json.loads(out)
            self.assertEqual(res["status"], "ok")
            self.assertEqual(res["deleted"], 1)
            self.assertEqual(res["kept"], 1)
            self.assertFalse(old_blob.exists())
            self.assertTrue(new_blob.exists())

    def test_gc_respects_active_sessions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            ws = Path(tmp)
            raw_dir = ws / "workbench" / ".cache" / "raw"
            raw_dir.mkdir(parents=True)
            old_blob = raw_dir / "3333333333333333.dat"
            old_blob.write_bytes(b"stale")
            old_mtime = time.time() - (48 * 3600)
            os.utime(old_blob, (old_mtime, old_mtime))

            sessions_dir = ws / "continuity" / ".mc-local" / "active-sessions"
            sessions_dir.mkdir(parents=True)
            fresh_hb = datetime.now(timezone.utc).isoformat()
            (sessions_dir / "S-999.json").write_text(
                json.dumps(
                    {
                        "session_id": "S-999",
                        "status": "active",
                        "heartbeat_at": fresh_hb,
                        "ttl_seconds": 3600,
                    }
                ),
                encoding="utf-8",
            )
            rc, out, err = _run_cli(["gc", "--workspace", str(ws), "--ttl-hours", "24"])
            self.assertEqual(rc, 0, err)
            res = json.loads(out)
            self.assertEqual(res["status"], "skipped")
            self.assertEqual(res["active_leases"], 1)
            self.assertTrue(old_blob.exists())

            # Closed session should no longer block TTL GC
            (sessions_dir / "S-999.json").write_text(
                json.dumps(
                    {
                        "session_id": "S-999",
                        "status": "closed",
                        "heartbeat_at": fresh_hb,
                        "ttl_seconds": 3600,
                    }
                ),
                encoding="utf-8",
            )
            rc, out, err = _run_cli(["gc", "--workspace", str(ws), "--ttl-hours", "24"])
            self.assertEqual(rc, 0, err)
            res = json.loads(out)
            self.assertEqual(res["status"], "ok")
            self.assertEqual(res["deleted"], 1)
            self.assertFalse(old_blob.exists())


if __name__ == "__main__":
    unittest.main()
