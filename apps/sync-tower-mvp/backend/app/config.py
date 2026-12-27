"""Configuration and safe path resolution for Sync-Tower MVP (loopback-only)."""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path


def _detect_default_roots(app_root: Path) -> tuple[Path, Path]:
    """Detect engine_root (repo containing this app) and move_root (live MOVE root).

    When running inside a `.worktrees/<name>/` checkout, `move_root` defaults to the
    parent main MOVE checkout if it contains `continuity/views/mission-control-snapshot.json`,
    so the operator immediately sees live Mission Control state without mutating `main`.
    """
    # app_root = <repo>/apps/sync-tower-mvp
    repo_root = app_root.parent.parent.resolve()
    engine_root = Path(os.environ.get("MOVE_ENGINE_ROOT", str(repo_root))).resolve()

    env_move_root = os.environ.get("MOVE_ROOT")
    if env_move_root:
        return Path(env_move_root).resolve(), engine_root

    # If inside .worktrees/<branch>, prefer parent repo for live continuity state
    if repo_root.parent.name == ".worktrees":
        parent_repo = repo_root.parent.parent.resolve()
        if (parent_repo / "continuity" / "views" / "mission-control-snapshot.json").exists():
            return parent_repo, engine_root

    return repo_root, engine_root


@dataclass(frozen=True)
class MvpSettings:
    move_root: Path
    engine_root: Path
    app_root: Path
    frontend_dist: Path
    host: str = "127.0.0.1"
    port: int = 8787

    @classmethod
    def from_env(
        cls,
        move_root: Path | None = None,
        engine_root: Path | None = None,
        port: int | None = None,
    ) -> "MvpSettings":
        app_root = Path(__file__).resolve().parents[2]
        detected_move, detected_engine = _detect_default_roots(app_root)
        resolved_move = (move_root or detected_move).resolve()
        resolved_engine = (engine_root or detected_engine).resolve()
        resolved_port = port if port is not None else int(os.environ.get("SYNC_TOWER_PORT", os.environ.get("SYNC_TOWER_MVP_PORT", "8787")))
        # Hard-lock host to loopback 127.0.0.1 (Deployment Operations Red Line 4)
        return cls(
            move_root=resolved_move,
            engine_root=resolved_engine,
            app_root=app_root,
            frontend_dist=app_root / "frontend" / "dist",
            host="127.0.0.1",
            port=resolved_port,
        )

    def with_move_root(self, new_move_root: Path) -> "MvpSettings":
        return MvpSettings(
            move_root=new_move_root.resolve(),
            engine_root=self.engine_root,
            app_root=self.app_root,
            frontend_dist=self.frontend_dist,
            host=self.host,
            port=self.port,
        )


def get_anchored_sha(repo_root: Path) -> str:
    if not (repo_root / ".git").exists():
        return "0000000"
    res = subprocess.run(
        ["git", "-C", str(repo_root), "rev-parse", "--short", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    sha = res.stdout.strip()
    return sha if res.returncode == 0 and sha else "0000000"
