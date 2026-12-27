#!/usr/bin/env python3
"""M13.2 Cross-Harness Dispatch Bridge — thin CLI worker + local blackboard.

Implements a local-first task queue so Hermes, Antigravity, Codex, and future
harnesses can dispatch bounded tasks in isolated execution directories and collect
verified Independent Implementation Review receipts.

Commands:
  enqueue   Add a task to the blackboard queue (source harness dispatches)
  claim     Claim a pending task for execution by a target harness
  complete  Mark a task complete and generate an Independent Implementation Review receipt
  list      List tasks filtered by status
  receipt   Show the Independent Implementation Review receipt for a task
  status    Check the status of a task

Rule 009: zero model names, provider names, or routing logic. The active
harness decides its own model routing; this bridge carries none.
Rule 4: zero personal-intelligence dependency, path reference, or runtime
import in C:/src/move. Secrets only as ${VAR_NAME} placeholders.
Independent Implementation Review: builder != fresh reviewer for any transition out of CONCEIVE; the
reviewer field on a receipt must differ from the builder harness.
"""

from __future__ import annotations

import argparse
import json
import os
import shlex
import shutil
import subprocess
import sys
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

if __package__:
    from .delegation_telemetry import record_delegation_event
else:
    from delegation_telemetry import record_delegation_event

MOVE_ROOT = Path(__file__).resolve().parent.parent
_DISPATCH_ENV = os.environ.get("MOVE_DISPATCH_DIR")
DISPATCH_DIR = Path(_DISPATCH_ENV) if _DISPATCH_ENV else MOVE_ROOT / "workbench" / "active" / "dispatch"
TASKS_DIR = DISPATCH_DIR / "tasks"
RECEIPTS_DIR = DISPATCH_DIR / "receipts"
WORKTREES_DIR = DISPATCH_DIR / "worktrees"

TASK_STATUSES = ("pending", "claimed", "completed", "failed")
RECEIPT_STATUSES = ("approved", "rejected")


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def utc_iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def default_runtime_dir(root: Path | None = None) -> Path:
    """Resolve dispatch runtime dir; honor MOVE_DISPATCH_DIR only when root is omitted."""
    if root is not None:
        return root.resolve() / "workbench" / "active" / "dispatch"
    env_dir = os.environ.get("MOVE_DISPATCH_DIR")
    if env_dir:
        return Path(env_dir)
    return MOVE_ROOT / "workbench" / "active" / "dispatch"


def ensure_dirs() -> None:
    DISPATCH_DIR.mkdir(parents=True, exist_ok=True)
    TASKS_DIR.mkdir(parents=True, exist_ok=True)
    RECEIPTS_DIR.mkdir(parents=True, exist_ok=True)
    WORKTREES_DIR.mkdir(parents=True, exist_ok=True)


def task_path(task_id: str) -> Path:
    return TASKS_DIR / f"{task_id}.json"


def receipt_path(receipt_id: str) -> Path:
    return RECEIPTS_DIR / f"{receipt_id}.json"


def load_task(task_id: str) -> dict[str, Any] | None:
    path = task_path(task_id)
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def save_task(task: dict[str, Any]) -> None:
    ensure_dirs()
    task_path(task["task_id"]).write_text(
        json.dumps(task, indent=2) + "\n", encoding="utf-8"
    )


def save_receipt(receipt: dict[str, Any]) -> None:
    ensure_dirs()
    receipt_path(receipt["receipt_id"]).write_text(
        json.dumps(receipt, indent=2) + "\n", encoding="utf-8"
    )


def load_receipt(receipt_id: str) -> dict[str, Any] | None:
    path = receipt_path(receipt_id)
    if not path.is_file():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def new_task_id() -> str:
    return f"task-{uuid.uuid4().hex[:12]}"


def new_receipt_id() -> str:
    return f"rcv-{uuid.uuid4().hex[:12]}"


def create_worktree(task_id: str) -> Path:
    """Create an isolated execution directory for task execution.

    Uses a plain directory (not a git worktree) to avoid creating nested
    .git directories, per Constitutional Rule 3 (zero nested .git dirs).

    Returns the path under workbench/active/dispatch/worktrees/<task_id>/.
    """
    ensure_dirs()
    worktree_path = WORKTREES_DIR / task_id
    worktree_path.mkdir(parents=True, exist_ok=True)
    return worktree_path


def remove_worktree(task_id: str) -> None:
    """Remove an isolated execution directory after task completion."""
    worktree_path = WORKTREES_DIR / task_id
    if worktree_path.exists():
        shutil.rmtree(worktree_path, ignore_errors=True)


