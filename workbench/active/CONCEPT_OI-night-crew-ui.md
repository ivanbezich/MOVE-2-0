# Night Crew UI — Concept Brief (v1)

- **Item:** `OI-night-crew-ui`
- **Phase:** `CONCEIVE` (ready for Gate 1)
- **Leads:** `cap-ux-ui-engineer` + `cap-ai-systems-engineer` (under `cap-davinci`)
- **Privacy Tier:** `tier-0-public`
- **Captured:** `2026-12-28` (`S-121`)

---

## 1. Objective

Provide a clean UI to add/drop approved off-hours maintenance tasks, configure their cadence/frequency, and read `workbench/outputs/MORNING_BRIEF.md` plus recent run reports—without spinning up a second web server or violating MOVE's report-only and harness-routing boundaries.

---

## 2. Locked v1 Architecture

- **UI Home:** New **`Night Crew`** view inside **Sync-Tower** (`apps/sync-tower-mvp`), reusing `:8787`, `DESIGN.md`, `tokens.json`, and `application-naming.yaml` (`Operate` mode for task/schedule toggles + `Read` mode for reports).
- **Config & Runner:**
  - Local gitignored manifest at `continuity/.mc-local/night-crew/config.json` (enabled catalog task IDs, cadence/frequency, last-run metadata).
  - Single deterministic runner `scripts/night_crew_runner.py` invoked by one manual OS/harness cron (plus optional on-demand `"Run Now"` trigger from the UI).
- **Task Safety Boundary:**
  - Strictly whitelisted report-only catalog IDs from [off-hours-maintenance.md](../../docs/operational/off-hours-maintenance.md) (5 checks: Contract & Hygiene Check, Docs Staleness Audit, AI Bus Intake Peek, Ollama Cooldown Batch Triage, Quarantine Seal Audit Prep).
  - Zero arbitrary shell execution over localhost; zero repo/`continuity/`/`profile/` writes; zero `git push`; model/endpoint routing stays harness-owned (`Rule 5`).
- **Reports & History:**
  - Latest overwritten summary written to `workbench/outputs/MORNING_BRIEF.md`.
  - Rolling last 14 timestamped runs stored in gitignored `continuity/.mc-local/night-crew/history/` and browsable in the Sync-Tower Night Crew view.

---

## 3. Affected Surfaces (For Gate-2 Blueprint)

- `scripts/night_crew_runner.py` + `scripts/test_night_crew_runner.py`
- `apps/sync-tower-mvp/backend/app/night_crew_service.py` + routes in `server.py` + backend tests
- `apps/sync-tower-mvp/frontend/src/components/NightCrewView.tsx` + nav wiring in `App.tsx` + `application-naming.yaml` panel registration

---

## 4. Non-Goals (v1)

- No standalone second web app or port.
- No arbitrary custom shell commands in the UI.
- No direct Windows `schtasks` mutation over HTTP.
- No unattended code-edit daemons (Pickup Hold remains active).
