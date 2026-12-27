export type Lane = "backlog" | "ready" | "in-progress" | "review" | "blocked" | "done";
export type Phase = "CONCEIVE" | "ORGANIZE" | "RENDER" | "EVOLVE";
export type TargetHarness = "antigravity" | "hermes" | "cli";
export type TargetRole = "DAVINCI" | "SUBSYSTEM_MANAGER" | "COREpump" | "COREpurify" | "custom"; // plain-language: allow-code
export type TransitionEventType = "transition" | "gate_approved" | "blocked" | "closed" | "note";
export type LensMode = "ops" | "command";
export type GroupingMode = "flat" | "runtime" | "sprint";
export type WorkspaceKind = "engine" | "user" | "project" | "organization";

export interface WorkspaceSummary {
  workspace_id: string;
  display_name: string;
  workspace_type: WorkspaceKind;
  isolation_tier: string;
  root_path: string;
  has_continuity: boolean;
  lifecycle_milestone?: string | null;
}

export interface WorkspacesResponse {
  active_workspace_id: string;
  workspaces: WorkspaceSummary[];
}

export interface WorkspaceSelectResponse {
  active_workspace_id: string;
  workspace: WorkspaceSummary;
  snapshot: MissionControlSnapshot;
}

export interface WorkItem {
  item_id: string;
  layer: string | number;
  workspace_id: string;
  plane: "engine" | "personal" | "organization";
  privacy_tier: "tier-0-public" | "tier-1-personal-private" | "tier-1-org-private";
  title: string;
  lane: Lane;
  phase: Phase;
  gate_status: string;
  wip_weight: number;
  accountable_role: string;
  needs_ivan: boolean;
  builder_session_id: string | null;
  reviewer_session_id: string | null;
  blueprint_ref: string | null;
  receipt_ref: string | null;
  depends_on: string[];
  sprint_id?: string | null;
  milestone_id?: string | null;
  execution_mode?: "fast-track" | "governed" | null;
  execution_hints?: {
    strength?: string;
    locality?: string;
    scheduling?: string;
    autonomy?: string;
  } | null;
  updated_at: string;
  version: number;
}

export interface SprintSummary {
  sprint_id: string;
  title: string;
  goal?: string | null;
  status: "planned" | "active" | "completed" | "archived";
  milestone_id?: string | null;
  start_date: string;
  end_date: string;
  workspace_id?: string | null;
}

export interface WipWarning {
  lane: string;
  current_wip: number;
  soft_limit: number;
  message: string;
}

export interface NeedsIvanEntry {
  item_id: string;
  title: string;
  lane: string;
  gate_status: string;
  accountable_role: string;
}

export interface MissionControlSnapshot {
  schema_version: string;
  compiled_at: string;
  source_repo: string;
  anchored_sha: string | null;
  projection_hash: string;
  wip_limits: Record<string, number>;
  wip_summary: Record<string, number>;
  wip_warnings: WipWarning[];
  items: WorkItem[];
  sprints?: SprintSummary[];
  needs_ivan_queue: NeedsIvanEntry[];
  active_leases: Record<string, unknown>[];
  health_checks: {
    items_count: number;
    events_count: number;
    review_violations?: string[];
    /** @deprecated 1-cycle alias for review_violations. */
    dec06_violations: string[]; // plain-language: allow-code
    stale_leases: string[];
  };
}

export interface HealthResponse {
  status: string;
  move_root: string;
  engine_root?: string;
  active_workspace_id?: string;
  anchored_sha: string;
}

export interface TransitionRequest {
  session_id: string;
  to_lane: Lane;
  to_phase?: Phase | null;
  to_gate_status?: string | null;
  expected_version: number;
  idempotency_key: string;
  actor_role?: string;
  event_type?: TransitionEventType;
  receipt?: string | null;
  reviewer_session_id?: string | null;
  needs_ivan?: boolean | null;
}

export interface TransitionResponse {
  ok: boolean;
  stdout: string;
  snapshot: MissionControlSnapshot;
}

export interface OutboxDispatchRequest {
  target_harness: TargetHarness;
  target_role: TargetRole;
  item_id?: string | null;
  session_id?: string | null;
  prompt: string;
}

export interface OutboxMessage {
  message_id: string;
  created_at: string;
  target_harness: TargetHarness;
  target_role: TargetRole;
  item_id: string | null;
  session_id: string | null;
  prompt: string;
  adapter_payload: {
    adapter: "AntigravityAdapter" | "HermesAdapter" | "CliAdapter";
    command_hint: string;
  };
  status: "queued" | "dispatched" | "failed";
}

export interface LiveSession {
  session_id: string;
  harness: "antigravity" | "hermes" | "cli" | "human-ivan" | "other";
  actor_role: string;
  status: "active" | "idle" | "stale" | "closed";
  is_subagent: boolean;
  parent_session_id: string | null;
  active_item_id: string | null;
  workspace_id: string | null;
  source: "lease" | "heartbeat" | "event" | "conversation_service";
  last_seen_at: string;
  lease_expires_at: string | null;
}

export interface DraftEntry {
  path: string;
  root:
    | "workbench"
    | "docs/blueprints"
    | "docs/architecture"
    | "docs/reference"
    | "docs/knowledge"
    | "continuity/receipts";
  name: string;
  size_bytes: number;
  modified_at: string;
}

export interface DraftContentResponse {
  path: string;
  content: string;
  size_bytes: number;
}

export interface DraftDiffResponse {
  path: string;
  diff: string;
  has_changes: boolean;
}

export interface QuarantineSeal {
  session_id: string;
  workspace_id: string;
  harness: string;
  stream: string;
  start_sha: string;
  end_sha: string;
  touched_paths: string[];
  execution_mode: string;
  harvest_status: "pending_audit" | "harvested" | "none";
  candidate_paths: string[];
  created_at: string;
  harvested_at?: string | null;
  harvest_receipt_ref?: string | null;
}

export interface QuarantineResponse {
  pending_audit_count: number;
  total_seals: number;
  advisory?: string | null;
  seals: QuarantineSeal[];
}

export interface SeedOverlayItem {
  id: string;
  title: string;
  stage: "raw" | "brainstormed" | "concept" | "ready" | "closed" | string;
  priority: "high" | "medium" | "low" | string;
  spark: string;
  kind: string;
  target_holon: string;
  work_mode: "project" | "continuous" | string;
  horizon: string;
  roadmap_ref: string;
  appetite: string;
  privacy_tier: string;
  resolution: string;
  promoted_to: string;
  updated: string;
}

export interface SeedOverlayResponse {
  configured: boolean;
  vault_mode: string | null;
  counts: {
    raw: number;
    brainstormed: number;
    concept: number;
    ready: number;
    promoted: number;
  };
  items: SeedOverlayItem[];
}

export type SseEventName = "snapshot_updated" | "sessions_updated" | "outbox_updated" | "heartbeat";
