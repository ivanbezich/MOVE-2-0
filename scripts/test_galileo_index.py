#!/usr/bin/env python3
"""Unit tests for GALILEO Knowledge Index R0 CLI and schemas (zero live Drive calls)."""

from __future__ import annotations

import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

import jsonschema
import yaml

SCRIPTS_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPTS_DIR.parent
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import galileo_index  # noqa: E402


class TestGalileoIndex(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.tmp_dir = Path(self._tmp.name)
        self.index_path = self.tmp_dir / "galileo-index.json"
        self.index_path.write_text(
            json.dumps(
                {
                    "schema_version": "1.0.0",
                    "workspace_id": "test-ws",
                    "index_privacy_tier": "tier-0-public",
                    "updated_at": "2026-12-12T00:00:00Z",
                    "entries": [],
                },
                indent=2,
            ),
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _run_cli(self, argv: list[str]) -> tuple[int, str, str]:
        out_buf = io.StringIO()
        err_buf = io.StringIO()
        with contextlib.redirect_stdout(out_buf), contextlib.redirect_stderr(err_buf):
            rc = galileo_index.main(argv)
        return rc, out_buf.getvalue(), err_buf.getvalue()

    def test_seed_index_is_valid(self) -> None:
        seed_path = REPO_ROOT / "docs" / "knowledge" / "galileo-index.json"
        rc, out, err = self._run_cli(["validate", "--index", str(seed_path)])
        self.assertEqual(rc, 0, msg=err)
        self.assertIn("VALID:", out)

    def test_add_valid_entries_and_query(self) -> None:
        rc, _, err = self._run_cli(
            [
                "add-entry",
                "--index",
                str(self.index_path),
                "--entry-id",
                "gdrive-spec-01",
                "--source-type",
                "gdrive_file",
                "--privacy-tier",
                "tier-0-public",
                "--title",
                "MOVE Architecture Spec PDF",
                "--accessed-date",
                "2026-12-12",
                "--verified-excerpt",
                "All repos remain independent siblings with zero nested .git.",
                "--added-by-permission",
                "file_approved_finding",
                "--drive-file-id",
                "1AbCDefGhIjKlMnOpQrStUvWxYz",
                "--drive-folder-tier",
                "tier-0-public",
                "--tags",
                "architecture,spec",
            ]
        )
        self.assertEqual(rc, 0, msg=err)

        rc, _, err = self._run_cli(
            [
                "add-entry",
                "--index",
                str(self.index_path),
                "--entry-id",
                "web-ref-01",
                "--source-type",
                "web_reference",
                "--privacy-tier",
                "tier-0-public",
                "--title",
                "JSON Schema 2020-12 Spec",
                "--accessed-date",
                "2026-12-12",
                "--verified-excerpt",
                "JSON Schema Draft 2020-12 defines if/then conditional subschemas.",
                "--added-by-permission",
                "return_report",
                "--url",
                "https://json-schema.org/draft/2020-12/json-schema-core",
                "--tags",
                "schema",
            ]
        )
        self.assertEqual(rc, 0, msg=err)

        rc, _, err = self._run_cli(
            [
                "add-entry",
                "--index",
                str(self.index_path),
                "--entry-id",
                "repo-charter-01",
                "--source-type",
                "repo_doc",
                "--privacy-tier",
                "tier-0-public",
                "--title",
                "GALILEO Charter",
                "--accessed-date",
                "2026-12-12",
                "--verified-excerpt",
                "GALILEO operates under the 3-permission boundary.",
                "--added-by-permission",
                "return_report",
                "--repo-path",
                "governance/galileo-charter.md",
                "--tags",
                "governance",
            ]
        )
        self.assertEqual(rc, 0, msg=err)

        rc, out, err = self._run_cli(
            ["query", "--index", str(self.index_path), "--source-type", "gdrive_file"]
        )
        self.assertEqual(rc, 0, msg=err)
        rows = json.loads(out)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["drive_file_id"], "1AbCDefGhIjKlMnOpQrStUvWxYz")

    def test_reject_tier_leak_in_tier0_index(self) -> None:
        rc, _, err = self._run_cli(
            [
                "add-entry",
                "--index",
                str(self.index_path),
                "--entry-id",
                "private-leak-01",
                "--source-type",
                "repo_doc",
                "--privacy-tier",
                "tier-1-personal-private",
                "--title",
                "Private Note",
                "--accessed-date",
                "2026-12-12",
                "--verified-excerpt",
                "Private data should never enter tier-0.",
                "--repo-path",
                "profile/note.md",
            ]
        )
        self.assertNotEqual(rc, 0)
        self.assertIn("ERROR:", err)

    def test_reject_gdrive_without_file_id_and_http_url(self) -> None:
        rc, _, _ = self._run_cli(
            [
                "add-entry",
                "--index",
                str(self.index_path),
                "--entry-id",
                "missing-id",
                "--source-type",
                "gdrive_file",
                "--privacy-tier",
                "tier-0-public",
                "--title",
                "Missing Drive ID",
                "--accessed-date",
                "2026-12-12",
                "--verified-excerpt",
                "Some excerpt.",
                "--drive-folder-tier",
                "tier-0-public",
            ]
        )
        self.assertNotEqual(rc, 0)

        rc, _, _ = self._run_cli(
            [
                "add-entry",
                "--index",
                str(self.index_path),
                "--entry-id",
                "insecure-url",
                "--source-type",
                "web_reference",
                "--privacy-tier",
                "tier-0-public",
                "--title",
                "Insecure HTTP URL",
                "--accessed-date",
                "2026-12-12",
                "--verified-excerpt",
                "Some excerpt.",
                "--url",
                "http://example.com/spec",
            ]
        )
        self.assertNotEqual(rc, 0)

    def test_true_seeker_status_transitions_and_emit_packet(self) -> None:
        for eid in ("claim-a", "claim-b"):
            rc, _, err = self._run_cli(
                [
                    "add-entry",
                    "--index",
                    str(self.index_path),
                    "--entry-id",
                    eid,
                    "--source-type",
                    "repo_doc",
                    "--privacy-tier",
                    "tier-0-public",
                    "--title",
                    f"Source {eid}",
                    "--accessed-date",
                    "2026-12-12",
                    "--verified-excerpt",
                    f"Verified excerpt for {eid}.",
                    "--repo-path",
                    f"docs/{eid}.md",
                ]
            )
            self.assertEqual(rc, 0, msg=err)

        # Reject contradicted without contradicts[]
        rc, _, _ = self._run_cli(
            [
                "set-status",
                "--index",
                str(self.index_path),
                "--entry-id",
                "claim-a",
                "--status",
                "contradicted",
            ]
        )
        self.assertNotEqual(rc, 0)

        # Valid contradiction transition
        rc, _, err = self._run_cli(
            [
                "set-status",
                "--index",
                str(self.index_path),
                "--entry-id",
                "claim-a",
                "--status",
                "contradicted",
                "--contradicts",
                "claim-b",
                "--superseded-by",
                "claim-b",
                "--conflict-notes",
                "claim-b reflects updated v2.0 contract.",
            ]
        )
        self.assertEqual(rc, 0, msg=err)

        # Emit folio packet -> forces scriba_cert_required=True and captures conflicts
        rc, out, err = self._run_cli(
            [
                "emit-packet",
                "--index",
                str(self.index_path),
                "--packet-id",
                "pkt-folio-01",
                "--task-id",
                "OI-galileo-holon-gdrive-index",
                "--target-role",
                "folio",
                "--gaps",
                "Need final release tag",
            ]
        )
        self.assertEqual(rc, 0, msg=err)
        pkt = json.loads(out)
        self.assertTrue(pkt["scriba_cert_required"])
        self.assertEqual(pkt["privacy_tier"], "tier-0-public")
        self.assertEqual(pkt["status"], "needs_review")
        self.assertEqual(len(pkt["conflicts"]), 1)
        self.assertEqual(pkt["conflicts"][0]["entry_id"], "claim-a")

    def test_folio_rejects_tier1_index(self) -> None:
        priv_index = self.tmp_dir / "private-index.json"
        priv_index.write_text(
            json.dumps(
                {
                    "schema_version": "1.0.0",
                    "workspace_id": "ivan-bezich",
                    "index_privacy_tier": "tier-1-personal-private",
                    "updated_at": "2026-12-12T00:00:00Z",
                    "entries": [
                        {
                            "entry_id": "priv-01",
                            "source_type": "repo_doc",
                            "privacy_tier": "tier-1-personal-private",
                            "status": "verified",
                            "title": "Private Entry",
                            "accessed_date": "2026-12-12",
                            "verified_excerpt": "Private excerpt.",
                            "added_by_permission": "return_report",
                            "repo_path": "profile/private.md",
                        }
                    ],
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        rc, _, err = self._run_cli(
            [
                "emit-packet",
                "--index",
                str(priv_index),
                "--packet-id",
                "pkt-bad-folio",
                "--task-id",
                "T-01",
                "--target-role",
                "folio",
            ]
        )
        self.assertNotEqual(rc, 0)
        self.assertIn("folio", err)

    def test_folio_allows_tier0_entry_ids_from_mixed_index_without_privacy_tier_flag(self) -> None:
        mixed_index = self.tmp_dir / "mixed-index.json"
        mixed_index.write_text(
            json.dumps(
                {
                    "schema_version": "1.0.0",
                    "workspace_id": "ivan-bezich",
                    "index_privacy_tier": "tier-1-personal-private",
                    "updated_at": "2026-12-12T00:00:00Z",
                    "entries": [
                        {
                            "entry_id": "pub-01",
                            "source_type": "repo_doc",
                            "privacy_tier": "tier-0-public",
                            "status": "verified",
                            "title": "Public Entry",
                            "accessed_date": "2026-12-12",
                            "verified_excerpt": "Public excerpt.",
                            "added_by_permission": "return_report",
                            "repo_path": "README.md",
                        },
                        {
                            "entry_id": "priv-01",
                            "source_type": "repo_doc",
                            "privacy_tier": "tier-1-personal-private",
                            "status": "verified",
                            "title": "Private Entry",
                            "accessed_date": "2026-12-12",
                            "verified_excerpt": "Private excerpt.",
                            "added_by_permission": "return_report",
                            "repo_path": "profile/private.md",
                        },
                    ],
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        rc, out, err = self._run_cli(
            [
                "emit-packet",
                "--index",
                str(mixed_index),
                "--packet-id",
                "pkt-mixed-folio-ok",
                "--task-id",
                "T-02",
                "--target-role",
                "folio",
                "--entry-ids",
                "pub-01",
            ]
        )
        self.assertEqual(rc, 0, msg=err)
        packet = json.loads(out)
        self.assertEqual(packet["privacy_tier"], "tier-0-public")
        self.assertTrue(packet["scriba_cert_required"])
        self.assertEqual([c["entry_id"] for c in packet["citations"]], ["pub-01"])

        rc_bad, _, err_bad = self._run_cli(
            [
                "emit-packet",
                "--index",
                str(mixed_index),
                "--packet-id",
                "pkt-mixed-folio-bad",
                "--task-id",
                "T-02",
                "--target-role",
                "folio",
                "--entry-ids",
                "pub-01,priv-01",
            ]
        )
        self.assertNotEqual(rc_bad, 0)
        self.assertIn("folio", err_bad)

    def test_workspace_schema_placeholders(self) -> None:
        ws_schema = json.loads(
            (REPO_ROOT / "config" / "schema" / "workspace.schema.json").read_text(encoding="utf-8")
        )
        for rel in (
            "workspaces/_template/workspace.yaml",
            "workspaces/descriptors/ivan-bezich.yaml",
        ):
            data = yaml.safe_load((REPO_ROOT / rel).read_text(encoding="utf-8"))
            jsonschema.validate(instance=data, schema=ws_schema)
            self.assertIn("knowledge_index", data)

        bad_ws = yaml.safe_load(
            (REPO_ROOT / "workspaces" / "descriptors" / "ivan-bezich.yaml").read_text(
                encoding="utf-8"
            )
        )
        bad_ws["knowledge_index"]["drive_folders"]["tier0_public"] = "1LiteralDriveIdNotAllowed"
        with self.assertRaises(jsonschema.ValidationError):
            jsonschema.validate(instance=bad_ws, schema=ws_schema)


if __name__ == "__main__":
    unittest.main()
