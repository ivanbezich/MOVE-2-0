"""Tests for /api/sessions (including subagents_only) and /api/events/stream SSE."""

from __future__ import annotations

from fastapi.testclient import TestClient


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
