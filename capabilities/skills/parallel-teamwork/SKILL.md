---
name: parallel-teamwork
capability_id: cap-parallel-teamwork
description: "Multi-agent orchestration for parallel builds, multi-lens councils, red-team challenges, and multi-topic batches across Antigravity, Hermes, and Codex."
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: orchestration
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-12-25"
  source_agent: antigravity
  source_tool: author-skill
  context: move-adapted-parallel-orchestration
  imported_from: null
compatible_participants: [antigravity, hermes, codex, ivan-bezich]
tags: [orchestration, multi-agent, parallel-workers, discovery-council, red-team, independent-critic]
related_skills: [davinci, implementation-guard, completion-verifier, galileo, lifecycle-gate-router]
requires_skills: [git-worktree-isolation]
---

# Parallel Teamwork Orchestration

## When to Use

Use whenever a task splits cleanly into **2+ non-overlapping workstreams** or benefits from **multi-perspective independent critique**—inside C.O.R.E. (`CONCEIVE`, `ORGANIZE`, `RENDER`) or standalone.

**Supported Modes:**
1. **`build` (Parallel Code / Docs / Same-Workspace Multi-Topic Delivery):** Parallel Workers edit strictly disjoint file sets in isolated sibling worktrees (`git-worktree-isolation`), pass deterministic script deterministic checks, and are audited by a fresh read-only Critic. Supports running 2+ pending `OI-*` topics concurrently **only within the same active workspace and privacy tier**.
2. **`council` (Discovery / Design / Review Council):** Read-only parallel Workers evaluate distinct lenses (e.g., architecture, security, ops/cost, UX) with zero worktrees required; external lookups route through `galileo`, and the fresh Critic hunts contradictions, blind spots, and unverified claims.
3. **`red-team` (Competitive Bake-Off):** Two Workers from **different model families** independently solve the same high-stakes design or architecture problem in read-only mode, and a third cross-family Critic scores both against a rubric to synthesize the strongest hybrid.

**Do NOT use** for single-file edits, tightly coupled refactors touching the same files, or cross-workspace / cross-privacy-tier work (run those in separate sessions per Human Gate Approval Authority).

**No tasks given yet? (`"multitask"` trigger):** If the user says `multitask` or invokes `parallel-teamwork` without naming specific tasks, run `cap-project-dashboard` (`compile_mission_control.py --root . --dashboard --top 5`) first, propose 2–3 non-overlapping combos, and run the chosen combo through Pre-Flight (Step 1.2) and execution below.

## Inputs

- Objective, mode (`build`, `council`, or `red-team`), `active_workspace`, and `privacy_tier`.
- Partition list: `2..N` discrete tasks with explicit `target_files` (`build`) or `lens` (`council` / `red-team`) and pass/fail acceptance criteria.
- For `governed` C.O.R.E. builds: Commander-signed Gate-2 Execution Blueprint pointer.

## Execution Steps

