---
corestream_state:
  item_id: "OI-sync-tower-dual-deck-alignment"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "AWAITING_GATE_2"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-sync-tower-dual-deck-alignment.md"
---

# Gate-2 Execution Blueprint — Sync-Tower Dual-Deck Alignment (`OI-sync-tower-dual-deck-alignment`)

- **Source:** `workbench/active/oi_sync_tower_dual_deck_scope_plan.md`, `continuity/items/OI-sync-tower-dual-deck-alignment.yaml`, and `cap-ux-ui-engineer` (`OI-move-ui-module` Gate-4 CLOSED — Proving Ground #1).
- **Target Repo & Mode:** `C:\src\move` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency).
- **Privacy Tier & Plane:** `tier-0-public` | `engine`.
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + `DEC-06`) | `execution_hints` per slice below.
- **Fresh Phase-4 Reviewer (`DEC-06`):** Fresh context (`reviewer_session_id != builder_session_id`).

---

## 1. MVP Cutline

### In Scope
1. **Slice `ST.1` — Layer A UI Memory Baseline (`standard`, `draft_patch`):**
   - Author `apps/sync-tower/PRODUCT.md` (Surface Mode: `Operate`, platform: localhost FastAPI + React/Vite SPA, users: Ivan + MOVE operators, offline/loopback constraints).
   - Author `apps/sync-tower/DESIGN.md` (documents incumbent dark-slate/indigo/emerald/rose visual system, `OPS_LANES` vs. `COMMAND_LANES` dual-deck rules, golden components `ScrumbanBoard` & `GatesPanel`, and offline/local-first typography constraints so refinements preserve incumbent identity).
2. **Slice `ST.2` — Dual-Deck Alignment, `dec06_ready` Badge & Naming Parity (`standard`, `draft_patch`):**
   - Update `apps/sync-tower/application-naming.yaml` to declare the 4 missing frontend panels (`ScrumbanBoard.tsx`, `LiveSessionsDrawer.tsx`, `OutboxDrawer.tsx`, `TransitionModal.tsx`) alongside existing `DraftReviewPanel.tsx` and `GatesPanel.tsx`.
   - Update `apps/sync-tower/frontend/src/components/ScrumbanBoard.tsx` to add a `dec06_ready` card badge mirroring `GatesPanel.tsx` (`Boolean(item.builder_session_id && item.reviewer_session_id && item.builder_session_id !== item.reviewer_session_id)`), and verify `OPS_LANES` vs. `COMMAND_LANES` 6-lane parity with zero silent lane drops when toggling lens.
3. **Slice `ST.3` — Closed-Loop `cap-ux-ui-engineer` QA & Post-Build Handoff (`standard`, `draft_patch`):**
   - Run `npm --prefix apps/sync-tower/frontend run build` (`tsc -b && vite build`), backend `pytest` (`12/12`), `check_application_naming.py`, and live `chrome-devtools` MCP + `a11y-debugging` verification on `http://127.0.0.1:8787` (via `scripts/sync_tower.py ensure`).
   - Emit post-build handoff block for `cap-deployment-operations` (noting `scripts/start_sync_tower.ps1` P1 defect remains tracked separately for M16 Wave 2).
4. **Slice `ST.4` — Fresh `DEC-06` Independent Implementation Review & Gate-4 Receipt (`deep`, `report_only`):**
   - Fresh reviewer (`reviewer_session_id != builder_session_id`) verifies all `R0` checks + `continuity/receipts/RECEIPT_OI-sync-tower-dual-deck-alignment.md`.

### Out of Scope
- Backend API changes (`apps/sync-tower/backend/app/main.py` frozen).
- `scripts/start_sync_tower.ps1` P1 launcher fix (tracked separately in M16 Wave 2).
- Remote `git push` (Red Line #4).

---

## 2. Exact File Touchlist

- `[CREATE]` `apps/sync-tower/PRODUCT.md` — Sync-Tower product truth & surface mode (`Operate`).
- `[CREATE]` `apps/sync-tower/DESIGN.md` — Sync-Tower visual system, dual-deck rules, and golden components.
- `[EDIT]` `apps/sync-tower/application-naming.yaml` — Declare `ScrumbanBoard.tsx`, `LiveSessionsDrawer.tsx`, `OutboxDrawer.tsx`, and `TransitionModal.tsx`.
- `[EDIT]` `apps/sync-tower/frontend/src/components/ScrumbanBoard.tsx` — Add `dec06_ready` card badge mirroring `GatesPanel.tsx` and confirm 6-lane parity.
- `[CREATE]` `continuity/receipts/RECEIPT_OI-sync-tower-dual-deck-alignment.md` — Fresh `DEC-06` review receipt at Gate-4.

---

## 3. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. `npm --prefix apps/sync-tower/frontend run build`
2. `apps/sync-tower/backend/.venv/Scripts/python -B -m pytest apps/sync-tower/backend/tests -q`
3. `py -3 -B scripts/check_application_naming.py --root . --common --app apps/sync-tower/application-naming.yaml`
4. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`
