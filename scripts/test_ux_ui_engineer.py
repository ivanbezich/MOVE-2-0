"""Unit tests for cap-ux-ui-engineer skill contracts and vendored deterministic lookup."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path


MOVE_ROOT = Path(__file__).resolve().parent.parent
SKILL_DIR = MOVE_ROOT / "capabilities" / "skills" / "ux-ui-engineer"
SKILL_MD = SKILL_DIR / "SKILL.md"
SEARCH_PY = SKILL_DIR / "scripts" / "search.py"


class TestUxUiEngineer(unittest.TestCase):
    def test_skill_md_line_budget_and_frontmatter(self) -> None:
        self.assertTrue(SKILL_MD.is_file(), f"Missing {SKILL_MD}")
        text = SKILL_MD.read_text(encoding="utf-8")
        lines = text.splitlines()
        self.assertLess(len(lines), 150, f"SKILL.md must be <150 lines, got {len(lines)}")
        self.assertIn("capability_id: cap-ux-ui-engineer", text)
        self.assertIn("privacy_tier: tier-0-public", text)
        self.assertIn("zero personal-intelligence dependency", text)

    def test_references_and_license_present(self) -> None:
        self.assertTrue((SKILL_DIR / "references" / "craft-and-critique.md").is_file())
        self.assertTrue((SKILL_DIR / "references" / "memory-and-handoff.md").is_file())
        self.assertTrue((SKILL_DIR / "references" / "LICENSE-MIT-ui-ux-pro-max.txt").is_file())

    def test_search_cli_design_system_smoke(self) -> None:
        self.assertTrue(SEARCH_PY.is_file(), f"Missing {SEARCH_PY}")
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SEARCH_PY),
                "developer mission control dashboard dark",
                "--design-system",
                "-p",
                "SyncTower",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("SyncTower", proc.stdout)

    def test_search_cli_dtcg_tokens_json(self) -> None:
        proc = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SEARCH_PY),
                "developer mission control dashboard dark",
                "--design-system",
                "--tokens",
                "dtcg",
                "-p",
                "SyncTower",
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertIn("$schema", payload)
        self.assertIn("color", payload)
        first_color = next(iter(payload["color"].values()))
        self.assertIn("$value", first_color)
        self.assertIn("$type", first_color)


if __name__ == "__main__":
    unittest.main()
