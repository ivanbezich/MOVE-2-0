"""Tests for MOVE 2.1 multi-workspace discovery, engine_root fallback, and project switching."""

from __future__ import annotations

from pathlib import Path

import yaml
from fastapi.testclient import TestClient

from app.config import VisualizerSettings
from app.main import create_app

REPO_ROOT = Path(__file__).resolve().parents[4]


def test_sibling_project_without_local_scripts_uses_engine_root_and_switches(tmp_path: Path) -> None:
    # Layout: <tmp>/move_ws (initial engine/workspace) + <tmp>/projects/demo-project (no scripts/, no config/schema/)
    src_root = tmp_path / "src"
    move_ws = src_root / "move_ws"
    (move_ws / "continuity" / "items").mkdir(parents=True)
    (move_ws / "continuity" / "receipts").mkdir(parents=True)
    (move_ws / "continuity" / "current-state.yaml").write_text(
        yaml.safe_dump({"schema_version": "1.0", "phase": "RENDER", "gate_status": "PENDING"}, sort_keys=False),
        encoding="utf-8",
    )
    (move_ws / "continuity" / "events.jsonl").write_text("", encoding="utf-8")

    proj_ws = src_root / "projects" / "demo-project"
    (proj_ws / "continuity" / "items").mkdir(parents=True)
    (proj_ws / "continuity" / "receipts").mkdir(parents=True)
    (proj_ws / "workbench" / "active").mkdir(parents=True)
    (proj_ws / "workspace.yaml").write_text(
        yaml.safe_dump(
            {
                "workspace_id": "demo-project",
                "workspace_type": "project",
                "display_name": "Demo Personal Project",
                "isolation_tier": "tier-1-personal-private",
                "lifecycle_milestone": "bootstrap",
                "profile_write": "approval_required",
                "workbench_write": "autonomous",
                "secret_env_path": "${MOVE_WORKSPACE_ENV_PATH}",
                "roots": {
                    "profile": "profile/",
                    "skills": "skills/",
                    "workbench_inbox": "workbench/inbox/",
                    "workbench_active": "workbench/active/",
                    "workbench_outputs": "workbench/outputs/",
                },
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    (proj_ws / "continuity" / "current-state.yaml").write_text(
        yaml.safe_dump({"schema_version": "1.0", "phase": "CONCEIVE", "gate_status": "PENDING"}, sort_keys=False),
        encoding="utf-8",
    )
    (proj_ws / "continuity" / "events.jsonl").write_text("", encoding="utf-8")
    (proj_ws / "continuity" / "items" / "PRJ-001.yaml").write_text(
        yaml.safe_dump(
            {
                "item_id": "PRJ-001",
                "layer": "layer-1",
                "workspace_id": "demo-project",
                "plane": "personal",
                "privacy_tier": "tier-1-personal-private",
                "title": "Bootstrap demo project tracker",
                "lane": "ready",
                "phase": "ORGANIZE",
                "gate_status": "GATE_1_APPROVED",
                "wip_weight": 1,
                "accountable_role": "subsystem-manager",
                "needs_ivan": False,
                "builder_session_id": None,
                "reviewer_session_id": None,
                "blueprint_ref": None,
                "receipt_ref": None,
                "depends_on": [],
                "updated_at": "2026-12-21T22:00:00Z",
                "version": 1,
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    settings = VisualizerSettings.from_env(move_root=move_ws, engine_root=REPO_ROOT)
    client = TestClient(create_app(settings))

    ws_res = client.get("/api/workspaces")
    assert ws_res.status_code == 200
    ws_ids = {w["workspace_id"] for w in ws_res.json()["workspaces"]}
    assert "demo-project" in ws_ids

    # Switch to sibling project workspace (which has NO scripts/ and NO config/schema/)
    sel_res = client.post("/api/workspaces/select", json={"workspace_id": "demo-project"})
    assert sel_res.status_code == 200, sel_res.text
    payload = sel_res.json()
    assert payload["active_workspace_id"] == "demo-project"
    assert len(payload["snapshot"]["items"]) == 1
    assert payload["snapshot"]["items"][0]["item_id"] == "PRJ-001"

    # Transition item inside the sibling project using MOVE Common's engine scripts & schemas
    tr_res = client.post(
        "/api/items/PRJ-001/transition",
        json={
            "session_id": "ivan-local-1",
            "to_lane": "in-progress",
            "to_phase": "RENDER",
            "expected_version": 1,
            "idempotency_key": "prj-001-start",
            "actor_role": "subsystem-manager",
            "event_type": "transition",
        },
    )
    assert tr_res.status_code == 200, tr_res.text
    assert tr_res.json()["snapshot"]["items"][0]["lane"] == "in-progress"

    # Unknown workspace fails closed with 404
    bad_res = client.post("/api/workspaces/select", json={"workspace_id": "nonexistent-ws"})
    assert bad_res.status_code == 404
