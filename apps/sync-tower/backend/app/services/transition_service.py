"""Transition service shelling out to scripts/mission_control_transition.py & compile_mission_control.py."""

from __future__ import annotations

import subprocess
import sys

from fastapi import HTTPException

from app.config import VisualizerSettings
from app.models import TransitionRequest, TransitionResponse
from app.services.snapshot_service import SnapshotService

CONFLICT_PREFIXES = (
    "CAS_MISMATCH:",
    "LEASE_CONFLICT:",
    "LAW_01_GATE_AUTHORITY_REQUIRED:",
    "DEC_06_SELF_REVIEW_FORBIDDEN:",
)


class TransitionService:
    def __init__(self, settings: VisualizerSettings, snapshot_service: SnapshotService) -> None:
        self.settings = settings
        self.snapshot_service = snapshot_service

    def transition_item(self, item_id: str, req: TransitionRequest) -> TransitionResponse:
        script = self.settings.resolve_script("mission_control_transition.py")
        cmd: list[str] = [
            sys.executable,
            str(script),
            "transition",
            "--root",
            str(self.settings.move_root),
            "--item-id",
            item_id,
            "--session-id",
            req.session_id,
            "--to-lane",
            req.to_lane,
            "--expected-version",
            str(req.expected_version),
            "--idempotency-key",
            req.idempotency_key,
            "--harness",
            "human-ivan",
            "--actor-role",
            req.actor_role,
            "--event-type",
            req.event_type,
        ]
        if req.to_phase:
            cmd.extend(["--to-phase", req.to_phase])
        if req.to_gate_status:
            cmd.extend(["--to-gate-status", req.to_gate_status])
        if req.receipt:
            cmd.extend(["--receipt", req.receipt])
        if req.reviewer_session_id:
            cmd.extend(["--reviewer-session-id", req.reviewer_session_id])
        if req.needs_ivan is not None:
            cmd.extend(["--needs-ivan", "true" if req.needs_ivan else "false"])

        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            stderr = (res.stderr or "").strip()
            stdout = (res.stdout or "").strip()
            detail = stderr or stdout or "mission_control_transition.py failed"
            if any(prefix in detail for prefix in CONFLICT_PREFIXES):
                raise HTTPException(status_code=409, detail=detail)
            raise HTTPException(status_code=400, detail=detail)

        self.snapshot_service.compile_snapshot()
        snapshot = self.snapshot_service.get_snapshot()
        return TransitionResponse(ok=True, stdout=(res.stdout or "").strip(), snapshot=snapshot)
