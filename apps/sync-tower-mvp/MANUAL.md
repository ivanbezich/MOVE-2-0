# Sync-Tower MVP — Operating Manual

**Branch / Worktree:** `exp/sync-tower-mvp` (`.worktrees/sync-tower-mvp/`)  
**Default URL:** [http://127.0.0.1:8788](http://127.0.0.1:8788) (loopback-only; incumbent Sync-Tower remains untouched on [http://127.0.0.1:8787](http://127.0.0.1:8787))

---

## 1. Quick Start (1-Command Local Launcher)

All commands run from the worktree root (`C:\src\move\.worktrees\sync-tower-mvp`):

| Goal | PowerShell 1-Command | Direct Python CLI |
| :--- | :--- | :--- |
| **Start / Ensure running** | `.\scripts\start_sync_tower_mvp.ps1` | `py -3 -B scripts/sync_tower_mvp.py ensure` |
| **Rebuild frontend + Start** | `.\scripts\start_sync_tower_mvp.ps1 -Build` | `npm --prefix apps/sync-tower-mvp/frontend run build; py -3 -B scripts/sync_tower_mvp.py ensure` |
| **Check live health** | `.\scripts\start_sync_tower_mvp.ps1 -Status` | `py -3 -B scripts/sync_tower_mvp.py status` |
| **Stop cleanly** | `.\scripts\start_sync_tower_mvp.ps1 -Stop` | `py -3 -B scripts/sync_tower_mvp.py stop` |
| **Point at another holon** | `.\scripts\start_sync_tower_mvp.ps1 -MoveRoot C:\src\opusmorph` | `py -3 -B scripts/sync_tower_mvp.py ensure --move-root C:\src\opusmorph` |

> **Zero `.venv` required:** The backend uses Python 3 standard library (`ThreadingHTTPServer`) + PyYAML only. When launched from `.worktrees/sync-tower-mvp`, it automatically detects and reads live continuity state from `C:\src\move` without mutating `main`.

---

## 2. Side-by-Side Comparison (`:8788` MVP vs. `:8787` Incumbent)

| Dimension | Incumbent Sync-Tower (`:8787`) | Alternative Sync-Tower MVP (`:8788`) |
| :--- | :--- | :--- |
| **Backend Runtime** | FastAPI + Uvicorn (`.venv` required) | Zero-dependency Python stdlib `ThreadingHTTPServer` (`py -3 -B`) |
| **Navigation Layout** | Top tab bar | Keyboard-first Left Rail + compact top telemetry strip |
| **Default Landing View** | Full Scrumban board | **Mission Brief** (side-by-side Mission Control vs. Operations ranked priorities, holds, harvest advisory, KPIs) |
| **Keyboard Ergonomics** | Mouse-driven | `1`–`5` switch views, `/` search, `r` recompile/refresh, `Esc` close drawer |
| **Design Tokens** | Tailwind utility classes | W3C DTCG [`tokens.json`](./tokens.json) → CSS custom properties (`--st-*`) |
| **Live Sync** | SSE stream | SSE `/api/stream` watching `projection_hash` |
| **State Mutations** | `mission_control_transition.py` (`LAW-01`) | `mission_control_transition.py` (`LAW-01`, zero direct YAML writes) |

---

## 3. Operating the 7 Views (`1`–`7`)

1. **Mission Brief (`1`):** Session pickup summary, active holds & harvest advisory banner, KPI counters, and side-by-side **Mission Control** vs. **Operations** ranked priority lists.
2. **Mission Control (`2`):** Dedicated Scrumban board (`sprint` + `runtime` tracks) with 6 canonical lanes, WIP indicators, milestone tags, rank pills, and **Reviewed** badges.
3. **Operations (`3`):** Dedicated continuous-flow Kanban board (`ops` track, sprint-free) with warm copper column headers.
4. **Roadmap & Sprints (`4`):** Parses `docs/ROADMAP.md` (`M10`–`M16` milestones) and `continuity/sprints/SPRINT-*.yaml` with linked work-item counts and 1-click jump to `docs/ROADMAP.md`.
5. **Approvals & Reviews (`5`):** Five Red Lines guard strip, active Principal sign-off queue, and recent Independent Review closures.
6. **Session History (`6`):** Searchable chronological list of MOVE sessions (`S-089` → `S-001`) with harness, SHA, and 1-click **Open Handoff**, plus **Session Seals** and **Activity Log** sub-tabs.
7. **Artifact Inspector (`7`):** Read-only file browser and Markdown/YAML/JSON renderer across allowlisted roots (including `docs/ROADMAP.md` and `apps/sync-tower-mvp/*`). Supports deep links:
   - `http://127.0.0.1:8788/?view=artifacts&path=apps/sync-tower-mvp/SPEC.md`

---

## 4. Workspace Switching & Governed Transitions

- **Workspace Switcher (Top Bar):** Discovers all workspaces in `workspaces/descriptors/*.yaml` plus `MOVE Common`. Switching workspaces updates the active backend `move_root` in memory (loopback-only) and loads that workspace's snapshot.
- **Governed Transitions (`ItemDetailDrawer`):** Click any work item card to inspect its settled framing, open questions, linked blueprint/receipt, and transition form. Submitting a transition invokes `scripts/mission_control_transition.py` with an auto-generated `idempotency_key` and recompiles `mission-control-snapshot.json`.

---

## 5. Security & Red Line Guardrails

- **Loopback Lock:** Server binds strictly to `127.0.0.1` (never `0.0.0.0`). Do not expose over a public tunnel without adding real authentication (`cap-deployment-operations` Red Line 4).
- **Fail-Closed Artifact Reader:** Path traversal (`..`), symlink escapes, and non-allowlisted roots/extensions (e.g., `.env`, `.py`, `.key`) return `HTTP 403 Forbidden`.
- **Zero External Network Calls:** System sans/monospace font stacks and local bundled assets only.

---

## 6. Troubleshooting & Branch Teardown / Promotion

- **Port `8788` already in use:** Run `.\scripts\start_sync_tower_mvp.ps1 -Stop` or launch on another port with `-Port 8789`.
- **Server logs:** Check `apps/sync-tower-mvp/.runtime/server.log`.
- **Verify backend & frontend health:**
  ```powershell
  py -3 -B -m unittest discover -s apps/sync-tower-mvp/backend/tests -v
  npm --prefix apps/sync-tower-mvp/frontend run build
  ```
- **Discard experiment cleanly (zero impact on `main`):**
  ```powershell
  .\scripts\start_sync_tower_mvp.ps1 -Stop
  Set-Location C:\src\move
  git worktree remove .worktrees/sync-tower-mvp --force
  git branch -D exp/sync-tower-mvp
  ```
- **Promote to `main` (Principal Gate-4 approval required):**
  Review `PROCESS_RECORD.md` and the `DEC-06` review verdict, then merge `exp/sync-tower-mvp` into `main` when authorized.
