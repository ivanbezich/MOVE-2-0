"""Read-only Resources, Registries & Catalogs Hub service for Sync-Tower MVP (Slice 1).

Strictly scopes `resources.json` to `<active_move_root>/resources.json` to prevent
cross-plane `tier-1-personal-private` leakage into `tier-0-public` workspaces.
Never reads or returns environment variable values—only boolean `env_present` flags.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

import yaml

from .config import MvpSettings
from .outbox_service import OutboxService


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _safe_load_yaml(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    return raw if isinstance(raw, dict) else None


def _safe_load_json(path: Path) -> dict[str, Any] | None:
    if not path.is_file():
        return None
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    return raw if isinstance(raw, dict) else None


def _env_presence(names: list[str]) -> list[dict[str, Any]]:
    return [
        {"name": name, "env_present": bool(os.environ.get(name, "").strip())}
        for name in names
    ]


def _probe_timeout_seconds() -> float:
    raw = os.environ.get("SYNC_TOWER_PROBE_TIMEOUT_MS", "3000").strip()
    try:
        ms = int(raw)
    except ValueError:
        ms = 3000
    return max(0.2, min(ms / 1000.0, 10.0))


def _http_get_json_status(
    url: str,
    headers: dict[str, str] | None = None,
    timeout_s: float = 3.0,
) -> tuple[str, dict[str, Any] | None]:
    req = Request(url, headers=headers or {}, method="GET")
    try:
        with urlopen(req, timeout=timeout_s) as resp:
            if 200 <= resp.status < 300:
                try:
                    data = json.loads(resp.read().decode("utf-8"))
                    return "ok", data if isinstance(data, dict) else None
                except Exception:
                    return "ok", None
            return "offline", None
    except HTTPError as exc:
        if exc.code in (401, 403):
            return "auth_error", None
        return "offline", None
    except (URLError, TimeoutError, OSError, ValueError):
        return "offline", None


class ResourcesHubService:
    """Aggregates local workspace registries, catalogs, and non-secret channel status."""

    def __init__(self, settings: MvpSettings) -> None:
        self.settings = settings

    def get_resources_hub(
        self,
        workspace_id: str = "move-common",
        privacy_tier: str = "tier-0-public",
        include_probes: bool = False,
    ) -> dict[str, Any]:
        root = self.settings.move_root
        engine = self.settings.engine_root
        checked_at = _utc_now_iso()

        registries = {
            "resource_catalog": self._read_resource_catalog(root),
            "capabilities": self._read_capabilities_registry(root, engine),
            "descriptors": self._read_descriptors(root, engine),
            "manifests": self._read_manifests(root, engine),
            "docs_catalog": self._read_docs_catalog(root, engine),
            "galileo_index": self._read_galileo_index(root, engine),
        }

        bridges = self.get_bridge_probes(include_network=include_probes)

        return {
            "workspace_id": workspace_id,
            "privacy_tier": privacy_tier,
            "checked_at": checked_at,
            "probes_included": include_probes,
            "registries": registries,
            "bridges": bridges,
        }

    def get_bridge_probes(self, include_network: bool = True) -> dict[str, Any]:
        timeout_s = _probe_timeout_seconds()
        ai_bus_state = OutboxService(self.settings).get_ai_bus_inbox_state(limit_receipts=5)

        # WhatsApp Bridge (move-comms-hub)
        comms_url = os.environ.get("COMMS_HUB_BASE_URL", "").strip().rstrip("/")
        wa_env_checks = _env_presence(
            [
                "COMMS_HUB_BASE_URL",
                "COMMS_HUB_API_TOKEN",
                "COMMS_HUB_CF_CLIENT_ID",
                "COMMS_HUB_CF_CLIENT_SECRET",
            ]
        )
        if not comms_url:
            wa_status = "unconfigured"
        elif not include_network:
            wa_status = "configured"
        else:
            headers: dict[str, str] = {}
            token = os.environ.get("COMMS_HUB_API_TOKEN", "").strip()
            cf_id = os.environ.get("COMMS_HUB_CF_CLIENT_ID", "").strip()
            cf_secret = os.environ.get("COMMS_HUB_CF_CLIENT_SECRET", "").strip()
            if token:
                headers["Authorization"] = f"Bearer {token}"
            if cf_id and cf_secret:
                headers["CF-Access-Client-Id"] = cf_id
                headers["CF-Access-Client-Secret"] = cf_secret
            wa_status, _ = _http_get_json_status(f"{comms_url}/api/health", headers=headers, timeout_s=timeout_s)

        # Email Bridge
        email_dir_raw = os.environ.get("EMAIL_BRIDGE_DATA_DIR", "").strip()
        email_env_checks = _env_presence(["EMAIL_BRIDGE_DATA_DIR"])
        email_status = "unconfigured"
        if email_dir_raw:
            email_path = Path(email_dir_raw)
            if (email_path / "state.json").is_file():
                email_status = "ok"
            else:
                email_status = "configured"

        # Ollama Q1 Nodes (local-ollama + optional oracle-ollama-arm-01)
        local_ollama_host = os.environ.get("OLLAMA_HOST", "http://127.0.0.1:11434").strip().rstrip("/")
        if not include_network:
            local_ollama_status = "configured"
            local_model_count = None
        else:
            local_ollama_status, local_data = _http_get_json_status(
                f"{local_ollama_host}/api/tags", timeout_s=timeout_s
            )
            models = (local_data or {}).get("models")
            local_model_count = len(models) if isinstance(models, list) else None

        oracle_url = os.environ.get("OLLAMA_ORACLE_BASE_URL", "").strip().rstrip("/")
        oracle_env_checks = _env_presence(
            [
                "OLLAMA_ORACLE_BASE_URL",
                "OLLAMA_ORACLE_CF_CLIENT_ID",
                "OLLAMA_ORACLE_CF_CLIENT_SECRET",
            ]
        )
        if not oracle_url:
            oracle_status = "unconfigured"
            oracle_model_count = None
        elif not include_network:
            oracle_status = "configured"
            oracle_model_count = None
        else:
            o_headers: dict[str, str] = {}
            o_id = os.environ.get("OLLAMA_ORACLE_CF_CLIENT_ID", "").strip()
            o_secret = os.environ.get("OLLAMA_ORACLE_CF_CLIENT_SECRET", "").strip()
            if o_id and o_secret:
                o_headers["CF-Access-Client-Id"] = o_id
                o_headers["CF-Access-Client-Secret"] = o_secret
            oracle_status, oracle_data = _http_get_json_status(
                f"{oracle_url}/api/tags", headers=o_headers, timeout_s=timeout_s
            )
            o_models = (oracle_data or {}).get("models")
            oracle_model_count = len(o_models) if isinstance(o_models, list) else None

        return {
            "ai_bus": {
                "status": str(ai_bus_state.get("status") or "unconfigured"),
                "pending_remote": int((ai_bus_state.get("pending_remote") or {}).get("total", 0)),
                "staged_count": int((ai_bus_state.get("staged") or {}).get("total", 0)),
                "artifact_path": "continuity/views/ai-bus-intake-status.json",
                "cli_hint": (
                    "py -3 -B scripts/ai_bus.py intake-check "
                    "--workspace-descriptor workspaces/descriptors/ivan-bezich.yaml "
                    "--allow-unconfigured"
                ),
            },
            "whatsapp_bridge": {
                "status": wa_status,
                "env_checks": wa_env_checks,
                "deep_link_url": None,
                "cli_hint": "node --test tools/whatsapp-bridge/test/*.test.mjs",
            },
            "email_bridge": {
                "status": email_status,
                "env_checks": email_env_checks,
                "cli_hint": "node --test tools/email-bridge/test/*.test.mjs",
            },
            "ollama_nodes": [
                {
                    "node_id": "local-ollama",
                    "status": local_ollama_status,
                    "model_count": local_model_count,
                    "env_checks": _env_presence(["OLLAMA_HOST"]),
                },
                {
                    "node_id": "oracle-ollama-arm-01",
                    "status": oracle_status,
                    "model_count": oracle_model_count,
                    "env_checks": oracle_env_checks,
                },
            ],
        }

    def _read_resource_catalog(self, active_root: Path) -> dict[str, Any]:
        # Strictly scoped to active_move_root ONLY (never cross-reads sibling personal resources.json).
        res_path = active_root / "resources.json"
        if not res_path.is_file():
            return {
                "present": False,
                "path_label": "resources.json",
                "count": 0,
                "entries": [],
            }
        data = _safe_load_json(res_path)
        if not data:
            return {
                "present": True,
                "path_label": "resources.json",
                "count": 0,
                "entries": [],
                "error": "Unable to parse resources.json",
            }
        raw_items = data.get("resources")
        if not isinstance(raw_items, list):
            raw_items = []
        entries: list[dict[str, Any]] = []
        for item in raw_items:
            if not isinstance(item, dict):
                continue
            # Exclude any accidental secret/token fields explicitly; keep structural metadata only.
            entries.append(
                {
                    "id": str(item.get("id") or item.get("resource_id") or ""),
                    "name": str(item.get("name") or item.get("display_name") or item.get("id") or ""),
                    "category": str(item.get("category") or item.get("type") or "resource"),
                    "status": str(item.get("status") or "unknown"),
                    "cost_tier": str(item.get("cost_tier") or item.get("tier") or ""),
                    "privacy_tier": str(item.get("privacy_tier") or ""),
                }
            )
        return {
            "present": True,
            "path_label": "resources.json",
            "count": len(entries),
            "entries": entries,
        }

    def _resolve_read_path(self, active_root: Path, engine_root: Path, rel_path: str) -> Path:
        candidate = active_root / rel_path
        if candidate.exists():
            return candidate
        if engine_root != active_root:
            fallback = engine_root / rel_path
            if fallback.exists():
                return fallback
        return candidate

    def _read_capabilities_registry(self, active_root: Path, engine_root: Path) -> dict[str, Any]:
        reg_path = self._resolve_read_path(active_root, engine_root, "capabilities/registry.yaml")
        data = _safe_load_yaml(reg_path)
        if not data:
            return {"version": "", "count": 0, "artifact_path": "capabilities/registry.yaml", "entries": []}
        raw_caps = data.get("capabilities")
        if not isinstance(raw_caps, list):
            raw_caps = []
        entries: list[dict[str, Any]] = []
        for cap in raw_caps:
            if not isinstance(cap, dict):
                continue
            entries.append(
                {
                    "id": str(cap.get("id") or ""),
                    "name": str(cap.get("name") or ""),
                    "status": str(cap.get("status") or "unknown"),
                    "path": str(cap.get("path") or ""),
                    "privacy_tier": str(cap.get("privacy_tier") or ""),
                }
            )
        return {
            "version": str(data.get("registry_version") or ""),
            "count": len(entries),
            "artifact_path": "capabilities/registry.yaml",
            "entries": entries,
        }

    def _read_descriptors(self, active_root: Path, engine_root: Path) -> dict[str, Any]:
        desc_dir = self._resolve_read_path(active_root, engine_root, "workspaces/descriptors")
        entries: list[dict[str, Any]] = []
        if desc_dir.is_dir():
            for path in sorted(desc_dir.glob("*.yaml")):
                raw = _safe_load_yaml(path)
                if not raw:
                    continue
                entries.append(
                    {
                        "workspace_id": str(raw.get("workspace_id") or raw.get("id") or path.stem),
                        "display_name": str(raw.get("display_name") or raw.get("name") or path.stem),
                        "workspace_type": str(raw.get("workspace_type") or raw.get("type") or "workspace"),
                        "privacy_tier": str(raw.get("privacy_tier") or raw.get("isolation_tier") or "unknown"),
                        "status": str(raw.get("status") or "active"),
                        "artifact_path": f"workspaces/descriptors/{path.name}",
                    }
                )
        return {"count": len(entries), "entries": entries}

    def _read_manifests(self, active_root: Path, engine_root: Path) -> dict[str, Any]:
        man_dir = self._resolve_read_path(active_root, engine_root, "config/manifests")
        entries: list[dict[str, Any]] = []
        if man_dir.is_dir():
            for path in sorted(man_dir.glob("*.yaml")):
                raw = _safe_load_yaml(path)
                if not raw:
                    continue
                harness = raw.get("harness") if isinstance(raw.get("harness"), dict) else {}
                tools = raw.get("tools") if isinstance(raw.get("tools"), list) else []
                entries.append(
                    {
                        "id": str(harness.get("id") or path.stem),
                        "name": str(harness.get("name") or path.stem),
                        "routing_owner": str(harness.get("routing_owner") or "harness"),
                        "privacy_tier": str(raw.get("privacy_tier") or ""),
                        "tool_count": len(tools),
                        "artifact_path": f"config/manifests/{path.name}",
                    }
                )
        return {"count": len(entries), "entries": entries}

    def _read_docs_catalog(self, active_root: Path, engine_root: Path) -> dict[str, Any]:
        cat_path = self._resolve_read_path(active_root, engine_root, "docs/catalog.yaml")
        data = _safe_load_yaml(cat_path)
        if not data:
            return {"version": "", "count": 0, "artifact_path": "docs/catalog.yaml", "entries": []}
        raw_docs = data.get("living_system_docs")
        if not isinstance(raw_docs, list):
            raw_docs = []
        entries: list[dict[str, Any]] = []
        for doc in raw_docs:
            if not isinstance(doc, dict):
                continue
            watched = doc.get("watched_paths")
            watched_list = [str(p) for p in watched] if isinstance(watched, list) else []
            entries.append(
                {
                    "id": str(doc.get("id") or ""),
                    "name": str(doc.get("name") or ""),
                    "owner": str(doc.get("owner") or ""),
                    "status": str(doc.get("status") or "unknown"),
                    "watched_paths": watched_list,
                }
            )
        return {
            "version": str(data.get("catalog_version") or ""),
            "count": len(entries),
            "artifact_path": "docs/catalog.yaml",
            "entries": entries,
        }

    def _read_galileo_index(self, active_root: Path, engine_root: Path) -> dict[str, Any]:
        idx_path = self._resolve_read_path(active_root, engine_root, "docs/knowledge/galileo-index.json")
        data = _safe_load_json(idx_path)
        if not data:
            return {
                "schema_version": "",
                "count": 0,
                "artifact_path": "docs/knowledge/galileo-index.json",
                "entries": [],
            }
        raw_entries = data.get("entries")
        if not isinstance(raw_entries, list):
            raw_entries = []
        entries: list[dict[str, Any]] = []
        for entry in raw_entries:
            if not isinstance(entry, dict):
                continue
            tags = entry.get("tags")
            tag_list = [str(t) for t in tags] if isinstance(tags, list) else []
            entries.append(
                {
                    "entry_id": str(entry.get("entry_id") or ""),
                    "title": str(entry.get("title") or ""),
                    "source_type": str(entry.get("source_type") or ""),
                    "status": str(entry.get("status") or "unknown"),
                    "accessed_date": str(entry.get("accessed_date") or ""),
                    "tags": tag_list,
                }
            )
        return {
            "schema_version": str(data.get("schema_version") or ""),
            "count": len(entries),
            "artifact_path": "docs/knowledge/galileo-index.json",
            "entries": entries,
        }
