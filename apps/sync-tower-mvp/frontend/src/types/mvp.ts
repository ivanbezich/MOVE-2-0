export type CanonicalLane =
  | "backlog"
  | "ready"
  | "in-progress"
  | "review"
  | "blocked"
  | "done";

export const CANONICAL_LANES: { id: CanonicalLane; label: string; opsLabel: string }[] = [
  { id: "backlog", label: "Backlog", opsLabel: "Intake" },
  { id: "ready", label: "Ready", opsLabel: "Queued" },
  { id: "in-progress", label: "In Progress", opsLabel: "Active" },
  { id: "review", label: "Review", opsLabel: "Verification" },
  { id: "blocked", label: "Blocked", opsLabel: "On Hold" },
  { id: "done", label: "Done", opsLabel: "Completed" },
];

export type ViewId =
  | "brief"
  | "mission"
  | "operations"
  | "inbox"
  | "resources"
  | "roadmap"
  | "approvals"
  | "sessions"
  | "artifacts"
  | "seed"
  | "night-crew";

export interface WorkspaceSummary {
  workspace_id: string;
  display_name: string;
  workspace_type: string;
  privacy_tier: string;
  root_path: string;
  exists: boolean;
  has_continuity: boolean;
}

export interface PickupInfo {
  current?: string;
  latest_session?: string;
  last_harness?: string;
  scope?: string;
  return_point?: string;
  supersedes?: string;
  decisions_due?: string[];
  holds?: string[];
}

export interface WorkItem {
  item_id: string;
  title: string;
  summary?: string | Record<string, string> | null;
  next_action?: string | null;
  last_session_id?: string | null;
  anchored_sha?: string | null;
  handoff_ref?: string | null;
  lane: CanonicalLane;
  phase: string;
  gate_status: string;
  priority?: string;
  effective_priority?: string;
  appetite?: string | null;
  consequence_of_waiting?: string | null;
  impact_scope?: string | null;
  wip_weight?: number | null;
  privacy_tier?: string | null;
  plane?: string | null;
  workspace_id?: string | null;
  track?: string;
  deck: "ops" | "command";
  milestone_id?: string | null;
  accountable_role?: string;
  domain_lead?: string;
  execution_mode?: string;
  needs_ivan: boolean;
  awaiting_gate: boolean;
  dec06_ready: boolean;
  builder_session_id?: string | null;
  reviewer_session_id?: string | null;
  blueprint_ref?: string | null;
  receipt_ref?: string | null;
  depends_on?: string[];
  accelerates?: string[];
  settled_framing?: string[];
  open_questions?: string[];
  rank?: number | null;
  band_label?: string | null;
  leverage_score?: number | null;
  rank_reasons?: string[];
  provenance?: Record<string, unknown> | null;
  created_at?: string | null;
  updated_at?: string;
  version?: number;
}

export interface RankedDeckEntry {
  rank: number;
  item_id: string;
  title: string;
  lane: CanonicalLane;
  phase: string;
  gate_status: string;
  band_label: string;
  effective_priority: string;
  leverage_score: number;
  reasons: string[];
  track: string;
  deck: "ops" | "command";
  needs_ivan: boolean;
  dec06_ready: boolean;
}

export interface QuarantineSummary {
  total_seals?: number;
  pending_audit_count?: number;
  pending_sessions?: string[];
  advisory?: string | null;
}

export interface OperationsGlidepath {
  total_ops: number;
  active_wip: number;
  backlog_count: number;
  blocked_count: number;
  done_count: number;
  completion_ratio: number;
  aging_over_14d: Array<{
    item_id: string;
    title: string;
    lane: string;
    age_days: number;
  }>;
  health_status: "idle" | "healthy" | "watch" | "attention" | string;
}

