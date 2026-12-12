"""FastAPI entrypoint for the MOVE 2.0 Maintenance Visualizer (localhost-only MVP)."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from app.config import VisualizerSettings
from app.models import (
    DraftContentResponse,
    DraftDiffResponse,
    DraftEntry,
    LiveSession,
    OutboxDispatchRequest,
    OutboxMessage,
    SprintSummary,
    TransitionRequest,
    TransitionResponse,
)
from app.services.draft_service import DraftService
from app.services.outbox_service import OutboxService
from app.services.session_service import SessionService
from app.services.snapshot_service import SnapshotService
from app.services.sse_service import SseService
from app.services.transition_service import TransitionService


def _get_anchored_sha(move_root: Path) -> str:
    if not (move_root / ".git").exists():
        return "0000000"
    res = subprocess.run(
        ["git", "-C", str(move_root), "rev-parse", "--short", "HEAD"],
        capture_output=True,
        text=True,
        check=False,
    )
    sha = res.stdout.strip()
    return sha if res.returncode == 0 and sha else "0000000"


def create_app(settings: VisualizerSettings | None = None) -> FastAPI:
    cfg = settings or VisualizerSettings.from_env()
    app = FastAPI(title="MOVE 2.0 Maintenance Visualizer", version="0.1.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    snapshot_svc = SnapshotService(cfg)
    transition_svc = TransitionService(cfg, snapshot_svc)
    outbox_svc = OutboxService(cfg)
    draft_svc = DraftService(cfg)
    session_svc = SessionService(cfg)
    sse_svc = SseService(cfg)

    @app.get("/api/health")
    def health() -> dict[str, str]:
        return {
            "status": "ok",
            "move_root": str(cfg.move_root),
            "anchored_sha": _get_anchored_sha(cfg.move_root),
        }

    @app.get("/api/snapshot")
    def get_snapshot(sprint_id: str | None = Query(default=None)) -> dict[str, Any]:
        return snapshot_svc.get_snapshot(sprint_id=sprint_id)

    @app.get("/api/sprints")
    def get_sprints() -> dict[str, list[SprintSummary]]:
        return {"sprints": snapshot_svc.list_sprints()}

    @app.post("/api/items/{item_id}/transition", response_model=TransitionResponse)
    def transition_item(item_id: str, req: TransitionRequest) -> TransitionResponse:
        return transition_svc.transition_item(item_id, req)

    @app.get("/api/outbox")
    def list_outbox(limit: int = Query(default=50, ge=1, le=200)) -> dict[str, list[OutboxMessage]]:
        return {"messages": outbox_svc.list_messages(limit=limit)}

    @app.post("/api/outbox/dispatch", response_model=OutboxMessage, status_code=201)
    def dispatch_outbox(req: OutboxDispatchRequest) -> OutboxMessage:
        return outbox_svc.dispatch(req)

    @app.get("/api/drafts/list")
    def list_drafts(root: str | None = Query(default=None)) -> dict[str, list[DraftEntry]]:
        return {"drafts": draft_svc.list_drafts(root_filter=root)}

    @app.get("/api/drafts/content", response_model=DraftContentResponse)
    def read_draft(path: str = Query(...)) -> DraftContentResponse:
        return draft_svc.read_draft(path)

    @app.get("/api/drafts/diff", response_model=DraftDiffResponse)
    def diff_draft(path: str = Query(...)) -> DraftDiffResponse:
        return draft_svc.get_diff(path)

    @app.get("/api/sessions")
    def list_sessions(subagents_only: bool = Query(default=False)) -> dict[str, list[LiveSession]]:
        return {"sessions": session_svc.list_sessions(subagents_only=subagents_only)}

    @app.get("/api/events/stream")
    async def stream_events(max_ticks: int | None = Query(default=None, ge=1, le=100)) -> StreamingResponse:
        return StreamingResponse(
            sse_svc.stream(max_ticks=max_ticks),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    return app


app = create_app()

if __name__ == "__main__":
    cfg = VisualizerSettings.from_env()
    uvicorn.run(app, host=cfg.host, port=cfg.port)
