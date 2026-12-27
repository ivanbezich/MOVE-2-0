"""Governed Human Gate Approval Authority transition wrapper delegating strictly to mission_control_transition.py."""

from __future__ import annotations

import subprocess
import sys
import uuid
from pathlib import Path
from typing import Any

from .config import MvpSettings

VALID_ACTIONS = {"claim", "transition", "release"}
VALID_LANES = {"backlog", "ready", "in-progress", "review", "blocked", "done"}


class TransitionService:
    def __init__(self, settings: MvpSettings) -> None:
        self._cfg = settings

    def _resolve_script(self) -> Path:
        script = self._cfg.engine_root / "scripts" / "mission_control_transition.py"
        if not script.exists():
            script = self._cfg.move_root / "scripts" / "mission_control_transition.py"
        if not script.exists():
            raise FileNotFoundError("scripts/mission_control_transition.py not found.")
        return script

    def build_command(self, item_id: str, payload: dict[str, Any], script_path: Path) -> tuple[list[str], str | None]:
        action = str(payload.get("action") or "transition").strip()
        if action not in VALID_ACTIONS:
            raise ValueError(f"Unsupported transition action: {action}")

        session_id = str(payload.get("session_id") or f"sync-tower-mvp-{uuid.uuid4().hex[:8]}")
        harness = str(payload.get("harness") or "human-ivan")
        actor_role = str(payload.get("actor_role") or "principal")

        cmd = [
            sys.executable,
            "-B",
            str(script_path),
            action,
            "--root",
            str(self._cfg.move_root),
            "--item-id",
            item_id,
            "--session-id",
            session_id,
        ]

        if action == "release":
            return cmd, None

        if action == "claim":
            cmd.extend(["--harness", harness, "--actor-role", actor_role])
            return cmd, None

        # action == "transition"
        to_lane = str(payload.get("to_lane") or "").strip()
        if to_lane not in VALID_LANES:
            raise ValueError(f"Valid to_lane is required for transition (got: {to_lane!r}).")

        if payload.get("expected_version") is None:
            raise ValueError("expected_version is required for transition (CAS guard).")
        try:
            expected_version = int(payload["expected_version"])
        except (TypeError, ValueError) as exc:
            raise ValueError("expected_version must be an integer.") from exc

        idempotency_key = str(payload.get("idempotency_key") or f"st-mvp-{item_id}-{uuid.uuid4().hex[:8]}")
        cmd.extend(
            [
                "--to-lane",
                to_lane,
                "--expected-version",
                str(expected_version),
                "--idempotency-key",
                idempotency_key,
                "--harness",
                harness,
                "--actor-role",
                actor_role,
            ]
        )
        if payload.get("to_phase"):
            cmd.extend(["--to-phase", str(payload["to_phase"])])
        if payload.get("to_gate_status"):
            cmd.extend(["--to-gate-status", str(payload["to_gate_status"])])
        return cmd, idempotency_key

    def transition_item(self, item_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        action = str(payload.get("action") or "transition").strip()
        if action not in VALID_ACTIONS:
            raise ValueError(f"Unsupported transition action: {action}")

        # Validate payload flags before resolving script so invalid payloads always fail fast with 400
        dummy_script = self._cfg.engine_root / "scripts" / "mission_control_transition.py"
        self.build_command(item_id, payload, dummy_script)

        script = self._resolve_script()
        cmd, idempotency_key = self.build_command(item_id, payload, script)

        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            raise RuntimeError(res.stderr.strip() or res.stdout.strip() or f"Transition exited {res.returncode}")

        return {
            "status": "ok",
            "item_id": item_id,
            "action": action,
            "idempotency_key": idempotency_key,
            "stdout": res.stdout.strip(),
        }
