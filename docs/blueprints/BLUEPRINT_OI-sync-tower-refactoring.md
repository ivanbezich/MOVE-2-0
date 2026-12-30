---
corestream_state:
  item_id: "OI-sync-tower-refactoring"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "AWAITING_GATE_2"
  privacy_tier: "tier-0-public"
  active_agent: "unassigned"
  research_ref: "staging/active/oi_sync_tower_dual_deck_scope_plan.md"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-sync-tower-refactoring.md"
---

# Gate-2 Execution Blueprint — Sync-Tower Refactoring (`OI-sync-tower-refactoring`)

- **Source:** Parallel read-only audit conducted in `S-079` (`Sync-Tower Backend Auditor`, `Sync-Tower Frontend Auditor`, and local `qwen3:4b` summary of `continuity/items/OI-sync-tower-refactoring.yaml`).
- **Target Repo & Mode:** `C:\src\move` (`public-engine`, scoped strictly to `apps/sync-tower/`).
- **Privacy Tier & Plane:** `tier-0-public` | `engine` (`track: sprint`).
- **Coordinating Leads:** `cap-davinci` + `cap-devops-pod` (`cap-ux-ui-engineer` + `cap-deployment-operations`) + `cap-ai-systems-engineer` (contract-preserving verification only).
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + Independent Implementation Review / `DEC-06`) — abstract scopes from `config/delegation-scopes.yaml` declared per slice below.
- **Fresh Phase-4 Reviewer (`DEC-06`):** Separate fresh reviewer session (`reviewer_session_id != builder_session_id`); never the Phase-3 builder context.
- **MVP Cutline:**
  - **In (6 low-risk, behavior-preserving slices):**
    - **Backend B1:** Deduplicate `WorkspaceService.discover_workspaces()` descriptor scanning and remove the double-scan on `GET /api/workspaces`.
    - **Backend B2:** Extract a unified `_make_session(...)` builder/normalizer in `SessionService` preserving exact merge precedence (`events -> leases -> heartbeats -> conversation_service`).
    - **Backend B3:** Replace the 6-tuple `_services()` factory in `backend/app/main.py` with targeted FastAPI `Depends(...)` providers (zero route or response-schema changes).
    - **Frontend F1:** Extract shared pure domain selectors & canonical lane constants into `frontend/src/domain/workItems.ts` (`isGateAwaitingItem`, `isDec06Ready`, `OPS_LANES`, `COMMAND_LANES`, `CANONICAL_LANES`) and fix the `"runtime"` grouping `<select>` option when `lens === "ops"`.
    - **Frontend F2:** Extract `WorkItemCard.tsx` (and `BoardToolbar.tsx`) out of `ScrumbanBoard.tsx` (`344` → `~150` lines), preserving Dual-Deck styling and `DESIGN.md` parity.
    - **Frontend F3:** Pass `quarantine` from `useSyncTowerData` into `DraftReviewPanel.tsx` (removing the redundant `/api/quarantine` fetch and stale-badge drift) and extract `QuarantineSealsView.tsx` (`326` → `~160 + ~120` lines).
    - **Naming Manifest:** Register any new `panel` components in `apps/sync-tower/application-naming.yaml` (`sources:`).
  - **Out (Explicitly Deferred):**
    - Any backend API route path, query parameter, HTTP status code, or response schema changes.
    - Scripts outside `apps/sync-tower/` (`scripts/session_banner.py`, `scripts/mc_move.py`, `scripts/mission_control_ranker.py`).
    - New features, visual redesigns, or shared `SlideOverDrawer` / `App.tsx` header extraction (can follow in a later pass if desired).
- **Live Callers / Operationalization (No Shelfware):**
  - **Build & Serve:** `apps/sync-tower/frontend` compiles to `frontend/dist` served live by `apps/sync-tower/backend` at `http://127.0.0.1:8787`.
  - **Deployment Operations Handoff (`cap-deployment-operations`):** After Phase 3 edits, rebuild `frontend/dist`, verify/restart Sync-Tower via `py -3 -B scripts/sync_tower.py ensure` (or restart only if backend changed), and probe both `GET http://127.0.0.1:8787/` and `GET http://127.0.0.1:8787/api/health` (`HTTP 200`, matching `anchored_sha`).
  - **UX/UI QA Handoff (`cap-ux-ui-engineer`):** Confirm both Command Center (`ops`) and Mission Control (`command`) decks render identically with zero console errors and `"runtime"` grouping hidden in `ops` mode.

## Exact File Touchlist

### Backend Stream (Disjoint from Frontend)
- `[EDIT]` `apps/sync-tower/backend/app/services/workspace_service.py` — Extract `_register_descriptors(...)` helper; allow `active_workspace_id(workspaces=None)` to avoid double scanning.
- `[EDIT]` `apps/sync-tower/backend/app/services/session_service.py` — Extract `_make_session(...)` helper unifying status clamping, `is_subagent`, `lease_expires_at` carry-over, and UTC formatting.
- `[EDIT]` `apps/sync-tower/backend/app/main.py` — Replace `_services()` 6-tuple factory with targeted `Depends(...)` providers; pass pre-discovered workspaces in `GET /api/workspaces`.

