# GALILEO Research Brief — How AI OSes Manage Model Orchestration & Tokenomics

**Capability:** `cap-galileo` (`return_report`) · **Session:** `S-143` · **Date:** 2026-12-29 · **Privacy Tier:** `tier-0-public`  
**Objective:** Understand how modern AI OSes / multi-agent runtimes orchestrate models and optimize tokenomics *before* modifying MOVE's routing, delegation, or Blueprint.

> [!IMPORTANT]
> **Biggest Counter-Intuitive Finding:** Raw token reduction ≠ lower cost. Under modern prompt caching, aggressive observation masking or context compaction can **increase total cost per solved task by 38%–116%** because context-starved agents take more turns, re-read files, and generate more un-discounted output tokens. AI OSes optimize **Cost-Per-Solved-Task**, not tokens-per-call.

---

## 1. The 5 Core Pillars of Modern AI OS Model Orchestration & Tokenomics

### Pillar 1 — Unified Routing + Cascading (Not Static Tiers Alone)
- **Pre-generation routing (RouteLLM-style):** A fast, cheap classifier (or deterministic rules + small 1B–3B model) picks the starting tier before calling any LLM.
- **Post-generation cascading (FrugalGPT-style):** Run a cheap/local SLM first, verify deterministically (JSON schema, regex, unit test, compiler, exit code — **zero LLM cost**), and escalate to a stronger model *only* on verification failure or high uncertainty.
- **Unified Cascade Routing:** Combines both — routes to the cheapest tier likely to pass, then cascades upward only on verified failure. Reported savings reach up to **50–70%** of routine agent steps shifted off frontier cloud APIs (up to 98% on idealized classification/QA benchmarks).
- **Role-based step decomposition:** Instead of one model per session, assign tiers per *step*:
  - *Deterministic / R0:* regex, SQL, AST, JSON schema validation, script checks (0 tokens).
  - *Router / Classifier / Slot-filling:* sub-10B SLM or ultra-fast free cloud tier (`<1s`).
  - *Synthesis / Drafting / Extraction:* standard/fast tier.
  - *Novel Planning / Hard Code / Multi-hop Reasoning:* frontier model with strict hop caps.

### Pillar 2 — Prefix Stability & Prompt Caching Economics
- KV prefix caching requires a **bit-identical prefix from token 0**. Any dynamic timestamp, session ID, or changing state near the top of the system prompt destroys the cache for the entire turn.
- **Best practice:** Lock static governance rules, core instructions, and tool definitions at the front; push all dynamic runtime state (`S-XXX`, dirty counts, timestamps, user message) strictly to the **suffix**.
- **MOVE check (contradiction surfaced):** Antigravity/MOVE session boot context mixes static rules with dynamic metadata — checking prefix stability across `AGENTS.md`, skills, and MCP tool definitions can save far more money per session than squeezing a 500-token `delegate_task` call.

### Pillar 3 — The Cost-Per-Solved-Task Paradox (Compaction & Masking)
- Recent empirical analyses across multi-step agent runs (e.g., SWE-bench, Loc-Bench) show:
  - Cached input tokens often cost **≤10%** of uncached input; **output tokens are never discounted**.
  - Naive turn-by-turn observation masking or aggressive context compaction saves input tokens *per call*, but if it strips facts the agent needs, the agent loops, re-reads files, and adds turns — inflating total **cost per solved task by 38%–116%**.
- **Best practice:** Compact **only at explicit phase boundaries** (keeping structured state: goals, locked constraints, verified facts, file pointers) instead of masking every turn.

