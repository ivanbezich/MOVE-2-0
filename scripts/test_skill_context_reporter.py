#!/usr/bin/env python3
"""Unit tests for scripts/skill_context_reporter.py."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import skill_context_reporter as scr  # noqa: E402


class TestSkillContextReporter(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_dir = Path(self._tmp.name)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _run_cli(self, argv: list[str]) -> tuple[int, str, str]:
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
            rc = scr.main(argv)
        return rc, out_buf.getvalue(), err_buf.getvalue()

    def test_measure_and_rank_skills_with_local_refs_only(self) -> None:
        small = self.tmp_dir / "alpha"
        small.mkdir()
        (small / "SKILL.md").write_text(
            "---\nname: alpha\ndescription: Small skill.\n---\n# Alpha\nSee [ext](https://example.com/a.md).\n",
            encoding="utf-8",
        )

        big = self.tmp_dir / "beta"
        refs = big / "references"
        refs.mkdir(parents=True)
        (refs / "guide.md").write_text("X" * 400, encoding="utf-8")
        (big / "SKILL.md").write_text(
            "---\nname: beta\ndescription: Larger skill.\n---\n# Beta\nSee [guide](references/guide.md) and [outside](../alpha/SKILL.md).\n",
            encoding="utf-8",
        )

        rc, out, err = self._run_cli(
            ["--skills-dir", str(self.tmp_dir), "--format", "json", "--line-threshold", "4"]
        )
        self.assertEqual(rc, 0, msg=err)
        payload = json.loads(out)
        self.assertEqual(payload["summary"]["skill_count"], 2)
        self.assertEqual([s["skill"] for s in payload["skills"]], ["beta", "alpha"])
        self.assertEqual(payload["skills"][0]["refs_count"], 1)
        self.assertEqual(payload["skills"][0]["refs_bytes"], 400)
        self.assertEqual(payload["skills"][1]["refs_count"], 0)
        self.assertEqual(
            payload["skills"][0]["reread_10t_tokens"],
            payload["skills"][0]["invoked_tokens"] * 10,
        )
        self.assertEqual(payload["summary"]["over_line_threshold"], ["beta", "alpha"])

    def test_markdown_top_and_fail_over_lines(self) -> None:
        skill = self.tmp_dir / "tall"
        skill.mkdir()
        (skill / "SKILL.md").write_text("\n".join(["line"] * 10) + "\n", encoding="utf-8")

        rc, out, _ = self._run_cli(
            [
                "--skills-dir",
                str(self.tmp_dir),
                "--format",
                "md",
                "--top",
                "1",
                "--line-threshold",
                "5",
                "--fail-over-lines",
            ]
        )
        self.assertEqual(rc, 1)
        self.assertIn("# MOVE Skill Context Report", out)
        self.assertIn("| `tall` | 10 |", out)

    def test_anchor_dedup_and_code_block_filtering(self) -> None:
        skill = self.tmp_dir / "gamma"
        refs = skill / "references"
        refs.mkdir(parents=True)
        (refs / "real.md").write_text("A" * 100, encoding="utf-8")
        (refs / "ignored.md").write_text("B" * 100, encoding="utf-8")
        (skill / "SKILL.md").write_text(
            "---\r\nname: gamma\r\ndescription: CRLF test.\r\n---\r\n"
            "# Gamma\r\n"
            "See [a](references/real.md#sec1) and [b](references/real.md?v=1).\r\n"
            "Inline `[skip](references/ignored.md)`.\r\n"
            "```md\r\n[skip2](references/ignored.md)\r\n```\r\n",
            encoding="utf-8",
            newline="",
        )
        rc, out, err = self._run_cli(["--skills-dir", str(self.tmp_dir), "--format", "json"])
        self.assertEqual(rc, 0, msg=err)
        row = json.loads(out)["skills"][0]
        self.assertEqual(row["refs_count"], 1)
        self.assertEqual(row["refs_bytes"], 100)
        self.assertGreater(row["passive_bytes"], len("name: gamma\r\ndescription: CRLF test."))

    def test_boundaries_and_error_cases(self) -> None:
        self.assertEqual(scr.estimate_tokens(0), 0)
        self.assertEqual(scr.estimate_tokens(1), 1)
        self.assertEqual(scr.estimate_tokens(4), 1)
        self.assertEqual(scr.estimate_tokens(5), 2)

        # Missing directory exits 1
        rc_miss, _, err_miss = self._run_cli(["--skills-dir", str(self.tmp_dir / "missing")])
        self.assertEqual(rc_miss, 1)
        self.assertIn("ERROR:", err_miss)

        # No-frontmatter skill at exact boundary passes --fail-over-lines, --top 1 truncates
        for name in ("one", "two"):
            sdir = self.tmp_dir / name
            sdir.mkdir()
            (sdir / "SKILL.md").write_text("\n".join(["x"] * 5) + "\n", encoding="utf-8")

        rc_eq, out_eq, err_eq = self._run_cli(
            [
                "--skills-dir",
                str(self.tmp_dir),
                "--format",
                "md",
                "--top",
                "1",
                "--line-threshold",
                "5",
                "--fail-over-lines",
            ]
        )
        self.assertEqual(rc_eq, 0, msg=err_eq)
        self.assertEqual(out_eq.count("| `"), 1)

        # Negative bounds rejected by argparse
        for bad_args in (["--top", "-1"], ["--line-threshold", "-5"]):
            with self.assertRaises(SystemExit):
                self._run_cli(["--skills-dir", str(self.tmp_dir), *bad_args])


if __name__ == "__main__":
    unittest.main()
