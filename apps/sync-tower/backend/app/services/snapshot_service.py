"""Snapshot & Sprint service reading Git SoT compiled views."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

from app.config import VisualizerSettings
from app.models import SprintSummary


def _file_mtime(path: Path) -> int:
    try:
        return path.stat().st_mtime_ns if path.is_file() else 0
    except OSError:
        return 0


class SnapshotService:
    def __init__(self, settings: VisualizerSettings) -> None:
        self.settings = settings

    @property
    def snapshot_path(self) -> Path:
        return self.settings.move_root / "continuity" / "views" / "mission-control-snapshot.json"

    def _refresh_if_stale(self) -> None:
        snapshot = self.snapshot_path
        move_root = self.settings.move_root
        snap_mtime = _file_mtime(snapshot)
        newest = snap_mtime
        items_dir = move_root / "continuity" / "items"
        if items_dir.is_dir():
            for path in items_dir.glob("*.yaml"):
                newest = max(newest, _file_mtime(path))
        newest = max(newest, _file_mtime(move_root / "continuity" / "events.jsonl"))
        if snap_mtime == 0 or newest > snap_mtime:
            self.compile_snapshot()

    def compile_snapshot(self) -> None:
        script = self.settings.resolve_script("compile_mission_control.py")
        res = subprocess.run(
            [sys.executable, str(script), "--root", str(self.settings.move_root), "--format", "all"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(f"compile_mission_control.py failed: {res.stderr.strip() or res.stdout.strip()}")

    def get_snapshot(self, sprint_id: str | None = None) -> dict[str, Any]:
        self._refresh_if_stale()

        data: dict[str, Any] = json.loads(self.snapshot_path.read_text(encoding="utf-8"))
        if sprint_id:
            all_items = data.get("items", [])
            filtered_items = [item for item in all_items if item.get("sprint_id") == sprint_id]
            filtered_ids = {item.get("item_id") for item in filtered_items}
            data = dict(data)
            data["items"] = filtered_items
            data["needs_ivan_queue"] = [
                q for q in data.get("needs_ivan_queue", []) if q.get("item_id") in filtered_ids
            ]
        return data

    def list_sprints(self) -> list[SprintSummary]:
        sprints_dir = self.settings.move_root / "continuity" / "sprints"
        if not sprints_dir.is_dir():
            return []
        result: list[SprintSummary] = []
        for path in sorted(sprints_dir.glob("*.yaml")):
            raw = yaml.safe_load(path.read_text(encoding="utf-8"))
            if isinstance(raw, dict) and "sprint_id" in raw:
                result.append(SprintSummary(**raw))
        return result
