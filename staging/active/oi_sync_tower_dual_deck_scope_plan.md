# Sync Tower Visualizer UI — Dual-Deck Alignment: Scope, Artifact Review & DEC-06 Plan

**Item:** OI-sync-tower-dual-deck-alignment (proposed — continuity/items/OI-sync-tower-dual-deck-alignment.yaml)
**Workspace:** move-common (tier-0-public)
**Head:** C:/src/move main @ 4ff7760 (ahead 1 of origin/main; **git push HELD — not executed**, pending Ivan approval)
**Mode:** governed (`execution_mode: governed`); Five Red Lines apply
**Date:** 2026-12-25

## 1. Status & baseline (verified this session)

- OI-governance-plain-language-naming CLOSED at Gate 4 (DEC-06 ACCEPT, reviewer hermes-S-055 vs builder antigravity-425cd4f9; seal continuity/quarantine/S-055.json; handoff staging/outputs/HANDOFF_S-055_oi_governance_plain_language_naming_dec_06_indep.md). M16 Wave 1 CLOSED locally at 4a9398f.
- Next topic per continuity/pickup.yaml `return_point`: Sync Tower Visualizer UI Dual-Deck alignment for Operations vs Mission Control decks — define scope, review existing apps/sync-tower/ Dual-Lens artifacts, plan DEC-06 review.
- Baseline green: `apps/sync-tower/backend/tests` — 12/12 pytest pass (backend .venv Python); `npm --prefix apps/sync-tower/frontend run build` (`tsc -b && vite build`) — OK.
- apps/sync-tower/frontend untouched since M11; only dist/ build outputs regenerated 2026-12-24.

Holds: no remote git push without Ivan authorization; no unapproved external spend; no profile/ writes; no tier-1 data to free/logging endpoints.

## 2. Scope definition

In scope (this alignment topic):

1. **Deck behavior alignment** — Operations deck (lens `ops`, Command Center: pure Kanban) vs Mission Control deck (lens `command`, Scrumban: sprint/runtime swimlanes, version + gate badges). Confirm lane sets, WIP limits, grouping modes, and per-lens action buttons are intentional, not drift.
2. **Dual-Lens artifact inventory & naming conformance** — every panel/service declared in apps/sync-tower/application-naming.yaml; folder kebab-case, service snake_case, panel PascalCase per Internal Naming Standard 1.0.0.
3. **DEC-06 visibility parity** — fresh-reviewer badge (`builder_session_id` != `reviewer_session_id`) shown on GatesPanel; extend equivalent `dec06_ready` signal to ScrumbanBoard card meta where items carry builder/reviewer sessions.
4. **Launcher defect tracking** — scripts/start_sync_tower.ps1 P1 defect (hardcoded `py -3` missing uvicorn/pytest on Python 3.14; unescaped `$env:MOVE_ROOT`) logged as a known open item, not fixed in this scope (that is M16 Wave 2 runtime hardening).

Out of scope:
- Backend API changes or new endpoints (`apps/sync-tower/backend/app/main.py` surface frozen for this topic)
- Git push to origin/main (held pending Ivan)
- M16 Wave 2 runtime hardening
- profile/ writes, secrets, LAW-05/LAW-06 boundaries, external spend/publish

Success criteria: scope signed off by Ivan; artifact gaps enumerated with owners; DEC-06 reviewer assigned (fresh context, `session_id != builder_session_id`); baseline tests remain green.

## 3. Dual-Lens artifact review

| Artifact | Role | Lens coverage | Status |
|---|---|---|---|
| `apps/sync-tower/backend/app/main.py` | FastAPI BFF (localhost-only): health, workspaces, snapshot, sprints, transitions, outbox, drafts, quarantine, sessions, SSE; serves `frontend/dist` SPA | Both (lens-agnostic) | Reviewed; v0.3.0; no changes planned |
| `backend/app/services/snapshot_service.py` | Compiles `continuity/views/mission-control-snapshot.json` via `compile_mission_control.py`; sprint filtering | Both | Reviewed |
| `frontend/src/App.tsx` | Shell: lens toggle ops/command, board/gates/drafts tabs, M10–M12 milestone progress, workspace switcher, SSE | Both | Reviewed; lens default `ops` |
| `frontend/src/components/ScrumbanBoard.tsx` | Lane grid: OPS_LANES vs COMMAND_LANES; version/sprint badges command-only; flat/runtime/sprint grouping; dispatch on `ready` | Ops + Command differentiated | Reviewed |
| `frontend/src/components/GatesPanel.tsx` | Principal HITL queue; DEC-06 verified badge; 5 Red Lines callout | Both | Reviewed |
| `frontend/src/components/DraftReviewPanel.tsx` | Sandboxed drafts + quarantine seals (read-only review) | Both | Reviewed |
| `frontend/src/components/{LiveSessionsDrawer,OutboxDrawer,TransitionModal}.tsx` | Sessions drawer (incl. subagents-only), outbox dispatch, transition modal | Command-leaning | Reviewed |
| `frontend/src/types/visualizer.ts` | `LensMode "ops"|"command"`; `WorkItem` incl. `builder_session_id`/`reviewer_session_id`/`execution_mode` | Both | Reviewed |
| `frontend/src/api/client.ts` | API bindings incl. SSE event stream | Both | Reviewed |
| `apps/sync-tower/application-naming.yaml` | Declares `snapshot_service.py`, `DraftReviewPanel.tsx`, `GatesPanel.tsx` | Naming registry | **Gap: ScrumbanBoard, LiveSessionsDrawer, OutboxDrawer, TransitionModal not declared** |
| `scripts/start_sync_tower.ps1` | Localhost launcher | Both | **Known P1 defect (see scope item 4)** |

