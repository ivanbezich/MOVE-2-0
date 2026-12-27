"""Roadmap & Sprints parser for MOVE workspaces (docs/ROADMAP.md + continuity/sprints/*.yaml)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml

from .config import MvpSettings

MILESTONE_RE = re.compile(r"^###\s+Milestone\s+`?(M\d+)`?\s+[—–-]\s+(.+)$")


class RoadmapService:
    def __init__(self, settings: MvpSettings) -> None:
        self._cfg = settings

    def _load_snapshot_items(self) -> list[dict[str, Any]]:
        snap_path = self._cfg.move_root / "continuity" / "views" / "mission-control-snapshot.json"
        if not snap_path.exists():
            return []
        try:
            data = json.loads(snap_path.read_text(encoding="utf-8"))
            return [it for it in (data.get("items") or []) if isinstance(it, dict)]
        except Exception:
            return []

    def _parse_roadmap_md(self) -> list[dict[str, Any]]:
        roadmap_path = self._cfg.move_root / "docs" / "ROADMAP.md"
        if not roadmap_path.exists():
            return []
        lines = roadmap_path.read_text(encoding="utf-8", errors="replace").splitlines()
        milestones: list[dict[str, Any]] = []
        current: dict[str, Any] | None = None

        for raw_line in lines:
            line = raw_line.strip()
            m = MILESTONE_RE.match(line)
            if m:
                if current:
                    milestones.append(current)
                ms_id = m.group(1)
                raw_title = m.group(2).strip()
                status = "planned"
                if "*(CLOSED)*" in raw_title or "(CLOSED)" in raw_title:
                    status = "closed"
                elif "Active Sprint" in raw_title or "ACTIVE" in raw_title.upper():
                    status = "active"
                clean_title = re.sub(r"\s*\*?\((?:CLOSED|Active Sprint[^)]*)\)\*?", "", raw_title).strip()
                current = {
                    "milestone_id": ms_id,
                    "title": clean_title,
                    "status": status,
                    "goal": "",
                    "highlights": [],
                }
                continue

            if current is None:
                continue

            if line.startswith("## "):
                milestones.append(current)
                current = None
                continue

            if line.startswith("*Goal:*") and not current["goal"]:
                current["goal"] = line[len("*Goal:*") :].strip()
            elif line.startswith("- **`") and len(current["highlights"]) < 6:
                cleaned = re.sub(r"\*\*|`", "", line[2:]).strip()
                current["highlights"].append(cleaned[:180])

        if current:
            milestones.append(current)
        return milestones

    def _load_sprints(self) -> list[dict[str, Any]]:
        sprints_dir = self._cfg.move_root / "continuity" / "sprints"
        if not sprints_dir.exists():
            return []
        sprints: list[dict[str, Any]] = []
        for p in sorted(sprints_dir.glob("SPRINT-*.yaml"), reverse=True):
            try:
                raw = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
            except Exception:
                continue
            if not isinstance(raw, dict):
                continue
            sprints.append(
                {
                    "sprint_id": str(raw.get("sprint_id") or p.stem),
                    "title": str(raw.get("title") or raw.get("name") or p.stem),
                    "milestone_id": str(raw.get("milestone_id") or ""),
                    "status": str(raw.get("status") or "unknown"),
                    "goal": str(raw.get("goal") or raw.get("objective") or ""),
                    "item_ids": list(raw.get("item_ids") or raw.get("items") or []),
                    "file_path": f"continuity/sprints/{p.name}",
                }
            )
        return sprints

    def get_roadmap(self) -> dict[str, Any]:
        milestones = self._parse_roadmap_md()
        sprints = self._load_sprints()
        items = self._load_snapshot_items()

        items_by_ms: dict[str, list[dict[str, Any]]] = {}
        for it in items:
            ms_id = str(it.get("milestone_id") or "").strip()
            if not ms_id:
                continue
            items_by_ms.setdefault(ms_id, []).append(
                {
                    "item_id": it.get("item_id"),
                    "title": it.get("title"),
                    "lane": it.get("lane"),
                    "phase": it.get("phase"),
                    "track": it.get("track") or "unassigned",
                }
            )

        for ms in milestones:
            linked = items_by_ms.get(ms["milestone_id"], [])
            ms["linked_items"] = linked
            ms["total_items"] = len(linked)
            ms["done_items"] = sum(1 for x in linked if x.get("lane") == "done")

        return {
            "roadmap_ref": "docs/ROADMAP.md",
            "milestones": milestones,
            "sprints": sprints,
        }
