"""Configuration settings for the MOVE 2.1 Holonic Visualizer."""

from __future__ import annotations

import os
from dataclasses import dataclass, field, replace
from pathlib import Path


def _default_engine_root() -> Path:
    env_engine = os.environ.get("MOVE_ENGINE_ROOT")
    if env_engine:
        return Path(env_engine).resolve()
    # apps/sync-tower/backend/app/config.py -> 4 parents up is MOVE Common engine root
    return Path(__file__).resolve().parents[4]


def _default_move_root() -> Path:
    env_root = os.environ.get("MOVE_ROOT")
    if env_root:
        return Path(env_root).resolve()
    return _default_engine_root()


@dataclass(frozen=True)
class VisualizerSettings:
    """Runtime settings resolved from environment variables (zero Tier-2 secrets)."""

    move_root: Path
    host: str
    port: int
    outbox_dir: Path
    sessions_dir: Path
    antigravity_conversation_service_url: str | None
    antigravity_conversation_token: str | None = field(default=None, repr=False)
    engine_root: Path = field(default_factory=_default_engine_root)

    def resolve_script(self, script_name: str) -> Path:
        """Resolve a deterministic script from move_root if complete, otherwise fall back to engine_root."""
        local_scripts = self.move_root / "scripts"
        if (
            (local_scripts / script_name).is_file()
            and (local_scripts / "mission_control_pickup.py").is_file()
            and (local_scripts / "mission_control_storage.py").is_file()
        ):
            return local_scripts / script_name
        return self.engine_root / "scripts" / script_name

    def for_workspace(self, workspace_root: Path) -> "VisualizerSettings":
        """Return a new settings instance pointed at a different mounted workspace root."""
        resolved = workspace_root.resolve()
        return replace(
            self,
            move_root=resolved,
            outbox_dir=resolved / "workbench" / "active" / "outbox",
            sessions_dir=resolved / "workbench" / "active" / "sessions",
        )

    @classmethod
    def from_env(cls, move_root: Path | None = None, engine_root: Path | None = None) -> "VisualizerSettings":
        eng = (engine_root or _default_engine_root()).resolve()
        root = (move_root or _default_move_root()).resolve()
        host = os.environ.get("VISUALIZER_HOST", "127.0.0.1").strip() or "127.0.0.1"
        if host not in {"127.0.0.1", "localhost", "::1"}:
            # Enforce loopback-only binding guardrail in MVP
            host = "127.0.0.1"
        port = int(os.environ.get("ANTIGRAVITY_SIDECAR_WEB_PORT") or os.environ.get("VISUALIZER_PORT") or "8787")

        outbox_env = os.environ.get("VISUALIZER_OUTBOX_DIR")
        outbox_dir = Path(outbox_env).resolve() if outbox_env else (root / "workbench" / "active" / "outbox")

        sessions_env = os.environ.get("VISUALIZER_SESSIONS_DIR")
        sessions_dir = (
            Path(sessions_env).resolve() if sessions_env else (root / "workbench" / "active" / "sessions")
        )

        ag_url = os.environ.get("ANTIGRAVITY_CONVERSATION_SERVICE_URL") or None
        ag_token = os.environ.get("ANTIGRAVITY_CONVERSATION_TOKEN") or None

        return cls(
            move_root=root,
            engine_root=eng,
            host=host,
            port=port,
            outbox_dir=outbox_dir,
            sessions_dir=sessions_dir,
            antigravity_conversation_service_url=ag_url,
            antigravity_conversation_token=ag_token,
        )