Review finding: the Dual-Lens structure exists and is consistent (ops = Command Center pure kanban; command = Mission Control scrumban). No cross-deck dual-write; all mutations flow through backend endpoints bounded by the 5 Red Lines. Naming coverage in `application-naming.yaml` is incomplete (4 of 8 frontend components undeclared).

## 4. Proposed build-phase alignment items (RENDER step, after this scope is approved)

A. Declare missing panels in `application-naming.yaml`: `ScrumbanBoard.tsx`, `LiveSessionsDrawer.tsx`, `OutboxDrawer.tsx`, `TransitionModal.tsx`.
B. Add `dec06_ready` card badge to `ScrumbanBoard` mirroring `GatesPanel` (`builder_session_id` && `reviewer_session_id` && distinct).
C. Confirm lane/WIP parity: ops `[backlog, ready, in-progress, review, blocked, done]` vs command `[backlog, ready, in-progress, review, blocked, done]` relabeled; no silent lane drops when toggling lens.
D. Log `scripts/start_sync_tower.ps1` P1 defect as a tracked follow-up (owner: ivan-bezich; out of this scope).

## 5. DEC-06 review plan

**Topic:** OI-sync-tower-dual-deck-alignment
**Phase now:** ORGANIZE (scope/blueprint) → `gate_status: PENDING`
**Builder (scoping):** hermes-S-055 (this session)
**Reviewer:** TBD — must be a fresh context, `reviewer_session_id != builder_session_id`, before any Gate-4 acceptance
**Execution mode:** governed — Gate-2 blueprint required before any RENDER build; Gate-4 requires fresh DEC-06 ACCEPT
**Evidence package:** this scope doc + artifact inventory (section 3) + baseline results (12/12 pytest; frontend build OK) + session quarantine seal

Gate criteria:
1. Scope (section 2) and artifact review (section 3) signed off by Ivan
2. DEC-06 reviewer named and confirmed fresh (no prior builder role on this item)
3. All alignment changes stay read-only on Git SoT except `staging/` outputs and `continuity/items/` item YAML
4. Baseline re-verified after any change: backend 12/12 pytest, frontend `tsc -b && vite build`, `compile_mission_control.py --root . --verify`

Blockers: none identified. Push remains held pending Ivan approval — no push will be attempted in this session.

## 6. Next actions

1. Ivan reviews this scope doc: approve / adjust / park.
2. If approved: create `continuity/items/OI-sync-tower-dual-deck-alignment.yaml` (see below), assign a fresh DEC-06 reviewer, proceed to Gate-2 blueprint.

---

## Registered item: continuity/items/OI-sync-tower-dual-deck-alignment.yaml

```yaml
item_id: OI-sync-tower-dual-deck-alignment
layer: layer-1
workspace_id: move-common
plane: engine
privacy_tier: tier-0-public
priority: P2-medium
appetite: m
consequence_of_waiting: low
title: "Sync Tower Visualizer UI Dual-Deck alignment: Operations vs Mission Control decks — scope, artifact review, DEC-06 plan"
lane: backlog
phase: ORGANIZE
gate_status: PENDING
wip_weight: 0
accountable_role: ivan-bezich
needs_ivan: true
execution_mode: governed
builder_session_id: hermes-S-055
reviewer_session_id: null
blueprint_ref: null
receipt_ref: null
depends_on:
  - OI-move-ui-module
settled_framing:
  - "Align Operations deck (Command Center, pure Kanban) and Mission Control deck (Scrumban, sprint/runtime swimlanes) in apps/sync-tower/ without changing the backend API surface."
  - "Governed mode: Five Red Lines apply; no git push without Ivan authorization; Gate-2 blueprint before any build; DEC-06 fresh reviewer required at Gate-4."
  - "Known gap: application-naming.yaml declares only 2 of 8 frontend panels; ScrumbanBoard lacks a DEC-06 dec06_ready card badge."
open_questions:
  - "Does the launcher P1 defect (scripts/start_sync_tower.ps1) belong in this scope or a separate M16 Wave 2 item?"
  - "Which new card-level signals (if any) should differ between ops and command lanes beyond existing version/sprint badges?"
updated_at: "2026-12-25T22:15:00-06:00"
version: 1
```

## 7. Verification performed

- `apps/sync-tower/backend/.venv/Scripts/python -B -m pytest apps/sync-tower/backend/tests -q` → 12 passed
- `npm --prefix apps/sync-tower/frontend run build` → `tsc -b && vite build` OK, built in 11.53s
- `git status` → main @ 4ff7760 ahead 1 of origin/main; 6 modified, 41 untracked; push not attempted