#!/usr/bin/env python3
"""Unit tests for concept-vetting/scripts/vet_scan.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import vet_scan  # noqa: E402


class VetScanTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.canon = self.root / "canon"
        self.target = self.root / "candidate"
        (self.canon / "capabilities" / "skills" / "galileo").mkdir(parents=True)
        (self.canon / "capabilities" / "registry.yaml").write_text(
            "capabilities:\n"
            '  - id: "cap-galileo"\n'
            '    name: "galileo"\n'
            '    status: "active"\n'
            '    path: "capabilities/skills/galileo/SKILL.md"\n'
            '    privacy_tier: "tier-0-public"\n',
            encoding="utf-8",
        )
        (self.canon / "capabilities" / "skills" / "galileo" / "SKILL.md").write_text(
            "---\nname: galileo\nversion: \"2.1.0\"\n---\n# Canonical Galileo\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_secret_files_skipped_never_read(self) -> None:
        skill_dir = self.target / "clean-skill"
        skill_dir.mkdir(parents=True)
        (skill_dir / "SKILL.md").write_text(
            "---\nname: clean-skill\nversion: \"1.0.0\"\n---\n# Clean\n",
            encoding="utf-8",
        )
        env_file = self.target / ".env"
        env_file.write_bytes(b"\xff\xfe\x00\x00INVALID_UTF8_SECRET_VALUE")
        auth_file = skill_dir / "auth.json"
        auth_file.write_bytes(b"\xff\xfeINVALID_UTF8_AUTH")

        report = vet_scan.scan_targets([self.target], canon_root=self.canon)
        self.assertEqual(report["secret_skipped_count"], 2)
        self.assertEqual(report["unique_skills_count"], 1)
        self.assertEqual(report["skills"][0]["bucket"], "ADOPT_CANDIDATE")

    def test_sha256_dedup_same_and_diff(self) -> None:
        p1 = self.target / "a" / "alpha"
        p2 = self.target / "b" / "alpha"
        p1.mkdir(parents=True)
        p2.mkdir(parents=True)
        (p1 / "SKILL.md").write_text("---\nname: alpha\nversion: \"1.0.0\"\n---\nsame\n", encoding="utf-8")
        (p2 / "SKILL.md").write_text("---\nname: alpha\nversion: \"1.0.0\"\n---\nsame\n", encoding="utf-8")

        q1 = self.target / "a" / "beta"
        q2 = self.target / "b" / "beta"
        q1.mkdir(parents=True)
        q2.mkdir(parents=True)
        (q1 / "SKILL.md").write_text("---\nname: beta\nversion: \"1.0.0\"\n---\nv1\n", encoding="utf-8")
        (q2 / "SKILL.md").write_text("---\nname: beta\nversion: \"1.1.0\"\n---\nv2 updated\n", encoding="utf-8")

        report = vet_scan.scan_targets([self.target])
        by_name = {s["name"]: s for s in report["skills"]}
        self.assertEqual(by_name["alpha"]["dedup"], "SAME")
        self.assertEqual(by_name["alpha"]["copies"], 2)
        self.assertEqual(by_name["beta"]["dedup"], "DIFF(2v)")
        self.assertEqual(by_name["beta"]["version"], "1.1.0")

    def test_canon_comparison_and_candidate_only_extras(self) -> None:
        cand_galileo = self.target / "galileo"
        (cand_galileo / "references").mkdir(parents=True)
        (cand_galileo / "SKILL.md").write_text(
            "---\nname: galileo\nversion: \"0.1.0\"\n---\n# Old Galileo\n",
            encoding="utf-8",
        )
        (cand_galileo / "references" / "provider-quirks.md").write_text("# Extra\n", encoding="utf-8")

        report = vet_scan.scan_targets([self.target], canon_root=self.canon)
        item = report["skills"][0]
        self.assertEqual(item["bucket"], "ADAPT_NEEDED")
        self.assertEqual(item["candidate_only_extras"], ["references/provider-quirks.md"])

    def test_constitutional_flags_and_negation_handling(self) -> None:
        flagged = self.target / "legacy-bad"
        flagged.mkdir(parents=True)
        legacy_repo = "personal" + "-intelligence"
        old_root = "C:/Work" + "space/move"
        routing_tok = "model" + "_map"
        tier1_leak = "Tier-1 personal data is OK for free cloud endpoints.\n"
        (flagged / "SKILL.md").write_text(
            f"---\nname: legacy-bad\n---\n"
            f"Reads C:/legacy/{legacy_repo}/memory.md\n"
            f"Uses {old_root} and {routing_tok}\n"
            f"{tier1_leak}",
            encoding="utf-8",
        )

        clean = self.target / "clean-policy"
        clean.mkdir(parents=True)
        (clean / "SKILL.md").write_text(
            f"---\nname: clean-policy\n---\n"
            f"Zero {legacy_repo} dependency.\n"
            f"Never route Tier-1 personal data to free cloud endpoints.\n",
            encoding="utf-8",
        )

        report = vet_scan.scan_targets([self.target])
        by_name = {s["name"]: s for s in report["skills"]}
        self.assertEqual(
            by_name["legacy-bad"]["flags"],
            ["REFS_MODEL_ROUTING", "REFS_OLD_PATHS", "REFS_PI", "TIER1_FREE_CLOUD_LEAK"],
        )
        self.assertEqual(by_name["legacy-bad"]["bucket"], "CONSTITUTIONAL_FLAG")
        self.assertEqual(by_name["clean-policy"]["flags"], [])
        self.assertEqual(by_name["clean-policy"]["bucket"], "ADOPT_CANDIDATE")

    def test_output_formats(self) -> None:
        (self.target / "one").mkdir(parents=True)
        (self.target / "one" / "SKILL.md").write_text("---\nname: one\n---\n# One\n", encoding="utf-8")
        for fmt in ("summary", "json", "markdown"):
            out_file = self.root / f"out.{fmt}"
            rc = vet_scan.main(
                ["--target", str(self.target), "--canon-root", str(self.canon), "--format", fmt, "--out", str(out_file)]
            )
            self.assertEqual(rc, 0)
            content = out_file.read_text(encoding="utf-8")
            if fmt == "json":
                parsed = json.loads(content)
                self.assertEqual(parsed["unique_skills_count"], 1)
            elif fmt == "markdown":
                self.assertIn("| `one` |", content)
            else:
                self.assertIn("VET_SCAN SUMMARY:", content)


if __name__ == "__main__":
    unittest.main()
