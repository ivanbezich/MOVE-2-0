"""Workspace & personal project discovery service for MOVE 2.1 multi-holon switching."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml
from fastapi import HTTPException

from app.config import VisualizerSettings
from app.models import WorkspaceSummary


def _safe_yaml(path: Path) -> dict[str, Any]:
    try:
        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        return raw if isinstance(raw, dict) else {}
    except Exception:
        return {}


class WorkspaceService:
    """Discovers MOVE Common plus provisioned sibling user, project, and org workspaces."""

    def __init__(self, initial_settings: VisualizerSettings) -> None:
        self._initial = initial_settings
        self._active_root = initial_settings.move_root.resolve()

    @property
    def active_settings(self) -> VisualizerSettings:
        if self._active_root == self._initial.move_root.resolve():
            return self._initial
        return self._initial.for_workspace(self._active_root)

    def _entry_from_root(
        self,
        root: Path,
        *,
        fallback_id: str,
        fallback_name: str,
        fallback_type: str,
        fallback_tier: str = "tier-1-personal-private",
    ) -> WorkspaceSummary | None:
        if not root.is_dir():
            return None
        resolved = root.resolve()
        ws_yaml = _safe_yaml(resolved / "workspace.yaml")
        ws_id = str(ws_yaml.get("workspace_id") or fallback_id)
        display_name = str(ws_yaml.get("display_name") or fallback_name)
        ws_type = str(ws_yaml.get("workspace_type") or fallback_type)
        if ws_type not in ("engine", "user", "project", "organization"):
            ws_type = "project"
        tier = str(ws_yaml.get("isolation_tier") or fallback_tier)
        milestone = ws_yaml.get("lifecycle_milestone")
        has_continuity = (resolved / "continuity").is_dir()
        return WorkspaceSummary(
            workspace_id=ws_id,
            display_name=display_name,
            workspace_type=ws_type,  # type: ignore[arg-type]
            isolation_tier=tier,
            root_path=str(resolved),
            has_continuity=has_continuity,
            lifecycle_milestone=str(milestone) if milestone else None,
        )

    def discover_workspaces(self) -> list[WorkspaceSummary]:
        by_root: dict[Path, WorkspaceSummary] = {}

        def _register(entry: WorkspaceSummary | None) -> None:
            if entry is None:
                return
            by_root[Path(entry.root_path).resolve()] = entry

        engine_root = self._initial.engine_root.resolve()
        initial_root = self._initial.move_root.resolve()

        # 1. Always include initial root (supports isolated temp test workspaces cleanly)
        if initial_root == engine_root:
            _register(
                WorkspaceSummary(
                    workspace_id="move-common",
                    display_name="MOVE 2.1 Engine (Common)",
                    workspace_type="engine",
                    isolation_tier="tier-0-public",
                    root_path=str(engine_root),
                    has_continuity=(engine_root / "continuity").is_dir(),
                    lifecycle_milestone="ongoing",
                )
            )
        else:
            _register(
                self._entry_from_root(
                    initial_root,
                    fallback_id=initial_root.name,
                    fallback_name=initial_root.name,
                    fallback_type="engine",
                    fallback_tier="tier-0-public",
                )
            )

        # 2. Scan sibling layout only when running against real engine_root (or when initial_root has sibling dirs)
        src_roots: list[Path] = []
        for candidate_src in (initial_root.parent, engine_root.parent):
            if candidate_src.is_dir() and candidate_src not in src_roots:
                # Only scan real MOVE parent trees (avoid scanning system Temp during unit tests unless under tmp_path)
                if candidate_src == initial_root.parent or initial_root == engine_root:
                    src_roots.append(candidate_src)

        # Descriptors inside active/engine workspaces/descriptors/*.yaml
        for desc_base in (initial_root / "workspaces" / "descriptors", engine_root / "workspaces" / "descriptors"):
            if initial_root != engine_root and desc_base.is_relative_to(engine_root):
                continue
            if desc_base.is_dir():
                for desc_file in sorted(desc_base.glob("*.yaml")):
                    data = _safe_yaml(desc_file)
                    ext = data.get("external_repo_path")
                    if isinstance(ext, str) and ext.strip():
                        ext_path = Path(ext)
                        if ext_path.is_dir():
                            _register(
                                self._entry_from_root(
                                    ext_path,
                                    fallback_id=str(data.get("workspace_id") or desc_file.stem),
                                    fallback_name=str(data.get("display_name") or desc_file.stem),
                                    fallback_type=str(data.get("workspace_type") or "user"),
                                    fallback_tier=str(data.get("isolation_tier") or "tier-1-personal-private"),
                                )
                            )

        for src_root in src_roots:
            # Private project descriptors registered under users/<user>/workbench/projects/*.yaml
            users_dir = src_root / "users"
            if users_dir.is_dir():
                for desc_file in sorted(users_dir.glob("*/workbench/projects/*.yaml")):
                    data = _safe_yaml(desc_file)
                    ext = data.get("external_repo_path")
                    if isinstance(ext, str) and ext.strip() and Path(ext).is_dir():
                        _register(
                            self._entry_from_root(
                                Path(ext),
                                fallback_id=str(data.get("workspace_id") or desc_file.stem),
                                fallback_name=str(data.get("display_name") or desc_file.stem),
                                fallback_type=str(data.get("workspace_type") or "project"),
                                fallback_tier=str(data.get("isolation_tier") or "tier-1-personal-private"),
                            )
                        )

            # Direct sibling projects/ and organizations/ with workspace.yaml
            for folder_name, default_type, default_tier in (
                ("projects", "project", "tier-1-personal-private"),
                ("organizations", "organization", "tier-1-org-private"),
            ):
                group_dir = src_root / folder_name
                if group_dir.is_dir():
                    for ws_file in sorted(group_dir.glob("*/workspace.yaml")):
                        _register(
                            self._entry_from_root(
                                ws_file.parent,
                                fallback_id=ws_file.parent.name,
                                fallback_name=ws_file.parent.name,
                                fallback_type=default_type,
                                fallback_tier=default_tier,
                            )
                        )

        return list(by_root.values())

    def active_workspace_id(self) -> str:
        for ws in self.discover_workspaces():
            if Path(ws.root_path).resolve() == self._active_root:
                return ws.workspace_id
        return self._active_root.name

    def select_workspace(self, workspace_id: str) -> WorkspaceSummary:
        for ws in self.discover_workspaces():
            if ws.workspace_id == workspace_id:
                target = Path(ws.root_path).resolve()
                # Ensure continuity dirs exist so empty/new user or project workspaces render cleanly
                (target / "continuity" / "items").mkdir(parents=True, exist_ok=True)
                (target / "continuity" / "views").mkdir(parents=True, exist_ok=True)
                self._active_root = target
                return ws
        raise HTTPException(status_code=404, detail=f"Workspace not found or not provisioned: {workspace_id}")
