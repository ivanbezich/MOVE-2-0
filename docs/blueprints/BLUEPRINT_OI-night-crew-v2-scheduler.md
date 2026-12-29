---
corestream_state:
  item_id: "OI-night-crew-v2-scheduler"
  phase: "EVOLVE"
  subsystem: "COREpulse"
  gate_status: "CLOSED"
  builder_session_id: "11e6eb76-e77f-4ec7-bec0-0e20023d5d08"
  reviewer_session_id: "f57da6a8-ba03-4c76-bab0-90bfbf5d64c6"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  research_status: "UNVERIFIED — EXTERNAL RESEARCH SKIPPED: internal MOVE Night Crew v1 runner and Sync-Tower MVP architecture already empirically verified in S-121/S-122"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-night-crew-v2-scheduler.md"
---

# Gate-2 Execution Blueprint — Night Crew v2 LLM Job Scheduler & Auto-Stagger

- **Source:** `workbench/active/CONCEPT_OI-night-crew-v2-scheduler.md` (`Gate-1 Approved`, `S-122`)
- **Target Repo & Mode:** `C:\src\move` (`public-engine`)
- **Privacy Tier & Plane:** `tier-0-public` | `engine`
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + Independent Implementation Review) | `execution_hints` per slice
- **Fresh Phase-4 Reviewer (`DEC-06`):** Fresh reviewer session (`reviewer_session_id != builder_session_id`)
- **MVP Cutline (In / Out):**
  - **In:** Local-time scheduling (`quiet_hours` + `preferred_time`), pool-aware greedy auto-stagger (`scripts/night_crew_scheduler.py`), `ollama-cooldown-batch` (`ollama_local` / `local_vram`) + `hermes-overnight-review` (`harness_hermes` / `cloud_quota`) strictly report-only pilots, Preview/Apply API & UI with weekly pool timeline, and CLI-only `--install-schtasks`.
  - **Out:** HTTP-driven `schtasks` mutations, hardcoded model/provider names in tracked Git files (`Rule 5`), unattended code-edit daemons, or arbitrary shell command inputs in the UI.
- **Live Callers / Operationalization (No Shelfware):**
  - `scripts/night_crew_runner.py` (invoked by OS Task Scheduler / `/schedule` / `NightCrewService`), `scripts/night_crew_scheduler.py` (invoked by `NightCrewService` & CLI), and `apps/sync-tower-mvp` (`NightCrewPanel.tsx` + `:8787/api/health`, handed off via `cap-devops-pod` / `cap-ux-ui-engineer` + `cap-deployment-operations`).

---

## Locked Gate-1 Decisions (`S-122`)

1. **A1 — Timezone:** Default `quiet_hours` and `preferred_time` to **local machine time** (matching OS Task Scheduler).
2. **A2 — First LLM Jobs:** Pilot **both** `ollama-cooldown-batch` (`ollama_local` lane, `local_vram` pool) and `hermes-overnight-review` (`harness_hermes` lane, `cloud_quota` pool), staggered across pools.
3. **A3 — Clock Registration:** Provide an explicit **CLI-only `--install-schtasks`** flag (terminal command only; never executed over HTTP).

---

## Exact File Touchlist

- `[CREATE]` `scripts/night_crew_scheduler.py` — Deterministic pool-aware greedy bin-packing auto-scheduler (`compute_auto_schedule`, `--preview`, `--apply`, and CLI-only `--install-schtasks`).
- `[CREATE]` `scripts/test_night_crew_scheduler.py` — Unit tests for pool non-overlap, weekly day spreading, local-time `quiet_hours` windows, conflict reporting, and `--install-schtasks` dry-run command generation.
- `[EDIT]` `scripts/night_crew_runner.py` — Backward-compatible `schema_version: "2.0"` local config (`scheduler` block + per-task `lane`, `pool`, `estimated_duration_min`, `local_profile_hint`), local-time `is_task_due()`, and the 2 strictly report-only LLM catalog tasks (`ollama-cooldown-batch`, `hermes-overnight-review`).
- `[EDIT]` `scripts/test_night_crew_runner.py` — Unit tests for v1→v2 config migration, local-time gating, and the 2 new catalog entries.
- `[EDIT]` `apps/sync-tower-mvp/backend/app/night_crew_service.py` — Add `preview_auto_schedule()` and `apply_auto_schedule()` delegating to `night_crew_scheduler.py` (zero `schtasks` over HTTP).
- `[EDIT]` `apps/sync-tower-mvp/backend/app/server.py` — Wire `POST /api/night-crew/auto-schedule/preview` and `POST /api/night-crew/auto-schedule/apply`.
- `[EDIT]` `apps/sync-tower-mvp/backend/tests/test_server.py` — API tests for preview/apply endpoints and input validation.
- `[EDIT]` `apps/sync-tower-mvp/frontend/src/types/mvp.ts` — Add v2 scheduler, lane, pool, timeline, and preview diff types.
- `[EDIT]` `apps/sync-tower-mvp/frontend/src/api/client.ts` — Add `previewNightCrewAutoSchedule` and `applyNightCrewAutoSchedule` methods.
- `[EDIT]` `apps/sync-tower-mvp/frontend/src/components/NightCrewPanel.tsx` — Update `Time (UTC)` to `Time (Local)`, add Execution Lane selector/badge, quiet-hours bar, `Auto-Schedule (Preview)` with Mon–Sun pool timeline + `Apply Schedule` confirmation, and copyable CLI `--install-schtasks` snippet.
- `[EDIT]` `docs/operational/off-hours-maintenance.md` — Document v2 catalog entries, execution lanes/pools, local-time scheduling, and the CLI-only `--install-schtasks` boundary.

