---
receipt_id: "GALILEO-2026-12-25-mcp-router-resource-hub"
task_id: "OI-mcp-router-model-rules-vetting"
capability_id: "cap-galileo"
permission_executed: "return_report"
active_workspace: "move-common"
harness: "antigravity"
builder_session_id: "antigravity-S-057"
reviewer_session_id: null
status: "completed"
privacy_tier: "tier-0-public"
sources_checked:
  - "Anthropic — Building Effective Agents / Orchestrator-Workers & heterogeneous model selection"
  - "LMSYS RouteLLM & FrugalGPT cost-cascade patterns; LiteLLM gateway architecture"
  - "Agent2Agent (A2A) Protocol v1.0 Specification — Agent Card & Agent Registry (a2a-protocol.org / github.com/a2aproject/A2A)"
  - "Agent Client Protocol (ACP, Zed & JetBrains) vs. Agent Communication Protocol (merged into A2A)"
  - "Model Context Protocol (MCP) Tasks Extension (io.modelcontextprotocol/tasks, 2025-2026 spec)"
  - "C:/src/move/staging/inbox/mcp-router-model-rules-v0.2.md (untrusted external proposal)"
  - "C:/src/move/scripts/mission_control_router.py & mission_control_dispatch.py (MOVE 2.1 baseline)"
---

# GALILEO Return Report: Authoritative Industry Patterns for Multi-Tier Delegation & Resource Hubs

> **Permission Boundary (`006`):** `return_report` only — non-authoritative findings staged in `staging/active/`. Zero mutations to `continuity/`, `governance/`, or `profile/`.

## 1. Findings Across the 3 Pillars

### Pillar 1 — Cost-Cascade Routing & Stopping "Delegation Laziness"
- **Separation of Gateway vs. Router (LiteLLM vs. RouteLLM / FrugalGPT):**
  - Industry teams separate **provider plumbing** (unified OpenAI-compatible proxy, API keys, rate limits, daily budgets, fallbacks — e.g., **LiteLLM**) from **task-to-tier routing** (deterministic rules for compliance/privacy + cost cascades that start on cheap/local models, run a programmatic verifier, and escalate only on failure).
- **Heterogeneous Orchestrator-Workers (Anthropic):**
  - Anthropic's *Building Effective Agents* recommends pairing a **frontier orchestrator** with **cheaper/faster workers in isolated context windows** — delegating at **clean subtask boundaries** (not mid-turn, because mid-stream model switching breaks prompt caching).
- **Anti-laziness takeaway:** Prompt-only instructions ("please use cheap models") fail because parent harnesses default to their own model. Deterministic routing at the tool/gateway boundary (0 LLM tokens) + structural verification before accepting outputs is the proven fix.

### Pillar 2 — Resource Hub & Harness-as-a-Resource (A2A + ACP)
- **A2A (Agent2Agent v1.0, Google / Linux Foundation):**
  - Standardizes peer-agent discovery via **Agent Cards** (`/.well-known/agent-card.json` or a centralized **Agent Registry**) declaring `skills[]`, `supportedInterfaces`, `capabilities`, and `auth`.
  - IBM's *Agent Communication Protocol* formally merged into **A2A**, unifying peer-to-peer delegation.
- **ACP (Agent Client Protocol, Zed + JetBrains):**
  - Acts like LSP over JSON-RPC 2.0 (`stdio`/WebSocket) specifically for connecting editors/clients to coding harnesses (Claude Code, Codex CLI, custom agents).
- **Direct fit for MOVE's paradox ("harness-agnostic" vs. "harness is a resource"):**
  - Leaders treat **harnesses as registered capability providers** inside a live **Registry / Resource Hub**, while keeping workflow/scope policies abstract and portable.

### Pillar 3 — MCP Async Tasks & Cross-Harness Portability
- **MCP Tasks Extension (`io.modelcontextprotocol/tasks`, mid-2026 spec):**
  - Replaces ad-hoc `start_job`/`poll_status` prompt hacks with a standard state machine (`working`, `input_required`, `completed`, `failed`, `cancelled`), `tasks/update`, and per-tool `execution.taskSupport` (`required | optional | forbidden`).
- **True-Seeker Contradiction Flag (vs. v0.2 Proposal):**
  - The v0.2 proposal claims MCP 2026-07-28 *deprecated* server-initiated sampling. **Contradicted:** the MCP Tasks spec explicitly integrates *task-augmented sampling* (`tasks.requests.sampling.createMessage`). Direct HTTP calls from a local router remain pragmatic when a harness lacks sampling support, but the deprecation claim in v0.2 is inaccurate.

## 2. How This Maps Cleanly to MOVE (3-Layer "Multi-Tool Adaptable Hub")

| Layer | Where It Lives | What It Owns | Rule 5 (`009`) / `LAW-06` Status |
| :--- | :--- | :--- | :--- |
| **1. Scope Policy & Lifecycle Hooks** | `C:\src\move\` (`tier-0-public`) | Abstract **Scope -> Capability & Cost/Privacy Matrix** (e.g., `coding -> coding_harness (paid_allowed)`, `triage/compression -> worker_model (local_free -> free_api -> paid)`, `tier-1-* -> local_or_zdr_only`) + boot/role/gate hooks + non-delegating tool exemptions. | **100% compliant** — zero concrete model/provider names or personal endpoints in MOVE Common. |
| **2. Live Resource Hub (A2A-aligned)** | `C:\src\users\<user>\resources.json` (`tier-1-*`) | Single maintained registry of what is plugged in *today*: local Ollama, Oracle ARM64, free APIs (Cloudflare/Groq/Nvidia/OpenRouter), AND coding harnesses (Agy, Codex, Hermes) with `AgentCard`-style capabilities, ZDR, and daily quotas. | **100% compliant** — extends existing `resource_register.py` + `mission_control_router.py`. |
| **3. Execution Router / Gateway** | Local user/harness MCP sidecar (or LiteLLM + thin MCP/CLI wrapper) outside `C:\src\move\` | Pure-Python 0-token enforcement: reads Layer 1 + Layer 2, enforces privacy/ZDR hard blocks, tracks atomic daily quotas, runs MCP async tasks for slow model calls, and dispatches coding scopes to registered harnesses (via `mission_control_dispatch.py` / ACP / A2A). | **100% compliant** — zero cross-workspace `mklink /J` runtime leaks; pluggable into Agy, Hermes, Codex, Cursor, CLI. |

## 3. Findings vs. Decisions (`006` Boundary)
- **Verified Findings:** Industry leaders converge on (a) gateway/router separation (LiteLLM + deterministic/cascade rules), (b) A2A Agent Cards + Agent Registry for heterogeneous harness discovery, (c) Zed/JetBrains ACP for coding harness wiring, and (d) MCP `io.modelcontextprotocol/tasks` for async delegation.
- **Approved Decisions:** None yet (still in `CONCEIVE`, `gate_status: PENDING`).
- **Open Items:** Decide whether to adopt this 3-layer Hub blueprint (and whether to build Phase 1 on top of **LiteLLM** vs. a lightweight custom Python MCP router, and whether to link `OI-mcp-router-model-rules-vetting` with `OI-a2a-acp-inter-agent-protocol`).
- **Permitted Next:** Principal Gate-1 ruling on the 3-layer architecture before moving to `ORGANIZE` (Gate-2 Blueprint).
