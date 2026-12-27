"""Pytest fixtures for MOVE 2.0 Maintenance Visualizer backend tests."""

from __future__ import annotations

import json
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient

BACKEND_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_DIR.parents[2]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from app.config import VisualizerSettings
from app.main import create_app


@pytest.fixture()
def temp_move_root(tmp_path: Path) -> Path:
    root = tmp_path / "move_ws"
    (root / "config" / "schema").mkdir(parents=True)
    (root / "scripts").mkdir(parents=True)
    (root / "continuity" / "items").mkdir(parents=True)
    (root / "continuity" / "sprints").mkdir(parents=True)
    (root / "continuity" / "receipts").mkdir(parents=True)
    (root / "continuity" / "leases").mkdir(parents=True)
    (root / "docs" / "blueprints").mkdir(parents=True)
    (root / "workbench" / "active" / "outbox").mkdir(parents=True)
    (root / "workbench" / "active" / "sessions").mkdir(parents=True)
    (root / "profile").mkdir(parents=True)

    for schema_name in (
        "work-item.schema.json",
        "continuity-event.schema.json",
        "mission-control-snapshot.schema.json",
        "sprint.schema.json",
    ):
        shutil.copy2(REPO_ROOT / "config" / "schema" / schema_name, root / "config" / "schema" / schema_name)

    for script_name in ("compile_mission_control.py", "mission_control_transition.py", "mission_control_pickup.py", "mission_control_router.py", "mission_control_storage.py"):
        shutil.copy2(REPO_ROOT / "scripts" / script_name, root / "scripts" / script_name)

    (root / "continuity" / "current-state.yaml").write_text(
        yaml.safe_dump(
            {
                "schema_version": "1.0",
                "as_of_checkpoint": "test-cp.md",
                "phase": "RENDER",
                "gate_status": "GATE_2_APPROVED",
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )
    (root / "continuity" / "events.jsonl").write_text("", encoding="utf-8")

    (root / "continuity" / "sprints" / "SPRINT-TEST-1.yaml").write_text(
        yaml.safe_dump(
            {
                "sprint_id": "SPRINT-TEST-1",
                "title": "Test Sprint 1",
                "goal": "Verify visualizer",
                "status": "active",
                "start_date": "2026-12-01",
                "end_date": "2026-12-14",
                "workspace_id": "move-common",
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    (root / "continuity" / "items" / "OI-test-1.yaml").write_text(
        yaml.safe_dump(
            {
                "item_id": "OI-test-1",
                "layer": "layer-1",
                "workspace_id": "move-common",
                "plane": "engine",
                "privacy_tier": "tier-0-public",
                "title": "Visualizer Test Item",
                "lane": "review",
                "phase": "RENDER",
                "gate_status": "AWAITING_GATE_3",
                "wip_weight": 1,
                "accountable_role": "COREpump",  # plain-language: allow-code
                "needs_ivan": True,
                "builder_session_id": "builder-001",
                "reviewer_session_id": None,
                "blueprint_ref": "docs/blueprints/BLUEPRINT_OI-test-1.md",
                "receipt_ref": None,
                "depends_on": [],
                "sprint_id": "SPRINT-TEST-1",
                "updated_at": "2026-12-12T10:00:00Z",
                "version": 1,
            },
            sort_keys=False,
        ),
        encoding="utf-8",
    )

    now = datetime.now(timezone.utc)
    (root / "continuity" / "leases" / "OI-test-1.lease.json").write_text(
        json.dumps(
            {
                "item_id": "OI-test-1",
                "session_id": "sess-parent-1",
                "harness": "antigravity",
                "actor_role": "DAVINCI",
                "acquired_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "expires_at": (now + timedelta(minutes=15)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "ttl_seconds": 900,
            }
        ),
        encoding="utf-8",
    )

    (root / "workbench" / "active" / "sessions" / "subagent-01.json").write_text(
        json.dumps(
            {
                "session_id": "subagent-01",
                "harness": "hermes",
                "actor_role": "COREpump",  # plain-language: allow-code
                "status": "active",
                "is_subagent": True,
                "parent_session_id": "sess-parent-1",
                "active_item_id": "OI-test-1",
                "workspace_id": "move-common",
                "last_seen_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
        ),
        encoding="utf-8",
    )

    (root / "workbench" / "draft-note.md").write_text("# Workbench Draft\nHello", encoding="utf-8")
    (root / "docs" / "blueprints" / "BLUEPRINT_OI-test-1.md").write_text("# Blueprint\nSpec", encoding="utf-8")
    (root / "continuity" / "receipts" / "RECEIPT_OI-test-1.md").write_text("# Receipt\nOK", encoding="utf-8")
    (root / "profile" / "secret.md").write_text("PRIVATE PROFILE", encoding="utf-8")

    return root


@pytest.fixture()
def client(temp_move_root: Path) -> TestClient:
    settings = VisualizerSettings.from_env(move_root=temp_move_root)
    app = create_app(settings)
    return TestClient(app)
