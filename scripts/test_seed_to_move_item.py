"""Stdlib unittest suite for scripts/seed_to_move_item.py."""

from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "seed_to_move_item.py"

SAMPLE_PUBLIC_BRIEF = """# Promotion Brief — SEED-042: Operations Intake Glidepath

> **Promoted On:** 2026-12-27  
> **Target Holon:** `move`  
> **Canonical Target URI:** `move:OI-ops-intake-glidepath`  
> **Kind:** `architecture` | **Spark:** `pain` | **Priority:** `high`  
> **Work Mode:** `continuous` | **Horizon:** `next` | **Roadmap Ref:** `ops-glidepath-intake` | **Appetite:** `s`  
> **Author / Attribution:** Ivan Bezich  

```yaml
corestream_state:
  item_id: "SEED-042"
  phase: "ORGANIZE"
  subsystem: "COREpulse"  # plain-language: allow-code
  gate_status: "AWAITING_GATE_2"
  privacy_tier: "tier-0-public"
  active_agent: "unassigned"
  artifact_pointer: "briefs/PROMOTION_BRIEF_SEED-042.md"
```
"""


class SeedToMoveItemTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_continuous_public_brief_maps_to_ops_glidepath(self) -> None:
        brief = self.tmp / "PROMOTION_BRIEF_SEED-042.md"
        brief.write_text(SAMPLE_PUBLIC_BRIEF, encoding="utf-8")
        res = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPT),
                "--brief",
                str(brief),
                "--item-id",
                "OI-ops-intake-glidepath",
                "--dry-run",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("item_id: OI-ops-intake-glidepath", res.stdout)
        self.assertIn("priority: P1-high", res.stdout)
        self.assertIn("appetite: s", res.stdout)
        self.assertIn("track: ops", res.stdout)
        self.assertIn("glidepath_ref: 'ops-glidepath-intake'", res.stdout)
        self.assertIn("gate_status: GATE_1_APPROVED", res.stdout)

    def test_project_milestone_brief_maps_to_sprint_milestone(self) -> None:
        brief = self.tmp / "PROMOTION_BRIEF_SEED-043.md"
        brief.write_text(
            SAMPLE_PUBLIC_BRIEF.replace("`continuous`", "`project`").replace(
                "`ops-glidepath-intake`", "`M16`"
            ),
            encoding="utf-8",
        )
        out_yaml = self.tmp / "OI-sprint-item.yaml"
        res = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPT),
                "--brief",
                str(brief),
                "--item-id",
                "OI-sprint-item",
                "--out",
                str(out_yaml),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        content = out_yaml.read_text(encoding="utf-8")
        self.assertIn("track: sprint", content)
        self.assertIn("milestone_id: M16", content)

    def test_privacy_fail_closed_blocks_tier1_into_tier0(self) -> None:
        brief = self.tmp / "PROMOTION_BRIEF_SEED-044.md"
        brief.write_text(
            SAMPLE_PUBLIC_BRIEF.replace("tier-0-public", "tier-1-personal-private"),
            encoding="utf-8",
        )
        res = subprocess.run(
            [
                sys.executable,
                "-B",
                str(SCRIPT),
                "--brief",
                str(brief),
                "--item-id",
                "OI-private-leak",
                "--workspace-privacy",
                "tier-0-public",
                "--dry-run",
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertNotEqual(res.returncode, 0)
        self.assertIn("PRIVACY BOUNDARY BLOCKED", res.stderr)


if __name__ == "__main__":
    unittest.main()
