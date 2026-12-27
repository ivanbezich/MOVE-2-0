"""Pydantic v2 models for the MOVE 2.0 Maintenance Visualizer API."""

from __future__ import annotations

from typing import Any, Literal
from pydantic import BaseModel, Field

LaneType = Literal["backlog", "ready", "in-progress", "review", "done", "blocked"]
PhaseType = Literal["CONCEIVE", "ORGANIZE", "RENDER", "EVOLVE"]
EventType = Literal["transition", "gate_approved", "blocked", "closed", "note"]
TargetHarnessType = Literal["antigravity", "hermes", "cli"]
TargetRoleType = Literal["DAVINCI", "SUBSYSTEM_MANAGER", "COREpump", "COREpurify", "custom"]  # plain-language: allow-code
WorkspaceKindType = Literal["engine", "user", "project", "organization"]


class WorkspaceSummary(BaseModel):
    workspace_id: str
    display_name: str
    workspace_type: WorkspaceKindType
    isolation_tier: str
    root_path: str
    has_continuity: bool = True
    lifecycle_milestone: str | None = None


class WorkspaceSelectRequest(BaseModel):
    workspace_id: str = Field(min_length=1)


class SprintSummary(BaseModel):
    sprint_id: str
    title: str
    goal: str | None = None
    status: Literal["planned", "active", "completed", "archived"]
    milestone_id: str | None = None
    start_date: str
    end_date: str
    workspace_id: str | None = None


class TransitionRequest(BaseModel):
    session_id: str = Field(min_length=1)
    to_lane: LaneType
    to_phase: PhaseType | None = None
    to_gate_status: str | None = None
    expected_version: int = Field(ge=1)
    idempotency_key: str = Field(min_length=1)
    actor_role: str = Field(default="human-ivan", min_length=1)
    event_type: EventType = "transition"
    receipt: str | None = None
    reviewer_session_id: str | None = None
    needs_ivan: bool | None = None


class TransitionResponse(BaseModel):
    ok: bool
    stdout: str
    snapshot: dict[str, Any]


class OutboxDispatchRequest(BaseModel):
    target_harness: TargetHarnessType
    target_role: TargetRoleType = "DAVINCI"
    item_id: str | None = None
    session_id: str | None = None
    prompt: str = Field(min_length=1)


class AdapterPayload(BaseModel):
    adapter: Literal["AntigravityAdapter", "HermesAdapter", "CliAdapter"]
    command_hint: str


class OutboxMessage(BaseModel):
    message_id: str
    created_at: str
    target_harness: TargetHarnessType
    target_role: TargetRoleType
    item_id: str | None = None
    session_id: str | None = None
    prompt: str
    adapter_payload: AdapterPayload
    status: Literal["queued", "dispatched", "failed"] = "queued"


class LiveSession(BaseModel):
    session_id: str
    harness: Literal["antigravity", "hermes", "cli", "human-ivan", "other"] = "other"
    actor_role: str = "unknown"
    status: Literal["active", "idle", "stale", "closed"] = "active"
    is_subagent: bool = False
    parent_session_id: str | None = None
    active_item_id: str | None = None
    workspace_id: str | None = None
    source: Literal["lease", "heartbeat", "event", "conversation_service"]
    last_seen_at: str
    lease_expires_at: str | None = None


class DraftEntry(BaseModel):
    path: str
    root: Literal[
        "workbench",
        "docs/blueprints",
        "docs/architecture",
        "docs/reference",
        "docs/knowledge",
        "continuity/receipts",
    ]
    name: str
    size_bytes: int
    modified_at: str


class DraftContentResponse(BaseModel):
    path: str
    content: str
    size_bytes: int


class DraftDiffResponse(BaseModel):
    path: str
    diff: str
    has_changes: bool


class QuarantineSealSummary(BaseModel):
    session_id: str
    workspace_id: str
    harness: str
    stream: str = "default"
    start_sha: str
    end_sha: str
    touched_paths: list[str] = Field(default_factory=list)
    execution_mode: str
    harvest_status: Literal["pending_audit", "harvested", "none"]
    candidate_paths: list[str] = Field(default_factory=list)
    created_at: str
    harvested_at: str | None = None
    harvest_receipt_ref: str | None = None


class QuarantineResponse(BaseModel):
    pending_audit_count: int
    total_seals: int
    advisory: str | None = None
    seals: list[QuarantineSealSummary] = Field(default_factory=list)
