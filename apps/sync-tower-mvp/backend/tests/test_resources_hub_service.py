"""Unit & HTTP integration tests for Sync-Tower Resources & Bridges Hub (Slice 1)."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.request import urlopen

BACKEND_ROOT = Path(__file__).resolve().parents[1]
if str(BACKEND_ROOT) not in sys.path:
    sys.path.insert(0, str(BACKEND_ROOT))

from app.config import MvpSettings  # noqa: E402
from app.resources_hub_service import ResourcesHubService  # noqa: E402
from app.server import SyncTowerMvpServer  # noqa: E402


class SyncTowerResourcesHubTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        (self.root / "capabilities").mkdir(parents=True)
        (self.root / "workspaces" / "descriptors").mkdir(parents=True)
        (self.root / "config" / "manifests").mkdir(parents=True)
        (self.root / "docs" / "knowledge").mkdir(parents=True)
        (self.root / "continuity" / "views").mkdir(parents=True)

        (self.root / "capabilities" / "registry.yaml").write_text(
            "registry_version: '2.1.0'\n"
            "capabilities:\n"
            "  - id: cap-davinci\n"
            "    name: davinci\n"
            "    status: active\n"
            "    path: capabilities/skills/davinci/SKILL.md\n"
            "    privacy_tier: tier-0-public\n",
            encoding="utf-8",
        )
        (self.root / "workspaces" / "descriptors" / "demo-org.yaml").write_text(
            "workspace_id: demo-org\n"
            "display_name: Demo Org\n"
            "workspace_type: organization\n"
            "privacy_tier: tier-1-org-private\n"
            "status: active\n",
            encoding="utf-8",
        )
        (self.root / "config" / "manifests" / "antigravity.yaml").write_text(
            "schema_version: '1.0.0'\n"
            "harness:\n"
            "  id: antigravity\n"
            "  name: Antigravity\n"
            "  routing_owner: harness\n"
            "privacy_tier: tier-0-public\n"
            "tools:\n"
            "  - id: prompt\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "catalog.yaml").write_text(
            "catalog_version: '1.0'\n"
            "living_system_docs:\n"
            "  - id: doc-manual\n"
            "    name: System Manual\n"
            "    owner: davinci\n"
            "    status: active\n"
            "    watched_paths:\n"
            "      - docs/manual.md\n",
            encoding="utf-8",
        )
        (self.root / "docs" / "knowledge" / "galileo-index.json").write_text(
            json.dumps(
                {
                    "schema_version": "1.0.0",
                    "entries": [
                        {
                            "entry_id": "ref-001",
                            "title": "Agent Design Notes",
                            "source_type": "gdrive_file",
                            "status": "verified",
                            "accessed_date": "2026-12-21",
                            "tags": ["agents"],
                        }
                    ],
                }
            ),
            encoding="utf-8",
        )

        self.settings = MvpSettings(
            move_root=self.root,
            engine_root=self.root,
            app_root=self.root,
            frontend_dist=self.root,
            host="127.0.0.1",
            port=0,
        )

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def test_reads_all_registries_and_reports_absent_resources_json(self) -> None:
        svc = ResourcesHubService(self.settings)
        payload = svc.get_resources_hub(workspace_id="move-common", privacy_tier="tier-0-public")

        self.assertEqual(payload["workspace_id"], "move-common")
        regs = payload["registries"]
        self.assertFalse(regs["resource_catalog"]["present"])
        self.assertEqual(regs["resource_catalog"]["count"], 0)
        self.assertEqual(regs["capabilities"]["count"], 1)
        self.assertEqual(regs["capabilities"]["entries"][0]["id"], "cap-davinci")
        self.assertEqual(regs["descriptors"]["count"], 1)
        self.assertEqual(regs["descriptors"]["entries"][0]["workspace_id"], "demo-org")
        self.assertEqual(regs["manifests"]["count"], 1)
        self.assertEqual(regs["manifests"]["entries"][0]["tool_count"], 1)
        self.assertEqual(regs["docs_catalog"]["count"], 1)
        self.assertEqual(regs["galileo_index"]["count"], 1)

    def test_never_leaks_secret_env_values_only_boolean_presence(self) -> None:
        secret_val = "super-secret-token-value-xyz"
        with patch.dict(os.environ, {"COMMS_HUB_API_TOKEN": secret_val, "COMMS_HUB_BASE_URL": "https://example.invalid"}):
            svc = ResourcesHubService(self.settings)
            payload = svc.get_resources_hub()
        serialized = json.dumps(payload)
        self.assertNotIn(secret_val, serialized)
        self.assertNotIn("https://example.invalid", serialized)
        checks = {c["name"]: c["env_present"] for c in payload["bridges"]["whatsapp_bridge"]["env_checks"]}
        self.assertTrue(checks["COMMS_HUB_API_TOKEN"])
        self.assertTrue(checks["COMMS_HUB_BASE_URL"])
        self.assertFalse(checks["COMMS_HUB_CF_CLIENT_ID"])

    def test_http_endpoint_sets_no_store_header(self) -> None:
        server = SyncTowerMvpServer(self.settings)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            port = server.server_address[1]
            with urlopen(f"http://127.0.0.1:{port}/api/resources-hub", timeout=5) as resp:
                self.assertEqual(resp.status, 200)
                self.assertEqual(resp.headers.get("Cache-Control"), "no-store")
                body = json.loads(resp.read().decode("utf-8"))
                self.assertIn("registries", body)
                self.assertIn("bridges", body)
                self.assertFalse(body.get("probes_included"))
                self.assertIn("ollama_nodes", body["bridges"])
        finally:
            server.shutdown()
            server.server_close()

    def test_live_probes_return_ok_and_auth_error_without_leaking_secrets(self) -> None:
        class _ProbeHandler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: object) -> None:  # noqa: A002
                pass

            def do_GET(self) -> None:  # noqa: N802
                if self.path == "/api/tags":
                    data = json.dumps({"models": [{"name": "m1"}, {"name": "m2"}]}).encode("utf-8")
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.send_header("Content-Length", str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                elif self.path == "/api/health":
                    self.send_response(401)
                    self.end_headers()
                else:
                    self.send_response(404)
                    self.end_headers()

        probe_srv = HTTPServer(("127.0.0.1", 0), _ProbeHandler)
        probe_thread = threading.Thread(target=probe_srv.serve_forever, daemon=True)
        probe_thread.start()
        try:
            probe_port = probe_srv.server_address[1]
            base = f"http://127.0.0.1:{probe_port}"
            env = {
                "OLLAMA_HOST": base,
                "OLLAMA_ORACLE_BASE_URL": base,
                "COMMS_HUB_BASE_URL": base,
                "COMMS_HUB_API_TOKEN": "tok-secret-999",
                "SYNC_TOWER_PROBE_TIMEOUT_MS": "1000",
            }
            with patch.dict(os.environ, env, clear=False):
                svc = ResourcesHubService(self.settings)
                payload = svc.get_resources_hub(include_probes=True)
            serialized = json.dumps(payload)
            self.assertNotIn("tok-secret-999", serialized)
            self.assertEqual(payload["bridges"]["whatsapp_bridge"]["status"], "auth_error")
            nodes = {n["node_id"]: n for n in payload["bridges"]["ollama_nodes"]}
            self.assertEqual(nodes["local-ollama"]["status"], "ok")
            self.assertEqual(nodes["local-ollama"]["model_count"], 2)
            self.assertEqual(nodes["oracle-ollama-arm-01"]["status"], "ok")
            self.assertEqual(nodes["oracle-ollama-arm-01"]["model_count"], 2)
        finally:
            probe_srv.shutdown()
            probe_srv.server_close()


if __name__ == "__main__":
    unittest.main()
