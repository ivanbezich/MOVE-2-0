# Independent Implementation Review Request (S4 / `DEC-06`) — `OI-move-tokenomics-router-hardening`

**Date:** 2026-12-29 · **Session:** `S-147` · **Privacy Tier:** `tier-0-public`  
**Blueprint:** `docs/blueprints/BLUEPRINT_OI-move-tokenomics-router-hardening.md` (`GATE_2_APPROVED`)  
**Rule:** Fresh reviewer session required (`builder_session_id != reviewer_session_id`; do NOT self-review).

---

## 1. Objective & Scope (Uncommitted S1–S3 Diffs)

Review the uncommitted S1–S3 changes across both sibling repos against `BLUEPRINT_OI-move-tokenomics-router-hardening.md`:

| Repo | File | Change Summary |
| :--- | :--- | :--- |
| `C:\src\mcp-delegation-router` | `mcp_router.py` | `+3` lines: optional `execution_pool: str | None = None` on `delegate_task` (both sync and async paths) |
| `C:\src\mcp-delegation-router` | `router_core.py` | `+293 / -28` net (`321+`): 3-state FSM (`rate_limit_state`, `quota_state`, `circuit_state`), global timeout budgets (`MCP_ROUTER_INTERACTIVE_BUDGET_SECONDS=15`, `MCP_ROUTER_BATCH_BUDGET_SECONDS=120`, `MCP_ROUTER_MIN_ATTEMPT_SECONDS=2.5`), `CIRCUIT_FAILURE_THRESHOLD=2`, `CIRCUIT_OPEN_COOLDOWN_SECONDS=120`, `VALID_EXECUTION_POOLS`, `_extract_usage`, `validate_output` R0 hooks |
| `C:\src\mcp-delegation-router` | `tests/test_mcp_router.py` | `+98` lines: unit tests for new FSM, budgets, pools, and telemetry |
| `C:\src\move` | `config/delegation-scopes.yaml` | `+5` lines: `default_pool` (`interactive_fast` for `compression`/`triage`/`drafting`/`bulk_synthesis`, `async_batch` for `deep_reasoning`); zero model/provider names |
| `C:\src\move` | `scripts/routing_maintenance.py` | `+46 / -4`: `compute_telemetry_digest` extended with `errors_402`, `tokens_in`, `tokens_out`, `cached_tokens`, `quota_parked`, `circuit_open` (backwards-compatible) |
| `C:\src\move` | `scripts/test_routing_maintenance.py` | `+58` lines: `test_telemetry_digest_tracks_402_tokens_and_circuit_states` |

*(Also verify whether the pre-existing `f4b7009` commit on `move` `origin/main..HEAD`—which split `free_llm_api` vs `free_other` in `mission_control_router.py` and swept 3 zero-diff archive renames—remains clean to push as-is.)*

---

## 2. Verified R0 Baseline (Run `2026-12-29` in `S-147`)

- `py -3 -B -m unittest discover -s C:\src\mcp-delegation-router\tests` → **PASS** (`18 tests in 1.744s, OK`)
- `py -3 -B -m unittest scripts/test_mission_control_router.py scripts/test_delegation_telemetry.py` → **PASS** (`17 tests in 1.568s, OK`)
- `py -3 -B -m unittest scripts/test_routing_maintenance.py` → **PASS** (`5 tests in 0.045s, OK`)
- `py -3 -B scripts/routing_maintenance.py telemetry-digest --runtime-dir workbench/active/dispatch` → **PASS** (new fields present, backwards-compatible with 20 historical events)
- `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict` → **PASS** (`strict=True`)

---

## 3. Specific Checklist for Fresh Reviewer

1. **3-state FSM correctness (`router_core.py`):**
   - `429` sets `rate_limit_state.cooldown_until` from `Retry-After` or bounded backoff (never marks `quota_state.parked`).
   - `402` sets `quota_state.parked = true` with `parked_until` (24h default / `MCP_ROUTER_402_PARK_SECONDS`).
   - `5xx` / timeout increments `circuit_state.consecutive_failures`, opens at threshold `2`, half-open probe after `120s`, resets on success.
   - Backwards compatibility with legacy `quota_ledger.json` entries (`exhausted` / `cooldown_until`).
2. **Global timeout budget & pool separation:**
   - Per-attempt timeout is clamped to remaining budget; loop exits with `fallback_hint: "budget_exhausted"` when `remaining < min_attempt`.
   - `interactive_fast` excludes cold/slow `ollama_chat` endpoints unless explicitly requested or in `async_batch`.
3. **Telemetry & privacy (`Rule 6` / `tier-0-public`):**
   - `usage` extraction handles both OpenAI `usage` and Ollama `prompt_eval_count` / `eval_count`.
   - Zero `tier-1-*` payload leakage; `config/delegation-scopes.yaml` contains zero hardcoded model/provider names.
4. **R0 verifiers & error handling:**
   - `validate_output` checks are non-breaking when optional params are omitted.
5. **Diff hygiene (`L-004`):**
   - When committing after review approval, always run `git diff --cached --name-status` before `SCRIBA L1` commit so no pre-staged unrelated files are swept in.

---

## 4. Expected Reviewer Output

- Verdict: `APPROVE` | `APPROVE_WITH_NITS` | `CHANGES_REQUESTED`
- Concrete findings (severity, `file:line`, failure mode, minimal fix)
- Confirmation for receipt: `continuity/receipts/RECEIPT_OI-move-tokenomics-router-hardening.md`

---

## 5. Copy-Paste Fresh Reviewer Prompt

```text
Perform an independent DEC-06 implementation review (fresh session, not builder) for OI-move-tokenomics-router-hardening using workbench/outputs/REVIEW_REQUEST_S-147_OI-move-tokenomics-router-hardening.md and docs/blueprints/BLUEPRINT_OI-move-tokenomics-router-hardening.md. Inspect the uncommitted diffs in C:\src\mcp-delegation-router (mcp_router.py, router_core.py, tests/test_mcp_router.py) and C:\src\move (config/delegation-scopes.yaml, scripts/routing_maintenance.py, scripts/test_routing_maintenance.py). Run or verify the R0 commands, check every item in Section 3, and return APPROVE | APPROVE_WITH_NITS | CHANGES_REQUESTED with concrete file:line findings. Do not edit files or commit/push.
```
