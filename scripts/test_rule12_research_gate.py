#!/usr/bin/env python3
"""Unit tests for Rule 12 pre-design research gate enforcement in verify_move_contracts.py."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from verify_move_contracts import (  # noqa: E402
    LEGACY_BLUEPRINTS_NO_RESEARCH_GATE,
    check_rule12_research_gate,
)


class Rule12ResearchGateTests(unittest.TestCase):
    def _write_bp(self, root: Path, name: str, frontmatter: str) -> Path:
        bp_dir = root / "docs" / "blueprints"
        bp_dir.mkdir(parents=True, exist_ok=True)
        bp_path = bp_dir / name
        bp_path.write_text(f"---\n{frontmatter.strip()}\n---\n\n# Blueprint\n", encoding="utf-8")
        return bp_path

    def test_valid_workbench_research_ref_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_bp(
                root,
                "BLUEPRINT_OI-test-workbench.md",
                """
corestream_state:
  item_id: "OI-test-workbench"
  research_ref: "workbench/active/RESEARCH_OI-test-workbench.md"
""",
            )
            errors: list[str] = []
            check_rule12_research_gate(root, errors)
            self.assertEqual(errors, [])

    def test_valid_tracked_docs_spike_ref_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spike_file = root / "docs" / "knowledge" / "SPIKE_test.md"
            spike_file.parent.mkdir(parents=True, exist_ok=True)
            spike_file.write_text("# Spike\n", encoding="utf-8")
            self._write_bp(
                root,
                "BLUEPRINT_OI-test-tracked.md",
                """
corestream_state:
  item_id: "OI-test-tracked"
  spike_ref: "docs/knowledge/SPIKE_test.md"
""",
            )
            errors: list[str] = []
            check_rule12_research_gate(root, errors)
            self.assertEqual(errors, [])

    def test_missing_tracked_docs_file_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_bp(
                root,
                "BLUEPRINT_OI-test-missing-file.md",
                """
corestream_state:
  item_id: "OI-test-missing-file"
  research_ref: "docs/knowledge/DOES_NOT_EXIST.md"
""",
            )
            errors: list[str] = []
            check_rule12_research_gate(root, errors)
            self.assertEqual(len(errors), 1)
            self.assertIn("does not exist on disk", errors[0])

    def test_absolute_path_and_traversal_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_bp(
                root,
                "BLUEPRINT_OI-test-abs.md",
                """
corestream_state:
  research_ref: "C:/Users/ivan/research.md"
""",
            )
            self._write_bp(
                root,
                "BLUEPRINT_OI-test-traversal.md",
                """
corestream_state:
  spike_ref: "../outside/spike.md"
""",
            )
            errors: list[str] = []
            check_rule12_research_gate(root, errors)
            self.assertEqual(len(errors), 2)
            self.assertTrue(all("repo-relative path without '..'" in err for err in errors))

    def test_unverified_stamp_with_reason_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_bp(
                root,
                "BLUEPRINT_OI-test-unverified-inline.md",
                """
corestream_state:
  research_status: "UNVERIFIED — EXTERNAL RESEARCH SKIPPED: offline environment"
""",
            )
            self._write_bp(
                root,
                "BLUEPRINT_OI-test-unverified-ascii.md",
                """
research_waiver: "UNVERIFIED - EXTERNAL RESEARCH SKIPPED"
research_waiver_reason: "Local-only hotfix with no external API surface"
""",
            )
            errors: list[str] = []
            check_rule12_research_gate(root, errors)
            self.assertEqual(errors, [])

    def test_unverified_stamp_without_reason_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_bp(
                root,
                "BLUEPRINT_OI-test-unverified-empty.md",
                """
corestream_state:
  research_status: "UNVERIFIED — EXTERNAL RESEARCH SKIPPED"
""",
            )
            errors: list[str] = []
            check_rule12_research_gate(root, errors)
            self.assertEqual(len(errors), 1)
            self.assertIn("non-empty reason", errors[0])

    def test_placeholder_or_missing_both_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_bp(
                root,
                "BLUEPRINT_OI-test-placeholder.md",
                """
corestream_state:
  research_ref: "TBD"
""",
            )
            self._write_bp(
                root,
                "BLUEPRINT_OI-test-missing-both.md",
                """
corestream_state:
  item_id: "OI-test-missing-both"
""",
            )
            errors: list[str] = []
            check_rule12_research_gate(root, errors)
            self.assertEqual(len(errors), 2)

    def test_grandfathered_legacy_blueprint_passes(self) -> None:
        legacy_name = sorted(LEGACY_BLUEPRINTS_NO_RESEARCH_GATE)[0]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._write_bp(
                root,
                legacy_name,
                """
corestream_state:
  item_id: "legacy"
""",
            )
            errors: list[str] = []
            check_rule12_research_gate(root, errors)
            self.assertEqual(errors, [])

    def test_live_repo_rule12_passes(self) -> None:
        errors: list[str] = []
        check_rule12_research_gate(REPO_ROOT, errors)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
