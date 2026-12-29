---
receipt_id: "RECEIPT_OI-move-tokenomics-router-hardening"
item_id: "OI-move-tokenomics-router-hardening"
task_id: "OI-move-tokenomics-router-hardening"
blueprint_ref: "docs/blueprints/BLUEPRINT_OI-move-tokenomics-router-hardening.md"
privacy_tier: "tier-0-public"
builder_session_id: "S-143"
reviewer_session_id: "0b5fd230-4e5f-4fc0-8779-fecd686f7387"
dec06_verdict: "ACCEPT_WITH_NOTES"
status: "CLOSED"
gate_status: "CLOSED"
harvest_status: "deferred"
lessons_learned:
  - "Staged workbench/inbox/2026-12-29-lesson-davinci-intake-tokenomics-sizing.md: high-blast-radius domains (tokenomics, routing, delegation) must force a sizing question instead of dropping into Express/L1."
  - "DEC-06 round-1 REJECT caught pool-default clamping mismatch affecting legacy/unscoped callers."
findings_vs_decisions:
  findings:
    - "sambanova-free and axforge-free both returned HTTP 402 on live spike-test (2026-12-29) and were paused in sibling resources.json."
    - "Plugin always-on rules total ~6,518 tokens/turn vs ~2,237 tokens for MOVE/AGENTS.md and ~222 tokens for mcp-delegation-router."
  approved_decisions:
    - "Primary metric locked to Cost-Per-Solved-Task; pool split locked to interactive_fast vs async_batch."
    - "Gate 4 approved by Principal after DEC-06 ACCEPT_WITH_NOTES (builder=S-143, reviewer=0b5fd230-4e5f-4fc0-8779-fecd686f7387)."
  open_items:
    - "Optional unit test for min_chars/max_chars/required_keys and persisted half_open state transition."
    - "Fork B session: deterministic high-blast-radius intake triggers and lead sizing."
  permitted_next:
    - "Commit S1-S3 locally across mcp-delegation-router (8b33832) and MOVE Common (remote push held)."
    - "Principal manual toggle in Antigravity Plugins Manager to trim unused plugin rules and duplicate MCP servers."
created_at: "2026-12-29T17:49:12Z"
---

# Receipt — `OI-move-tokenomics-router-hardening` (`S-143`)

## Summary
Hardened the MOVE delegation router (`C:\src\mcp-delegation-router\`) and MOVE Common routing policy/maintenance (`C:\src\move\`) for **`Cost-Per-Solved-Task`** optimization across **`interactive_fast`** vs. **`async_batch`** pools, backed by Fork A review and GALILEO research (`RESEARCH_GALILEO_ai_os_model_orchestration_tokenomics.md`).

## Changes Delivered
- `C:\src\mcp-delegation-router\router_core.py`: 3-state orthogonal FSM (`rate_limit_state` `429` `15s->30s->60s->120s` cap `300s` honoring `Retry-After`; `quota_state` `402` 24h park; `circuit_state` `closed/open/half_open` on `5xx`/timeouts), global timeout budgets (`15s` interactive / `120s` batch / `2.5s` min attempt), `execution_pool` filtering (`interactive_fast` skips cold `ollama_chat` unless `tier-1-*` / local locality), thread-local `usage` extraction (`tokens_in`, `tokens_out`, `cached_tokens`), and optional R0 deterministic verifier hooks (`min_chars`, `max_chars`, `required_keys`).
- `C:\src\mcp-delegation-router\mcp_router.py`: Optional `execution_pool` parameter on `delegate_task`.
- `C:\src\mcp-delegation-router\tests\test_mcp_router.py`: 5 new tests + `async_batch` pool alignment on legacy `test_429`.
- `C:\src\move\config\delegation-scopes.yaml`: Optional `default_pool` per scope (zero hardcoded model/provider names).
- `C:\src\move\scripts\routing_maintenance.py`: Extended `compute_telemetry_digest` with `errors_402`, `tokens_in`, `tokens_out`, `cached_tokens`, `quota_parked`, `circuit_open`, and `error_class` matching.
- `C:\src\move\scripts\test_routing_maintenance.py`: Added `test_telemetry_digest_tracks_402_tokens_and_circuit_states`.

## DEC-06 Independent Verification (`0b5fd230-4e5f-4fc0-8779-fecd686f7387`)
- **Initial Review:** `REJECT` (caught pool-default clamping mismatch breaking `test_inflight_lease...`, plus 5 medium/low findings).
- **Re-Review after Remediation:** **`ACCEPT_WITH_NOTES`**
  - `py -3 -B -m unittest discover -s C:\src\mcp-delegation-router\tests -v` → **EXIT 0** (18/18 OK)
  - `py -3 -B -m unittest scripts/test_mission_control_router.py scripts/test_delegation_telemetry.py scripts/test_routing_maintenance.py` → **EXIT 0** (22/22 OK)
  - `py -3 -B scripts/routing_maintenance.py telemetry-digest --runtime-dir workbench/active/dispatch` → **EXIT 0**
  - `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict` → **EXIT 0**

## Non-Blocking Notes (Follow-Up)
- Optional unit test covering `min_chars`, `max_chars`, and `required_keys` in `tests/test_mcp_router.py`.
- Optional persisted `state: "half_open"` transition on cooldown expiry for strict single-probe gating across concurrent requests.

## Manual Principal Follow-Ups (Outside Repo Code)
- Antigravity Plugins Manager: disable unused/heavy plugins contributing ~6.5k always-on rule tokens/turn (`google-cloud-developer/remote-env-auth.md` ~2.9k tok, `google-home-developer/AGENTS.md` ~908 tok) and remove duplicate MCP servers (`chrome-devtools`/`chrome_devtools`, two `developer-knowledge`, two `whatsapp-baileys`).

## S-147 Independent S4 Confirmation (`3705ac2a-10ab-499b-a0d1-db44da33fb1a`)
- **Verdict:** **`APPROVE_WITH_NITS`** (builder=`S-143`, reviewer=`3705ac2a-10ab-499b-a0d1-db44da33fb1a`, fresh read-only isolated subagent)
- **Confirmed:** Zero blockers, zero privacy leaks, `config/delegation-scopes.yaml` contains zero hardcoded model/provider names, `f4b7009` confirmed SAFE TO PUSH.
- **Nits logged for follow-up:**
  - `LOW`: `router_core.py:465-473` — dead `half_open` branch; gate concurrent probes after cooldown expiry with `_is_inflight(rid)` or persist `state: "half_open"`.
  - `NIT`: `router_core.py:366-371` — numeric `Retry-After` only (HTTP-date falls back safely to exponential backoff).
  - `NIT`: `tests/test_mcp_router.py` — add targeted tests for `429 Retry-After` keeping `quota_state.parked` false, `validate_output` optional constraints, and multi-attempt `budget_exhausted`.
- **Disposition:** Accepted `APPROVE_WITH_NITS` by Principal (`S-147`). Committed locally across both repos via `SCRIBA L1` (remote push held pending Principal go).