### Frontend Stream (Disjoint from Backend)
- `[CREATE]` `apps/sync-tower/frontend/src/domain/workItems.ts` — Pure selectors (`isGateAwaitingItem`, `isDec06Ready`) and single canonical lane config source (`OPS_LANES`, `COMMAND_LANES`, `CANONICAL_LANES`).
- `[CREATE]` `apps/sync-tower/frontend/src/components/WorkItemCard.tsx` — Extracted work-item card preserving Dual-Deck `ops` vs `command` metadata parity.
- `[CREATE]` `apps/sync-tower/frontend/src/components/BoardToolbar.tsx` — Extracted toolbar hiding `"runtime"` grouping option when `lens === "ops"`.
- `[CREATE]` `apps/sync-tower/frontend/src/components/QuarantineSealsView.tsx` — Extracted Stage 3.5 Quarantine seals inspector panel.
- `[EDIT]` `apps/sync-tower/frontend/src/components/ScrumbanBoard.tsx` — Consume `workItems.ts`, `WorkItemCard`, and `BoardToolbar`.
- `[EDIT]` `apps/sync-tower/frontend/src/components/GatesPanel.tsx` — Consume `isGateAwaitingItem` and `isDec06Ready` from `workItems.ts`.
- `[EDIT]` `apps/sync-tower/frontend/src/components/TransitionModal.tsx` — Consume `CANONICAL_LANES` from `workItems.ts`.
- `[EDIT]` `apps/sync-tower/frontend/src/components/DraftReviewPanel.tsx` — Accept `quarantine` prop from `App.tsx`, remove redundant fetch effect, render `QuarantineSealsView`.
- `[EDIT]` `apps/sync-tower/frontend/src/App.tsx` — Consume `isGateAwaitingItem` and pass `quarantine` prop down to `DraftReviewPanel`.

### Shared Metadata (Lead-Only Serialized Update)
- `[EDIT]` `apps/sync-tower/application-naming.yaml` — Declare new `panel` components in `sources:` and validate with `check_application_naming.py`.

## Per-Slice Delegation Scopes (`config/delegation-scopes.yaml`, `009`-compliant)

| Slice | Target Stream | Abstract Scope | `inline_allowed` | `execution_hints` | Parallelism |
| :--- | :--- | :--- | :--- | :--- | :--- |
| B1 — `WorkspaceService` dedup | Backend | `coding` | `true` | `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: draft_patch` | Parallel with F1–F3 |
| B2 — `SessionService` normalizer | Backend | `coding` | `true` | `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: draft_patch` | Parallel with F1–F3 |
| B3 — FastAPI `Depends` providers | Backend | `coding` | `true` | `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: draft_patch` | After B1 in Backend stream |
| F1 — Domain selectors & lanes | Frontend | `coding` | `true` | `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: draft_patch` | Parallel with B1–B3 (blocks F2) |
| F2 — `WorkItemCard` + `BoardToolbar` | Frontend | `coding` | `true` | `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: draft_patch` | After F1 in Frontend stream |
| F3 — `DraftReviewPanel` + `QuarantineSealsView` | Frontend | `coding` | `true` | `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: draft_patch` | Parallel with F2 |
| Naming & Gate-3 Summary | Shared | `drafting` / `compression` | `false` | `strength: light`, `locality: local_only`, `scheduling: interactive`, `autonomy: report_only` | Lead-only serialized post-build |

> Zero concrete model names, provider names, or endpoints are prescribed here; the active harness binds supply at runtime (`local_owned -> always_free -> free -> paid`).

## Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. `py -3 -B -m pytest apps/sync-tower/backend/tests -v`
2. `npm --prefix apps/sync-tower/frontend run build`
3. `py -3 -B scripts/check_application_naming.py --root . --common --app apps/sync-tower/application-naming.yaml`
4. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`
5. Live probe: `py -3 -B scripts/sync_tower.py status` and HTTP 200 checks on `http://127.0.0.1:8787/` and `http://127.0.0.1:8787/api/health`.

## Station 4 QA Checklist (`VALIDATE`)

- [x] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) at `docs/blueprints/BLUEPRINT_OI-sync-tower-refactoring.md`.
- [x] **Fresh-Context Isolation (`DEC-06`):** Separate Builder and Fresh Phase-4 Reviewer explicitly assigned.
- [x] **Zero Scope Creep:** Strictly `apps/sync-tower/` with zero backend API surface changes; scripts outside `apps/sync-tower/` excluded.
- [x] **Anti-Recursion & Depth-2 Cap:** Disjoint Backend and Frontend streams eligible for `cap-parallel-teamwork` (`mode: build`); no extra abstraction layer.
- [x] **Privacy & Secret Safe:** `tier-0-public`; zero secrets; zero `seed-vault` content.
- [x] **Blind-Execution Ready:** Exact touchlist, slice responsibilities, naming manifest update, and `R0` verification commands locked.
- [x] **Delegation Pre-Flight (`config/delegation-scopes.yaml`):** Every slice tagged with abstract scope and zero hardcoded model/provider names.
- [x] **Operationalization & Deployment Wiring (No Shelfware):** Includes `frontend/dist` rebuild, `cap-deployment-operations` live health probe on `127.0.0.1:8787`, and `cap-ux-ui-engineer` Dual-Deck check.
- [x] **Rule 12 Pre-Design Research:** Grounded in `oi_sync_tower_dual_deck_scope_plan.md` plus `S-079` parallel Backend/Frontend audit and local Ollama item summary.
