"""Tests for /api/outbox/* and sandboxed /api/drafts/* endpoints."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient


@pytest.mark.parametrize(
    ("harness", "expected_adapter"),
    [
        ("antigravity", "AntigravityAdapter"),
        ("hermes", "HermesAdapter"),
        ("cli", "CliAdapter"),
    ],
)
def test_outbox_dispatch_adapters(client: TestClient, harness: str, expected_adapter: str) -> None:
    res = client.post(
        "/api/outbox/dispatch",
        json={
            "target_harness": harness,
            "target_role": "DAVINCI",
            "item_id": "OI-test-1",
            "prompt": f"Review OI-test-1 via {harness}",
        },
    )
    assert res.status_code == 201, res.text
    msg = res.json()
    assert msg["target_harness"] == harness
    assert msg["adapter_payload"]["adapter"] == expected_adapter
    assert msg["status"] == "queued"

    list_res = client.get("/api/outbox")
    assert list_res.status_code == 200
    assert any(m["message_id"] == msg["message_id"] for m in list_res.json()["messages"])


def test_drafts_allowed_roots_and_traversal_blocked(client: TestClient) -> None:
    list_res = client.get("/api/drafts/list")
    assert list_res.status_code == 200
    paths = {d["path"] for d in list_res.json()["drafts"]}
    assert "workbench/draft-note.md" in paths
    assert "docs/blueprints/BLUEPRINT_OI-test-1.md" in paths
    assert "continuity/receipts/RECEIPT_OI-test-1.md" in paths
    assert "profile/secret.md" not in paths

    # Allowed reads
    for allowed in (
        "workbench/draft-note.md",
        "docs/blueprints/BLUEPRINT_OI-test-1.md",
        "continuity/receipts/RECEIPT_OI-test-1.md",
    ):
        r = client.get("/api/drafts/content", params={"path": allowed})
        assert r.status_code == 200, r.text
        assert len(r.json()["content"]) > 0

        d = client.get("/api/drafts/diff", params={"path": allowed})
        assert d.status_code == 200

    # Disallowed / traversal paths -> 403
    for forbidden in (
        "profile/secret.md",
        "workbench/../profile/secret.md",
        "../outside.md",
        "scripts/mc_transition.py",
    ):
        r = client.get("/api/drafts/content", params={"path": forbidden})
        assert r.status_code == 403, f"Expected 403 for {forbidden}, got {r.status_code}"

        d = client.get("/api/drafts/diff", params={"path": forbidden})
        assert d.status_code == 403
