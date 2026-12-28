"""Single-pass MOVE workspace discovery and safe loopback switching."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import yaml

from .config import MvpSettings


class WorkspaceService:
    def __init__(self, initial_settings: MvpSettings) -> None:
        self._initial = initial_settings
        self._active = initial_settings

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
        seen: dict[str, dict[str, Any]] = {}
        # Always include primary MOVE Common workspace
        common_root = self._initial.move_root
        seen["move-common"] = {
            "workspace_id": "move-common",
            "display_name": "MOVE Common",
            "workspace_type": "public-engine",
            "privacy_tier": "tier-0-public",
            "root_path": str(common_root),
            "exists": common_root.exists(),
            "has_continuity": (common_root / "continuity").exists(),
        }

        for desc_dir in self._descriptor_roots():
            if not desc_dir.exists():
                continue
            for path in sorted(desc_dir.glob("*.yaml")):
                try:
                    raw = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
                except Exception:
                    continue
                if not isinstance(raw, dict):
                    continue
                ws_id = str(raw.get("workspace_id") or raw.get("id") or path.stem).strip()
                if not ws_id or ws_id in seen:
                    continue
                root_raw = (
                    raw.get("root_path")
                    or raw.get("local_path")
                    or raw.get("external_repo_path")
                    or ""
                )
                ws_path = Path(str(root_raw)) if root_raw else None
                exists = bool(ws_path and ws_path.exists())
                has_cont = bool(ws_path and (ws_path / "continuity").exists())
                seen[ws_id] = {
                    "workspace_id": ws_id,
                    "display_name": str(raw.get("display_name") or raw.get("name") or ws_id),
                    "workspace_type": str(raw.get("workspace_type") or raw.get("type") or "workspace"),
                    "privacy_tier": str(raw.get("privacy_tier") or raw.get("isolation_tier") or "unknown"),
                    "root_path": str(ws_path) if ws_path else "",
                    "exists": exists,
                    "has_continuity": has_cont,
                }
        return list(seen.values())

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
