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


class SnapshotService:
    def __init__(self, settings: VisualizerSettings) -> None:
        self.settings = settings

    @property
    def snapshot_path(self) -> Path:
        return self.settings.move_root / "continuity" / "views" / "mission-control-snapshot.json"

    def compile_snapshot(self) -> None:
        script = self.settings.move_root / "scripts" / "compile_mission_control.py"
        res = subprocess.run(
            [sys.executable, str(script), "--root", str(self.settings.move_root), "--format", "all"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(f"compile_mission_control.py failed: {res.stderr.strip() or res.stdout.strip()}")

    def get_snapshot(self, sprint_id: str | None = None) -> dict[str, Any]:
        if not self.snapshot_path.is_file():
            self.compile_snapshot()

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
