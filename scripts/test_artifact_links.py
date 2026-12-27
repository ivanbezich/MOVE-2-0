#!/usr/bin/env python3
"""Unit tests for scripts/artifact_links.py."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import artifact_links as al  # noqa: E402


class TestArtifactLinks(unittest.TestCase):
    def test_eligibility_matches_allowed_roots_and_suffixes(self) -> None:
        self.assertTrue(al.is_sync_tower_draft_eligible("workbench/active/note.md"))
        self.assertTrue(al.is_sync_tower_draft_eligible("docs/blueprints/BLUEPRINT_X.md"))
        self.assertTrue(al.is_sync_tower_draft_eligible("docs/architecture/ARCH.md"))
        self.assertTrue(al.is_sync_tower_draft_eligible("docs/reference/REF.yaml"))
        self.assertTrue(al.is_sync_tower_draft_eligible("docs/knowledge/galileo-index.json"))
        self.assertTrue(al.is_sync_tower_draft_eligible("continuity/receipts/RECEIPT_X.md"))

        self.assertFalse(al.is_sync_tower_draft_eligible("docs/other/BLOCKED.md"))
        self.assertFalse(al.is_sync_tower_draft_eligible(".env"))
        self.assertFalse(al.is_sync_tower_draft_eligible("profile/soul.md"))
        self.assertFalse(al.is_sync_tower_draft_eligible("docs/blueprints/../../.env"))
        self.assertFalse(al.is_sync_tower_draft_eligible("docs/reference/binary.bin"))
        self.assertFalse(al.is_sync_tower_draft_eligible("/abs/path.md"))
        self.assertFalse(al.is_sync_tower_draft_eligible("C:\\src\\move\\docs\\blueprints\\a.md"))

    def test_format_includes_sync_tower_url_only_when_reachable_and_eligible(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            doc = root / "docs" / "architecture" / "GUIDE.md"
            doc.parent.mkdir(parents=True, exist_ok=True)
            doc.write_text("# Guide\n", encoding="utf-8")

            online = al.format_artifact_links(
                "docs\\architecture\\GUIDE.md",
                repo_root=root,
                sync_tower_reachable=True,
            )
            self.assertEqual(online["rel_path"], "docs/architecture/GUIDE.md")
            self.assertTrue(online["file_uri"].startswith("file:///"))
            self.assertEqual(
                online["sync_tower_url"],
                "http://127.0.0.1:8787/?tab=drafts&draft=docs/architecture/GUIDE.md",
            )
            self.assertIn("[Preview in Sync-Tower]", online["markdown"])

            offline = al.format_artifact_links(
                "docs/architecture/GUIDE.md",
                repo_root=root,
                sync_tower_reachable=False,
            )
            self.assertIsNone(offline["sync_tower_url"])
            self.assertNotIn("127.0.0.1:8787", offline["markdown"])
            self.assertIn("`docs/architecture/GUIDE.md`", offline["markdown"])

            blocked = al.format_artifact_links(
                ".env",
                repo_root=root,
                sync_tower_reachable=True,
            )
            self.assertFalse(blocked["sync_tower_eligible"])
            self.assertIsNone(blocked["sync_tower_url"])
            self.assertNotIn("127.0.0.1:8787", blocked["markdown"])


if __name__ == "__main__":
    unittest.main()
