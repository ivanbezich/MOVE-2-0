"""Unit tests for scripts/lint_plain_language.py."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import yaml

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import lint_plain_language as lpl


def _seed_glossary(root: Path) -> None:
    gov = root / "governance"
    gov.mkdir(parents=True, exist_ok=True)
    data = {
        "version": "1.0.0",
        "entries": [
            {"code": "DEC-06", "plain_name": "Independent Implementation Review"},  # plain-language: allow-code
            {"code": "LAW-01", "plain_name": "Human Gate Approval Authority"},  # plain-language: allow-code
            {"code": "009", "plain_name": "Harness-Owned Model Routing"},  # plain-language: allow-code
            {"code": "R0-R4", "plain_name": "Execution Tiers"},  # plain-language: allow-code
            {"code": "OI-*", "plain_name": "Mission Control Work Item"},
            {"code": "COREspark / COREpump", "plain_name": "Ideation / Implementation"},  # plain-language: allow-code
        ],
    }
    (gov / "plain-language-glossary.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")


class TestLintPlainLanguage(unittest.TestCase):
    def test_flags_prose_and_skips_code_blocks_and_allow_marker(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_glossary(root)
            sample = root / "AGENTS.md"
            sample.write_text(
                "\n".join([
                    "# Rules",
                    "Require DEC-06 and LAW-01 before closing.",  # plain-language: allow-code
                    "Per 009 and R0 checks, keep OI-123 intact.",  # plain-language: allow-code
                    "Use COREpump for build.",  # plain-language: allow-code
                    "```",
                    "DEC-06 inside fence should be skipped",  # plain-language: allow-code
                    "```",
                    "Inline `DEC-06` in Markdown should be skipped.",  # plain-language: allow-code
                    "Intentional DEC-06 example <!-- plain-language: allow-code -->",
                ]),
                encoding="utf-8",
            )
            res = lpl.scan_workspace(root, ["AGENTS.md"])
            matches = [f["match"] for f in res["findings"]]
            self.assertEqual(matches, ["DEC-06", "LAW-01", "009", "R0", "COREpump"])  # plain-language: allow-code

    def test_skips_venv_and_glossary(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_glossary(root)
            venv_file = root / "apps" / ".venv" / "lib" / "bad.py"
            venv_file.parent.mkdir(parents=True, exist_ok=True)
            venv_file.write_text("# DEC-06\n", encoding="utf-8")  # plain-language: allow-code
            res = lpl.scan_workspace(root, ["apps", "governance"])
            self.assertEqual(res["total_findings"], 0)

    def test_flags_ui_tsx_labels(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_glossary(root)
            tsx = root / "apps" / "Board.tsx"
            tsx.parent.mkdir(parents=True, exist_ok=True)
            tsx.write_text('<span>DEC-06 Ready</span>\n', encoding="utf-8")  # plain-language: allow-code
            res = lpl.scan_workspace(root, ["apps"])
            self.assertEqual(res["total_findings"], 1)
            self.assertEqual(res["findings"][0]["suggestion"], "Independent Implementation Review")

    def test_deprecated_skip_scoped_to_schema_json_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_glossary(root)
            schema = root / "config" / "schema" / "demo.schema.json"
            schema.parent.mkdir(parents=True, exist_ok=True)
            schema.write_text(
                '{\n  "properties": {\n'
                '    "dec06_violations": { "type": "array", "deprecated": true },\n'  # plain-language: allow-code
                '    "bad_prop": { "type": "string", "description": "Violates LAW-01" }\n'  # plain-language: allow-code
                '  }\n}\n',
                encoding="utf-8",
            )
            non_schema = root / "config" / "other.json"
            non_schema.write_text(
                '{"deprecated": true, "note": "Contains LAW-01"}\n',  # plain-language: allow-code
                encoding="utf-8",
            )
            res = lpl.scan_workspace(root, ["config"])
            self.assertEqual(res["total_findings"], 2)
            files = sorted(f["file"] for f in res["findings"])
            self.assertEqual(files, ["config/other.json", "config/schema/demo.schema.json"])

    def test_flags_underscore_suffixed_dec06_token(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_glossary(root)
            py = root / "scripts" / "sample.py"
            py.parent.mkdir(parents=True, exist_ok=True)
            py.write_text('MSG = "DEC_06_VIOLATION: nope"\n', encoding="utf-8")  # plain-language: allow-code
            res = lpl.scan_workspace(root, ["scripts"])
            self.assertEqual(res["total_findings"], 1)
            self.assertEqual(res["findings"][0]["match"], "DEC_06_VIOLATION")  # plain-language: allow-code

    def test_skips_worktrees_and_node_modules_dirs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            _seed_glossary(root)
            wt_file = root / ".worktrees" / "sub" / "AGENTS.md"
            wt_file.parent.mkdir(parents=True, exist_ok=True)
            wt_file.write_text("DEC-06 in linked worktree\n", encoding="utf-8")  # plain-language: allow-code
            nm_file = root / "apps" / "node_modules" / "pkg" / "index.js"
            nm_file.parent.mkdir(parents=True, exist_ok=True)
            nm_file.write_text("// LAW-01\n", encoding="utf-8")  # plain-language: allow-code
            res = lpl.scan_workspace(root, [".worktrees", "apps"])
            self.assertEqual(res["total_findings"], 0)


if __name__ == "__main__":
    unittest.main()
