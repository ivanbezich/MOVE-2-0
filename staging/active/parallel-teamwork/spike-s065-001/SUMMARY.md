# Parallel Teamwork Live Spike Summary (`spike-s065-001`)

- **Run ID / Trace ID:** `spike-s065-001` / `tr-s065-pt-spike-001`
- **Mode / Privacy Tier:** `council` (read-only) / `tier-0-public`
- **Overall Status:** `completed` (0 paid credits used; 2/3 distinct providers due to live failover collision)

## Execution Telemetry

| Role | Task / Lens | Resource ID | Provider | Model | Latency | Result |
| :--- | :--- | :--- | :--- | :--- | :---: | :---: |
| **Worker 1** | `w1_ops_cost` (Ops / FinOps) | `groq-free` *(failover from `openrouter-hermes` 429)* | `groq` | `openai/gpt-oss-120b` | 877 ms | `completed` |
| **Worker 2** | `w2_security_governance` (Security / Governance) | `groq-free` *(excluded `openrouter-hermes`)* | `groq` | `openai/gpt-oss-120b` | 1,094 ms | `completed` |
| **Critic** | `audit_council.json` (Independent Cross-Family) | `axforge-free` *(excluded `groq-free`; failed over past 5 endpoints)* | `axforge` | `qwen3.8-27b` | 39,120 ms | `completed` (valid JSON) |

## Key Spike Findings (Empirical Evidence)

1. **`cap-parallel-teamwork` Protocol & Cross-Family Critic Verified:**
   - Durable `run_state.json`, isolated task contracts, parallel Workers, and independent cross-family JSON Critic (`axforge/qwen3.8-27b` auditing `groq/openai/gpt-oss-120b`) executed end-to-end with zero paid spend.
   - The Critic genuinely caught missing evidence rather than rubber-stamping (it returned `FAIL` because the spike script omitted the task contracts from the Critic prompt—proving `SKILL.md` Step 4's rule to pass `task_<id>.md` alongside Worker outputs is essential).
2. **`exclude_resource_ids` Works, But Static Exclusion Can Collide on Failover:**
   - `openrouter-hermes` returned `HTTP 429` (786 ms), causing Worker 1 to fail over to `groq-free` — colliding with Worker 2 (which had only excluded `openrouter-hermes`).
   - **Recommendation:** Add an optional in-flight provider lease (or `preferred_resource_id` / disjoint candidate slicing) in `router_core.py` for true zero-collision spreading under failover.
3. **Live Provider Health Gaps Discovered on `deep_reasoning` Failover Chain:**
   - `openrouter-hermes`: `HTTP 429` (marked exhausted for the entire UTC day—even if transient RPM burst).
   - `gemini-ai-studio-free`: `HTTP 404 Not Found` (172 ms) — endpoint URL/model slug needs fixing in `resources.json`.
   - `nvidia-nim-free`: `HTTP 404 Not Found` (199 ms) — model slug `nvidia/nemotron-3-ultra-550b-a55b` needs fixing in `resources.json`.
   - `sambanova-free`, `oracle-ollama-arm-01`, `ollama-local-qwen3`: hit the 90 s read timeout on the Critic prompt (5 m 15 s total wall time before `axforge-free` succeeded in 39 s).
   - **Recommendation:** Lower default cloud API read timeout (e.g., 30–45 s) and distinguish RPM 429 cooldown from full UTC-day exhaustion.

## Artifacts
- `staging/active/parallel-teamwork/spike-s065-001/run_state.json`
- `staging/active/parallel-teamwork/spike-s065-001/task_w1_ops_cost.md`
- `staging/active/parallel-teamwork/spike-s065-001/task_w2_security_governance.md`
- `staging/active/parallel-teamwork/spike-s065-001/result_w1_ops_cost.md`
- `staging/active/parallel-teamwork/spike-s065-001/result_w2_security_governance.md`
- `staging/active/parallel-teamwork/spike-s065-001/audit_council.json`
