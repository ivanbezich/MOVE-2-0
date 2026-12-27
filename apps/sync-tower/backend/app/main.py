"""FastAPI entrypoint for the MOVE 2.1 Holonic Visualizer (localhost-only MVP)."""

from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles

from app.config import VisualizerSettings
from app.seed_overlay import read_seed_overlay
from app.models import (
    DraftContentResponse,
    DraftDiffResponse,
    DraftEntry,
    LiveSession,
    OutboxDispatchRequest,
    OutboxMessage,
    QuarantineResponse,
    SprintSummary,
    TransitionRequest,
    TransitionResponse,
    WorkspaceSelectRequest,
    WorkspaceSummary,
)
from app.services.draft_service import DraftService
from app.services.outbox_service import OutboxService
from app.services.session_service import SessionService
from app.services.snapshot_service import SnapshotService
from app.services.sse_service import SseService
from app.services.transition_service import TransitionService
from app.services.workspace_service import WorkspaceService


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
    initial_cfg = settings or VisualizerSettings.from_env()
    app = FastAPI(title="MOVE 2.1 Sync-Tower", version="0.3.0")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    workspace_svc = WorkspaceService(initial_cfg)

    def _services() -> tuple[
        VisualizerSettings,
        SnapshotService,
        TransitionService,
        OutboxService,
        DraftService,
        SessionService,
        SseService,
    ]:
        cfg = workspace_svc.active_settings
        snap = SnapshotService(cfg)
        return (
            cfg,
            snap,
            TransitionService(cfg, snap),
            OutboxService(cfg),
            DraftService(cfg),
            SessionService(cfg),
            SseService(cfg, settings_provider=lambda: workspace_svc.active_settings),
        )

    @app.get("/api/health")
    def health() -> dict[str, str]:
        cfg = workspace_svc.active_settings
        return {
            "status": "ok",
            "move_root": str(cfg.move_root),
            "engine_root": str(cfg.engine_root),
            "active_workspace_id": workspace_svc.active_workspace_id(),
            "anchored_sha": _get_anchored_sha(cfg.move_root),
        }

    @app.get("/api/workspaces")
    def list_workspaces() -> dict[str, Any]:
        workspaces = workspace_svc.discover_workspaces()
        return {
            "active_workspace_id": workspace_svc.active_workspace_id(workspaces=workspaces),
            "workspaces": workspaces,
        }

    @app.post("/api/workspaces/select")
    def select_workspace(req: WorkspaceSelectRequest) -> dict[str, Any]:
        selected: WorkspaceSummary = workspace_svc.select_workspace(req.workspace_id)
        _, snap_svc, *_ = _services()
        snap_svc.compile_snapshot()
        return {
            "active_workspace_id": selected.workspace_id,
            "workspace": selected,
            "snapshot": snap_svc.get_snapshot(),
        }

    @app.get("/api/snapshot")
    def get_snapshot(sprint_id: str | None = Query(default=None)) -> dict[str, Any]:
        _, snapshot_svc, *_ = _services()
        return snapshot_svc.get_snapshot(sprint_id=sprint_id)

    @app.get("/api/sprints")
    def get_sprints() -> dict[str, list[SprintSummary]]:
        _, snapshot_svc, *_ = _services()
        return {"sprints": snapshot_svc.list_sprints()}

    @app.post("/api/items/{item_id}/transition", response_model=TransitionResponse)
    def transition_item(item_id: str, req: TransitionRequest) -> TransitionResponse:
        _, _, transition_svc, *_ = _services()
        return transition_svc.transition_item(item_id, req)

    @app.get("/api/outbox")
    def list_outbox(limit: int = Query(default=50, ge=1, le=200)) -> dict[str, list[OutboxMessage]]:
        _, _, _, outbox_svc, *_ = _services()
        return {"messages": outbox_svc.list_messages(limit=limit)}

    @app.post("/api/outbox/dispatch", response_model=OutboxMessage, status_code=201)
    def dispatch_outbox(req: OutboxDispatchRequest) -> OutboxMessage:
        _, _, _, outbox_svc, *_ = _services()
        return outbox_svc.dispatch(req)

    @app.get("/api/drafts/list")
    def list_drafts(root: str | None = Query(default=None)) -> dict[str, list[DraftEntry]]:
        _, _, _, _, draft_svc, *_ = _services()
        return {"drafts": draft_svc.list_drafts(root_filter=root)}

    @app.get("/api/drafts/content", response_model=DraftContentResponse)
    def read_draft(path: str = Query(...)) -> DraftContentResponse:
        _, _, _, _, draft_svc, *_ = _services()
        return draft_svc.read_draft(path)

    @app.get("/api/drafts/diff", response_model=DraftDiffResponse)
    def diff_draft(path: str = Query(...)) -> DraftDiffResponse:
        _, _, _, _, draft_svc, *_ = _services()
        return draft_svc.get_diff(path)

    @app.get("/api/quarantine", response_model=QuarantineResponse)
    def list_quarantine() -> QuarantineResponse:
        _, _, _, _, draft_svc, *_ = _services()
        return draft_svc.list_quarantine()

    @app.get("/api/seed-overlay")
    def get_seed_overlay() -> dict[str, Any]:
        return read_seed_overlay()

    @app.get("/api/sessions")
    def list_sessions(subagents_only: bool = Query(default=False)) -> dict[str, list[LiveSession]]:
        *_, session_svc, _ = _services()
        return {"sessions": session_svc.list_sessions(subagents_only=subagents_only)}

    @app.get("/api/events/stream")
    async def stream_events(max_ticks: int | None = Query(default=None, ge=1, le=100)) -> StreamingResponse:
        *_, sse_svc = _services()
        return StreamingResponse(
            sse_svc.stream(max_ticks=max_ticks),
            media_type="text/event-stream",
            headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
        )

    dist_dir = (Path(__file__).resolve().parents[2] / "frontend" / "dist").resolve()
    index_file = dist_dir / "index.html"
    if index_file.is_file():
        assets_dir = dist_dir / "assets"
        if assets_dir.is_dir():
            app.mount("/assets", StaticFiles(directory=str(assets_dir)), name="assets")

        @app.get("/{full_path:path}", include_in_schema=False)
        def serve_spa(full_path: str) -> FileResponse:
            if full_path == "api" or full_path.startswith("api/"):
                raise HTTPException(status_code=404, detail="Not Found")
            if full_path:
                candidate = (dist_dir / full_path).resolve()
                if candidate.is_file() and candidate.is_relative_to(dist_dir):
                    return FileResponse(candidate)
            return FileResponse(index_file)

    return app


app = create_app()

if __name__ == "__main__":
    cfg = VisualizerSettings.from_env()
    uvicorn.run(app, host=cfg.host, port=cfg.port)
