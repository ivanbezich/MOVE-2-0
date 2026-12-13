#!/usr/bin/env python3
"""Unit tests for grounded-citations/scripts/sources.py."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources  # noqa: E402


class SourcesTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.tmp_path = Path(self.tmp.name)
        self.ledger = self.tmp_path / "ledger.json"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_resolve_ledger_path_precedence(self) -> None:
        explicit = sources.resolve_ledger_path(str(self.ledger))
        self.assertEqual(explicit, self.ledger)

        with mock.patch.dict(
            os.environ,
            {
                "MOVE_CITATION_LEDGER": str(self.tmp_path / "move.json"),
                "HERMES_CITATION_LEDGER": str(self.tmp_path / "hermes.json"),
            },
            clear=False,
        ):
            self.assertEqual(sources.resolve_ledger_path(), self.tmp_path / "move.json")

        with mock.patch.dict(
            os.environ,
            {"HERMES_CITATION_LEDGER": str(self.tmp_path / "hermes.json")},
            clear=False,
        ):
            env_copy = dict(os.environ)
            env_copy.pop("MOVE_CITATION_LEDGER", None)
            with mock.patch.dict(os.environ, env_copy, clear=True):
                self.assertEqual(sources.resolve_ledger_path(), self.tmp_path / "hermes.json")

        env_no_ledgers = {
            k: v
            for k, v in os.environ.items()
            if k not in ("MOVE_CITATION_LEDGER", "HERMES_CITATION_LEDGER")
        }
        with mock.patch.dict(os.environ, env_no_ledgers, clear=True):
            default_path = sources.resolve_ledger_path()
            self.assertEqual(
                default_path, Path.home() / ".cache" / "move-citations" / "ledger.json"
            )

    def test_reset_add_normalization_and_idempotency(self) -> None:
        rc = sources.main(["--ledger", str(self.ledger), "reset"])
        self.assertEqual(rc, 0)

        entries1 = sources.add_sources(
            self.ledger, ["https://example.com/a/#section"], title="Example A"
        )
        entries2 = sources.add_sources(self.ledger, ["https://example.com/a/"])
        entries3 = sources.add_sources(self.ledger, ["https://example.com/b?x=1"])

        self.assertEqual(entries1[0]["id"], 1)
        self.assertEqual(entries2[0]["id"], 1)
        self.assertEqual(entries2[0]["url"], "https://example.com/a")
        self.assertEqual(entries2[0]["title"], "Example A")
        self.assertEqual(entries3[0]["id"], 2)

    def test_ingest_from_json(self) -> None:
        payload_file = self.tmp_path / "results.json"
        payload_file.write_text(
            json.dumps(
                {
                    "data": {
                        "web": [
                            {"url": "https://example.org/doc1", "title": "Doc 1"},
                            {"link": "https://example.org/doc1/", "name": "Dup"},
                            {"source_url": "https://example.org/doc2", "title": "Doc 2"},
                        ]
                    }
                }
            ),
            encoding="utf-8",
        )
        rc = sources.main(["--ledger", str(self.ledger), "ingest", str(payload_file)])
        self.assertEqual(rc, 0)
        data = sources.load_ledger(self.ledger)
        self.assertEqual(len(data["sources"]), 2)
        self.assertEqual(data["sources"][0]["title"], "Doc 1")
        self.assertEqual(data["sources"][1]["url"], "https://example.org/doc2")

    def test_quote_verbatim_pass_and_paraphrase_reject(self) -> None:
        sources.add_sources(self.ledger, ["https://example.com/ice"], title="Ice Facts")
        page = self.tmp_path / "page.txt"
        page.write_text(
            "In physics, _[ice](https://example.com/w)_ floats because it is less dense than liquid water.",
            encoding="utf-8",
        )
        rc = sources.main(
            [
                "--ledger",
                str(self.ledger),
                "quote",
                "1",
                "--text",
                "ice floats because it is less dense than liquid water",
                "--from",
                str(page),
            ]
        )
        self.assertEqual(rc, 0)

        with self.assertRaises(SystemExit):
            sources.attach_quote(
                self.ledger,
                1,
                "frozen water rises above liquid water",
                page.read_text(encoding="utf-8"),
            )

    def test_render_replace_and_verify_gates(self) -> None:
        sources.add_sources(self.ledger, ["https://example.com/one"], title="One")
        page = self.tmp_path / "one.txt"
        page.write_text("Deterministic ledgers prevent fabricated source URLs.", encoding="utf-8")
        sources.attach_quote(
            self.ledger,
            1,
            "Deterministic ledgers prevent fabricated source URLs.",
            page.read_text(encoding="utf-8"),
        )

        draft = self.tmp_path / "draft.md"
        draft.write_text(
            "# Report\n\n"
            "Deterministic ledgers prevent fabricated source URLs.[1]\n"
            "This extra note has model context.[unverified]\n",
            encoding="utf-8",
        )

        # Fails before Sources block is rendered
        code_no_block, errs_no_block, _ = sources.verify_draft(
            draft, sources.load_ledger(self.ledger)["sources"]
        )
        self.assertEqual(code_no_block, 1)
        self.assertTrue(any("no `Sources:` block" in e for e in errs_no_block))

        # Render evidence block in place
        rc_render = sources.main(
            [
                "--ledger",
                str(self.ledger),
                "render",
                "--style",
                "evidence",
                "--replace-in",
                str(draft),
            ]
        )
        self.assertEqual(rc_render, 0)
        rendered_text = draft.read_text(encoding="utf-8")
        self.assertIn("## Sources", rendered_text)
        self.assertIn("https://example.com/one", rendered_text)

        # Strict + evidence + min-coverage passes
        code_ok, errs_ok, _ = sources.verify_draft(
            draft,
            sources.load_ledger(self.ledger)["sources"],
            strict=True,
            min_coverage=1.0,
            require_evidence=True,
        )
        self.assertEqual(code_ok, 0, errs_ok)

        # Unknown citation fails
        bad_draft = self.tmp_path / "bad.md"
        bad_draft.write_text(
            "Hallucinated reference appears here.[9]\n\n## Sources\n\n[9] https://bad.invalid\n",
            encoding="utf-8",
        )
        code_bad, errs_bad, _ = sources.verify_draft(
            bad_draft, sources.load_ledger(self.ledger)["sources"]
        )
        self.assertEqual(code_bad, 1)
        self.assertTrue(any("not in the ledger" in e for e in errs_bad))


if __name__ == "__main__":
    unittest.main()
