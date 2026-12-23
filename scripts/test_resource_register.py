#!/usr/bin/env python3
"""Unit tests for scripts/resource_register.py."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CLI = REPO_ROOT / "scripts" / "resource_register.py"


def run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-B", str(CLI), *args],
        capture_output=True,
        text=True,
        check=False,
    )


class ResourceRegisterTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.reg_path = Path(self._tmp.name) / "resources.json"

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_template_is_valid(self) -> None:
        template = REPO_ROOT / "workspaces" / "_template" / "resources.json"
        res = run_cli("validate", "--register", str(template))
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("VALID:", res.stdout)

    def test_init_stage_promote_query_lifecycle(self) -> None:
        r_init = run_cli(
            "init",
            "--path",
            str(self.reg_path),
            "--workspace-id",
            "demo-ws",
            "--privacy-tier",
            "tier-1-personal-private",
        )
        self.assertEqual(r_init.returncode, 0, r_init.stderr)

        r_stage = run_cli(
            "stage",
            "--register",
            str(self.reg_path),
            "--id",
            "oracle-free-tier",
            "--name",
            "Oracle Cloud Free Tier",
            "--category",
            "cloud",
            "--provider",
            "Oracle",
            "--cost-tier",
            "always_free",
            "--surfaced-by",
            "human",
            "--credential-refs",
            "${OCI_TENANCY_OCID},${OCI_USER_OCID}",
            "--tags",
            "cloud,free-tier,compute",
            "--specs-json",
            '{"compute": "Always Free AMD/ARM"}',
        )
        self.assertEqual(r_stage.returncode, 0, r_stage.stderr)

        # Updating a staged entry succeeds without --force
        r_restage = run_cli(
            "stage",
            "--register",
            str(self.reg_path),
            "--id",
            "oracle-free-tier",
            "--name",
            "Oracle Cloud Free Tier (Updated)",
            "--category",
            "cloud",
            "--provider",
            "Oracle",
            "--cost-tier",
            "always_free",
            "--surfaced-by",
            "galileo",
            "--source-url",
            "https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier.htm",
        )
        self.assertEqual(r_restage.returncode, 0, r_restage.stderr)

        r_prom = run_cli(
            "promote",
            "--register",
            str(self.reg_path),
            "--id",
            "oracle-free-tier",
            "--status",
            "active",
        )
        self.assertEqual(r_prom.returncode, 0, r_prom.stderr)

        # Refuses to silently overwrite an active entry without --force
        r_block = run_cli(
            "stage",
            "--register",
            str(self.reg_path),
            "--id",
            "oracle-free-tier",
            "--name",
            "Overwrite Attempt",
            "--category",
            "cloud",
            "--provider",
            "Oracle",
        )
        self.assertNotEqual(r_block.returncode, 0)
        self.assertIn("Refusing to overwrite non-staged entry", r_block.stderr)

        r_qry = run_cli(
            "query",
            "--register",
            str(self.reg_path),
            "--status",
            "active",
            "--provider",
            "oracle",
        )
        self.assertEqual(r_qry.returncode, 0, r_qry.stderr)
        rows = json.loads(r_qry.stdout)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["resource_id"], "oracle-free-tier")
        self.assertTrue(rows[0].get("verified_at"))

        r_md = run_cli(
            "query",
            "--register",
            str(self.reg_path),
            "--format",
            "markdown",
        )
        self.assertEqual(r_md.returncode, 0, r_md.stderr)
        self.assertIn("oracle-free-tier", r_md.stdout)

    def test_rejects_literal_secret_and_tier_leak(self) -> None:
        run_cli(
            "init",
            "--path",
            str(self.reg_path),
            "--workspace-id",
            "public-ws",
            "--privacy-tier",
            "tier-0-public",
        )
        # Rejects tier-1 entry inside tier-0 register
        r_tier = run_cli(
            "stage",
            "--register",
            str(self.reg_path),
            "--id",
            "private-cloud",
            "--name",
            "Private Account",
            "--category",
            "cloud",
            "--provider",
            "Oracle",
            "--privacy-tier",
            "tier-1-personal-private",
        )
        self.assertNotEqual(r_tier.returncode, 0)
        self.assertIn("Tier leak", r_tier.stderr)

        # Rejects raw OCID inside notes
        r_ocid = run_cli(
            "stage",
            "--register",
            str(self.reg_path),
            "--id",
            "bad-ocid",
            "--name",
            "Leak Test",
            "--category",
            "cloud",
            "--provider",
            "Oracle",
            "--notes",
            "ocid1.tenancy.oc1..aaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        )
        self.assertNotEqual(r_ocid.returncode, 0)
        self.assertIn("leak detected", r_ocid.stderr)

        # Rejects non-${VAR_NAME} credential ref
        r_ref = run_cli(
            "stage",
            "--register",
            str(self.reg_path),
            "--id",
            "bad-ref",
            "--name",
            "Bad Ref",
            "--category",
            "cloud",
            "--provider",
            "Oracle",
            "--credential-refs",
            "raw_token_here",
        )
        self.assertNotEqual(r_ref.returncode, 0)

    def test_rejects_tier_1_blocked_tag_in_public_register(self) -> None:
        run_cli(
            "init",
            "--path",
            str(self.reg_path),
            "--workspace-id",
            "public-ws",
            "--privacy-tier",
            "tier-0-public",
        )
        r = run_cli(
            "stage",
            "--register",
            str(self.reg_path),
            "--id",
            "external-model",
            "--name",
            "External Model",
            "--category",
            "ai_model",
            "--provider",
            "Acme",
            "--tags",
            "tier-1-blocked",
        )
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("Tier hygiene", r.stderr)

    def test_query_filters_by_capability_and_zdr_status(self) -> None:
        run_cli(
            "init",
            "--path",
            str(self.reg_path),
            "--workspace-id",
            "demo-ws",
            "--privacy-tier",
            "tier-0-public",
        )
        run_cli(
            "stage",
            "--register",
            str(self.reg_path),
            "--id",
            "model-a",
            "--name",
            "Model A",
            "--category",
            "ai_model",
            "--provider",
            "Acme",
            "--capabilities",
            "inference,embedding",
            "--zdr-status",
            "zdr",
        )
        run_cli(
            "stage",
            "--register",
            str(self.reg_path),
            "--id",
            "model-b",
            "--name",
            "Model B",
            "--category",
            "ai_model",
            "--provider",
            "Acme",
            "--capabilities",
            "inference",
            "--zdr-status",
            "not-zdr",
        )
        r_cap = run_cli(
            "query",
            "--register",
            str(self.reg_path),
            "--capability",
            "embedding",
        )
        self.assertEqual(r_cap.returncode, 0, r_cap.stderr)
        rows = json.loads(r_cap.stdout)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["resource_id"], "model-a")

        r_zdr = run_cli(
            "query",
            "--register",
            str(self.reg_path),
            "--zdr-status",
            "zdr",
        )
        self.assertEqual(r_zdr.returncode, 0, r_zdr.stderr)
        rows = json.loads(r_zdr.stdout)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["resource_id"], "model-a")

    def test_query_include_register_overlay_and_guards(self) -> None:
        shared_path = Path(self._tmp.name) / "shared.json"
        public_path = Path(self._tmp.name) / "public.json"

        run_cli(
            "init",
            "--path",
            str(self.reg_path),
            "--workspace-id",
            "ivan-bezich",
            "--privacy-tier",
            "tier-1-personal-private",
        )
        run_cli(
            "init",
            "--path",
            str(shared_path),
            "--workspace-id",
            "move-infra",
            "--privacy-tier",
            "tier-1-org-private",
        )
        run_cli(
            "init",
            "--path",
            str(public_path),
            "--workspace-id",
            "move-common",
            "--privacy-tier",
            "tier-0-public",
        )

        # Same ID in both registers -> active register wins
        run_cli(
            "stage",
            "--register",
            str(self.reg_path),
            "--id",
            "shared-cloud",
            "--name",
            "Local Override",
            "--category",
            "cloud",
            "--provider",
            "Oracle",
        )
        run_cli(
            "stage",
            "--register",
            str(shared_path),
            "--id",
            "shared-cloud",
            "--name",
            "Shared Oracle",
            "--category",
            "cloud",
            "--provider",
            "Oracle",
        )
        run_cli(
            "stage",
            "--register",
            str(shared_path),
            "--id",
            "github-saas",
            "--name",
            "GitHub",
            "--category",
            "saas",
            "--provider",
            "GitHub",
            "--capabilities",
            "git-hosting",
        )

        # Overlay returns local override + shared-readonly entry
        r_ov = run_cli(
            "query",
            "--register",
            str(self.reg_path),
            "--include-register",
            str(shared_path),
        )
        self.assertEqual(r_ov.returncode, 0, r_ov.stderr)
        rows = {r["resource_id"]: r for r in json.loads(r_ov.stdout)}
        self.assertEqual(set(rows.keys()), {"shared-cloud", "github-saas"})
        self.assertEqual(rows["shared-cloud"]["name"], "Local Override")
        self.assertEqual(rows["shared-cloud"]["source_workspace"], "ivan-bezich")
        self.assertEqual(rows["shared-cloud"]["access_mode"], "local")
        self.assertEqual(rows["github-saas"]["source_workspace"], "move-infra")
        self.assertEqual(rows["github-saas"]["access_mode"], "shared-readonly")

        # Markdown format shows Source and Access columns
        r_md = run_cli(
            "query",
            "--register",
            str(self.reg_path),
            "--include-register",
            str(shared_path),
            "--format",
            "markdown",
        )
        self.assertEqual(r_md.returncode, 0, r_md.stderr)
        self.assertIn("| Source | Access |", r_md.stdout)
        self.assertIn("shared-readonly", r_md.stdout)

        # Missing included register fails closed
        r_miss = run_cli(
            "query",
            "--register",
            str(self.reg_path),
            "--include-register",
            str(Path(self._tmp.name) / "missing.json"),
        )
        self.assertNotEqual(r_miss.returncode, 0)
        self.assertIn("not found", r_miss.stderr)

        # Tier-0-public primary register rejects tier-1 included register
        r_leak = run_cli(
            "query",
            "--register",
            str(public_path),
            "--include-register",
            str(shared_path),
        )
        self.assertNotEqual(r_leak.returncode, 0)
        self.assertIn("Tier leak", r_leak.stderr)


if __name__ == "__main__":
    unittest.main()
