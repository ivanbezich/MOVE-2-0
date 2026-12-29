---
item_id: OI-tracker-entry-routing-and-continuation-gate
related_items:
  - OI-operations-glidepaths
gate_status: CLOSED
builder_session_id: S-138
reviewer_session_id: 589d3f55-e58a-46b1-9185-773dd971b900
research_ref: "Rule-12 web search (2026-12-29): 5-part handoff packets, git-state drift checks, single-purpose ticket control planes"
created_at: 2026-12-29
privacy_tier: tier-0-public
---

# Blueprint — Unified Tracker Entry Routing, Item Continuation Booter & Operations Glidepaths (Layer A)

## 1. Objective & Scope

Deploy the official MOVE 2.1 Backlog, Roadmap, Operations Glidepaths (Layer A), S.E.E.D., and Item-Attached Continuation Booter system across `C:\src\move`, `C:\src\seed-pipeline`, and `C:\src\seed-vault` (local-only, zero remote push):

1. **Slice 1 (`OI-tracker-entry-routing-and-continuation-gate`):**
   - **2-Stage Intake Gate:** Stage 1 (Pre-Workbench Incubation in `S.E.E.D.` vs. Committed Active Tracker work) and Stage 2 (Mission Control Scrumban `track: sprint | runtime` vs. Operations Kanban `track: ops`).
   - **Schema & Verifier Enforcement (`R0`):** Require `track`, `summary`, and `next_action` on all active (`lane != "done"`) work items in `scripts/verify_move_contracts.py --strict`, and reject `track: ops` items carrying `sprint_id` or `milestone_id`.
   - **Deterministic Intake CLI (`scripts/mc_intake.py`):** Enforce Stage 1 (`--pre-workbench` refusal directing to `seed.py new`) and Stage 2 (`sprint|runtime|ops`, rejecting `ops` + `milestone_id`), validate continuation fields (`summary`, `next_action`), write schema-valid YAML, append `create` event, and recompile snapshot.
   - **Deterministic Item Booter (`scripts/mc_boot.py`) & Handoff Auto-Attachment (`scripts/mission_control_handoff.py --item`):** Store structured continuation state (`summary`, `next_action`, `settled_framing`, `open_questions`, `last_session_id`, `anchored_sha`, `handoff_ref`) directly on `continuity/items/OI-*.yaml`, auto-updated on session closeout, and dynamically compile a zero-drift primer with live Traffic Control checks (git SHA drift, parallel active sessions, unfinished dependencies, holds).
   - **S.E.E.D. Engine & Vault Hardening (`seed-pipeline` / `seed-vault`):** Add optional `summary` frontmatter key, reject empty/placeholder `--note` on `seed.py new`, warn on missing `summary` / `## Spark` in `seed.py lint`, backfill active `SEED-018..021` summaries, and promote `SEED-019` to `move:OI-operations-glidepaths`.
   - **Active Backlog Audit & Re-Tag:** Fix `OI-future-repos` (`ops` -> `sprint`), backfill `track`, `summary`, and `next_action` across all active `OI-*.yaml` items.
   - **Sync-Tower UI:** Add `GET /api/items/{item_id}/boot`, `summary` on S.E.E.D. overlay cards, and a 1-click **"Copy Boot Prompt"** + Traffic Control badge inside `ItemDetailDrawer.tsx`.

2. **Slice 2 (`OI-operations-glidepaths` — Layer A):**
   - Compute deterministic `operations_glidepath` flow-health metrics in `scripts/compile_mission_control.py` from `track == "ops"` items (`total_ops`, `active_wip`, `backlog_count`, `blocked_count`, `done_count`, `completion_ratio`, `aging_over_14d`, `health_status`).
   - Surface a compact collapsible **Operations Glidepath (Layer A)** strip in `OperationsBoardPanel.tsx`.
   - Defer Layer B (`continuity/glidepaths/*.yaml` target-slope schema) until a real business/org Operations holon runs as a Rule-11 SPIKE.

## 2. Rule-12 External Practice Check

Current multi-session agentic coding practice (2025–2026) converges on three invariants verified via web search:
- **Structured 5-part continuation packets** (objective, current state/evidence, decisions/guardrails, roadblocks, immediate next action) prevent context decay across fresh sessions.
- **Live Git state verification** at session entry prevents stale-handoff collisions when parallel sessions advance `HEAD` underneath a parked item.
- **Single-purpose ticket control planes** treat the tracker item as the durable source of truth rather than free-form chat history.

## 3. Verification Criteria

- `py -3 -B -m unittest discover -s C:\src\seed-pipeline\tests` passes.
- `py -3 -B C:\src\seed-pipeline\scripts\seed.py --vault C:\src\seed-vault lint` passes with 0 errors, 0 warnings.
- `py -3 -B -m unittest scripts/test_mc_intake.py scripts/test_mc_boot.py scripts/test_mission_control.py scripts/test_mission_control_handoff.py` passes.
- `py -3 -B -m pytest apps/sync-tower-mvp/backend/tests` passes.
- `npm run build` in `apps/sync-tower-mvp/frontend` succeeds.
- `py -3 -B scripts/compile_mission_control.py --root . --format all --verify` and `py -3 -B scripts/verify_move_contracts.py --root . --strict` pass.
- Live Sync-Tower `/api/health` and `/api/items/OI-tracker-entry-routing-and-continuation-gate/boot` return HTTP 200.