### 1. Pre-Flight Gate & Durable Ledger (Lead — Depth 1)
1. **Privacy Gate:** Check `privacy_tier`. If `tier-1-*`, constrain Lead, Workers, and Critic to `local_only`, `remote_private_tunneled`, or approved paid ZDR supply—never external free/logging endpoints.
2. **Delegation-Router Pre-Flight (Always-On):** Before dispatching **any** Worker or Critic, check live supply and route delegatable scopes (`compression`, `triage`, `drafting`, `bulk_synthesis`, `deep_reasoning`, read-only review/audit) via **`mcp-delegation-router:delegate_task`** (`local_owned -> always_free -> free -> payg_always_free -> paid`). *(Note: `delegate_task` is single-shot and has no shell/test loop, so use it for bounded synthesis/drafting/audit rather than forcing multi-turn repo-edit loops through it; if a paid Worker or Critic runs instead, record a 1-line `cost_justification` before dispatch.)*
3. **Disjoint Ownership Check (`build` mode):** Verify zero overlapping `target_files` across parallel Workers. Reserve shared control files (`capabilities/registry.yaml`, `continuity/pickup.yaml`, `continuity/current-state.yaml`, barrel/index files) as **Lead-only serialized updates** after workers finish. If overlap exists, re-partition or run serially.
4. **Workspace Isolation (`build` mode):** Invoke `capabilities/skills/git-worktree-isolation/SKILL.md` (or harness-native branch/worktree isolation) so worktrees live **outside** the repository tree (zero nested `.git` directories).
5. **Initialize Durable Run State:** Create `<active_workspace>/workbench/active/parallel-teamwork/<run_id>/run_state.json` recording `run_id`, `trace_id`, `mode`, `privacy_tier`, and each task's `status` (`pending | running | completed | passed | failed | halted`), `attempt`, `assigned_provider`, `model_family`, and `worktree_path`. On resume after a crash or quota hit, skip `passed` tasks and run only `pending`/`failed` ones.
6. **Write Transport-Neutral Task Contracts:** Write one contract per worker to `<active_workspace>/workbench/active/parallel-teamwork/<run_id>/task_<id>.md` containing:
   - Envelope metadata: `run_id`, `trace_id`, `task_id`, `privacy_tier`, `depth: 2 (atomic)`, `mode`.
   - Least-privilege boundary: read-only (`council` / `red-team` / Critic) or exact `target_files` (`build`), zero secret injection.
   - FinOps bounds: `max_attempts: 2`, `max_tool_turns` ceiling, `allow_paid_escalation: false` (default).
   - Strict context isolation: include *only* task-specific inputs and acceptance criteria—never forward the full parent chat transcript.

### 2. Team Selection, Provider Spreading & Diversity (Harness-Owned Routing — Harness-Owned Model Routing)
Map roles to abstract delegation scopes (`config/delegation-scopes.yaml`); let the active harness or delegation router resolve concrete endpoints without hardcoding models or vendors in MOVE Common:
- **GALILEO Research Gate (Research Authority Boundary — Non-Negotiable):** Any `council` or `build` stream performing research, source comparison, contradiction hunting, or discovery brief synthesis **must** load and run under `cap-galileo` (`capabilities/skills/galileo/SKILL.md`, default permission `return_report`). **Zero ad-hoc non-GALILEO research subagents.**
- **Free-First Net-Cost Rule:** Enforced in Pre-Flight (Step 1.2) — gather bounded source excerpts before delegating single-shot scopes, and log a 1-line `cost_justification` (e.g., `needs_tool_loop`, `delegation_overhead_higher`, `free_supply_offline`) before any `paid` non-coding or Critic pass.
- **Lead (Orchestrator, Depth 1):** `deep_reasoning` — plans partitions, enforces gates, integrates verified outputs.
- **Workers (1..N, Depth 2 Atomic):** `coding` (`build`, tool-verified harness workers only) or `bulk_synthesis` / `triage` (`council` / `red-team`) — execute one bounded contract; **forbidden to spawn subagents or nested C.O.R.E. cycles**.
- **Critic (Independent, Depth 2 Atomic):** `deep_reasoning` (strictly read-only, fresh context) — audits deliverables against `task_<id>.md` without seeing the Worker's reasoning trace.

**Anti-Throttling & Anti-Bias Rules:**
- **Provider Spreading:** Assign **at most 1 parallel Worker per distinct eligible provider/node** to prevent `429` burst throttling and single-concurrency serialization. Bound batch size to `max_workers <= min(3, distinct_eligible_providers)` (e.g., `<= 2` when only two private ZDR nodes are available, or `1` serial when only one node is eligible).
- **Cross-Family Critic (Best-Effort):** Assign the Critic to a **different model family** from the Worker whenever another eligible family exists to mitigate LLM self-preference and shared blind spots. In `council` and `red-team` modes, spread Workers across distinct model families as well.

