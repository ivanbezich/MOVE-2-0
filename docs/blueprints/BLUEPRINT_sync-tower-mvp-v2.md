---
corestream_state:
  item_id: "EXP-sync-tower-mvp-v2"
  phase: "RENDER"
  subsystem: "COREpump"
  gate_status: "GATE_2_APPROVED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  research_ref: "apps/sync-tower-mvp/SPEC.md"
  artifact_pointer: "docs/blueprints/BLUEPRINT_sync-tower-mvp-v2.md"
---

# Gate-2 Execution Blueprint — Sync-Tower MVP v0.2 (Branded Dual-Deck, Roadmap & Session History)

- **Source:** Principal morning review feedback on `exp/sync-tower-mvp @ ae8f03e` + [SPEC.md](../../apps/sync-tower-mvp/SPEC.md) + incumbent brand audit (`apps/sync-tower/frontend/src/index.css`, `tailwind.config.js`, `docs/ROADMAP.md`, `continuity/sprints/`).
- **Target Repo & Mode:** `C:\src\move\.worktrees\sync-tower-mvp` (isolated branch `exp/sync-tower-mvp`, `public-engine`; `main @ 0e03c5b` and incumbent `:8787` untouched).
- **Privacy Tier & Plane:** `tier-0-public` | `engine` (`track: sprint`).
- **Coordinating Leads:** `cap-davinci` + `cap-devops-pod` (`cap-ux-ui-engineer` + `cap-deployment-operations`).
- **Execution Mode & Hints (`009`):** `governed` (Five Red Lines + Independent Implementation Review) — abstract scopes declared per slice below.
- **Fresh Phase-4 Reviewer:** Separate fresh read-only reviewer session (`reviewer_session_id != builder_session_id`).
- **MVP v0.2 Cutline:**
  - **In:**
    1. Plain-language UI labels everywhere (zero `DEC-06` / `LAW-01` user-facing strings).
    2. MOVE v2.1 brand palette (`#16181A` charcoal, `#252525` surface, `#3B3834` borders, `#F4F1EA`/`#E4DFD5` stone, `#A85D28` copper, `#22D3EE`/`#0E7490` cyan) + offline `@fontsource-variable/{cormorant-garamond,inter,jetbrains-mono}`.
    3. Dedicated **Mission Control** (Scrumban with Sprint/Runtime swimlanes) and **Operations** (pure Kanban) left-rail views.
    4. Backend `roadmap_service.py` (`/api/roadmap`) + **Roadmap & Sprints** view (`M10`–`M16` + `continuity/sprints/*.yaml`).
    5. Backend `session_service.py` (`/api/sessions`) + **Session History** view (`S-089` → `S-001` with 1-click handoff preview + quarantine & event log tabs).
  - **Out:** Merging to `main`, `git push`, modifying incumbent `apps/sync-tower/`, or mutating `docs/ROADMAP.md` / `continuity/sprints/`.
- **Live Callers / Operationalization (No Shelfware):**
  - Frontend compiles to `apps/sync-tower-mvp/frontend/dist`, served live by `apps/sync-tower-mvp/backend` on `http://127.0.0.1:8788`.
  - Restart live `:8788` server and verify HTTP 200 on `/`, `/api/health`, `/api/overview`, `/api/roadmap`, `/api/sessions`, plus fail-closed `403` probes.

## Exact File Touchlist

### Backend Stream (`apps/sync-tower-mvp/backend/`)
- `[CREATE]` `apps/sync-tower-mvp/backend/app/roadmap_service.py` — Parse `docs/ROADMAP.md` milestones (`M10`–`M16`) and `continuity/sprints/*.yaml` with linked work-item counts.
- `[CREATE]` `apps/sync-tower-mvp/backend/app/session_service.py` — Parse `continuity/pickup.yaml` (`sources` + `streams`), `workbench/outputs/HANDOFF_S-*.md` frontmatter, and `continuity/quarantine/S-*.json` into chronological session history.
- `[EDIT]` `apps/sync-tower-mvp/backend/app/server.py` — Wire `GET /api/roadmap` and `GET /api/sessions`.
- `[EDIT]` `apps/sync-tower-mvp/backend/tests/test_server.py` — Add unit tests for `/api/roadmap` and `/api/sessions`.