### Pillar 4 — Multi-Agent State Bloat vs. Owned-Field Handoffs
- Multi-agent workflows multiply token consumption **5x–30x** (and up to **1,000x** in coding loops) primarily because frameworks pass entire 40k-token transcripts from agent to agent (`Planner → Researcher → Critic → Planner`).
- **Best practice:** Pass **flat, typed handoff capsules** (like MOVE's `<=500`-token `S1_FACTS_LOCKED` capsule) + sparse pointers/file IDs rather than full chat history.
- **Semantic Caching (guarded):** Hybrid semantic + KV caching with risk scoring cuts **30%–60%** of redundant calls, *provided* stale tool state is excluded.

### Pillar 5 — Error-Retry Amplification, Hybrid Local-Cloud & Kill-Switches
- **Error-retry amplification:** Feeding malformed JSON or repeated tool tracebacks back into a frontier model multiplies spend rapidly. Intercept syntax/schema failures **programmatically** or with a fast local repair pass first.
- **Strict error-type state machine (3 orthogonal states):**
  - `rate_limit_state` (short TTL from `429` + `Retry-After`)
  - `quota_state` (long-term park on `402` / billing exhaustion)
  - `circuit_state` (`Closed/Open/Half-Open` strictly for `5xx` / timeouts)
- **Two-phase budget accounting & loop kill-switches:** Reserve worst-case spend (input + `max_tokens`) before dispatch, settle against returned `usage` metadata, enforce hard per-task/per-session token caps, and trip a circuit breaker to human review on repeated identical tool failures.

---

## 2. How This Exposes Contradictions in MOVE Today

| Assumption in Current MOVE | What GALILEO Research Reveals | Impact |
| :--- | :--- | :--- |
| "Free-first delegation (`delegate_task`) is our main tokenomics lever." | **Prefix stability + KV cache hit rate + avoiding retry amplification** often dwarf single-shot free-tier offloading in total session savings. | We may be optimizing a 5% lever while ignoring a 50% lever. |
| "`inline_allowed: false` should force delegation for 5 scopes." | Static rules ignore **break-even & verification cost** — if a cheap model fails and retries on the parent, total cost rises. | Need **cascade + deterministic check**, not blind forced offload. |
| "Track `ok/fail` and `ms` in `routing_telemetry.jsonl`." | Without `tokens_in`, `tokens_out`, `cached_tokens`, and `task_resolved`, you **cannot compute Cost-Per-Solved-Task**. | Flying blind on actual ROI. |
| "Use `local_owned`/`oracle` first in `default_cost_order`." | Cold-loading a 14B–30B model synchronously (`25–90s`) kills interactive loops; SLM-first only wins when **warm & fast (`<1–2s`)** or **async/batch**. | Need separate `interactive_fast` vs. `async_batch` cost orders. |
| "Eager MCP loading is bad everywhere." | True for 20+ servers (48k–135k tokens), **false** for 1 tiny meta-tool (~160 tokens). | Hybrid: lazy for big servers, eager for tiny core routing tool. |

---

## 3. Additional Questions We Need to Answer Before Designing MOVE's Tokenomics Blueprint

These are the high-leverage questions that weren't on the table yet:

1. **What is MOVE's primary optimization target?**
   - Minimizing **real dollars / paid subscription quota burn**, minimizing **wall-clock latency**, or maximizing **offline/private autonomy**? *(These lead to different default routes.)*
2. **Are we optimizing `Cost-Per-Solved-Task` or `Free-Pool Utilization`?**
   - Would you accept a slightly higher paid-model hit if it completes a task in 1 turn instead of 3 turns of free-model retries?
3. **Where does the actual token burn happen today across your 3 harnesses (Antigravity, Hermes, Codex)?**
   - Is 80% of burn coming from (a) uncached system prompts/skills/MCP schemas, (b) large `read_file` dumps, (c) multi-turn error retries, or (d) missing delegation on `compression`/`triage`/`drafting`?
4. **Should MOVE split routing into two distinct pools (`interactive_fast` vs. `async_batch`)?**
   - Right now `local_owned` (`ollama-local`) and `oracle` (`qwen3:30b-a3b`) sit ahead of `<1s` cloud APIs (`groq-free`, `gemini-ai-studio-free`) even for interactive work, causing 25–90s stalls.
5. **What deterministic verifiers (`R0`) define a "pass" for each delegated scope?**
   - For `FrugalGPT`-style cascading to work without calling a frontier model as judge, each scope (`compression`, `triage`, `drafting`, `bulk_synthesis`) needs a cheap deterministic pass check (JSON schema, required keys, length bounds, citation regex).
6. **How do we handle prefix stability across harnesses?**
   - Are dynamic timestamps, session IDs, or dirty-file counts getting injected into early system prompts/rules before static content (destroying KV prompt caching)?
7. **What are your hard per-task / per-session kill-switch thresholds?**
   - How many consecutive identical tool errors or total tokens/retries should automatically halt a loop and ask you instead of continuing?
8. **Should `resources.json` / `mcp-delegation-router` support `usage` settlement (`tokens_in`, `tokens_out`, `cached_tokens`) AND semantic/exact caching for repeated read-only calls?**

---

## 4. Sources Checked (`GALILEO return_report`)
- **Tiered routing & cascades (FrugalGPT / RouteLLM / Unified Cascade Routing):** `agentfieldbook.org`, `mlr.press`, `vertexcybertech.com`, `branemind.com`, `prompt20.com`, `khimananda.com`, `elsontan.com`, `freecodecamp.org`, `arxiv.org` (GreenServ/online bandits), `nrouter.ai`.
- **Prompt caching, prefix stability, observation masking & Cost-Per-Solved-Task:** `arxiv.org` (empirical SWE-bench/Loc-Bench masking vs. caching cost study), `synthorai.io`, `betterclaw.io`, `digitalapplied.com`, `projectdiscovery.io`, `medium.com`.
- **Semantic caching, speculative decoding, state shape & kill-switches:** `gitconnected.com`, `arxiv.org`, `towardsdatascience.com`, `solo.io`, `mintive.com`, `cockroachlabs.com`, `ssntpl.com`, `sonarsource.com`.
- **SLM vs. frontier LLM economics & retry amplification:** `cloudfirstconsulting.com`, `agihouse.org`, `github.io`, `orkes.io`, `mixroute.ai`, `sim.ai`, `dev.to`.
- **Prior MOVE SoT (from Fork A review):** `C:\src\mcp-delegation-router\router_core.py`, `scripts/mission_control_router.py`, `workbench/active/dispatch/routing_telemetry.jsonl`, `C:\src\users\ivan-bezich\resources.json`.
