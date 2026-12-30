# SPEC: `mcp-delegation-router` Health Ranking, Quarantine & Telemetry Wiring

- **Type:** `DEFINE-FIRST` Blueprint (`High-Blast-Radius Surface` per `L-004` — routing/tokenomics/telemetry)
- **Date:** 2026-12-29
- **Status:** `draft` (awaiting Principal approval before any `router_core.py` edit)
- **Privacy Tier:** `tier-0-public`
- **Target Repo:** `C:\src\mcp-delegation-router\` (sibling repo; zero edits to `C:\src\move\` contracts required)
- **Non-Goal:** Do **NOT** install or depend on LiteLLM (`BerriAI/litellm`). Zero new runtime dependencies.

---

## 1. Evidence Baseline (Live Runtime Audit, `2026-12-26 .. 2026-12-29`)
- **Source:** `C:\Users\Ivan\.move-delegation-router\runtime\{routing_telemetry.jsonl, quota_ledger.json, model_stats.json}`
- **Totals:** `104` calls · **`35` ok (`33.7%`)** · **`69` fail (`66.3%`)** · `p50=1.68s` · **`p95=90.12s`** · `max=90.61s`
- **Top errors:** `TimeoutError` (`26`), `HTTP 402` (`17`), `HTTP 429` (`15`), `HTTP 401` (`7`), `HTTP 404/400` (`3`).
- **Winners vs. Dead Weight:** `gemini-ai-studio-free` (`17/19`, `89.5%`, `1.5–2.4s`), `groq-free` (`11/14`, `78.6%`, `1.3–1.6s`) vs. `sambanova-free` (`0/18`), `openrouter-hermes` (`0/16`), `oracle-ollama-arm-01` (`0/5`, all 45–90s timeouts), `nvidia-nim-free` (`1/10`), `ollama-local-qwen3` (`3/14`, `0/3` on `deep_reasoning`).

---

## 2. Three Exact Code-Level Findings in `router_core.py`

1. **`401` / `404` errors are never quarantined** (`router_core.py:782–818`):
   - `402` parks via `_mark_402` (`L747–781`), `429` backs off via `_mark_429` (`L697–746`), and `>=500` opens `circuit_state`.
   - `HTTP 401` (`7` hits) and `HTTP 404` (`2` hits) fall through into `status_code >= 400` with **zero cooldown/park**, so dead keys/models keep getting retried.
2. **Health score sits behind `order_map`, `priority_rank`, and `STATUS_RANK`** (`router_core.py:568–578`):
   - A `0/18 (0%)` endpoint can stay ranked above an `89.5%` healthy endpoint purely due to static `priority_rank` / cost tier.
   - `_effective_timeout` (`L438–444`) returns full `DEFAULT_TIMEOUT` (`90s`) for all `ollama_chat` calls regardless of scope/latency history.
3. **Stale live process / telemetry schema gap** (`routing_telemetry.jsonl`, latest row `2026-12-29T20:49:28Z`):
   - Current `router_core.py` source *already* includes `tokens_in`, `tokens_out`, `cached_tokens`, `execution_pool`, `model`, `cost_tier`, and `error_class` in `append_jsonl(...)` (`L842–858`).
   - Yet **0 of 104 live rows** contain those fields (`keys = ['error', 'id', 'ms', 'privacy_tier', 'resource_id', 'scope', 'ts', 'valid']`). A long-running MCP process (or older caller) is writing the legacy schema — and `sambanova-free` has no `quota_state` entry in `quota_ledger.json`.

---

## 3. Proposed Surgical Changes (3 Bounded Slices)

### Slice A — Auto-Quarantine `401`/`404` + Health-Tiered Ranking
- **Quarantine `401` / `404` (`router_core.py` `L782–818`):**
  - Park `401` (`auth_failed`) and `404` (`model_not_found`) in `quota_state` with `parked: true`, `parked_until: now + 86400`, `status_code`, and `reason` (same orthogonal schema as `402`). Emit `error_class: "auth"` / `"not_found"`.
  - Add a tiny helper (`clear_park` or manual CLI flag in `cli_delegate.py`) so Ivan can unpark after rotating a key.
- **Health-gate inside `rank_candidates` (`router_core.py:555–578`):**
  - Compute `health_tier` from `model_stats.json` (when `runs >= 3`):
    - `0` = healthy (`reliability >= 0.50`) or cold-start (`runs < 3`)
    - `1` = degraded (`reliability < 0.50` — sorted behind healthy candidates of equal `privacy_tier`, while still eligible as last-resort fallback!)
  - Insert `health_tier` **ahead of** `priority_rank` (and keep `meets_strength_penalty`, `in_flight_penalty`, and `is_privacy_compatible` strictly higher so **privacy locks are never weakened**).

### Slice B — Scope-Aware Local Timeout
- **`_effective_timeout` (`router_core.py:438–444`):**
  - Cap `ollama_chat` timeout to **`min(DEFAULT_TIMEOUT, 30.0)`** when `scope` is bounded/fast (`compression`, `triage`, `drafting`, `summarize`) or `execution_pool == "interactive_fast"`, keeping `90s` only for explicit `deep_reasoning` / `async_batch` local-only runs.
  - Also pass optional `strip_thinking` cleanup on `ollama_chat` responses (reusing the verified `</think>` rule from `config/evals/behavior-regression-v1/ollama_provider.py`).

### Slice C — Restart & Verify Telemetry Field Emission
- **Zero-code check first:** Restart the active `mcp-delegation-router` MCP server process (and verify no stale `router_core.py` copy is loaded via `mcp_router.py`), run 1 synthetic `tier-0-public` `delegate_task`, and assert the new `routing_telemetry.jsonl` row includes `tokens_in`, `tokens_out`, `cached_tokens`, `execution_pool`, `model`, `cost_tier`, and `error_class`.
- **Workspace hygiene (separate manual step):** Disable or fix `sambanova-free` (`402`), `openrouter-hermes` (`429`), and any `401` keys inside `C:\src\users\ivan-bezich\resources.json` (requires Red Line 3/human edit — never auto-mutate secrets/config).

---

## 4. Verification Plan & Acceptance Gates
1. **Unit tests (`C:\src\mcp-delegation-router\tests\test_mcp_router.py`):**
   - `401` and `404` park the resource for 24h and skip it on the next `rank_candidates` call.
   - `health_tier` ranks a healthy `gemini-ai-studio-free`-style endpoint ahead of a `0/5` degraded endpoint with better static `priority_rank`, **while never letting `tier-1-*` bypass `is_privacy_compatible`**.
   - `_effective_timeout` caps fast-scope `ollama_chat` at `30s` and preserves `90s` for `deep_reasoning` local-only.
   - `ollama_chat` response strips unopened `...</think>` traces cleanly.
2. **Existing suite:** `py -3 -B -m unittest tests/test_mcp_router.py -v` passes.
3. **Live smoke:** Confirm 1 new `routing_telemetry.jsonl` row emits the full schema (`tokens_in`, `tokens_out`, `cached_tokens`, `model`, `cost_tier`, `execution_pool`).
4. **Independent review gate:** Per `L-004` + Governed Lane, fresh review before merging any `router_core.py` edit.

---

## 5. Rollback
Single-repo revert in `C:\src\mcp-delegation-router\` (`git revert <sha>`). Runtime JSON files (`quota_ledger.json`, `model_stats.json`) remain backward-compatible (`quota_state` already supports `parked`/`parked_until`).
