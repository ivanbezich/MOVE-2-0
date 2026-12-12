"""Configuration settings for the MOVE 2.0 Maintenance Visualizer."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path


def _default_move_root() -> Path:
    env_root = os.environ.get("MOVE_ROOT")
    if env_root:
        return Path(env_root).resolve()
    # apps/visualizer/backend/app/config.py -> 4 parents up is MOVE root
    return Path(__file__).resolve().parents[4]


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

    @classmethod
    def from_env(cls, move_root: Path | None = None) -> "VisualizerSettings":
        root = (move_root or _default_move_root()).resolve()
        host = os.environ.get("VISUALIZER_HOST", "127.0.0.1").strip() or "127.0.0.1"
        if host not in {"127.0.0.1", "localhost", "::1"}:
            # Enforce loopback-only binding guardrail in MVP
            host = "127.0.0.1"
        port = int(os.environ.get("VISUALIZER_PORT", "8787"))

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
            host=host,
            port=port,
            outbox_dir=outbox_dir,
            sessions_dir=sessions_dir,
            antigravity_conversation_service_url=ag_url,
            antigravity_conversation_token=ag_token,
        )
