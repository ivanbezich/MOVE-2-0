#!/usr/bin/env python3
"""Cross-platform, vendor-free launcher for MOVE 2.1 Sync-Tower."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_HOST = "127.0.0.1"
DEFAULT_PORT = 8787


def _runtime_dir(repo_root: Path) -> Path:
    return repo_root / "continuity" / ".mc-local"


def _pid_path(repo_root: Path) -> Path:
    return _runtime_dir(repo_root) / "sync-tower.pid"


def _log_path(repo_root: Path) -> Path:
    return _runtime_dir(repo_root) / "sync-tower.log"


def _backend_dir(repo_root: Path) -> Path:
    return repo_root / "apps" / "sync-tower-mvp" / "backend"


def _frontend_dir(repo_root: Path) -> Path:
    return repo_root / "apps" / "sync-tower-mvp" / "frontend"


def _frontend_dist_index(repo_root: Path) -> Path:
    return _frontend_dir(repo_root) / "dist" / "index.html"


def _venv_python(repo_root: Path) -> Path:
    venv_dir = _backend_dir(repo_root) / ".venv"
    if os.name == "nt":
        return venv_dir / "Scripts" / "python.exe"
    return venv_dir / "bin" / "python"


def _bootstrap_hint() -> str:
    if os.name == "nt":
        return "py -3 -B scripts/sync_tower.py bootstrap"
    return "python3 -B scripts/sync_tower.py bootstrap"


def _python_candidates(repo_root: Path) -> list[list[str]]:
    candidates: list[list[str]] = []
    venv_py = _venv_python(repo_root)
    if venv_py.is_file():
        candidates.append([str(venv_py)])

    if sys.executable:
        candidates.append([sys.executable])

    for name in ("python", "python3"):
        found = shutil.which(name)
        if found:
            candidates.append([found])

    if os.name == "nt" and shutil.which("py"):
        candidates.append(["py", "-3"])

    deduped: list[list[str]] = []
    seen: set[tuple[str, ...]] = set()
    for cmd in candidates:
        key = tuple(cmd)
        if key not in seen:
            seen.add(key)
            deduped.append(cmd)
    return deduped


def resolve_backend_python(repo_root: Path) -> list[str] | None:
    """Return the first Python command capable of importing stdlib Sync-Tower app.server."""
    for cmd in _python_candidates(repo_root):
        try:
            proc = subprocess.run(
                [*cmd, "-B", "-c", "import app.server"],
                cwd=str(_backend_dir(repo_root)),
                env=_build_child_env(repo_root, DEFAULT_PORT),
                capture_output=True,
                text=True,
                timeout=5,
                check=False,
            )
        except (OSError, subprocess.SubprocessError):
            continue
        if proc.returncode == 0:
            return cmd
    return None


def check_health(host: str, port: int, timeout: float = 2.0) -> dict[str, Any] | None:
    """Return parsed /api/health JSON if Sync-Tower is healthy, else None."""
    url = f"http://{host}:{port}/api/health"
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            if resp.status != 200:
                return None
            payload = json.loads(resp.read().decode("utf-8"))
    except (urllib.error.URLError, TimeoutError, ValueError, OSError):
        return None
    if isinstance(payload, dict) and payload.get("status") == "ok":
        return payload
    return None


def _read_pid_record(repo_root: Path) -> dict[str, Any] | None:
    path = _pid_path(repo_root)
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return data if isinstance(data, dict) else None


def _write_pid_record(repo_root: Path, record: dict[str, Any]) -> None:
    runtime = _runtime_dir(repo_root)
    runtime.mkdir(parents=True, exist_ok=True)
    _pid_path(repo_root).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def _remove_pid_record(repo_root: Path) -> None:
    try:
        _pid_path(repo_root).unlink()
    except FileNotFoundError:
        pass


def _build_child_env(repo_root: Path, port: int) -> dict[str, str]:
    env = os.environ.copy()
    env.pop("ANTIGRAVITY_SIDECAR_WEB_PORT", None)
    env["MOVE_ROOT"] = str(repo_root)
    env["MOVE_ENGINE_ROOT"] = str(repo_root)
    env["VISUALIZER_HOST"] = DEFAULT_HOST
    env["VISUALIZER_PORT"] = str(port)
    env["SYNC_TOWER_PORT"] = str(port)
    env["SYNC_TOWER_MVP_PORT"] = str(port)
    if "SEED_VAULT" not in env and "SEED_VAULT_PATH" not in env:
        default_vault = repo_root.parent / "seed-vault"
        if default_vault.is_dir():
            env["SEED_VAULT"] = str(default_vault)
    return env


def _spawn_detached_backend(
    python_cmd: list[str],
    repo_root: Path,
    port: int,
) -> subprocess.Popen[bytes]:
    runtime = _runtime_dir(repo_root)
    runtime.mkdir(parents=True, exist_ok=True)
    log_file = _log_path(repo_root)
    backend_dir = _backend_dir(repo_root)
    env = _build_child_env(repo_root, port)

    kwargs: dict[str, Any] = {
        "cwd": str(backend_dir),
        "env": env,
        "stdin": subprocess.DEVNULL,
    }
    if os.name == "nt":
        base_flags = (
            getattr(subprocess, "DETACHED_PROCESS", 0x00000008)
            | getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0x00000200)
            | getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        )
        breakaway_flag = getattr(subprocess, "CREATE_BREAKAWAY_FROM_JOB", 0x01000000)
        with open(log_file, "ab") as log_handle:
            kwargs["stdout"] = log_handle
            kwargs["stderr"] = subprocess.STDOUT
            try:
                kwargs["creationflags"] = base_flags | breakaway_flag
                proc = subprocess.Popen([*python_cmd, "-B", "-m", "app.server", "--port", str(port)], **kwargs)
            except OSError as exc:
                if not isinstance(exc, PermissionError) and getattr(exc, "winerror", None) != 5:
                    raise
                kwargs["creationflags"] = base_flags
                proc = subprocess.Popen([*python_cmd, "-B", "-m", "app.server", "--port", str(port)], **kwargs)
    else:
        kwargs["start_new_session"] = True
        with open(log_file, "ab") as log_handle:
            kwargs["stdout"] = log_handle
            kwargs["stderr"] = subprocess.STDOUT
            proc = subprocess.Popen([*python_cmd, "-B", "-m", "app.server", "--port", str(port)], **kwargs)
    return proc


def _emit(payload: dict[str, Any], message: str, as_json: bool) -> None:
    if as_json:
        print(json.dumps(payload))
    else:
        print(message)


def cmd_ensure(
    repo_root: Path,
    port: int,
    wait_seconds: float,
    strict: bool,
    as_json: bool,
) -> int:
    url = f"http://{DEFAULT_HOST}:{port}"
    health = check_health(DEFAULT_HOST, port)
    if health is not None:
        _emit(
            {
                "status": "running",
                "already_running": True,
                "url": url,
                "health": health,
            },
            f"Sync-Tower running: {url} (already listening)",
            as_json,
        )
        return 0

    python_cmd = resolve_backend_python(repo_root)
    if python_cmd is None:
        hint = _bootstrap_hint()
        msg = (
            f"Sync-Tower not started: backend dependencies (fastapi, uvicorn) not found. "
            f"Run `{hint}` once on this machine to set up the local UI."
        )
        _emit(
            {
                "status": "missing_dependencies",
                "url": url,
                "bootstrap_command": hint,
            },
            msg,
            as_json,
        )
        return 1 if strict else 0

    dist_ready = _frontend_dist_index(repo_root).is_file()
    if not dist_ready and not as_json:
        print(
            f"Warning: frontend UI bundle not built yet ({_frontend_dist_index(repo_root)}). "
            f"Run `{_bootstrap_hint()}` to build the SPA.",
            file=sys.stderr,
        )

    proc = _spawn_detached_backend(python_cmd, repo_root, port)
    record = {
        "pid": proc.pid,
        "host": DEFAULT_HOST,
        "port": port,
        "python": python_cmd,
        "started_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }
    _write_pid_record(repo_root, record)

    deadline = time.monotonic() + max(wait_seconds, 0.25)
    while time.monotonic() < deadline:
        health = check_health(DEFAULT_HOST, port, timeout=2.0)
        if health is not None:
            _emit(
                {
                    "status": "started",
                    "already_running": False,
                    "pid": proc.pid,
                    "url": url,
                    "frontend_dist_ready": dist_ready,
                    "health": health,
                },
                f"Sync-Tower started: {url} (pid {proc.pid})",
                as_json,
            )
            return 0
        if proc.poll() is not None:
            break
        time.sleep(0.25)

    msg = f"Sync-Tower failed to become healthy at {url} (check {_log_path(repo_root)})."
    _emit(
        {
            "status": "failed",
            "pid": proc.pid,
            "url": url,
            "log_path": str(_log_path(repo_root)),
        },
        msg,
        as_json,
    )
    return 1 if strict else 0


def cmd_status(repo_root: Path, port: int, as_json: bool) -> int:
    url = f"http://{DEFAULT_HOST}:{port}"
    health = check_health(DEFAULT_HOST, port)
    pid_record = _read_pid_record(repo_root)
    dist_ready = _frontend_dist_index(repo_root).is_file()
    backend_py = resolve_backend_python(repo_root)
    payload = {
        "status": "running" if health is not None else "stopped",
        "url": url,
        "frontend_dist_ready": dist_ready,
        "backend_python_ready": backend_py is not None,
        "backend_python": backend_py,
        "pid_record": pid_record,
        "health": health,
    }
    if health is not None:
        pid_text = f" pid={pid_record.get('pid')}" if pid_record and pid_record.get("pid") else ""
        _emit(
            payload,
            f"Sync-Tower running: {url}{pid_text} (dist_ready={dist_ready})",
            as_json,
        )
        return 0
    _emit(
        payload,
        f"Sync-Tower stopped ({url}; backend_python_ready={backend_py is not None}, dist_ready={dist_ready})",
        as_json,
    )
    return 1


def cmd_stop(repo_root: Path, port: int, as_json: bool) -> int:
    pid_record = _read_pid_record(repo_root)
    if not pid_record or not isinstance(pid_record.get("pid"), int):
        _remove_pid_record(repo_root)
        _emit(
            {"status": "stopped", "pid": None, "url": f"http://{DEFAULT_HOST}:{port}"},
            "Sync-Tower stopped (no active PID record).",
            as_json,
        )
        return 0

    pid = pid_record["pid"]
    if os.name == "nt":
        subprocess.run(
            ["taskkill", "/PID", str(pid), "/T", "/F"],
            capture_output=True,
            text=True,
            check=False,
        )
    else:
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    _remove_pid_record(repo_root)
    _emit(
        {"status": "stopped", "pid": pid, "url": f"http://{DEFAULT_HOST}:{port}"},
        f"Sync-Tower stopped (pid {pid}).",
        as_json,
    )
    return 0


def cmd_bootstrap(repo_root: Path) -> int:
    backend_dir = _backend_dir(repo_root)
    frontend_dir = _frontend_dir(repo_root)
    venv_dir = backend_dir / ".venv"
    venv_py = _venv_python(repo_root)

    if not venv_py.is_file():
        print(f"Creating backend virtualenv at {venv_dir}...")
        subprocess.run([sys.executable, "-m", "venv", str(venv_dir)], check=True)

    reqs = backend_dir / "requirements.txt"
    print(f"Installing backend dependencies from {reqs}...")
    subprocess.run([str(venv_py), "-m", "pip", "install", "-r", str(reqs)], check=True)

    npm_exe = shutil.which("npm")
    if not npm_exe:
        raise RuntimeError("`npm` not found on PATH; install Node.js to build the Sync-Tower frontend.")

    install_cmd = "ci" if (frontend_dir / "package-lock.json").is_file() else "install"
    print(f"Installing frontend dependencies (`npm {install_cmd}`)...")
    subprocess.run([npm_exe, "--prefix", str(frontend_dir), install_cmd], check=True)

    print("Building frontend SPA (`npm run build`)...")
    subprocess.run([npm_exe, "--prefix", str(frontend_dir), "run", "build"], check=True)
    print(f"Sync-Tower bootstrap complete. Start with: `{sys.executable} -B scripts/sync_tower.py ensure`")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Cross-platform, vendor-free MOVE 2.1 Sync-Tower CLI.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    for name in ("ensure", "status", "stop", "bootstrap"):
        sub = subparsers.add_parser(name)
        sub.add_argument("--root", default=".", help="MOVE repository root (default: .)")
        if name != "bootstrap":
            sub.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"Loopback port (default: {DEFAULT_PORT})")
            sub.add_argument("--json", action="store_true", help="Emit machine-readable JSON output")
        if name == "ensure":
            sub.add_argument("--wait-seconds", type=float, default=15.0, help="Health-check wait timeout")
            sub.add_argument("--strict", action="store_true", help="Exit non-zero if Sync-Tower cannot start")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    repo_root = Path(args.root).resolve()

    if args.command == "ensure":
        return cmd_ensure(repo_root, args.port, args.wait_seconds, args.strict, args.json)
    if args.command == "status":
        return cmd_status(repo_root, args.port, args.json)
    if args.command == "stop":
        return cmd_stop(repo_root, args.port, args.json)
    if args.command == "bootstrap":
        return cmd_bootstrap(repo_root)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
