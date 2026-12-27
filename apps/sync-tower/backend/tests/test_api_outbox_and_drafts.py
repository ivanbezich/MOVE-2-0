"""Tests for /api/outbox/* and sandboxed /api/drafts/* endpoints."""

from __future__ import annotations

import json
from pathlib import Path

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


def test_drafts_allowed_roots_and_traversal_blocked(client: TestClient, temp_move_root: Path) -> None:
    # Seed the three newly approved docs/ allowlist roots plus disallowed/secret fixtures.
    new_docs = {
        "docs/architecture/ARCH_TEST.md": "# Architecture test\n",
        "docs/reference/REF_TEST.md": "# Reference test\n",
        "docs/knowledge/KNOW_TEST.json": '{"ok": true}\n',
        "docs/other/BLOCKED.md": "# Blocked subdir\n",
        "docs/reference/ignored.bin": "binary",
        "workbench/.env": "INNER_SECRET=1\n",
        ".env": "SECRET=1\n",
    }
    for rel, body in new_docs.items():
        target = temp_move_root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")

    list_res = client.get("/api/drafts/list")
    assert list_res.status_code == 200
    paths = {d["path"] for d in list_res.json()["drafts"]}
    assert "workbench/draft-note.md" in paths
    assert "docs/blueprints/BLUEPRINT_OI-test-1.md" in paths
    assert "docs/architecture/ARCH_TEST.md" in paths
    assert "docs/reference/REF_TEST.md" in paths
    assert "docs/knowledge/KNOW_TEST.json" in paths
    assert "continuity/receipts/RECEIPT_OI-test-1.md" in paths
    assert "docs/other/BLOCKED.md" not in paths
    assert "docs/reference/ignored.bin" not in paths
    assert "workbench/.env" not in paths
    assert ".env" not in paths
    assert "profile/secret.md" not in paths

    # Allowed reads
    for allowed in (
        "workbench/draft-note.md",
        "docs/blueprints/BLUEPRINT_OI-test-1.md",
        "docs/architecture/ARCH_TEST.md",
        "docs/reference/REF_TEST.md",
        "docs/knowledge/KNOW_TEST.json",
        "continuity/receipts/RECEIPT_OI-test-1.md",
    ):
        r = client.get("/api/drafts/content", params={"path": allowed})
        assert r.status_code == 200, r.text
        assert len(r.json()["content"]) > 0

        d = client.get("/api/drafts/diff", params={"path": allowed})
        assert d.status_code == 200

    # Disallowed / traversal / secret / non-allowed suffix / absolute paths -> 403
    for forbidden in (
        "profile/secret.md",
        "workbench/../profile/secret.md",
        "workbench/.env",
        "docs/blueprints/../../.env",
        "docs/other/BLOCKED.md",
        "docs/reference/ignored.bin",
        ".env",
        "../outside.md",
        "scripts/mission_control_transition.py",
        str(temp_move_root / "docs/blueprints/BLUEPRINT_OI-test-1.md"),
        "/etc/passwd",
    ):
        r = client.get("/api/drafts/content", params={"path": forbidden})
        assert r.status_code == 403, f"Expected 403 for {forbidden}, got {r.status_code}"

        d = client.get("/api/drafts/diff", params={"path": forbidden})
        assert d.status_code == 403


def test_quarantine_endpoint_summary_and_advisory(client: TestClient, temp_move_root: Path) -> None:
    empty_res = client.get("/api/quarantine")
    assert empty_res.status_code == 200
    assert empty_res.json() == {
        "pending_audit_count": 0,
        "total_seals": 0,
        "advisory": None,
        "seals": [],
    }

    qdir = temp_move_root / "continuity" / "quarantine"
    qdir.mkdir(parents=True, exist_ok=True)
    for idx, status in enumerate(("pending_audit", "pending_audit", "pending_audit", "harvested"), start=1):
        seal = {
            "session_id": f"S-{idx:03d}",
            "workspace_id": "move",
            "harness": "antigravity",
            "stream": "default",
            "start_sha": "aaaaaaa",
            "end_sha": "bbbbbbb",
            "touched_paths": ["README.md"],
            "execution_mode": "fast-track",
            "harvest_status": status,
            "candidate_paths": [],
            "created_at": f"2026-12-23T0{idx}:00:00Z",
            "harvested_at": "2026-12-23T05:00:00Z" if status == "harvested" else None,
            "harvest_receipt_ref": None,
        }
        (qdir / f"S-{idx:03d}.json").write_text(json.dumps(seal), encoding="utf-8")

    res = client.get("/api/quarantine")
    assert res.status_code == 200
    body = res.json()
    assert body["pending_audit_count"] == 3
    assert body["total_seals"] == 4
    assert body["advisory"] is not None
    assert body["seals"][0]["session_id"] == "S-004"