### Frontend Stream (`apps/sync-tower-mvp/frontend/`)
- `[EDIT]` `apps/sync-tower-mvp/frontend/package.json` — Add `@fontsource-variable/cormorant-garamond`, `@fontsource-variable/inter`, `@fontsource-variable/jetbrains-mono`.
- `[EDIT]` `apps/sync-tower-mvp/tokens.json` & `apps/sync-tower-mvp/DESIGN.md` — Update to MOVE v2.1 Charcoal/Stone/Copper/Cyan tokens & brand typography.
- `[EDIT]` `apps/sync-tower-mvp/frontend/src/index.css` & `tailwind.config.js` — Import offline variable fonts, map `--st-*` brand tokens, copper header accent & serif heading rules.
- `[EDIT]` `apps/sync-tower-mvp/frontend/src/types/mvp.ts` & `src/api/client.ts` — Add `RoadmapResponse`, `SessionHistoryEntry`, `ViewId` (7 views), and API client methods.
- `[CREATE]` `apps/sync-tower-mvp/frontend/src/components/MissionControlBoardPanel.tsx` — Dedicated Scrumban view (`sprint` + `runtime` swimlanes, WIP indicators, plain-language `Reviewed` badge).
- `[CREATE]` `apps/sync-tower-mvp/frontend/src/components/OperationsBoardPanel.tsx` — Dedicated continuous-flow Kanban view (`ops` track, zero sprint chrome).
- `[CREATE]` `apps/sync-tower-mvp/frontend/src/components/RoadmapSprintsPanel.tsx` — Milestones `M10`–`M16`, active sprint card, and linked items.
- `[CREATE]` `apps/sync-tower-mvp/frontend/src/components/SessionHistoryPanel.tsx` — Searchable `S-089` → `S-001` session timeline with 1-click Handoff preview + embedded Quarantine Seals & Event Log sub-tabs.
- `[DELETE]` `apps/sync-tower-mvp/frontend/src/components/DualDeckBoardPanel.tsx` & `QuarantineTimelinePanel.tsx` — Replaced cleanly by the dedicated deck boards and unified Session History panel.
- `[EDIT]` `apps/sync-tower-mvp/frontend/src/components/MissionBriefPanel.tsx`, `GatesQueuePanel.tsx`, `ItemDetailDrawer.tsx`, `App.tsx` — Apply MOVE v2.1 branding (copper monogram/header bar), remove all `DEC-06`/`LAW-01` UI jargon, wire 7 left-rail views (`1`–`7`).

### Shared Metadata & Docs
- `[EDIT]` `apps/sync-tower-mvp/application-naming.yaml` — Sync declared services (6) and panels (7).
- `[EDIT]` `apps/sync-tower-mvp/MANUAL.md` & `PROCESS_RECORD.md` — Document v0.2 views, branding, and C.O.R.E. Phase 1–4 execution trail.

## Per-Slice Delegation Scopes (`config/delegation-scopes.yaml`, `009`-compliant)

| Slice | Stream | Abstract Scope | `inline_allowed` | `execution_hints` |
| :--- | :--- | :--- | :--- | :--- |
| S1 — `roadmap_service.py` + `session_service.py` + API + tests | Backend | `coding` | `true` | `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: draft_patch` |
| S2 — MOVE v2.1 Brand Tokens, Fonts & Dedicated Boards/Views | Frontend | `coding` | `true` | `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: draft_patch` |
| S3 — Naming Manifest, Manual & Process Record | Docs | `drafting` | `true` | `strength: light`, `locality: local_only`, `scheduling: interactive`, `autonomy: draft_patch` |
| S4 — Fresh Independent Implementation Review | Verification | `deep_reasoning` | `false` | `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: report_only` |

## Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. `py -3 -B -m unittest discover -s apps/sync-tower-mvp/backend/tests -v`
2. `npm --prefix apps/sync-tower-mvp/frontend run build`
3. `py -3 -B scripts/check_application_naming.py --root . --common --app apps/sync-tower-mvp/application-naming.yaml`
4. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move\.worktrees\sync-tower-mvp" --strict`
5. Plain-language UI lint: confirm 0 occurrences of `DEC-06` or `LAW-01` in `apps/sync-tower-mvp/frontend/src/**/*.tsx`
6. Live probes on `http://127.0.0.1:8788`: `/`, `/api/health`, `/api/overview`, `/api/roadmap`, `/api/sessions`, and 4× fail-closed `403` probes.

## Station 4 QA Checklist (`VALIDATE`)

- [x] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) at `docs/blueprints/BLUEPRINT_sync-tower-mvp-v2.md`.
- [x] **Fresh-Context Isolation:** Separate Phase-3 Builder and Fresh Phase-4 Reviewer explicitly assigned.
- [x] **Zero Scope Creep:** Strictly `apps/sync-tower-mvp/` inside `.worktrees/sync-tower-mvp`; `main` and `:8787` untouched.
- [x] **Privacy & Secret Safe:** `tier-0-public`; zero Tier-2 secrets; 100% offline-bundled fonts.
- [x] **Blind-Execution Ready:** Exact touchlist, 7-view IA, brand tokens, and `R0` verification commands locked.
- [x] **Operationalization (No Shelfware):** Includes `frontend/dist` rebuild, live `:8788` restart, and full endpoint probes.
- [x] **Rule 12 Pre-Design Research:** Grounded in `apps/sync-tower-mvp/SPEC.md` and incumbent brand/roadmap audit.
