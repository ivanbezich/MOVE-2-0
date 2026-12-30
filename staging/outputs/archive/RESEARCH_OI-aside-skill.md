# Rule 12 External Due Diligence — `OI-aside-skill` (`cap-aside`)

- **Date:** 2026-12-26
- **Lead:** `cap-ai-systems-engineer` (under `cap-davinci`)
- **Sources:** Web due diligence on Claude Code `/btw` (v2.1.72) and 2026 AI coding agent background subagent delegation patterns.

## 1. Context & Gap in MOVE 2.1

- **External Benchmark (`/btw`):** Claude Code introduced `/btw` as a non-blocking, zero-tool overlay that inherits the parent conversation's full context and leaves zero trace in main session history — ideal for quick recall, but **unable to read files, run deterministic checks, or log backlog items**.
- **MOVE Gap:** MOVE already has `seed` (long-term idea capture), `help-me-understand` (in-thread orientation pause), `learn`/`galileo` (external/codebase research), and `parallel-teamwork` (heavy 2+ worker orchestration with worktrees and critics). It lacks a **lightweight, single-shot side-delegate** (`aside`) for:
  1. **Mode A (Read-Only Side-Question / Spot-Audit):** e.g., *"/aside why didn't you run the evaluation according to governance?"*
  2. **Mode B (Bounded Write Side-Action / Capture):** e.g., *"/aside add this to backlog"*

## 2. 2026 Industry Gotchas & Mitigations

| Industry Gotcha (2026) | Mitigation Baked Into `aside` |
| :--- | :--- |
| **Stale Read / Overwrite Cycles** (parent and side-worker editing the same file) | Mode A is strictly read-only; Mode B enforces a **Disjoint-File Collision Guard** (never touches files active/modified in the main thread). |
| **Git Workspace Contamination** (`git checkout`/`reset`/`stash` wiping in-flight edits) | Mode B is strictly barred from destructive or state-resetting Git commands. |
| **Semantic Conflicts** | Mode B is scoped to non-overlapping housekeeping (e.g., S.E.E.D. capture, `staging/inbox/` notes) rather than concurrent code refactors. |
| **Context Bloat & Telemetry Blind Spots** | Dispatch uses a `<=500`-token minimal handoff capsule (no full-transcript dump) and returns a concise report or 1-line receipt. |

## 3. 12-Month Trajectory

Industry practice is converging on standardized, least-privilege subagent/A2A task envelopes with explicit read-only vs. disjoint-write boundaries, abstract capability/scope routing (`009`-compliant), and deterministic verification before accepting side-outputs.