# ---------------------------------------------------------------------------
# Subcommands
# ---------------------------------------------------------------------------

def cmd_enqueue(args: argparse.Namespace) -> int:
    ensure_dirs()
    task_id = new_task_id()
    command = shlex.join(shlex.split(args.arg)) if args.arg else ""
    task: dict[str, Any] = {
        "task_id": task_id,
        "source_harness": args.source,
        "target_harness": args.target,
        "tool": args.tool,
        "command": command,
        "status": "pending",
        "created_at": utc_iso(utc_now()),
        "claimed_at": None,
        "claimed_by": None,
        "completed_at": None,
        "worktree": None,
        "receipt_id": None,
        "error": None,
    }
    save_task(task)
    print(json.dumps({"task_id": task_id, "status": "pending"}, indent=2))
    return 0


def cmd_claim(args: argparse.Namespace) -> int:
    task = load_task(args.task_id)
    if task is None:
        print(f"TASK_NOT_FOUND: '{args.task_id}'", file=sys.stderr)
        return 1
    if task["status"] != "pending":
        print(
            f"TASK_NOT_PENDING: '{args.task_id}' is '{task['status']}', not 'pending'",
            file=sys.stderr,
        )
        return 1
    if args.target and task["target_harness"] != args.target:
        print(
            f"TARGET_MISMATCH: task targets '{task['target_harness']}', "
            f"not '{args.target}'",
            file=sys.stderr,
        )
        return 1

    task["status"] = "claimed"
    task["claimed_at"] = utc_iso(utc_now())
    task["claimed_by"] = args.target or task["target_harness"]
    save_task(task)
    print(
        json.dumps(
            {
                "task_id": task["task_id"],
                "status": "claimed",
                "claimed_by": task["claimed_by"],
            },
            indent=2,
        )
    )
    return 0


def cmd_complete(args: argparse.Namespace) -> int:
    task = load_task(args.task_id)
    if task is None:
        print(f"TASK_NOT_FOUND: '{args.task_id}'", file=sys.stderr)
        return 1
    if task["status"] not in ("claimed", "completed"):
        print(
            f"TASK_NOT_CLAIMABLE: '{args.task_id}' is '{task['status']}'",
            file=sys.stderr,
        )
        return 1

    # Build isolated execution directory and run the command if present.
    stdout = ""
    stderr = ""
    exit_code = 0
    error = None
    worktree_path = None
    t0 = time.monotonic()

    if task["command"]:
        try:
            worktree_path = create_worktree(task["task_id"])
            proc = subprocess.run(
                task["command"],
                shell=True,
                capture_output=True,
                text=True,
                timeout=120,
                cwd=str(worktree_path),
            )
            stdout = proc.stdout
            stderr = proc.stderr
            exit_code = proc.returncode
        except subprocess.TimeoutExpired:
            error = "command timed out (120s)"
            exit_code = -1
        except Exception as exc:  # noqa: BLE001
            error = str(exc)
            exit_code = -1

    elapsed_ms = int((time.monotonic() - t0) * 1000)
    task["status"] = "failed" if error or exit_code != 0 else "completed"
    task["completed_at"] = utc_iso(utc_now())
    task["worktree"] = str(worktree_path) if worktree_path else None
    task["stdout"] = stdout
    task["stderr"] = stderr
    task["exit_code"] = exit_code
    task["error"] = error
    save_task(task)

    record_delegation_event(
        DISPATCH_DIR,
        event_id=task["task_id"],
        scope=task.get("tool") or "dispatch",
        privacy_tier=task.get("privacy_tier") or "tier-0-public",
        resource_id=task.get("claimed_by") or task.get("target_harness") or "unknown",
        ms=elapsed_ms,
        valid=(task["status"] == "completed"),
        error=error or (f"exit_code={exit_code}" if exit_code != 0 else None),
        actor=f"dispatch:{task.get('source_harness') or 'unknown'}->{task.get('claimed_by') or task.get('target_harness') or 'unknown'}",
        mode="sequential",
        status="done" if task["status"] == "completed" else "failed",
        target=task["task_id"],
        cost_tier=task.get("cost_tier"),
        session_id=task.get("session_id"),
    )

    # Generate Independent Implementation Review receipt. Builder = claimed_by (the executing harness).
    # Reviewer must differ from builder (builder != fresh reviewer).
    builder = task["claimed_by"] or task["target_harness"]
    reviewer = args.reviewer
    if reviewer == builder:
        print(
            f"INDEPENDENT_REVIEW_VIOLATION: reviewer '{reviewer}' equals builder '{builder}' "
            f"for task '{args.task_id}'",
            file=sys.stderr,
        )
        return 1

    receipt_status = "approved" if not error and exit_code == 0 else "rejected"
    receipt: dict[str, Any] = {
        "receipt_id": new_receipt_id(),
        "task_id": task["task_id"],
        "builder_harness": builder,
        "reviewer": reviewer,
        "reviewed_at": utc_iso(utc_now()),
        "status": receipt_status,
        "worktree": task["worktree"],
        "command": task["command"],
        "stdout": stdout,
        "stderr": stderr,
        "exit_code": exit_code,
        "error": error,
    }
    save_receipt(receipt)
    task["receipt_id"] = receipt["receipt_id"]
    save_task(task)

    print(json.dumps(receipt, indent=2))
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    ensure_dirs()
    status_filter = args.status
    results: list[dict[str, Any]] = []
    for path in sorted(TASKS_DIR.glob("*.json")):
        task = json.loads(path.read_text(encoding="utf-8"))
        if status_filter and task["status"] != status_filter:
            continue
        results.append(
            {
                "task_id": task["task_id"],
                "source_harness": task["source_harness"],
                "target_harness": task["target_harness"],
                "tool": task["tool"],
                "status": task["status"],
                "created_at": task["created_at"],
                "claimed_by": task.get("claimed_by"),
                "receipt_id": task.get("receipt_id"),
            }
        )
    results.sort(key=lambda t: t["created_at"], reverse=True)
    print(json.dumps(results, indent=2))
    return 0


