# Full Review — MOVE Tokenomics & Delegation Economics (`S-143`, Fork A)

**Date:** 2026-12-29 · **Privacy Tier:** `tier-0-public` · **Status:** Review Complete (no policy/router code modified beyond `f4b7009` display fix)  
**Scope:** Why harnesses under-utilize free/local LLM endpoints, actual `mcp-delegation-router` code audit, live 9-endpoint health spike, external industry practice comparison (`GALILEO return_report`), and a phased fix plan.

> [!IMPORTANT]
> **Key Finding:** The problem is **not** that agents simply "forget" to call free endpoints. The router (`C:\src\mcp-delegation-router\router_core.py`) currently lacks an `HTTP 402` quota circuit breaker, a global timeout budget, token-usage telemetry, and healthy-vs-broken pool separation. Adding more prompt rules before fixing those 4 engine flaws will increase latency and rubber-stamping without reliably lowering cost.

---

## 1. Verified State of Truth (SoT)

### 1.1 Supply Reality (`C:\src\users\ivan-bezich\resources.json`)
- Boot summary previously reported `free_api=26`, mixing LLM APIs with free SaaS tools (GitHub, Notion, Linear, Cloudflare DNS, Kaggle, etc.).
- After `f4b7009` (`scripts/mission_control_router.py`) and pausing `sambanova-free` & `axforge-free`, the live supply is:
  `local_owned=6 | always_free=2 | free_llm_api=6 | free_other=18 | paid=4` (36 active/trial).
- **Actual routable non-paid LLM endpoints audited (9 before pause → 7 after):**

| Resource ID | `cost_tier` / `billing_mode` | Live `spike-test` (`2026-12-29`) | Prior Telemetry (`20` events) | Current Status |
| :--- | :--- | :--- | :--- | :--- |
| `gemini-ai-studio-free` | `free` / `free` | **PASS `200` · `814 ms`** | 2/2 ok (~2.2s) | `active` |
| `groq-free` | `free` / `free` | **PASS `200` · `887 ms`** | 5/5 ok (~1.9–3.4s) | `active` |
| `aion-labs-free` | `free` / `free` | **PASS `200` · `3,966 ms`** | 0 calls | `active` |
| `openrouter-hermes` | `free` / `free` | **FAIL `429` · `1,624 ms`** | 0/2 ok (429) | `active` |
| `nvidia-nim-free` | `free` / `free` | **FAIL timeout `>15s`** | 1/2 ok (35s timeout) | `active` |
| `oracle-ollama-arm-01` | `always_free` / `payg_always_free` | **FAIL timeout `>25s`** | 0/1 ok (90s timeout) | `active` |
| `ollama-local-qwen3` | `local_owned` / `local_owned` | **FAIL timeout `>25s`** | 0/1 ok (90s timeout) | `active` |
| `sambanova-free` | `free` / `free` | **FAIL `402` · `763 ms`** | 0/4 ok (402) | **`paused`** |
| `axforge-free` | `free` / `free` | **FAIL `402` · `1,310 ms`** | 1/3 ok (2 timeouts) | **`paused`** |

*(Three additional free LLM entries are `staged` without keys/tokens: Cloudflare Workers AI, Z.AI, Nous.)*

### 1.2 Actual Utilization (`workbench/active/dispatch/routing_telemetry.jsonl`)
- **20 total events** between `2026-12-26T06:11:20Z` and `2026-12-29T12:13:47Z`.
- **Only 1 call in the last 3 days** (`groq-free`, `triage`, `S-132`, `1,876 ms`).
- Worst observed failover chain (`del_b02220a5`, `deep_reasoning`): `sambanova-free` (402) → `nvidia-nim-free` (35s timeout) → `oracle-ollama-arm-01` (90s timeout) → `ollama-local-qwen3` (90s timeout) → `axforge-free` (21s) = **~236 seconds (~4 minutes)** for one answer.

### 1.3 Live Code Audit (`C:\src\mcp-delegation-router\router_core.py`)
1. **No `HTTP 402` / hard-quota state (`lines 612–619`):** Only `status_code == 429` updates `quota_ledger.json`. Any `402 Payment Required` only increments `fail` in `model_stats.json` and keeps retrying forever.
2. **No global timeout budget (`lines 58–59, 576`):** `DEFAULT_CLOUD_TIMEOUT = 35s` and `DEFAULT_TIMEOUT = 90s` (`ollama_chat`) apply *per attempt*. A 5-provider chain can block synchronously for **285 seconds** inside a single MCP tool call.
3. **Flawed `429` exhaustion logic (`lines 61, 581–598`):** 5 `HTTP 429` responses in one UTC day set `exhausted: true` for the *entire day*, conflating short-term RPM/TPM bursts with exhausted daily quota.
4. **Zero tokenomics fields in telemetry (`lines 605, 616, 634`):** Logs only `id, ts, scope, privacy_tier, resource_id, ms, valid, error`. No `tokens_in`, `tokens_out`, `model`, `estimated_cost_usd`, or `saved_tokens_vs_inline`.
5. **No cold-start vs. dead distinction for `local_owned` / `oracle`:** `ollama-local-qwen3` and `oracle-ollama-arm-01` both timed out at `25s` on `spike-test` and `90s` on `deep_reasoning` because cold-loading a 14B–30B model exceeds the synchronous tool budget.
6. **Lazy-load friction in Antigravity MCP:** `mcp-delegation-router:delegate_task` is lazy-loaded (not in the eager tool list). Every invocation requires reading its JSON schema file + calling `call_mcp_tool` (~1 extra round-trip).
7. **Tool-loop mismatch:** `delegate_task` is single-shot (`prompt: string`). It cannot run tools or read files directly, so agentic turns default to inline (`cost_justification: needs_tool_loop`).

