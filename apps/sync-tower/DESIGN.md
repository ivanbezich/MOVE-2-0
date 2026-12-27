---
name: "Sync-Tower"
mode: "Operate"
description: "High-density dark-slate Mission Control console with dual-deck Kanban/Scrumban parity and explicit Gate / Independent Implementation Review readiness cues."
---

# Design System & Rules

- **Tokens Source:** Incumbent Tailwind v4 CSS variables (`slate-950` / `slate-900` / `slate-800` surfaces, `sky-400` / `indigo-500` active & orchestration accents, `emerald-500` verified/ready states, `amber-500` WIP/pending-review warnings, `rose-500` Principal gate holds).
- **Typography:** Offline-safe local/system sans-serif (`ui-sans-serif, system-ui, sans-serif`) and monospace (`ui-monospace, SFMono-Regular, Menlo, monospace`) for IDs, SHAs, versions, and execution hints. Never require external font CDNs.
- **Layout & Density (`Operate` Mode):**
  - **Dual-Deck Rules:**
    - `OPS_LANES` (Coordination — Command Center, pure Kanban) and `COMMAND_LANES` (Orchestration — Mission Control, Scrumban) **must** map 1:1 to the exact same 6 canonical lane IDs (`backlog`, `ready`, `in-progress`, `review`, `blocked`, `done`).
    - Toggling `lens` (`ops` ↔ `command`) or `groupingMode` (`flat` / `runtime` / `sprint`) must never silently drop lanes or items.
  - Responsive 6-column grid at `xl:grid-cols-6`, 2-column at `md:grid-cols-2`, 1-column at `375px` mobile.
- **Golden Components:**
  - `apps/sync-tower/frontend/src/components/ScrumbanBoard.tsx` — Dual-deck board, swimlane grouping, and `reviewReady` card badge (`builder_session_id` && `reviewer_session_id` && `builder_session_id !== reviewer_session_id`).
  - `apps/sync-tower/frontend/src/components/GatesPanel.tsx` — Derived Principal Gates queue, Five Red Lines strip, and matching `reviewReady` verification indicator.
- **Avoid:**
  - Hardcoded external network requests, external font `@import`s, or dual-write state mutations outside `mission_control_transition.py`.
  - Asymmetric lane lists between `OPS_LANES` and `COMMAND_LANES`.

## Agent Intent Log
- **Why preserve incumbent dark-slate tokens & system fonts:** Sync-Tower is an air-gapped/loopback-first operator console; preserving the existing `slate`/`sky`/`emerald`/`amber`/`rose` semantic palette and system font stack avoids visual churn and keeps the bundle 100% offline-safe.
- **Why mirror `reviewReady` on `ScrumbanBoard.tsx`:** Operators triaging cards on the main board need immediate visibility into whether Independent Implementation Review (`builder_session_id !== reviewer_session_id`) is satisfied without switching to the Gates tab.