def cmd_receipt(args: argparse.Namespace) -> int:
    task = load_task(args.task_id)
    if task is None:
        print(f"TASK_NOT_FOUND: '{args.task_id}'", file=sys.stderr)
        return 1
    receipt_id = task.get("receipt_id")
    if not receipt_id:
        print(f"NO_RECEIPT: task '{args.task_id}' has no receipt yet", file=sys.stderr)
        return 1
    path = receipt_path(receipt_id)
    if not path.is_file():
        print(f"RECEIPT_NOT_FOUND: '{receipt_id}'", file=sys.stderr)
        return 1
    print(path.read_text(encoding="utf-8"), end="")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    task = load_task(args.task_id)
    if task is None:
        print(f"TASK_NOT_FOUND: '{args.task_id}'", file=sys.stderr)
        return 1
    print(
        json.dumps(
            {
                "task_id": task["task_id"],
                "status": task["status"],
                "source_harness": task["source_harness"],
                "target_harness": task["target_harness"],
                "tool": task["tool"],
                "claimed_by": task.get("claimed_by"),
                "completed_at": task.get("completed_at"),
                "receipt_id": task.get("receipt_id"),
                "error": task.get("error"),
            },
            indent=2,
        )
    )
    return 0


# ---------------------------------------------------------------------------
# Parser
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="M13.2 Cross-Harness Dispatch Bridge (thin CLI worker + blackboard)."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    p_enq = subparsers.add_parser("enqueue", help="Add a task to the blackboard queue")
    p_enq.add_argument("--source", required=True, help="Source harness id")
    p_enq.add_argument("--target", required=True, help="Target harness id")
    p_enq.add_argument("--tool", required=True, help="Tool id to invoke (e.g. shell)")
    p_enq.add_argument("--arg", help="Tool argument string (shell-quoted)")
    p_enq.set_defaults(func=cmd_enqueue)

    p_clm = subparsers.add_parser("claim", help="Claim a pending task for execution")
    p_clm.add_argument("--task-id", required=True, help="Task id to claim")
    p_clm.add_argument(
        "--target", required=True, help="Target harness id claiming the task"
    )
    p_clm.set_defaults(func=cmd_claim)

    p_cmp = subparsers.add_parser(
        "complete", help="Mark a task complete and generate an Independent Implementation Review receipt"
    )
    p_cmp.add_argument("--task-id", required=True, help="Task id to complete")
    p_cmp.add_argument(
        "--reviewer", required=True, help="Fresh reviewer id (must differ from builder)"
    )
    p_cmp.set_defaults(func=cmd_complete)

    p_lst = subparsers.add_parser("list", help="List tasks filtered by status")
    p_lst.add_argument("--status", choices=TASK_STATUSES, help="Filter by status")
    p_lst.set_defaults(func=cmd_list)

    p_rcp = subparsers.add_parser("receipt", help="Show the Independent Implementation Review receipt for a task")
    p_rcp.add_argument("--task-id", required=True, help="Task id")
    p_rcp.set_defaults(func=cmd_receipt)

    p_sts = subparsers.add_parser("status", help="Check the status of a task")
    p_sts.add_argument("--task-id", required=True, help="Task id")
    p_sts.set_defaults(func=cmd_status)

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
