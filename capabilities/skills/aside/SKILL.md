---
name: aside
capability_id: cap-aside
description: >-
  Lightweight single-shot side-delegate for read-only side-questions/spot-audits (Mode A) and bounded non-overlapping side-actions/captures (Mode B) without derailing or bloating the main thread.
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
  created_at: "2026-12-26"
  source_agent: antigravity
  source_tool: author-skill
  context: OI-aside-skill
  imported_from: null
compatible_participants: [antigravity, hermes, codex, ivan-bezich]
tags: [aside, side-delegate, context-hygiene, subagent, delegation]
related_skills: [davinci, parallel-teamwork, seed, help-me-understand, galileo, lifecycle-gate-router]
---

# `aside` — Lightweight Single-Shot Side-Delegate (`cap-aside`)

## When to Use

Invoke whenever the user prefixes a side-request with `/aside`, *"on the side"*, or *"by the way"* to resolve a tangential question, spot-audit, or housekeeping capture without derailing or bloating the main thread.

**Boundaries vs. Sibling Skills:**
- Use `aside` for **1-off, single-agent** side-questions or bounded non-overlapping side-actions.
- Use `parallel-teamwork` for **2+ parallel workers**, multi-lens councils, or code builds requiring isolated worktrees.
- Use `help-me-understand` for an **in-thread** plain-English pause on the current task.
- Use `galileo` / `learn` for deep multi-source external research.
- Use `seed` directly when you only need a deterministic CLI capture without subagent reasoning.

## Inputs

- `mode`: `read_only` (Mode A) | `bounded_write` (Mode B)
- `objective`: Exact side-question, audit target, or capture instruction
- `target_pointers`: Specific file paths, rules, or CLI targets to inspect/write
- `forbidden_paths`: All files currently active or modified in the main thread
- `privacy_tier`: Active workspace privacy tier (`tier-0-public`, `tier-1-*`, etc.)
- `output_format`: `concise_report` (Mode A) | `one_line_receipt` (Mode B)

## Execution Steps

1. **Classify Mode & Enforce Gates:**
   - **Mode A (`read_only`):** Side-questions, governance spot-audits, or quick file checks. Strictly zero writes.
   - **Mode B (`bounded_write`):** Non-overlapping housekeeping (e.g., logging to `workbench/inbox/` or `seed.py new`). Enforce the 5 Red Lines (no `profile/` writes, no Tier-2 secrets, no remote push, no external spend, no destructive ops).
   - **Privacy Gate:** If `privacy_tier` is `tier-1-*`, restrict dispatch to local, private-tunneled, or approved ZDR endpoints — never external free/logging APIs.

2. **Build Minimal Side-Contract (`<=500` tokens):**
   - Assemble a compact capsule containing only `mode`, `objective`, `target_pointers`, `forbidden_paths`, `privacy_tier`, and `output_format`.
   - **Never** forward the full parent chat transcript.

3. **Dispatch Atomic Depth-2 Side-Worker (Harness-Owned Model Routing-Compliant):**
   - Let the active harness map the side-task to an abstract delegation scope (`triage`, `bulk_synthesis`, or `drafting` in `config/delegation-scopes.yaml`).
   - **Mode A:** Dispatch an isolated read-only subagent to inspect `target_pointers` and return a concise, source-grounded report.
   - **Mode B:** Dispatch a bounded side-worker (or deterministic deterministic script CLI) enforcing the **Disjoint-File Collision Guard**:
     - Verify zero overlap with `forbidden_paths` (never edit files in-flight in the main thread).
     - Never run state-resetting Git commands (`git checkout`, `git reset`, `git stash`, `git clean`).
     - Return a 1-line verified receipt naming the exact file or item created.

4. **Resume Main Thread Cleanly:**
   - Surface the concise report (Mode A) or 1-line receipt (Mode B) **with a compact visibility stamp** (`Who/What · Model & Cost Tier · Scope & Mode · Target & Status`) to the user and continue the primary task without importing tangential context.

## Outputs

- **Mode A:** Concise, evidence-grounded report or answer (no workspace mutations).
- **Mode B:** 1-line verified receipt with the created artifact path or ID.

## Guardrails

- **Max Fractal Depth = 2 (Atomic):** Side-workers never spawn child subagents or nested C.O.R.E. cycles.
- **Disjoint-File Collision Guard:** Mode B never touches `forbidden_paths` or in-flight main-thread files.
- **Zero Destructive Git Ops:** Side-workers never run `git checkout`, `git reset`, `git stash`, or `git push`.
- **Harness-Owned Routing:** Zero hardcoded model or provider names.
- **No `./.tmp/` Scratch Files:** Write transient artifacts only to `<active_workspace>/workbench/{inbox,active,outputs}/`.