### 3. Parallel Execution & Completeness Quorum (Workers — Depth 2)
- Dispatch Workers using the active harness's native primitive, MCP delegation router, or verified inter-agent transport (see `references/harness-adapters.md`; degrade cleanly to serial execution when parallel spawning is unavailable).
- **Mandatory Visibility Stamp:** On dispatch and completion, report a compact table showing **Who/What** (worker role/capability/tool), **Model & Cost Tier** (exact model or `inherited: <model>` + `local_owned | always_free | free | paid`), **Scope & Mode** (`delegation-scopes.yaml` scope + `parallel | sequential | read_only | bounded_write`), and **Target & Status** (disjoint path/slice + `queued | running | done | failed`).
- Each Worker writes only to its assigned paths (`build`) or findings artifact (`council` / `red-team`) and emits `<active_workspace>/workbench/active/parallel-teamwork/<run_id>/result_<id>.md` with `status`, `assigned_provider`, `model_family`, changed files, and summary.
- **Completeness Quorum:** Lead verifies every `task_<id>.md` has a matching `result_<id>.md` with `status: completed` before advancing. If a Worker fails or hits a rate limit, fail over to a *different* eligible provider—never silently drop a task or hallucinate missing results.

### 4. Deterministic deterministic script Gate Before Independent Critic
- **`build` mode (Mandatory):** Run deterministic deterministic script verification (unit tests, linters, schema validators, `verify_move_contracts.py --strict`) on each Worker's diff **before** invoking the LLM Critic. Failing deterministic script checks short-circuit directly to the Fixer loop without wasting Critic tokens.
- **Fresh Read-Only Critic:** Provide *only* `task_<id>.md`, deterministic script command output, and the Worker's diff/result. Critic writes `<active_workspace>/workbench/active/parallel-teamwork/<run_id>/audit_<id>.json` with `{"trace_id": "...", "status": "PASS" | "FAIL", "defects": [...]}`.
- In `council` / `red-team` mode, Critic also emits a contradiction, blind-spot, and rubric synthesis across all Worker outputs.

### 5. Bounded Fix Loop, Integration & HITL Gate (Lead)
- **If `FAIL` and `attempt < 2`:** Increment `attempt` in `run_state.json`, spawn one targeted Fixer Worker with the defect list, re-run deterministic script, and re-run the fresh Critic.
- **If `FAIL` at `attempt == 2`:** Mark `halted` in `run_state.json` and escalate to Human-in-the-Loop (HITL) with the defect report—never thrash.
- **If `PASS` (`build`):** Integrate verified worker diffs into the working/feature branch, apply Lead-only serialized updates to any shared control files, clean up temporary worktrees, and run full deterministic script verification.
- **Mandatory Gates:** Intra-milestone Critic `PASS` does **not** replace formal Independent Implementation Review Independent Implementation Review (distinct reviewer session ID) for `governed` work. Present `<run_id>/SUMMARY.md` for explicit HITL sign-off before merging to `main`, mutating `profile/`, or pushing to any remote.

## Outputs

- Durable workbench run folder: `<active_workspace>/workbench/active/parallel-teamwork/<run_id>/` containing `run_state.json`, `task_<id>.md`, `result_<id>.md`, `audit_<id>.json`, and `SUMMARY.md`.
- Verified branch/worktree diffs (`build`) or synthesized decision brief (`council` / `red-team`).

## Guardrails

- **Zero Shared Writes:** Two parallel Workers never edit the same file in the same batch.
- **Max Fractal Depth = 2:** Workers and Critics are strictly atomic and never invoke `parallel-teamwork` or spawn child agents.
- **No Self-Grading:** A Worker never audits its own output; always run deterministic script gates before the cross-family Critic.
- **Least Privilege & No Secret Leakage:** `council` and Critic agents stay read-only; never inject Tier-2 secrets into task contracts or untrusted worker contexts.
- **No `./.tmp/` or Nested `.git`:** All artifacts live in `<active_workspace>/workbench/active/`; all worktrees follow `git-worktree-isolation`.
- **No Silent `profile/` Writes or Remote Pushes:** Human approval required for all 5 Red Lines.
