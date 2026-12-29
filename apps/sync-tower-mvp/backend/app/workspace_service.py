"""Single-pass MOVE workspace discovery and safe loopback switching."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

from .config import MvpSettings

_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)


class WorkspaceService:
    def __init__(self, initial_settings: MvpSettings) -> None:
        self._initial = initial_settings
        self._active = initial_settings
        self._discover_cache_sig: tuple[Any, ...] | None = None
        self._discover_cache_raw: list[tuple[str, dict[str, Any], Path | None]] | None = None

    @property
    def active_settings(self) -> MvpSettings:
        return self._active

    def _descriptor_roots(self) -> list[Path]:
        candidates: list[Path] = [self._initial.move_root / "workspaces" / "descriptors"]
        if self._initial.engine_root != self._initial.move_root:
            candidates.append(self._initial.engine_root / "workspaces" / "descriptors")

        move_parent = self._initial.move_root.resolve().parent
        if move_parent.is_dir():
            candidates.extend(sorted(move_parent.glob("users/*/workbench/projects")))

        extra_dirs = os.environ.get("MOVE_EXTRA_DESCRIPTOR_DIRS", "")
        for raw_dir in extra_dirs.split(os.pathsep):
            cleaned = raw_dir.strip()
            if cleaned:
                candidates.append(Path(cleaned))

        roots: list[Path] = []
        seen_resolved: set[Path] = set()
        for candidate in candidates:
            if not candidate.is_dir():
                continue
            resolved = candidate.resolve()
            if resolved not in seen_resolved:
                seen_resolved.add(resolved)
                roots.append(resolved)
        return roots

    def discover_workspaces(self) -> list[dict[str, Any]]:
        roots = self._descriptor_roots()
        desc_files: list[tuple[Path, int]] = []
        for desc_dir in roots:
            if not desc_dir.exists():
                continue
            for path in sorted(desc_dir.glob("*.yaml")):
                try:
                    desc_files.append((path, path.stat().st_mtime_ns))
                except OSError:
                    continue

        sig = (tuple(roots), tuple(desc_files))
        if self._discover_cache_sig == sig and self._discover_cache_raw is not None:
            parsed_entries = self._discover_cache_raw
        else:
            parsed_entries = []
            seen_ids: set[str] = {"move-common"}
            for path, _ in desc_files:
                try:
                    raw = yaml.load(path.read_text(encoding="utf-8"), Loader=_YAML_LOADER) or {}
                except Exception:
                    continue
                if not isinstance(raw, dict):
                    continue
                ws_id = str(raw.get("workspace_id") or raw.get("id") or path.stem).strip()
                if not ws_id or ws_id in seen_ids:
                    continue
                seen_ids.add(ws_id)
                root_raw = (
                    raw.get("root_path")
                    or raw.get("local_path")
                    or raw.get("external_repo_path")
                    or ""
                )
                ws_path = Path(str(root_raw)) if root_raw else None
                base_entry = {
                    "workspace_id": ws_id,
                    "display_name": str(raw.get("display_name") or raw.get("name") or ws_id),
                    "workspace_type": str(raw.get("workspace_type") or raw.get("type") or "workspace"),
                    "privacy_tier": str(raw.get("privacy_tier") or raw.get("isolation_tier") or "unknown"),
                    "root_path": str(ws_path) if ws_path else "",
                }
                parsed_entries.append((ws_id, base_entry, ws_path))
            self._discover_cache_sig = sig
            self._discover_cache_raw = parsed_entries

        common_root = self._initial.move_root
        result: list[dict[str, Any]] = [
            {
                "workspace_id": "move-common",
                "display_name": "MOVE Common",
                "workspace_type": "public-engine",
                "privacy_tier": "tier-0-public",
                "root_path": str(common_root),
                "exists": common_root.exists(),
                "has_continuity": (common_root / "continuity").exists(),
            }
        ]
        for _, base_entry, ws_path in parsed_entries:
            entry = dict(base_entry)
            entry["exists"] = bool(ws_path and ws_path.exists())
            entry["has_continuity"] = bool(ws_path and (ws_path / "continuity").exists())
            result.append(entry)
        return result

    def active_workspace_id(self, workspaces: list[dict[str, Any]] | None = None) -> str:
        ws_list = workspaces if workspaces is not None else self.discover_workspaces()
        active_resolved = self._active.move_root.resolve()
        for ws in ws_list:
            rp = ws.get("root_path")
            if rp and Path(rp).resolve() == active_resolved:
                return str(ws["workspace_id"])
        return "move-common"

    def select_workspace(self, workspace_id: str) -> dict[str, Any]:
        ws_list = self.discover_workspaces()
        for ws in ws_list:
            if ws["workspace_id"] == workspace_id:
                rp = ws.get("root_path")
                if not rp or not Path(rp).exists():
                    raise ValueError(f"Workspace path does not exist on disk: {workspace_id}")
                self._active = self._active.with_move_root(Path(rp))
                return ws
        raise KeyError(f"Unknown workspace_id: {workspace_id}")
