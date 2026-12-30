#!/usr/bin/env python3
"""Unit tests for scripts/lesson_store.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import lesson_store  # noqa: E402


class LessonStoreTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.store = Path(self._tmp.name) / "lessons.json"
        lesson_store.init_store(self.store, "tier-0-public")

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_add_query_and_outcome(self) -> None:
        l1 = lesson_store.add_lesson(
            self.store,
            rule="Use PowerShell here-strings for multiline python -c.",
            why="Prevents PowerShell 5.1 array-slice quoting errors.",
            tags=["powershell", "cli"],
            source_session="S-133",
            source_type="tool_failure",
            status="active",
        )
        self.assertEqual(l1["lesson_id"], "L-001")
        lesson_store.add_lesson(
            self.store,
            rule="Candidate unapproved note.",
            why="Should not appear in active query.",
            tags=["powershell"],
            source_session="S-133",
            source_type="correction",
            status="candidate",
        )
        hits = lesson_store.query_lessons(
            lesson_store.load_store(self.store), tags=["powershell"], status="active"
        )
        self.assertEqual([h["lesson_id"] for h in hits], ["L-001"])

        miss = lesson_store.query_lessons(
            lesson_store.load_store(self.store), tags=["sync-tower"], status="active"
        )
        self.assertEqual(miss, [])

        updated = lesson_store.record_outcome(self.store, "L-001", helpful=True)
        self.assertEqual(updated["helpful_count"], 1)
        updated = lesson_store.record_outcome(self.store, "L-001", helpful=False)
        self.assertEqual(updated["harmful_count"], 1)

    def test_audit_reports_unscored_and_review_candidates(self) -> None:
        lesson_store.add_lesson(
            self.store,
            rule="Unscored active rule.",
            why="Needs feedback tracking.",
            tags=["galileo"],
            source_session="S-145",
            source_type="method_trace",
            status="active",
        )
        lesson_store.add_lesson(
            self.store,
            rule="Noisy rule.",
            why="Produces false positives.",
            tags=["galileo", "memory"],
            source_session="S-145",
            source_type="correction",
            status="active",
        )
        lesson_store.record_outcome(self.store, "L-002", helpful=False)
        report = lesson_store.audit_store(lesson_store.load_store(self.store))
        self.assertEqual(report["total"], 2)
        self.assertEqual(report["by_status"]["active"], 2)
        self.assertEqual(report["unscored_active"], ["L-001"])
        self.assertEqual(report["review_candidates"], ["L-002"])
        self.assertEqual(report["active_tags"], {"galileo": 2, "memory": 1})

    def test_supersede_and_retire(self) -> None:
        lesson_store.add_lesson(
            self.store,
            rule="Old rule.",
            why="Old failure.",
            tags=["harvest"],
            source_session="S-130",
            source_type="method_trace",
            status="active",
        )
        l2 = lesson_store.add_lesson(
            self.store,
            rule="New rule.",
            why="Supersedes old rule.",
            tags=["harvest"],
            source_session="S-133",
            source_type="correction",
            status="active",
            supersedes=["L-001"],
        )
        data = lesson_store.load_store(self.store)
        by_id = {x["lesson_id"]: x for x in data["lessons"]}
        self.assertEqual(by_id["L-001"]["status"], "superseded")
        self.assertEqual(l2["supersedes"], ["L-001"])
        self.assertEqual(lesson_store.validate_store(data), [])

        lesson_store.retire_lesson(self.store, "L-002", "Fixed in code.")
        data = lesson_store.load_store(self.store)
        self.assertEqual(data["lessons"][1]["status"], "retired")
        self.assertEqual(data["lessons"][1]["retire_reason"], "Fixed in code.")

    def test_rejects_tier_leak_and_circular_supersede(self) -> None:
        with self.assertRaises(ValueError):
            lesson_store.add_lesson(
                self.store,
                rule="Private note.",
                why="Must not leak.",
                tags=["private"],
                source_session="S-133",
                source_type="correction",
                privacy_tier="tier-1-personal-private",
            )

        lesson_store.add_lesson(
            self.store,
            rule="A",
            why="A",
            tags=["x"],
            source_session="S-133",
            source_type="correction",
        )
        lesson_store.add_lesson(
            self.store,
            rule="B",
            why="B",
            tags=["x"],
            source_session="S-133",
            source_type="correction",
            supersedes=["L-001"],
        )
        raw = json.loads(self.store.read_text(encoding="utf-8"))
        raw["lessons"][0]["supersedes"] = ["L-002"]
        errors = lesson_store.validate_store(raw)
        self.assertTrue(any("circular" in e for e in errors), errors)

    def test_query_include_common_federation(self) -> None:
        import contextlib
        import io

        priv_store = Path(self._tmp.name) / "priv-lessons.json"
        lesson_store.init_store(priv_store, "tier-1-personal-private")
        lesson_store.add_lesson(
            self.store,
            rule="Common tier-0 rule.",
            why="Shared across repos.",
            tags=["galileo"],
            source_session="S-161",
            source_type="method_trace",
            status="active",
        )
        lesson_store.add_lesson(
            priv_store,
            rule="Private local rule.",
            why="Local only.",
            tags=["galileo"],
            source_session="S-161",
            source_type="correction",
            status="active",
        )
        # Keep colliding L-001 IDs in both stores — neither must be dropped
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = lesson_store.main(
                [
                    "query",
                    "--store",
                    str(priv_store),
                    "--tags",
                    "galileo",
                    "--include-common",
                    "--common-store",
                    str(self.store),
                    "--json",
                ]
            )
        self.assertEqual(rc, 0)
        rows = json.loads(buf.getvalue())
        self.assertEqual(len(rows), 2)
        self.assertEqual([r["lesson_id"] for r in rows], ["L-001", "L-001"])
        self.assertEqual(rows[0]["rule"], "Private local rule.")
        self.assertEqual(rows[1]["rule"], "Common tier-0 rule.")
        self.assertEqual(rows[1]["_source"], "common")

        err_buf = io.StringIO()
        with contextlib.redirect_stderr(err_buf):
            rc_bad = lesson_store.main(
                [
                    "query",
                    "--store",
                    str(self.store),
                    "--include-common",
                    "--common-store",
                    str(priv_store),
                ]
            )
        self.assertNotEqual(rc_bad, 0)
        self.assertIn("refuses non-tier-0-public", err_buf.getvalue())

        miss_buf = io.StringIO()
        with contextlib.redirect_stderr(miss_buf):
            rc_miss = lesson_store.main(
                [
                    "query",
                    "--store",
                    str(self.store),
                    "--include-common",
                    "--common-store",
                    str(Path(self._tmp.name) / "missing.json"),
                ]
            )
        self.assertNotEqual(rc_miss, 0)
        self.assertIn("not found", miss_buf.getvalue())


if __name__ == "__main__":
    unittest.main()
