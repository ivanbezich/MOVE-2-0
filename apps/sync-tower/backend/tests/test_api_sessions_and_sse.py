"""Tests for /api/sessions (including subagents_only) and /api/events/stream SSE."""

from __future__ import annotations

import os
import time
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.config import VisualizerSettings
from app.services.sse_service import SseService
from app.services.snapshot_service import SnapshotService


def test_sessions_merge_and_subagents_filter(client: TestClient) -> None:
    all_res = client.get("/api/sessions")
    assert all_res.status_code == 200
    sessions = all_res.json()["sessions"]
    ids = {s["session_id"] for s in sessions}
    assert "sess-parent-1" in ids
    assert "subagent-01" in ids

    sub_res = client.get("/api/sessions?subagents_only=true")
    assert sub_res.status_code == 200
    sub_sessions = sub_res.json()["sessions"]
    assert len(sub_sessions) == 1
    assert sub_sessions[0]["session_id"] == "subagent-01"
    assert sub_sessions[0]["is_subagent"] is True
    assert sub_sessions[0]["parent_session_id"] == "sess-parent-1"


def test_sse_stream_handshake(client: TestClient) -> None:
    with client.stream("GET", "/api/events/stream?max_ticks=1") as resp:
        assert resp.status_code == 200
        assert "text/event-stream" in resp.headers["content-type"]
        body = "".join(resp.iter_text())
        assert "event: heartbeat" in body
        assert '"status":"connected"' in body


def test_sse_signature_changes_when_item_log_changes(temp_move_root: Path) -> None:
    svc = SseService(VisualizerSettings.from_env(move_root=temp_move_root))
    before = svc._snapshot_sig()
    item = temp_move_root / "continuity" / "items" / "OI-test-1.yaml"
    future = time.time() + 60
    os.utime(item, (future, future))
    assert svc._snapshot_sig() != before


def test_snapshot_recompiles_when_item_newer_than_view(
    temp_move_root: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    settings = VisualizerSettings.from_env(move_root=temp_move_root)
    svc = SnapshotService(settings)
    calls: list[int] = []
    original = svc.compile_snapshot

    def record() -> None:
        calls.append(1)
        original()

    monkeypatch.setattr(svc, "compile_snapshot", record)

    svc.get_snapshot()
    assert len(calls) == 1

    item = temp_move_root / "continuity" / "items" / "OI-test-1.yaml"
    os.utime(item, (time.time() + 2, time.time() + 2))

    svc.get_snapshot()
    assert len(calls) == 2

    # After recompile the compiled view is newer than the item log: no redundant rebuild.
    fresh_snap_ns = svc.snapshot_path.stat().st_mtime_ns
    os.utime(item, (fresh_snap_ns / 1e9 - 2, fresh_snap_ns / 1e9 - 2))

    svc.get_snapshot()
    assert len(calls) == 2
