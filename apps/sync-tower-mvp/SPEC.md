# Product & Technical Spec Sheet — Sync-Tower MVP v0.2

- **Branch / Worktree:** `exp/sync-tower-mvp` (`C:\src\move\.worktrees\sync-tower-mvp`)
- **Workflow Bound:** C.O.R.E. (`COREspark` → `COREpulse` → `COREpump` → `COREpurify`), `execution_mode: governed`
- **Surface Mode:** `Operate` (local-first loopback console at `http://127.0.0.1:8788`)
- **Privacy Tier & Plane:** `tier-0-public` | `engine`

---

## 1. Purpose & v0.2 Goals (Principal Feedback Driven)

Upgrade the v0.1 alternative visualizer on `exp/sync-tower-mvp` to resolve all 5 gaps surfaced during the 2026-12-27 morning review:
1. **Plain-Language UI Labels:** Eliminate all opaque internal governance codes (`DEC-06`, `LAW-01`, `Stage 3.5`, `R0`) from primary UI navigation, badges, headings, and drawers. Use clear human labels (**Independent Review**, **Reviewed**, **Principal Approval**, **Session Seals**).
2. **MOVE v2.1 Brand Identity:** Replace generic blue-slate styling with MOVE's verified v2.1 brand palette & offline-bundled typography (`#16181A` charcoal canvas, `#252525` surface, `#3B3834` card borders, `#F4F1EA` / `#E4DFD5` stone text, `#A85D28` copper brand/human accent, `#22D3EE` / `#0E7490` cyan system accent; **Cormorant Garamond Variable** headings + **Inter Variable** UI + **JetBrains Mono Variable** data/IDs).
3. **Dedicated Deck Boards:** Split the combined toggle board into two distinct left-rail views:
   - **Operations (Kanban)** — continuous flow for `track: ops` work (`Intake → Queued → Active → Verification → On Hold → Completed`).
   - **Mission Control (Scrumban)** — engineering workshop for `track: sprint | runtime` work with explicit **Sprint** vs. **Runtime** swimlane grouping, milestone tags, and WIP counters.
4. **Roadmap & Sprints View:** Display MOVE's canonical roadmap milestones (`M10`–`M16` parsed from `docs/ROADMAP.md`), sprint progress (`continuity/sprints/SPRINT-*.yaml`), and linked work items per milestone.
5. **Session History View:** Display a searchable chronological history of MOVE sessions (`S-089` → `S-001` from `continuity/pickup.yaml`, `workbench/outputs/HANDOFF_S-*.md`, and `continuity/quarantine/S-*.json`) with harness badge, anchored SHA, summary, seal status, and 1-click **"Open Handoff"** into the Artifact Inspector.

---

## 2. Information Architecture (7 Left-Rail Views + Keyboard Shortcuts)

| Key | Nav Label | Purpose | Primary Data Source |
| :---: | :--- | :--- | :--- |
| `1` | **Mission Brief** | Executive landing view: active session, holds/advisories, KPIs, side-by-side Mission Control vs. Operations ranked priorities | `/api/overview` |
| `2` | **Mission Control** | Scrumban board (`sprint` + `runtime` swimlanes, 6 canonical lanes, WIP indicators, rank pills, **Reviewed** badge) | `/api/overview` |
| `3` | **Operations** | Pure continuous-flow Kanban board (`ops` track, 6 canonical lanes, no sprint ceremony) | `/api/overview` |
| `4` | **Roadmap & Sprints** | Milestones `M10`–`M16` status cards, active Sprint (`SPRINT-M13`), and linked work items | `/api/roadmap` |
| `5` | **Approvals & Reviews** | Principal sign-off queue, Five Red Lines strip, and Independent Review verification table | `/api/overview` |
| `6` | **Session History** | Searchable `S-089` → `S-001` timeline + Quarantine seals + Continuity Event Log | `/api/sessions`, `/api/quarantine`, `/api/events` |
| `7` | **Artifact Inspector** | Sandboxed read-only Markdown/YAML/JSON reader with `?view=artifacts&path=...` deep links | `/api/artifacts/list`, `/api/artifacts/read` |

---

## 3. Acceptance Criteria (Testable `R0` + Visual)

1. Zero occurrences of `"DEC-06"` or `"LAW-01"` in user-facing UI strings (`frontend/src/**/*.tsx`).
2. Offline-bundled `@fontsource-variable/{cormorant-garamond,inter,jetbrains-mono}` loaded cleanly with MOVE copper (`#A85D28`), charcoal (`#16181A`), stone (`#E4DFD5`), and cyan (`#22D3EE`) tokens in `tokens.json`, `DESIGN.md`, and `index.css`.
3. Separate **Mission Control** (Scrumban with Sprint/Runtime swimlanes) and **Operations** (pure Kanban) views both preserve 6-lane canonical parity (`backlog`, `ready`, `in-progress`, `review`, `blocked`, `done`).
4. `GET /api/roadmap` returns parsed milestones (`M10`–`M16`) and `continuity/sprints/*.yaml` entries; **Roadmap & Sprints** renders them cleanly with linked item counts.
5. `GET /api/sessions` returns chronological sessions (`S-089` → `S-001`) with handoff path, harness, anchored SHA, and quarantine status; clicking **"Open Handoff"** opens the exact `HANDOFF_S-*.md` in Artifact Inspector.
6. All backend `unittest`, frontend `tsc --noEmit && vite build`, `check_application_naming.py`, `verify_move_contracts.py --strict`, and live HTTP/SSE/403 probes PASS.
7. Fresh-context Independent Implementation Review (`reviewer_session_id != builder_session_id`) returns `ACCEPT`.
