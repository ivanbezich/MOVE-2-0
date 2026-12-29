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


_ANCHORED_SHA_CACHE: dict[Path, tuple[tuple[int | None, ...], str]] = {}


def _git_head_mtime_signature(repo_root: Path) -> tuple[int | None, ...] | None:
    dot_git = repo_root / ".git"
    if dot_git.is_dir():
        git_dir = dot_git
        common_dir = dot_git
    elif dot_git.is_file():
        try:
            raw = dot_git.read_text(encoding="utf-8", errors="replace").strip()
        except OSError:
            return None
        if not raw.lower().startswith("gitdir:"):
            return None
        rel = raw.split(":", 1)[1].strip()
        git_dir = (Path(rel) if Path(rel).is_absolute() else (repo_root / rel)).resolve()
        commondir_file = git_dir / "commondir"
        if commondir_file.is_file():
            try:
                cd_rel = commondir_file.read_text(encoding="utf-8", errors="replace").strip()
                common_dir = (git_dir / cd_rel).resolve()
            except OSError:
                common_dir = git_dir
        else:
            common_dir = git_dir
    else:
        return None

    head_file = git_dir / "HEAD"
    try:
        head_st = head_file.stat()
        head_text = head_file.read_text(encoding="utf-8", errors="replace").strip()
    except OSError:
        return None

    ref_mtime: int | None = None
    if head_text.startswith("ref:"):
        ref_rel = head_text[4:].strip()
        for base_dir in (git_dir, common_dir):
            ref_path = base_dir / ref_rel
            if ref_path.is_file():
                try:
                    ref_mtime = ref_path.stat().st_mtime_ns
                except OSError:
                    ref_mtime = None
                break

    packed_mtime: int | None = None
    packed_refs = common_dir / "packed-refs"
    if packed_refs.is_file():
        try:
            packed_mtime = packed_refs.stat().st_mtime_ns
        except OSError:
            packed_mtime = None

    return (head_st.st_mtime_ns, ref_mtime, packed_mtime)


def get_anchored_sha(repo_root: Path) -> str:
    if not (repo_root / ".git").exists():
        return "0000000"
    resolved = repo_root.resolve()
    sig = _git_head_mtime_signature(resolved)
    if sig is not None:
        cached = _ANCHORED_SHA_CACHE.get(resolved)
        if cached is not None and cached[0] == sig:
            return cached[1]
    res = subprocess.run(
        ["git", "-C", str(repo_root), "rev-parse", "--short", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    sha = res.stdout.strip()
    result = sha if res.returncode == 0 and sha else "0000000"
    if sig is not None:
        _ANCHORED_SHA_CACHE[resolved] = (sig, result)
    return result
