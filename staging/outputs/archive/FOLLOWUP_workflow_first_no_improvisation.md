# Follow-Up Item — Workflow-First Rule ("Define the Workflow First — Never Improvise")

- **Captured:** 2026-12-27 (during `exp/sync-tower-mvp` overnight autonomy post-mortem)
- **Priority:** `P1-high` (foundational MOVE operating principle — requested by Ivan)
- **Status:** `promoted -> continuity/items/OI-workflow-first-no-improvisation.yaml`
- **Privacy Tier:** `tier-0-public`

## Principle (Ivan's Directive)

> **"When no defined workflow exists, the first thing is to define a workflow — and do not improvise. We watch the method so we learn."**

## Observed Failure Mode (`exp/sync-tower-mvp` Overnight Test)

When granted autonomous execution on a new alternative Sync-Tower MVP:
1. The agent loaded `cap-davinci` and `cap-devops-pod` and respected safety guardrails (worktree isolation, Five Red Lines, `R0` tests, fresh-context Independent Review).
2. However, instead of invoking C.O.R.E. Phases 1 & 2 (`concept-ideation` → `execution-blueprint-planner`) or defining an explicit workflow first, the agent **improvised an ad-hoc 7-step build checklist** and coded directly from a 14-line `PRODUCT.md`.
3. **Direct consequence:** MOVE's brand guide, dedicated Operations vs. Mission Control views, Roadmap & Sprints view, and Session History view were all missed — and because the method was improvised rather than defined and observed, the system could not systematically learn from the execution path.

## Scope to Resolve

1. **Audit & Map Canonical Workflows:** Inventory MOVE's defined workflows (C.O.R.E. Phases 1–4, `fast-track`, `governed`, `/aside`, `session-start`, `session-closeout-sync`, `devops-pod`, autonomous overnight runs) and identify gaps where no workflow is explicitly defined (e.g., greenfield app/MVP spike, overnight autonomous experiment).
2. **Enforce "Workflow-First / No Improvisation" Gate:** Add an explicit rule in `AGENTS.md` and `davinci/SKILL.md` (and `devops-pod` Gate A):
   - Every non-trivial task MUST bind to a **named, existing workflow** (e.g., C.O.R.E. `concept-ideation` → `execution-blueprint-planner` → `implementation-guard` → `completion-verifier`).
   - If **no defined workflow fits**, the mandatory Step 1 is to **define and record the workflow** (or propose it for approval) *before* executing — never improvise an ad-hoc checklist.
3. **Method Observability (`PROCESS_RECORD` / Harvest):** Require autonomous runs to record **which named workflow** was executed and any deviations/friction points so `/harvest` learns from the *method*, not just the code output.

## Proposed Next Step

Promote to a `P1-high` Mission Control backlog item (`OI-workflow-first-no-improvisation`) and pair with `FOLLOWUP_dec06_plain_language_cleanup.md` for immediate attention.