---

## 2. External Practice Comparison (`GALILEO return_report`)

### 2.1 Lazy vs. Eager MCP Tool Loading ("MCP Tax")
- **External findings:** Full MCP tool schemas average ~500–710 tokens per tool; 20–25 multi-server connectors consume 48k–135k tokens upfront before turn 1, inflating every cache-read turn and degrading tool-selection accuracy beyond ~30–50 tools.
- **Best practice:** Keep **large tool suites lazy/deferred** (reducing upfront schema tax by **85–95%**), while **selectively eager-loading** only the 1–2 tiny, high-frequency meta-tools whose discovery round-trip hurts automation or latency.
- **MOVE takeaway:** Do *not* flip all MCP servers to eager. `delegate_task` alone is tiny (~637 bytes / ~160 tokens schema), so making **only `mcp-delegation-router:delegate_task` eager** costs almost zero context while removing the discovery tax on every turn.

### 2.2 Multi-Provider LLM Router Circuit Breakers & Timeout Budgets
- **External findings:** Standard microservice circuit breakers trip on `429` and cause failover cascades. Best-practice LLM routers use **3 orthogonal per-provider states**:
  1. `rate_limit_state` (short TTL from `429` + `Retry-After` header — *never* marks a provider dead for the whole day).
  2. `quota_state` (long-term park until billing/manual reset on `HTTP 402` / quota-exhausted body).
  3. `circuit_state` (`Closed / Open / Half-Open` strictly for infrastructure failures: `5xx`, `529`, timeouts, connection drops).
- **Global Timeout Budget:** Enforce one total deadline per request; skip the next fallback if remaining budget `< min_ttft`.
- **Two-Phase Budget Accounting:** Reserve worst-case cost/tokens upfront and settle against returned `usage` metadata (`prompt_tokens`, `completion_tokens`).

---

## 3. Break-Even Rules: When Inline Beats Delegation (and Vice Versa)

| Task Pattern | Optimal Route | Why |
| :--- | :--- | :--- |
| Short Q&A, single-file edit, tightly coupled tool loop (`<= 2` files) | **Inline (parent)** | Serializing context + round-trip latency exceeds saving. |
| Summarizing/distilling 3+ files, large logs, or raw transcripts (`compression`) | **`groq-free` / `gemini-ai-studio-free` / local `gemma4-compress`** | High input-token ratio, zero tool loop needed, `<1s` cloud response. |
| Batch inbox/error classification (`triage`) | **`groq-free` / `gemini-ai-studio-free`** | Structured output, `<1s`, zero parent tokens burned. |
| Disjoint multi-source synthesis (`bulk_synthesis`) | **`gemini-ai-studio-free` / `aion-labs-free` / `groq-free`** | Parallelizable, keeps parent context clean. |
| Heavy offline / cooldown reasoning (`deep_reasoning`) | **`oracle-ollama-arm-01` / `ollama-local-qwen3` (async only!)** | Too slow for synchronous `25–35s` interactive calls; run via `async_mode: true` or cooldown queue. |
| `tier-1-personal-private` anything | **`local_owned` or ZDR `oracle` only** | Hard privacy rule (`Rule 6`) — never send to non-ZDR free APIs. |

---

## 4. Phased Remediation Roadmap (for Principal Decision)

- **Phase A — Router Engine Hardening (`C:\src\mcp-delegation-router\router_core.py`):**
  1. Add 3-state FSM (`rate_limit_state` respecting `Retry-After` / short cooldown, `quota_state` parking `HTTP 402` for 24h+ or manual reset, `circuit_state` for `5xx`/timeouts).
  2. Add a **global request timeout budget** (e.g., `15s` fast scopes, `25s` standard interactive, `async_mode` for `deep_reasoning` on local/Oracle).
  3. Capture `tokens_in`, `tokens_out`, `model`, and `cost_tier` in `routing_telemetry.jsonl` whenever the API returns `usage`.
- **Phase B — Harness Wiring & Pool Hygiene:**
  1. Selectively **eager-load only `delegate_task`** (~160 tokens) in Antigravity MCP config — keep heavy MCP servers lazy.
  2. Separate interactive fast-pool (`groq-free`, `gemini-ai-studio-free`, `aion-labs-free`) from slow/async `deep` pool (`oracle-ollama-arm-01`, `ollama-local-qwen3`).
  3. Schedule `routing_maintenance.py spike-test` weekly/on-alert to catch silent `402` / `429` drift before sessions stall.
- **Phase C — Observability & Governance:**
  1. Add a weekly `tokenomics` digest (inline vs. delegated calls, ok rate, p95 latency, actual tokens offloaded).
  2. Pair with **Fork B** (deterministic high-blast-radius topic/item trigger so small diffs in routing/tokenomics never slip into `Express`).

---

## 5. Sources Checked
- Repo / Local SoT: `C:\src\mcp-delegation-router\router_core.py`, `mcp_router.py`, `scripts/mission_control_router.py`, `scripts/routing_maintenance.py`, `config/delegation-scopes.yaml`, `workbench/active/dispatch/routing_telemetry.jsonl`, `C:\src\users\ivan-bezich\resources.json`.
- Live empirical data: `spike-test` across all 9 active non-paid LLM endpoints (`2026-12-29`).
- Web research (`GALILEO return_report`):
  - MCP deferred vs. eager tool loading benchmarks (statnive.com, sanity.io, sulat.com, scalekit.com, baseten.co, truefoundry.com, arxiv.org).
  - Multi-provider LLM router circuit breakers & timeout budgets (infro.io, nrouter.ai, backendbytes.com, odock.ai, deepinspect.ai).