export interface ItemBootResponse {
  packet: {
    item_id: string;
    title: string;
    summary: string;
    next_action: string;
    continuation: {
      last_session_id?: string | null;
      anchored_sha?: string | null;
      updated_at?: string | null;
    };
    traffic_control: {
      current_sha?: string | null;
      sha_drift: boolean;
      commits_since_anchor: number;
      recent_commits: string[];
      parallel_conflicts: Array<{
        session_id: string;
        harness: string;
        live_status: string;
      }>;
      unfinished_dependencies: Array<{ item_id: string; lane: string }>;
      holds: string[];
    };
  };
  markdown: string;
}

export interface OverviewResponse {
  workspace_id: string;
  move_root: string;
  anchored_sha: string;
  compiled_at: string;
  projection_hash: string;
  pickup: PickupInfo;
  lane_counts: Record<CanonicalLane, number>;
  wip_limits: Record<string, number>;
  wip_summary: Record<string, number>;
  wip_warnings: string[];
  track_summary: Record<string, number>;
  operations_glidepath?: OperationsGlidepath;
  active_leases: Array<Record<string, unknown>>;
  needs_ivan_queue: Array<Record<string, unknown>>;
  quarantine_summary: QuarantineSummary;
  health_checks: Array<Record<string, unknown>>;
  sprints: Array<Record<string, unknown>>;
  ranked_decks: {
    mission_control: RankedDeckEntry[];
    operations: RankedDeckEntry[];
  };
  items: WorkItem[];
}

export interface RoadmapLinkedItem {
  item_id: string;
  title: string;
  lane: CanonicalLane;
  phase: string;
  track: string;
}

export interface RoadmapMilestone {
  milestone_id: string;
  title: string;
  status: "closed" | "active" | "planned";
  goal: string;
  highlights: string[];
  linked_items: RoadmapLinkedItem[];
  total_items: number;
  done_items: number;
}

export interface SprintEntry {
  sprint_id: string;
  title: string;
  milestone_id: string;
  status: string;
  goal: string;
  item_ids: string[];
  file_path: string;
}

export interface RoadmapResponse {
  roadmap_ref: string;
  milestones: RoadmapMilestone[];
  sprints: SprintEntry[];
}

export interface SessionHistoryEntry {
  session_id: string;
  topic: string;
  harness: string;
  anchored_sha: string;
  created_at: string;
  goal: string;
  handoff_path: string | null;
  quarantine_status: string;
  touched_count: number;
}

export interface SessionHistoryResponse {
  latest_session: string;
  total: number;
  sessions: SessionHistoryEntry[];
}

export interface QuarantineSeal {
  session_id: string;
  status: string;
  harness: string;
  stream: string;
  start_sha: string;
  end_sha: string;
  closed_at: string;
  touched_count: number;
  touched_paths: string[];
  summary: string;
}

export interface ContinuityEvent {
  event_id?: string;
  timestamp?: string;
  item_id?: string;
  event_type?: string;
  actor_role?: string;
  harness?: string;
  session_id?: string;
  anchored_sha?: string;
  new_state?: Record<string, unknown>;
}

export interface ArtifactEntry {
  path: string;
  root: string;
  name: string;
  suffix: string;
  size_bytes: number;
  modified_ts: number;
}

export interface ArtifactDocument {
  path: string;
  name: string;
  suffix: string;
  size_bytes: number;
  truncated: boolean;
  content: string;
}

