---
corestream_state:
  item_id: "OI-move-tokenomics-router-hardening"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  builder_session_id: "S-143"
  reviewer_session_id: "0b5fd230-4e5f-4fc0-8779-fecd686f7387"
  research_ref: "workbench/active/RESEARCH_GALILEO_ai_os_model_orchestration_tokenomics.md"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-move-tokenomics-router-hardening.md"
---

# Gate-2 Execution Blueprint — MOVE Tokenomics & Delegation Router Hardening

`[COREpulse | ORGANIZE | Gate 2 Pending]`

- **Source:** `OI-move-tokenomics-router-hardening` (approved Fork A review: `workbench/active/REVIEW_MOVE_tokenomics_and_delegation_economics.md` + GALILEO research: `workbench/active/RESEARCH_GALILEO_ai_os_model_orchestration_tokenomics.md` + S-143 empirical audit)
- **Target Repos & Mode:**
  - `C:\src\mcp-delegation-router\` (`standard`, sibling repo — router engine & tests)
  - `C:\src\move\` (`public-engine`, `tier-0-public` — scope policy, maintenance & telemetry contracts)
- **Privacy Tier & Plane:** `tier-0-public` | `engine` (no `tier-1-*` payloads sent to non-ZDR free APIs; `resources.json` stays in sibling personal workspace)
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + `DEC-06`)
  - Primary metric locked by Principal: **`Cost-Per-Solved-Task`**
  - Pool split locked by Principal: **`interactive_fast`** (`<2s` warm cloud/SLM) vs. **`async_batch`** (`local`/`Oracle` deep models)
- **Fresh Phase-4 Reviewer (`DEC-06`):** `<fresh reviewer session != builder_session_id>` (Hermes or fresh Antigravity session)
- **MVP Cutline:**
  - **In Scope:**
    1. 3-state orthogonal circuit breaker in `router_core.py` (`rate_limit_state` for `429` + `Retry-After`, `quota_state` for `402` long-term park, `circuit_state` `closed/open/half_open` for `5xx`/timeouts).
    2. Global per-delegation timeout budget (replacing unbounded per-attempt `35s`/`90s` chains that hit `236s`) + `execution_pool` (`interactive_fast` vs. `async_batch`).
    3. `usage` telemetry capture (`tokens_in`, `tokens_out`, `cached_tokens`, `model`, `cost_tier`, `execution_pool`) in `routing_telemetry.jsonl`.
    4. Optional R0 deterministic verifier registry hooks (non-empty, min/max chars, JSON validity, required keys) for `FrugalGPT`-style cascading before escalating.
    5. Updated `config/delegation-scopes.yaml` optional `default_pool` field + `scripts/routing_maintenance.py` `telemetry-digest` reporting `402`/quota-parked, `circuit_open`, and token totals.
  - **Out of Scope (explicit non-goals):**
    - Automatic mutation of `C:\src\users\ivan-bezich\resources.json`, `profile/`, or `mcp_config.json`.
    - Learned classifier routers (`RouteLLM` neural router training) or semantic vector caching (deferred until `tokens_in`/`tokens_out` baseline exists).
    - Modifying `AGENTS.md` / `core-lifecycle.md` intake rules (handled in **Fork B**).
- **Live Callers / Operationalization (No Shelfware):**
  - `mcp-delegation-router` (`mcp_router.py` `delegate_task` tool) calls `DelegationRouter.delegate_task` live.
  - `scripts/routing_maintenance.py telemetry-digest` consumes the new telemetry fields (`tokens_in`, `tokens_out`, `quota_state`, `circuit_state`).
  - Manual checklist emitted at closeout for Antigravity user-controlled plugin rule trimming (`google-cloud-developer/remote-env-auth.md` ~2.9k tok, `google-home-developer/AGENTS.md` ~908 tok) and duplicate MCP server cleanup (`chrome-devtools`/`chrome_devtools`, two `developer-knowledge`, two `whatsapp-baileys`).

---

## Slices & Delegation Pre-Flight (`config/delegation-scopes.yaml`)

| Slice | Target Repo | Scope (`delegation-scopes.yaml`) | Pool / Mode | Responsibility |
| :--- | :--- | :--- | :--- | :--- |
| **S1** | `mcp-delegation-router` | `coding` (`inline_allowed: true`) | sequential | 3-state FSM (`429` TTL / `402` quota park / `5xx` circuit breaker) + unit tests |
| **S2** | `mcp-delegation-router` | `coding` (`inline_allowed: true`) | sequential (after S1) | Global timeout budget + `interactive_fast` vs. `async_batch` pool filtering + `usage` telemetry (`tokens_in`, `tokens_out`, `cached_tokens`) |
| **S3** | `move` | `coding` (`inline_allowed: true`) | parallel with S2 (disjoint repo) | Extend `config/delegation-scopes.yaml` (optional `default_pool`) + `scripts/routing_maintenance.py` `telemetry-digest` token/quota summary + unit tests |
| **S4** | Both | `triage` / `deep_reasoning` (`inline_allowed: false`) | fresh `DEC-06` reviewer | Independent verification of S1–S3 against this Blueprint (`builder_session_id != reviewer_session_id`) |

---

## Exact File Touchlist
- `[EDIT]` `C:\src\mcp-delegation-router\router_core.py` — Implement 3-state FSM (`rate_limit_state`, `quota_state`, `circuit_state`), global timeout budget, `execution_pool` (`interactive_fast` vs. `async_batch`), `usage` extraction (`tokens_in`, `tokens_out`, `cached_tokens`), and R0 pass checks.
- `[EDIT]` `C:\src\mcp-delegation-router\mcp_router.py` — Expose optional `execution_pool: str | None = None` parameter on `delegate_task` (backwards-compatible default).
- `[EDIT]` `C:\src\mcp-delegation-router\test_router.py` *(or existing test file — confirm path in Phase 3 STAGE)* — Add unit tests for `402` park, `429` short TTL (`Retry-After`), `5xx`/timeout circuit half-open recovery, global timeout deadline enforcement, `execution_pool` routing, and `usage` telemetry fields.
- `[EDIT]` `C:\src\move\config\delegation-scopes.yaml` — Add optional `default_pool` (`interactive_fast` | `async_batch`) per scope without hardcoding any model/provider names (`Rule 5` / `009`).
- `[EDIT]` `C:\src\move\scripts\routing_maintenance.py` — Extend `compute_telemetry_digest` to report `errors_402`, `quota_parked`, `circuit_open`, `tokens_in`, `tokens_out`, and `cached_tokens` (backwards-compatible with older JSONL lines lacking `usage`).
- `[EDIT]` `C:\src\move\scripts\test_routing_maintenance.py` *(or existing test file — confirm path in Phase 3 STAGE)* — Unit tests for updated digest fields and backwards compatibility.
- `[CREATE]` `C:\src\move\continuity\receipts\RECEIPT_OI-move-tokenomics-router-hardening.md` — Final Gate-3/4 verification & `DEC-06` receipt (written at Phase 4).

---

## Data Contracts / Interfaces

### 1. 3-State Provider Health (`quota_ledger.json`, per `resource_id`)
```json
{
  "rate_limit_state": { "cooldown_until": 0.0, "hits_429_window": 0 },
  "quota_state": { "parked": false, "reason": null, "parked_until": 0.0, "status_code": 402 },
  "circuit_state": { "state": "closed", "consecutive_failures": 0, "opened_at": 0.0, "cooldown_secs": 120 },
  "date": "2026-12-29",
  "used": 0
}
```
- `HTTP 429`: Sets `rate_limit_state.cooldown_until` from `Retry-After` header (or bounded exponential backoff `15s -> 30s -> 60s -> 120s`, capped at `300s`). **Never** sets `quota_state.parked` for short RPM/TPM bursts.
- `HTTP 402` (or explicit billing/credit-exhaustion): Sets `quota_state.parked = true`, `parked_until = now + 86400` (24h, overridable via env `MCP_ROUTER_402_PARK_SECONDS`).
- `HTTP 5xx` / timeout / connection error: Increments `circuit_state.consecutive_failures`; opens circuit after `2` consecutive failures (`half_open` probe after `120s`).

### 2. Global Timeout Budget & Execution Pools
- `MCP_ROUTER_INTERACTIVE_BUDGET_SECONDS` (default `15.0`), `MCP_ROUTER_BATCH_BUDGET_SECONDS` (default `120.0`), `MCP_ROUTER_MIN_ATTEMPT_SECONDS` (default `2.5`).
- Before starting each candidate attempt, compute `remaining = deadline - time.monotonic()`. If `remaining < min_attempt`, stop the chain immediately and return `status: "failed"` with `fallback_hint: "budget_exhausted"`.
- `interactive_fast`: Excludes cold/slow `ollama_chat` endpoints unless explicitly warmed or requested via `async_batch`.
- `async_batch`: Allows `local_owned` and `always_free` / `oracle` deep models with full batch budget.

### 3. Extended Telemetry Event (`routing_telemetry.jsonl`, backwards-compatible)
Preserves existing keys (`id, ts, scope, privacy_tier, resource_id, ms, valid, error`) and adds optional keys:
- `execution_pool`: `"interactive_fast" | "async_batch"`
- `model`: string (returned or configured model id)
- `cost_tier`: `"local_owned" | "always_free" | "free" | "payg_always_free" | "paid"`
- `tokens_in`, `tokens_out`, `cached_tokens`: int or `null` (extracted from OpenAI `usage` or Ollama `prompt_eval_count` / `eval_count`)
- `error_class`: `"rate_limit" | "quota" | "timeout" | "server" | "client" | "validation" | null`

---

## Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)
1. `py -3 -B -m pytest C:\src\mcp-delegation-router` *(or `unittest` matching existing suite in `C:\src\mcp-delegation-router`)*
2. `py -3 -B -m unittest scripts/test_mission_control_router.py scripts/test_delegation_telemetry.py`
3. `py -3 -B scripts/routing_maintenance.py telemetry-digest --runtime-dir workbench/active/dispatch`
4. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`

---

## Station 4 QA Gate Checklist
- [x] Canonical `corestream_state` YAML header & path (`docs/blueprints/BLUEPRINT_OI-move-tokenomics-router-hardening.md`)
- [x] Separate Phase-3 Builder vs. Fresh Phase-4 Reviewer (`DEC-06`)
- [x] Zero scope creep (every touchlist entry maps to MVP cutline)
- [x] Anti-recursion & Depth-2 cap respected
- [x] Privacy & secret safe (`tier-0-public`, zero literal secrets, `Rule 6` intact)
- [x] Blind-execution ready (`S1`–`S3` exact contracts & `R0` commands)
- [x] Delegation pre-flight scopes declared (zero hardcoded model/provider names)
- [x] Operationalization / live callers declared (`mcp_router.py` + `routing_maintenance.py`)
- [x] Rule 12 pre-design research declared (`research_ref` set)

`[COREpulse | ORGANIZE | Gate 2 Ready]`