---

## Data Contracts / Interfaces

### 1. Local Config (`continuity/.mc-local/night-crew/config.json`, gitignored, `schema_version: "2.0"`)
```json
{
  "schema_version": "2.0",
  "updated_at": "2026-12-29T01:45:00Z",
  "scheduler": {
    "timezone": "local",
    "quiet_hours_start": "00:00",
    "quiet_hours_end": "06:00",
    "min_cooldown_gap_min": 15
  },
  "tasks": {
    "ollama-cooldown-batch": {
      "enabled": true,
      "frequency": "daily",
      "preferred_time": "01:00",
      "days_of_week": ["mon", "tue", "wed", "thu", "fri", "sat", "sun"],
      "lane": "ollama_local",
      "pool": "local_vram",
      "estimated_duration_min": 20,
      "local_profile_hint": "code",
      "last_run_at": null,
      "last_status": null
    }
  }
}
```
- **Rule 5 Guardrail:** `lane` and `pool` are abstract identifiers; any optional `local_profile_hint` lives strictly in gitignored `.mc-local/` config, never in tracked Git files.

### 2. Auto-Schedule Preview / Apply (`POST /api/night-crew/auto-schedule/preview` & `/apply`)
- **Request:** `{ "quiet_hours_start": "00:00", "quiet_hours_end": "06:00", "min_cooldown_gap_min": 15 }` (all optional; defaults to saved `scheduler` settings).
- **Response:** `{ "proposed_tasks": {...}, "diff": [{"task_id", "old_time", "new_time", "old_days", "new_days", "lane", "pool"}], "timeline": {...}, "conflicts": [...], "schtasks_command": "py -3 -B \".../scripts/night_crew_scheduler.py\" --root \"...\" --install-schtasks" }`.

### 3. Strictly Report-Only LLM Pilot Guardrails
- `ollama-cooldown-batch`: Invokes `run-cooldown-jobs.ps1` / `ollama_worker` in report-only mode or summarizes queue output; zero repo writes outside `workbench/outputs/MORNING_BRIEF.md` and `~/.gemini/ollama-jobs/`.
- `hermes-overnight-review`: Invokes `hermes` in read-only review mode on `continuity/` / `workbench/outputs/` (if `hermes` is on `PATH`; `WARN` if unreachable); zero repo edits, zero commits, zero `git push`.

---

## Execution Slices & Delegation Pre-Flight (`config/delegation-scopes.yaml`)

1. **Slice 1 (`coding`):** `scripts/night_crew_scheduler.py` + `scripts/test_night_crew_scheduler.py` (standalone deterministic scheduler + CLI `--install-schtasks`).
2. **Slice 2 (`coding`):** `scripts/night_crew_runner.py` + `scripts/test_night_crew_runner.py` + Sync-Tower backend (`night_crew_service.py`, `server.py`, `test_server.py`).
3. **Slice 3 (`coding` / `cap-ux-ui-engineer` + `cap-devops-pod`):** Sync-Tower frontend (`mvp.ts`, `client.ts`, `NightCrewPanel.tsx`), `docs/operational/off-hours-maintenance.md`, `npm run build`, and live browser QA on `:8787`.

---

## Deterministic Verification Commands (for Phase 3 SMOKE-TEST)

1. `py -3 -B -m unittest scripts/test_night_crew_scheduler.py scripts/test_night_crew_runner.py`
2. `py -3 -B -m unittest apps/sync-tower-mvp/backend/tests/test_server.py -k night_crew`
3. `Push-Location apps/sync-tower-mvp/frontend; npm run build; Pop-Location`
4. `py -3 -B scripts/sync_tower.py stop; py -3 -B scripts/sync_tower.py ensure`
5. `py -3 -B scripts/night_crew_scheduler.py --root . --preview`
6. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`

---

## Rollback & Station-4 QA Checklist

- **Rollback:** `night_crew_scheduler.py` is additive and writes only to gitignored `continuity/.mc-local/night-crew/config.json`; `git revert` cleanly restores v1 without data loss.
- [x] **Canonical State & Path:** Valid `corestream_state` YAML header saved at `docs/blueprints/BLUEPRINT_OI-night-crew-v2-scheduler.md`.
- [x] **Fresh-Context Isolation:** Phase-3 Builder != Fresh Phase-4 Reviewer (`DEC-06`).
- [x] **Zero Scope Creep:** Every touchlist file maps directly to the MVP cutline.
- [x] **Anti-Recursion & Depth-2 Cap:** Extends existing Night Crew runner/UI without new meta-frameworks.
- [x] **Privacy & Secret Safe:** `tier-0-public`, zero Tier-2 secrets, zero hardcoded models (`Rule 5`).
- [x] **Blind-Execution Ready:** Exact touchlist, schemas, and `R0` commands specified.
- [x] **Delegation Pre-Flight:** All 3 slices tagged with `coding` scope (no hardcoded model names).
- [x] **Operationalization & Deployment Wiring:** Wired into `NightCrewService`, `NightCrewPanel.tsx`, and `cap-devops-pod` live health check on `:8787`.
- [x] **Rule 12 Pre-Design Research:** Explicit `research_status` declared in `corestream_state`.
