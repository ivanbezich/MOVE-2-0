"""Night Crew service for Sync-Tower MVP (delegates to scripts/night_crew_runner.py)."""

from __future__ import annotations

import importlib.util
from pathlib import Path
from typing import Any

from .config import MvpSettings


def _load_script_module(engine_root: Path, script_name: str, mod_name: str):
    script_path = engine_root / "scripts" / script_name
    if not script_path.is_file():
        script_path = Path(__file__).resolve().parents[4] / "scripts" / script_name
    if not script_path.is_file():
        raise FileNotFoundError(f"{script_name} not found at {script_path}")
    spec = importlib.util.spec_from_file_location(mod_name, script_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Unable to load {script_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class NightCrewService:
    def __init__(self, settings: MvpSettings) -> None:
        self.cfg = settings
        self.runner = _load_script_module(settings.engine_root, "night_crew_runner.py", "move_night_crew_runner")
        self.scheduler = _load_script_module(settings.engine_root, "night_crew_scheduler.py", "move_night_crew_scheduler")

    def _cron_command(self) -> str:
        runner_script = self.cfg.engine_root / "scripts" / "night_crew_runner.py"
        return f'py -3 -B "{runner_script}" --root "{self.cfg.move_root}"'

    def get_state(self) -> dict[str, Any]:
        ncr = self.runner
        config = ncr.load_config(self.cfg.move_root)
        b_path = ncr.brief_path(self.cfg.move_root)
        brief_md = b_path.read_text(encoding="utf-8") if b_path.is_file() else ""
        history = ncr.list_history(self.cfg.move_root, limit=ncr.MAX_HISTORY)
        latest_run = history[0] if history else None
        return {
            "catalog": list(ncr.CATALOG),
            "frequencies": list(ncr.FREQUENCY_HOURS.keys()),
            "lanes": list(ncr.LANE_TO_POOL.keys()),
            "lane_pools": dict(ncr.LANE_TO_POOL),
            "config": config,
            "latest_brief_path": "workbench/outputs/MORNING_BRIEF.md",
            "latest_brief_markdown": brief_md,
            "latest_run": latest_run,
            "history": [
                {
                    "run_id": h.get("run_id"),
                    "ran_at": h.get("ran_at"),
                    "force": bool(h.get("force", False)),
                    "overall_status": h.get("overall_status"),
                    "results_count": len(h.get("results") or []),
                }
                for h in history
            ],
            "cron_command": self._cron_command(),
            "schtasks_command": self.scheduler.schtasks_cli_command(self.cfg.move_root),
        }

    def update_config(self, body: dict[str, Any]) -> dict[str, Any]:
        tasks = body.get("tasks")
        scheduler_patch = body.get("scheduler")
        if tasks is None and scheduler_patch is None:
            raise ValueError("Request body must include 'tasks' and/or 'scheduler'.")
        self.runner.save_config(
            self.cfg.move_root,
            tasks if tasks is not None else {},
            scheduler_update=scheduler_patch,
        )
        return self.get_state()

    def preview_auto_schedule(self, body: dict[str, Any]) -> dict[str, Any]:
        return self.scheduler.compute_auto_schedule(
            self.cfg.move_root,
            quiet_hours_start=body.get("quiet_hours_start"),
            quiet_hours_end=body.get("quiet_hours_end"),
            min_cooldown_gap_min=body.get("min_cooldown_gap_min"),
            timezone_mode=body.get("timezone"),
        )

    def apply_auto_schedule(self, body: dict[str, Any]) -> dict[str, Any]:
        res = self.scheduler.apply_auto_schedule(
            self.cfg.move_root,
            quiet_hours_start=body.get("quiet_hours_start"),
            quiet_hours_end=body.get("quiet_hours_end"),
            min_cooldown_gap_min=body.get("min_cooldown_gap_min"),
            timezone_mode=body.get("timezone"),
        )
        return {"schedule": res, **self.get_state()}

    def run_now(self, body: dict[str, Any]) -> dict[str, Any]:
        raw_ids = body.get("task_ids")
        task_ids: list[str] | None = None
        if raw_ids is not None:
            if not isinstance(raw_ids, list) or not all(isinstance(x, str) for x in raw_ids):
                raise ValueError("'task_ids' must be a list of strings.")
            task_ids = raw_ids
        run_rec = self.runner.run_night_crew(self.cfg.move_root, force=True, task_ids=task_ids)
        return {"run": run_rec, **self.get_state()}

    def get_history_run(self, run_id: str) -> dict[str, Any]:
        return self.runner.read_history_run(self.cfg.move_root, run_id)