export interface SeedOverlayItem {
  id: string;
  title: string;
  summary?: string;
  stage: string;
  priority: string;
  spark: string;
  kind: string;
  target_holon: string;
  work_mode: string;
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

export type OutboxRole =
  | "DAVINCI"
  | "SUBSYSTEM_MANAGER"
  | "Builder"
  | "Independent Reviewer"
  | "custom";

export interface OutboxParticipant {
  id: string;
  label: string;
  quadrant: "Q2" | "Q3";
  transport: string;
  adapter: string;
}

export interface OutboxMessage {
  schema_version: string;
  message_id: string;
  envelope_id: string;
  created_at: string;
  target_harness: string;
  target_role: OutboxRole;
  quadrant: "Q2" | "Q3";
  transport: string;
  privacy_tier: string;
  cwd: string;
  item_id?: string | null;
  session_id?: string | null;
  prompt: string;
  adapter_payload: {
    adapter: string;
    command_hint: string;
  };
  envelope_path: string;
  status: string;
}

export interface OutboxReceipt {
  id: string;
  status: string;
  target: string;
  file: string;
  updated_at: string;
}

export interface AiBusInboxReceipt {
  drop_id: string;
  lane: string;
  remote_name: string;
  ingested_at: string;
  vetting_status: string;
  approval_status: string;
  violations_count: number;
}

export interface AiBusInboxState {
  status: string;
  checked_at: string | null;
  transport: string | null;
  staging_root: string | null;
  pending_remote_known: boolean;
  cached: boolean;
  pending_remote: {
    tier0: number;
    tier1: number;
    total: number;
  };
  staged: {
    vetted_clean: number;
    needs_stamp: number;
    quarantined: number;
    other_status: number;
    total: number;
  };
  receipts: AiBusInboxReceipt[];
}

export interface OutboxStateResponse {
  participants: OutboxParticipant[];
  roles: OutboxRole[];
  messages: OutboxMessage[];
  receipts: OutboxReceipt[];
  ai_bus_inbox?: AiBusInboxState;
}

export interface OutboxDispatchRequest {
  target_harness: string;
  target_role: OutboxRole;
  item_id?: string | null;
  session_id?: string | null;
  prompt: string;
  privacy_tier?: string;
}

export interface LiveDelegationEntry {
  id?: string;
  ts?: string;
  scope?: string;
  resource_id?: string;
  ms?: number;
  valid?: boolean;
  error?: string;
  status?: string;
  target?: string;
  cost_tier?: string;
}

export interface SessionSignalEvent {
  ts?: string;
  session_id?: string;
  harness?: string;
  event_type?: string;
  sha?: string;
  detail?: string;
}

export interface LiveSessionEntry {
  session_id: string;
  harness: string;
  mode: string;
  branch?: string;
  worktree_path?: string | null;
  start_sha?: string;
  head_sha?: string;
  drift?: boolean;
  handoff_ref?: string | null;
  active_lead?: string | null;
  active_items?: string[];
  resource_claims?: string[];
  leases?: Array<Record<string, unknown>>;
  delegations?: LiveDelegationEntry[];
  started_at?: string;
  heartbeat_at?: string;
  ttl_seconds?: number;
  status?: string;
  live_status: "active" | "awaiting_human" | "stale" | "closed";
  parse_error?: string;
}

export interface LiveSessionsResponse {
  active_count: number;
  awaiting_human_count: number;
  stale_count: number;
  head_sha: string;
  sessions: LiveSessionEntry[];
  recent_events: SessionSignalEvent[];
}

export type NightCrewFrequency = "every_6h" | "daily" | "weekly" | "manual";
export type NightCrewWeekday = "mon" | "tue" | "wed" | "thu" | "fri" | "sat" | "sun";
export type NightCrewLane =
  | "r0_script"
  | "ollama_local"
  | "ollama_oracle"
  | "harness_hermes"
  | "harness_codex"
  | "harness_antigravity";
export type NightCrewPool = "r0_cpu" | "local_vram" | "oracle_cpu" | "cloud_quota";

export interface NightCrewCatalogItem {
  task_id: string;
  title: string;
  description: string;
  command_display: string;
  kind: string;
  default_lane?: NightCrewLane;
  default_pool?: NightCrewPool;
  estimated_duration_min?: number;
}

export interface NightCrewSchedulerConfig {
  timezone: "local" | "utc";
  quiet_hours_start: string;
  quiet_hours_end: string;
  min_cooldown_gap_min: number;
}

export interface NightCrewTaskConfig {
  enabled: boolean;
  frequency: NightCrewFrequency;
  preferred_time: string | null;
  days_of_week: NightCrewWeekday[];
  lane: NightCrewLane;
  pool: NightCrewPool;
  estimated_duration_min: number;
  local_profile_hint?: string | null;
  last_run_at: string | null;
  last_status: string | null;
}

export interface NightCrewAutoScheduleDiff {
  task_id: string;
  title: string;
  old_time: string | null;
  new_time: string;
  old_days: NightCrewWeekday[];
  new_days: NightCrewWeekday[];
  lane: NightCrewLane;
  pool: NightCrewPool;
  estimated_duration_min: number;
  changed: boolean;
}

export interface NightCrewTimelineSlot {
  task_id: string;
  title: string;
  start_time: string;
  end_time: string;
  lane: NightCrewLane;
  pool: NightCrewPool;
  duration_min: number;
}

export interface NightCrewAutoSchedulePreview {
  applied?: boolean;
  scheduler: NightCrewSchedulerConfig;
  proposed_tasks: Record<string, Partial<NightCrewTaskConfig>>;
  diff: NightCrewAutoScheduleDiff[];
  timeline: Record<NightCrewWeekday, NightCrewTimelineSlot[]>;
  conflicts: string[];
  schtasks_command: string;
}

export interface NightCrewCheckResult {
  task_id: string;
  title: string;
  status: "PASS" | "WARN" | "FAIL" | "SKIPPED";
  summary: string;
  duration_ms: number;
  output_tail?: string;
}

export interface NightCrewRun {
  run_id: string;
  ran_at: string;
  force: boolean;
  overall_status: "PASS" | "WARN" | "FAIL";
  results: NightCrewCheckResult[];
}

export interface NightCrewHistorySummary {
  run_id: string;
  ran_at: string;
  force: boolean;
  overall_status: "PASS" | "WARN" | "FAIL";
  results_count: number;
}

export interface NightCrewStateResponse {
  catalog: NightCrewCatalogItem[];
  frequencies: NightCrewFrequency[];
  lanes?: NightCrewLane[];
  lane_pools?: Record<string, NightCrewPool>;
  config: {
    schema_version: string;
    updated_at: string;
    scheduler?: NightCrewSchedulerConfig;
    tasks: Record<string, NightCrewTaskConfig>;
  };
  latest_brief_path: string;
  latest_brief_markdown: string;
  latest_run: NightCrewRun | null;
  history: NightCrewHistorySummary[];
  cron_command: string;
  schtasks_command?: string;
}

export type InboxChannelStatus =
  | "ok"
  | "degraded"
  | "offline"
  | "auth_error"
  | "unconfigured"
  | "error";

export interface StagingInboxItem {
  path: string;
  name: string;
  folder: string;
  suffix: string;
  title: string;
  size_bytes: number;
  modified_ts: number;
  modified_at: string;
  age_days?: number;
  is_stale?: boolean;
}

export interface InboxStagingState {
  status: InboxChannelStatus;
  checked_at: string;
  total: number;
  items: StagingInboxItem[];
}

export interface InboxEmailSummaryItem {
  id: string;
  timestamp: string;
  category: string;
  project_slug: string;
  sender_domain: string;
  subject_redacted: string;
  summary: string;
  draft_ready: boolean;
  owner_verified: boolean;
}

export interface InboxOracleEmailState {
  status: InboxChannelStatus;
  mode?: string;
  checked_at: string;
  cached?: boolean;
  error_summary?: string | null;
  last_poll_at?: string | null;
  actionable_count: number;
  drafts_this_hour: number;
  recent_summaries: InboxEmailSummaryItem[];
}

export interface InboxWhatsAppDropItem {
  id: string;
  timestamp: string;
  project_slug: string;
  category: string;
  summary: string;
}

export interface InboxOracleWhatsAppState {
  status: InboxChannelStatus;
  mode?: string;
  checked_at: string;
  cached?: boolean;
  error_summary?: string | null;
  connection_state: string;
  stale_command_count: number;
  unread_routed_count: number;
  recent_drops_summary: InboxWhatsAppDropItem[];
}

export type PickupTrayStatus = "queued" | "claimed" | "handled" | "archived";

export interface InboxPickupTrayItem {
  pickup_id: string;
  source: "email-bridge" | "whatsapp-bridge" | string;
  command: string;
  project_slug: string;
  title_redacted: string;
  instruction_preview: string;
  created_at: string;
  status: PickupTrayStatus;
  claimed_by?: string | null;
  claimed_at?: string | null;
  handled_at?: string | null;
  resolution_note?: string | null;
}

export interface InboxPickupTrayState {
  status: InboxChannelStatus;
  mode?: string;
  checked_at: string;
  cached?: boolean;
  error_summary?: string | null;
  queued_count: number;
  items: InboxPickupTrayItem[];
}

export type StagingMoveDestination = "active" | "archive";

export interface StagingMoveResponse {
  ok: boolean;
  moved_from: string;
  moved_to: string;
  destination: StagingMoveDestination;
  staging_inbox: InboxStagingState;
  staging_active?: InboxStagingState;
}

export interface StagingPromoteResponse {
  ok: boolean;
  item_id: string;
  title: string;
  track: "sprint" | "runtime" | "ops";
  source_note: string;
  archived_to: string;
  staging_inbox: InboxStagingState;
  staging_active: InboxStagingState;
}

export interface InboxStateResponse {
  privacy_mode: "tier-0-local-only" | "hybrid-ephemeral";
  generated_at: string;
  summary: {
    actionable_total: number;
    ai_bus_attention: number;
    staging_count: number;
    pickup_queued: number;
  };
  ai_bus: AiBusInboxState;
  staging_inbox: InboxStagingState;
  staging_active?: InboxStagingState;
  staging_summary?: {
    inbox: number;
    active: number;
    outputs: number;
    memory: number;
  };
  email_bridge: InboxOracleEmailState;
  whatsapp_bridge: InboxOracleWhatsAppState;
  pickup_tray: InboxPickupTrayState;
}

export interface ResourcesHubEnvCheck {
  name: string;
  env_present: boolean;
}

export interface ResourcesHubOllamaNode {
  node_id: string;
  status: string;
  model_count: number | null;
  env_checks: ResourcesHubEnvCheck[];
}

export interface ResourcesHubResponse {
  workspace_id: string;
  privacy_tier: string;
  checked_at: string;
  probes_included?: boolean;
  registries: {
    resource_catalog: {
      present: boolean;
      path_label: string;
      count: number;
      error?: string;
      entries: Array<{
        id: string;
        name: string;
        category: string;
        status: string;
        cost_tier: string;
        privacy_tier: string;
      }>;
    };
    capabilities: {
      version: string;
      count: number;
      artifact_path: string;
      entries: Array<{
        id: string;
        name: string;
        status: string;
        path: string;
        privacy_tier: string;
      }>;
    };
    descriptors: {
      count: number;
      entries: Array<{
        workspace_id: string;
        display_name: string;
        workspace_type: string;
        privacy_tier: string;
        status: string;
        artifact_path: string;
      }>;
    };
    manifests: {
      count: number;
      entries: Array<{
        id: string;
        name: string;
        routing_owner: string;
        privacy_tier: string;
        tool_count: number;
        artifact_path: string;
      }>;
    };
    docs_catalog: {
      version: string;
      count: number;
      artifact_path: string;
      entries: Array<{
        id: string;
        name: string;
        owner: string;
        status: string;
        watched_paths: string[];
      }>;
    };
    galileo_index: {
      schema_version: string;
      count: number;
      artifact_path: string;
      entries: Array<{
        entry_id: string;
        title: string;
        source_type: string;
        status: string;
        accessed_date: string;
        tags: string[];
      }>;
    };
  };
  bridges: {
    ai_bus: {
      status: string;
      pending_remote: number;
      staged_count: number;
      artifact_path: string;
      cli_hint: string;
    };
    whatsapp_bridge: {
      status: string;
      env_checks: ResourcesHubEnvCheck[];
      deep_link_url: string | null;
      cli_hint: string;
    };
    email_bridge: {
      status: string;
      env_checks: ResourcesHubEnvCheck[];
      cli_hint: string;
    };
    ollama_nodes?: ResourcesHubOllamaNode[];
  };
}
