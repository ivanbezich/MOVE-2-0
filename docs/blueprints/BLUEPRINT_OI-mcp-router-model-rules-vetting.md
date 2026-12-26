---
corestream_state:
  item_id: "OI-mcp-router-model-rules-vetting"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  builder_session_id: "antigravity-S-057"
  reviewer_session_id: "antigravity-7ceb997e"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-mcp-router-model-rules-vetting.md"
---

# Gate-2 Execution Blueprint — 3-Layer Multi-Tool Resource Hub & Quota-Aware Delegation Router (Phase 1)

- **Source:** `OI-mcp-router-model-rules-vetting` (vetted from `workbench/inbox/mcp-router-model-rules-v0.2.md` + `workbench/active/GALILEO_REPORT_mcp_router_resource_hub_2026-12-25.md`; Gate-1 3-Layer Hub ruling locked by Principal on 2026-12-25)
- **Target Repos & Modes:**
  - Layer 1 (Scope Policy, Boot Summary & R0 Guards): `C:\src\move\` (`public-engine`, `tier-0-public`)
  - Layer 2 (Live Resource Hub — A2A-aligned): `C:\src\users\ivan-bezich\` (`standard`, `tier-1-personal-private`, optional metadata extension to existing `resources.json`)
  - Layer 3 (Local Execution Router MCP Sidecar): `C:\src\mcp-delegation-router\` (new independent sibling repo, `standard`, zero nested `.git`, installed at user/harness MCP layer)
- **Privacy Tier & Plane:** `tier-0-public` (`engine`) for MOVE Common Layer 1; `tier-1-personal-private` (`personal`) for Layer 2/3 runtime state
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + `DEC-06`)
  - Slice 1 (MOVE Common Layer 1 scope policy + boot summary + contract guard): `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: gated_interactive`, `required_capabilities: [shell, git_worktree]`
  - Slice 2 (Sibling `mcp-delegation-router` Phase 1 stateless model offloader + MCP Tasks + atomic quota ledger): `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: gated_interactive`, `required_capabilities: [shell, git_worktree]`
  - Slice 3 (Agy / Hermes / Codex 5-line standing rule & `/session-start` boot-banner wiring): `strength: light`, `locality: local_only`, `scheduling: interactive`, `autonomy: gated_interactive`, `required_capabilities: [shell]`
- **Fresh Phase-4 Reviewer (`DEC-06`):** Separate fresh-context session (`reviewer_session_id != builder_session_id`, e.g., fresh Hermes or fresh Antigravity session) required before Gate-4 closure.
- **MVP Cutline:**
  - **In (Phase 1):**
    1. Abstract, vendor-free **Scope-to-Capability Policy** (`config/delegation-scopes.yaml` + schema) in `C:\src\move\` — maps generic task scopes (`compression`, `triage`, `drafting`, `bulk_synthesis`, `deep_reasoning`, `coding`) to abstract capability classes, cost waterfall (`local_owned -> always_free -> free -> paid`), privacy constraints, and non-delegating tool exemptions (`full_delegation`, `cli_bridge_fallback`, `inline_exemption` -> `[UNVERIFIED_INLINE]`). **Zero concrete model or provider names in `C:\src\move\`.**
    2. Deterministic 5-line **Boot Contract summary** (`scripts/mission_control_router.py --boot-summary --register <path>`) wired into `session-start` (`SKILL.md`) so Agy, Hermes, and Codex see live available supply at mission start at 0 LLM tokens.
    3. Standalone sibling repo `C:\src\mcp-delegation-router\` exposing MCP stdio tool `delegate_task(scope, prompt, privacy_tier, expect_json)` + async task status (`get_delegation_status` / MCP `io.modelcontextprotocol/tasks` state machine) reading Layer 1 policy + Layer 2 `resources.json`, enforcing `mission_control_router._is_privacy_compatible` (hard-blocking `tier-1-*` from non-ZDR/free APIs), atomic `FileLock` + `os.replace` daily `quota_ledger.json`, validation-gated `model_stats.json`, and HITL-staged `routing_proposals.yaml` (never auto-mutating policy).
    4. Widen `scripts/verify_move_contracts.py` Check 2 to reject stray `routing_rules.yaml` / concrete `model_pools` inside `C:\src\move\`.
  - **Out (Deferred to Phase 2 / `OI-a2a-acp-inter-agent-protocol`):**
    1. Live harness-to-harness coding dispatch (Hermes -> Codex/Agy via ACP/A2A) — Phase 1 only reserves the A2A-aligned `AgentCard` capability fields in `resources.json` so Phase 2 plugs in without schema migration.
    2. Cross-workspace `mklink /J` shared `runtime/` junctions (explicitly rejected per MOVE Rule 1 / `LAW-06`).
    3. Automatic promotion of unlisted tasks into `explicit_tasks` (always staged for HITL approval).

---

## Exact File Touchlist

### Slice 1 — MOVE Common Layer 1 (`C:\src\move\`, `tier-0-public`)
- `[CREATE]` `config/schema/delegation-scopes.schema.json` — JSON Schema for vendor-free abstract scope-to-capability routing matrix and exemption modes (forbids concrete model/provider strings).
- `[CREATE]` `config/delegation-scopes.yaml` — Canonical abstract scope policy (`compression`, `triage`, `drafting`, `bulk_synthesis`, `deep_reasoning`, `coding`), cost-waterfall priority, privacy rules, and 3 capability-exemption modes (`full_delegation`, `cli_bridge_fallback`, `inline_exemption`).
- `[EDIT]` `scripts/mission_control_router.py` — Add `evaluate_scope_route(scope, privacy_tier, policy, resources)` and CLI `--boot-summary --register <path>` emitting a 5-line live environment summary (0 LLM tokens, reusing existing `COST_RANK` and `_is_privacy_compatible`).
- `[EDIT]` `scripts/test_mission_control_router.py` — Add unit tests covering: `tier-1-*` hard-blocked from non-ZDR free APIs, `local_owned -> always_free -> free -> paid` ordering, `coding` scope requiring frontier/coding_harness, and `--boot-summary` output format.
- `[EDIT]` `scripts/verify_move_contracts.py` — Extend Check 2 to fail if `routing_rules.yaml` or forbidden `model_pools` keys exist anywhere under `C:\src\move\config\` or `C:\src\move\modules\`.
- `[EDIT]` `capabilities/skills/session-start/SKILL.md` — Add optional Step 5 (`--boot-summary`) when a workspace `resources.json` is configured.
- `[EDIT]` `AGENTS.md` — Add a concise 5-line Operational Convention pointing harnesses to call `delegate_task(scope=...)` for delegatable scopes when the local router MCP is mounted (preserving Rule 5 / `009`).

### Slice 2 — Standalone Execution Router (`C:\src\mcp-delegation-router\`, sibling repo)
- `[CREATE]` `C:\src\mcp-delegation-router\mcp_router.py` — Stateless FastMCP stdio server exposing `delegate_task` and `get_delegation_status` (durable `delegation_id` + `working|input_required|completed|failed|cancelled` state machine), reading `MOVE_SCOPE_POLICY_PATH` (Layer 1) + `MOVE_RESOURCE_REGISTER_PATH` (Layer 2) + `${VAR_NAME}` env credentials only.
- `[CREATE]` `C:\src\mcp-delegation-router\cli_delegate.py` — Shell fallback (`cli_bridge_fallback`) for harnesses without MCP support (e.g., Codex CLI / scripts).
- `[CREATE]` `C:\src\mcp-delegation-router\tests\test_mcp_router.py` — Unit & concurrency tests: (1) `tier-1-personal-private` hard-blocked from non-ZDR free APIs, (2) 2-process atomic lock stress test on `quota_ledger.json` & `model_stats.json`, (3) validation-gated stats (invalid JSON does not increment `ok`), (4) `get_delegation_status` async lifecycle, (5) error telemetry on provider failure (no silent `except Exception: continue`).
- `[CREATE]` `C:\src\mcp-delegation-router\README.md` — Setup, `${VAR_NAME}` env contract, and MCP registration snippet for Antigravity, Hermes, and Codex.

### Slice 3 — Resource Hub Alignment (`C:\src\users\ivan-bezich\`, `tier-1-personal-private` — HITL-gated)
- `[EDIT]` `C:\src\users\ivan-bezich\resources.json` — Tag existing active/trial resources (local Ollama, Oracle ARM64, free APIs, and coding harnesses Agy/Codex/Hermes) with matching abstract `capabilities` (e.g., `compression`, `triage`, `bulk_synthesis`, `deep_reasoning`, `coding_harness`) and `daily_quota_limit` metadata (zero literal secrets; `${VAR_NAME}` refs only).

---

## Data Contracts / Interfaces

1. **Abstract Scope Entry (`config/delegation-scopes.yaml` — `tier-0-public`, zero model names):**
   - `scopes.<scope_id>`: `{ required_capability, min_strength, preferred_cost_order, allow_paid_escalation, inline_allowed, requires_delegation_receipt }`
   - `capability_exemptions`: `full_delegation` | `cli_bridge_fallback` | `inline_exemption` (`gate_tag: "unverified_inline"`, requires second-pass `DEC-06` audit at Verify/Evolve for governed items).
2. **Environment Variables (Tier-2 Secret Hygiene — `${VAR_NAME}` only, never in Git):**
   - `MOVE_SCOPE_POLICY_PATH` (default: `C:\src\move\config\delegation-scopes.yaml`)
   - `MOVE_RESOURCE_REGISTER_PATH` (explicit per-workspace path, e.g. `C:\src\users\ivan-bezich\resources.json`; fail-closed if missing)
   - `MCP_ROUTER_RUNTIME_DIR` (local per-account runtime dir for `quota_ledger.json`, `model_stats.json`, `routing_telemetry.jsonl`, `routing_proposals.yaml`; never symlinked into `C:\src\move\`)
   - Provider API keys read strictly via `os.environ.get(resource["credential_env_var"])`.
3. **Delegation Receipt (`delegate_task` return payload):**
   - `{ delegation_id, scope, privacy_tier, resource_id, status, validated, latency_ms, output }` — `status` follows MCP Tasks lifecycle (`working | input_required | completed | failed | cancelled`).

---

## Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)
1. `py -3 -B -m unittest scripts/test_mission_control_router.py -v`
2. `py -3 -B scripts/mission_control_router.py --boot-summary --register C:\src\users\ivan-bezich\resources.json`
3. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`
4. `py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --verify`
5. `py -3 -B -m pytest C:\src\mcp-delegation-router\tests\test_mcp_router.py -v`

---

## Station 4 (`VALIDATE`) QA Checklist
- [x] **Canonical State & Path:** Valid `corestream_state` YAML header (`ORGANIZE` / `COREpulse` / `AWAITING_GATE_2`) at `docs/blueprints/BLUEPRINT_OI-mcp-router-model-rules-vetting.md`.
- [x] **Fresh-Context Isolation (`DEC-06`):** Separate fresh reviewer session required at Gate 4 (`reviewer_session_id != builder_session_id`).
- [x] **Zero Scope Creep:** Phase 1 delivers stateless model offloading + 5-line boot banner + A2A-ready resource tags; Phase 2 harness dispatch explicitly cut out.
- [x] **Anti-Recursion & Depth-2 Cap:** Extends existing `mission_control_router.py` and `resources.json` instead of duplicating them; sibling MCP server stays decoupled.
- [x] **Privacy & Secret Safe:** Zero concrete models/providers in `C:\src\move\`; `tier-1-*` hard-blocked from non-ZDR free APIs; `${VAR_NAME}` placeholders only; zero cross-workspace `mklink /J` runtime sharing.
- [x] **Blind-Execution Ready & Rollback Clear:** Disabling the sibling MCP server and reverting the Layer 1 commit cleanly restores prior state with zero data loss.
