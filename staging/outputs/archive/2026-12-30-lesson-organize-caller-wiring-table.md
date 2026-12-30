---
type: lesson_candidate
date: "2026-12-30"
session_id: "S-170"
scope_tags: [core-organize, blueprint, no-shelfware, deployment, davinci, galileo]
privacy_tier: tier-0-public
status: staged
---

# Lesson: Phase 2 (ORGANIZE) Must Specify Caller Wiring, Not Just Design

- **What failed:** In `S-170`, even *with* a written `DEPLOYMENT_PLAN.md`, the worktree build added `galileo_index.py validate --stats`, a 3-mode selector (`quick | deep | systematic`), and a `PRISMA-lite search-log.jsonl` prose spec **without wiring them into live callers** (`davinci/SKILL.md`, `harvest/SKILL.md`, or `SKILL.md` `task_envelope`).
- **Why:** Phase 2 plans described *what to build and in what order* ("P0 → P1 → P2"), trusting the builder to wire entrypoints and callers. Prose rules inside a deep reference doc (`deep-research-fanout.md`) don't fire if nothing dispatches them.
- **Minimal fix (proposed for `execution-blueprint-planner` / `implementation-guard`):** Require a 3-column **Caller Wiring Table** (`New Flag / Doc / Rule | Exact Existing Caller File | Check That Fails If Unwired`) before Phase 3 begins. **Any row without a live caller gets cut before building.**
