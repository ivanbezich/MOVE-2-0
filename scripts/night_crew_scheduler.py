"""Deterministic pool-aware auto-scheduler for MOVE Night Crew v2.

Distributes enabled Night Crew tasks across quiet-hours time slots and days of
the week without overlapping tasks that share the same concurrency pool
(r0_cpu, local_vram, oracle_cpu, cloud_quota).
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import night_crew_runner as ncr  # noqa: E402

WEEKLY_SPREAD_ORDER: tuple[str, ...] = ("mon", "wed", "fri", "tue", "thu", "sat", "sun")


def _parse_hhmm_minutes(hhmm: str) -> int:
    m = ncr.TIME_HHMM_RE.match(hhmm.strip())
    if not m:
        raise ValueError(f"Invalid HH:MM time: '{hhmm}'")
    return int(m.group(1)) * 60 + int(m.group(2))


def _format_minutes(total_min: int) -> str:
    wrapped = total_min % (24 * 60)
    return f"{wrapped // 60:02d}:{wrapped % 60:02d}"


def _window_bounds(start_hhmm: str, end_hhmm: str) -> tuple[int, int]:
    start_m = _parse_hhmm_minutes(start_hhmm)
    end_m = _parse_hhmm_minutes(end_hhmm)
    if end_m <= start_m:
        end_m += 24 * 60
    return start_m, end_m


def _overlaps(a_start: int, a_end: int, b_start: int, b_end: int) -> bool:
    return a_start < b_end and b_start < a_end


def _find_slot(
    occupied_by_day: dict[str, list[tuple[int, int]]],
    days: list[str],
    win_start: int,
    win_end: int,
    duration: int,
    gap: int,
) -> int | None:
    span = duration + gap
    candidates: list[int] = [win_start]
    for d in days:
        for _, occ_end in occupied_by_day.get(d, []):
            candidates.append(occ_end)
    for start in sorted(set(candidates)):
        if start < win_start or start + duration > win_end:
            continue
        end = start + span
        if all(
            not _overlaps(start, end, occ_s, occ_e)
            for d in days
            for occ_s, occ_e in occupied_by_day.get(d, [])
        ):
            return start
    return None


def schtasks_cli_command(root: Path) -> str:
    scheduler_script = root.resolve() / "scripts" / "night_crew_scheduler.py"
    return f'py -3 -B "{scheduler_script}" --root "{root.resolve()}" --install-schtasks'


def build_schtasks_args(root: Path, task_name: str = "MOVE_NightCrew") -> list[str]:
    runner_script = root.resolve() / "scripts" / "night_crew_runner.py"
    tr = f'py -3 -B "{runner_script}" --root "{root.resolve()}"'
    return [
        "schtasks",
        "/Create",
        "/TN",
        task_name,
        "/SC",
        "HOURLY",
        "/MO",
        "1",
        "/TR",
        tr,
        "/F",
    ]


def compute_auto_schedule(
    root: Path,
    *,
    quiet_hours_start: str | None = None,
    quiet_hours_end: str | None = None,
    min_cooldown_gap_min: int | None = None,
    timezone_mode: str | None = None,
) -> dict[str, Any]:
    root = root.resolve()
    cfg = ncr.load_config(root)
    sched = dict(cfg.get("scheduler") or ncr.DEFAULT_SCHEDULER)
    if quiet_hours_start is not None:
        _parse_hhmm_minutes(quiet_hours_start)
        sched["quiet_hours_start"] = quiet_hours_start
    if quiet_hours_end is not None:
        _parse_hhmm_minutes(quiet_hours_end)
        sched["quiet_hours_end"] = quiet_hours_end
    if min_cooldown_gap_min is not None:
        if not isinstance(min_cooldown_gap_min, int) or isinstance(min_cooldown_gap_min, bool) or not (0 <= min_cooldown_gap_min <= 120):
            raise ValueError("min_cooldown_gap_min must be an integer between 0 and 120.")
        sched["min_cooldown_gap_min"] = min_cooldown_gap_min
    if timezone_mode is not None:
        if timezone_mode not in ("local", "utc"):
            raise ValueError("timezone must be 'local' or 'utc'.")
        sched["timezone"] = timezone_mode

    win_start, win_end = _window_bounds(sched["quiet_hours_start"], sched["quiet_hours_end"])
    gap = int(sched["min_cooldown_gap_min"])

    tasks_cfg = cfg["tasks"]
    freq_rank = {"weekly": 0, "daily": 1, "every_6h": 2}
    active_ids = [
        item["task_id"]
        for item in ncr.CATALOG
        if tasks_cfg[item["task_id"]]["enabled"] and tasks_cfg[item["task_id"]]["frequency"] != "manual"
    ]
    active_ids.sort(
        key=lambda tid: (
            freq_rank.get(tasks_cfg[tid]["frequency"], 9),
            -int(tasks_cfg[tid]["estimated_duration_min"]),
            tid,
        )
    )

    # pool -> day -> list[(start_min, end_min_with_gap)]
    occupied: dict[str, dict[str, list[tuple[int, int]]]] = {}
    pool_day_load: dict[str, dict[str, int]] = {}
    timeline: dict[str, list[dict[str, Any]]] = {d: [] for d in ncr.DAYS_OF_WEEK}
    proposed_tasks: dict[str, dict[str, Any]] = {}
    diff: list[dict[str, Any]] = []
    conflicts: list[str] = []

    weekly_cursor = 0
    for tid in active_ids:
        t_cfg = tasks_cfg[tid]
        pool = str(t_cfg["pool"])
        lane = str(t_cfg["lane"])
        dur = int(t_cfg["estimated_duration_min"])
        freq = str(t_cfg["frequency"])
        occ_pool = occupied.setdefault(pool, {d: [] for d in ncr.DAYS_OF_WEEK})
        load_pool = pool_day_load.setdefault(pool, {d: 0 for d in ncr.DAYS_OF_WEEK})

        if freq == "weekly":
            ordered_days = sorted(
                WEEKLY_SPREAD_ORDER,
                key=lambda d: (load_pool[d], WEEKLY_SPREAD_ORDER.index(d)),
            )
            chosen_day = ordered_days[weekly_cursor % 1]
            target_days = [chosen_day]
            weekly_cursor += 1
        else:
            target_days = list(ncr.DAYS_OF_WEEK)

        slot_start = _find_slot(occ_pool, target_days, win_start, win_end, dur, gap)
        if slot_start is None:
            conflicts.append(
                f"{tid} ({lane}/{pool}, {dur}m) could not fit cleanly inside {sched['quiet_hours_start']}–{sched['quiet_hours_end']}."
            )
            slot_start = max(win_start, win_end - dur)

        new_time = _format_minutes(slot_start)
        end_time = _format_minutes(slot_start + dur)
        for d in target_days:
            occ_pool[d].append((slot_start, slot_start + dur + gap))
            load_pool[d] += dur + gap
            timeline[d].append(
                {
                    "task_id": tid,
                    "title": ncr.CATALOG_BY_ID[tid]["title"],
                    "start_time": new_time,
                    "end_time": end_time,
                    "lane": lane,
                    "pool": pool,
                    "duration_min": dur,
                }
            )

        proposed_tasks[tid] = {
            "preferred_time": new_time,
            "days_of_week": target_days,
            "lane": lane,
            "pool": pool,
            "estimated_duration_min": dur,
        }
        old_time = t_cfg.get("preferred_time")
        old_days = list(t_cfg.get("days_of_week") or ncr.DAYS_OF_WEEK)
        diff.append(
            {
                "task_id": tid,
                "title": ncr.CATALOG_BY_ID[tid]["title"],
                "old_time": old_time,
                "new_time": new_time,
                "old_days": old_days,
                "new_days": target_days,
                "lane": lane,
                "pool": pool,
                "estimated_duration_min": dur,
                "changed": (old_time != new_time) or (old_days != target_days),
            }
        )

    for d in ncr.DAYS_OF_WEEK:
        timeline[d].sort(key=lambda slot: (slot["start_time"], slot["pool"], slot["task_id"]))

    return {
        "scheduler": sched,
        "proposed_tasks": proposed_tasks,
        "diff": diff,
        "timeline": timeline,
        "conflicts": conflicts,
        "schtasks_command": schtasks_cli_command(root),
    }


def apply_auto_schedule(
    root: Path,
    *,
    quiet_hours_start: str | None = None,
    quiet_hours_end: str | None = None,
    min_cooldown_gap_min: int | None = None,
    timezone_mode: str | None = None,
) -> dict[str, Any]:
    preview = compute_auto_schedule(
        root,
        quiet_hours_start=quiet_hours_start,
        quiet_hours_end=quiet_hours_end,
        min_cooldown_gap_min=min_cooldown_gap_min,
        timezone_mode=timezone_mode,
    )
    tasks_patch = {
        tid: {
            "preferred_time": entry["preferred_time"],
            "days_of_week": entry["days_of_week"],
        }
        for tid, entry in preview["proposed_tasks"].items()
    }
    ncr.save_config(root, tasks_patch, scheduler_update=preview["scheduler"])
    return {"applied": True, **preview}


def main() -> int:
    parser = argparse.ArgumentParser(description="Pool-aware Night Crew v2 auto-scheduler.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Path to MOVE workspace root")
    parser.add_argument("--preview", action="store_true", help="Compute and print proposed schedule without saving")
    parser.add_argument("--apply", action="store_true", help="Apply computed schedule to local Night Crew config")
    parser.add_argument("--install-schtasks", action="store_true", help="CLI-only: register hourly Night Crew task in Windows Task Scheduler")
    parser.add_argument("--dry-run", action="store_true", help="With --install-schtasks, print command without executing")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    if args.install_schtasks:
        cmd = build_schtasks_args(args.root)
        if args.dry_run:
            print("DRY-RUN:", subprocess.list2cmdline(cmd))
            return 0
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.stdout.strip():
            print(proc.stdout.strip())
        if proc.stderr.strip():
            print(proc.stderr.strip(), file=sys.stderr)
        return proc.returncode

    if args.apply:
        res = apply_auto_schedule(args.root)
    else:
        res = compute_auto_schedule(args.root)

    if args.json:
        print(json.dumps(res, indent=2))
    else:
        mode = "APPLIED" if res.get("applied") else "PREVIEW"
        sched = res["scheduler"]
        print(f"NIGHT_CREW_SCHEDULE [{mode}] tz={sched['timezone']} quiet={sched['quiet_hours_start']}-{sched['quiet_hours_end']} gap={sched['min_cooldown_gap_min']}m")
        for row in res["diff"]:
            days_str = ",".join(row["new_days"])
            print(f"  - {row['task_id']} [{row['lane']}/{row['pool']}]: {row['old_time'] or 'unset'} -> {row['new_time']} ({days_str})")
        if res["conflicts"]:
            print("CONFLICTS:")
            for c in res["conflicts"]:
                print(f"  ! {c}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
