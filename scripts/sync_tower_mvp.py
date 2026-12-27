"""Vendor-free 1-command local launcher for Sync-Tower MVP (127.0.0.1:8788)."""

from __future__ import annotations

import argparse
import json
import os
import signal
import subprocess
import sys
import time
from pathlib import Path
from urllib.error import URLError
from urllib.request import urlopen

DEFAULT_PORT = 8787
DEFAULT_HOST = "127.0.0.1"


def _repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _pid_file(repo_root: Path) -> Path:
    runtime_dir = repo_root / "apps" / "sync-tower-mvp" / ".runtime"
    runtime_dir.mkdir(parents=True, exist_ok=True)
    return runtime_dir / "sync-tower-mvp.pid"


def _probe_health(port: int, timeout: float = 1.5) -> dict | None:
    try:
        with urlopen(f"http://{DEFAULT_HOST}:{port}/api/health", timeout=timeout) as resp:
            if resp.status == 200:
                return json.loads(resp.read().decode("utf-8"))
    except (URLError, OSError, ValueError):
        return None
    return None


def cmd_status(port: int) -> int:
    health = _probe_health(port)
    if health:
        print(f"Sync-Tower MVP running: http://{DEFAULT_HOST}:{port} (sha={health.get('anchored_sha')}, ws={health.get('active_workspace_id')})")
        print(json.dumps(health, indent=2))
        return 0
    print(f"Sync-Tower MVP stopped (http://{DEFAULT_HOST}:{port} unreachable)")
    return 1


def cmd_stop(repo_root: Path, port: int) -> int:
    pid_path = _pid_file(repo_root)
    if not pid_path.exists():
        print("No PID file found; checking port status...")
        return 0 if _probe_health(port) is None else 1

    try:
        pid = int(pid_path.read_text(encoding="utf-8").strip())
    except ValueError:
        pid_path.unlink(missing_ok=True)
        print("Invalid PID file cleaned.")
        return 0

    try:
        if os.name == "nt":
            subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True, check=False)
        else:
            os.kill(pid, signal.SIGTERM)
    except OSError:
        pass
    finally:
        pid_path.unlink(missing_ok=True)

    time.sleep(0.5)
    if _probe_health(port) is None:
        print(f"Sync-Tower MVP stopped cleanly (pid={pid}).")
        return 0
    print(f"Warning: port {port} still responding after stopping pid={pid}.")
    return 1


def cmd_ensure(repo_root: Path, port: int, move_root: Path | None) -> int:
    existing = _probe_health(port)
    if existing and existing.get("app") == "sync-tower-mvp":
        print(f"Sync-Tower MVP running: http://{DEFAULT_HOST}:{port} (already listening)")
        return 0

    backend_dir = repo_root / "apps" / "sync-tower-mvp" / "backend"
    env = os.environ.copy()
    env["PYTHONPATH"] = str(backend_dir)
    env["SYNC_TOWER_MVP_PORT"] = str(port)
    if move_root:
        env["MOVE_ROOT"] = str(move_root.resolve())

    cmd = [sys.executable, "-B", "-m", "app.server", "--port", str(port)]
    if move_root:
        cmd.extend(["--move-root", str(move_root.resolve())])

    runtime_dir = repo_root / "apps" / "sync-tower-mvp" / ".runtime"
    runtime_dir.mkdir(parents=True, exist_ok=True)
    log_path = runtime_dir / "server.log"

    creationflags = 0
    if os.name == "nt":
        creationflags = subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.CREATE_NO_WINDOW

    with log_path.open("ab") as log_f:
        proc = subprocess.Popen(
            cmd,
            cwd=str(backend_dir),
            env=env,
            stdout=log_f,
            stderr=log_f,
            creationflags=creationflags,
            close_fds=True,
        )

    _pid_file(repo_root).write_text(str(proc.pid), encoding="utf-8")

    for _ in range(30):
        health = _probe_health(port, timeout=1.0)
        if health and health.get("app") == "sync-tower-mvp":
            print(f"Sync-Tower MVP started: http://{DEFAULT_HOST}:{port} (pid={proc.pid}, sha={health.get('anchored_sha')})")
            return 0
        time.sleep(0.25)

    print(f"ERROR: Sync-Tower MVP failed to pass /api/health on http://{DEFAULT_HOST}:{port}. See {log_path}")
    return 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Manage Sync-Tower MVP local loopback server.")
    parser.add_argument("action", choices=["ensure", "start", "status", "stop"], default="ensure", nargs="?")
    parser.add_argument("--port", type=int, default=int(os.environ.get("SYNC_TOWER_MVP_PORT", str(DEFAULT_PORT))))
    parser.add_argument("--move-root", type=Path, default=None)
    args = parser.parse_args()

    repo_root = _repo_root()
    if args.action == "status":
        return cmd_status(args.port)
    if args.action == "stop":
        return cmd_stop(repo_root, args.port)
    return cmd_ensure(repo_root, args.port, args.move_root)


if __name__ == "__main__":
    raise SystemExit(main())
