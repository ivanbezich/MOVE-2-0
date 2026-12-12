"""Tests for /api/health, /api/snapshot, /api/sprints, and /api/items/{item_id}/transition."""

from __future__ import annotations

from fastapi.testclient import TestClient


def test_health_and_sprints(client: TestClient) -> None:
    res = client.get("/api/health")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "ok"
    assert "move_root" in body
    assert "anchored_sha" in body

    sprints_res = client.get("/api/sprints")
    assert sprints_res.status_code == 200
    sprints = sprints_res.json()["sprints"]
    assert len(sprints) == 1
    assert sprints[0]["sprint_id"] == "SPRINT-TEST-1"


def test_snapshot_and_sprint_filter(client: TestClient) -> None:
    res = client.get("/api/snapshot")
    assert res.status_code == 200
    snap = res.json()
    assert len(snap["items"]) == 1
    assert snap["items"][0]["item_id"] == "OI-test-1"

    filtered = client.get("/api/snapshot?sprint_id=SPRINT-TEST-1")
    assert filtered.status_code == 200
    assert len(filtered.json()["items"]) == 1

    empty = client.get("/api/snapshot?sprint_id=NONEXISTENT")
    assert empty.status_code == 200
    assert empty.json()["items"] == []


def test_transition_cas_success_and_conflict(client: TestClient) -> None:
    # Lease is held by sess-parent-1, so use sess-parent-1 to approve gate 3
    ok_res = client.post(
        "/api/items/OI-test-1/transition",
        json={
            "session_id": "sess-parent-1",
            "to_lane": "review",
            "to_gate_status": "GATE_3_APPROVED",
            "expected_version": 1,
            "idempotency_key": "idem-vis-1",
            "actor_role": "human-ivan",
            "event_type": "gate_approved",
            "needs_ivan": False,
        },
    )
    assert ok_res.status_code == 200, ok_res.text
    payload = ok_res.json()
    assert payload["ok"] is True
    assert payload["snapshot"]["items"][0]["version"] == 2
    assert payload["snapshot"]["items"][0]["gate_status"] == "GATE_3_APPROVED"

    # Stale expected_version -> 409 CAS_MISMATCH
    conflict_res = client.post(
        "/api/items/OI-test-1/transition",
        json={
            "session_id": "sess-parent-1",
            "to_lane": "done",
            "expected_version": 1,
            "idempotency_key": "idem-vis-2",
            "actor_role": "human-ivan",
            "event_type": "transition",
        },
    )
    assert conflict_res.status_code == 409
    assert "CAS_MISMATCH" in conflict_res.json()["detail"]


def test_transition_unknown_item_returns_400(client: TestClient) -> None:
    res = client.post(
        "/api/items/DOES-NOT-EXIST/transition",
        json={
            "session_id": "sess-1",
            "to_lane": "ready",
            "expected_version": 1,
            "idempotency_key": "idem-missing",
        },
    )
    assert res.status_code == 400
