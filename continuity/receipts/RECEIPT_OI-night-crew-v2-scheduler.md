---
item_id: OI-night-crew-v2-scheduler
title: Night Crew v2 — Pool-Aware Auto-Scheduler, Local-Time Gating & Dual LLM Pilots
status: CLOSED
verdict: ACCEPT
builder_session_id: 11e6eb76-e77f-4ec7-bec0-0e20023d5d08
reviewer_session_id: f57da6a8-ba03-4c76-bab0-90bfbf5d64c6
blueprint_ref: docs/blueprints/BLUEPRINT_OI-night-crew-v2-scheduler.md
harvest_status: "complete"
harvest_audit:
  skill_workflow: "No new skill needed; Night Crew v2 and off-hours policy live in docs/operational/off-hours-maintenance.md and scripts/night_crew_*.py."
  prompt_pattern: "N/A (Delegation Visibility rule already codified in AGENTS.md and docs/operational/delegation-scope.md at 389bfd3 and refined at a07d743)."
  template_boilerplate: "N/A (reuses existing RECEIPT_* and Sync-Tower NightCrewPanel patterns)."
  decision_lesson: "Both lessons_learned (frontend TSX plain-language lint and compile_mission_control --format all before git push) are already enforced deterministically by lint_plain_language.py and deployment_gate.py."
  identity_context: "No profile/ or identity changes; S-122 quarantine seal audited and marked harvested in S-124."
closed_at: "2026-12-29T02:01:00Z"
findings_vs_decisions:
  findings:
    - "Pool-aware greedy bin-packing staggers same-pool Night Crew jobs across local quiet hours without overlap."
    - "Both ollama-cooldown-batch (local_vram) and hermes-overnight-review (cloud_quota) run as strictly report-only pilots under Rule 5."
  approved_decisions:
    - "A1: Default quiet_hours and preferred_time to local machine time."
    - "A2: Pilot both ollama-cooldown-batch and hermes-overnight-review staggered across pools."
    - "A3: Expose --install-schtasks strictly as a CLI-only flag (never over HTTP)."
    - "Gate-2 Blueprint and Gate-4 Independent Implementation Review (ACCEPT) approved."
  open_items:
    - "Optional: run CLI --install-schtasks from terminal to register hourly Windows Task Scheduler trigger."
  permitted_next:
    - "Run py -3 -B scripts/night_crew_scheduler.py --root . --install-schtasks if ready to arm hourly Windows Task Scheduler."
    - "Run cap-harvest at session closeout to audit lessons_learned."
lessons_learned:
  - "Plain-language lint (lint_plain_language.py) checks frontend TSX labels too: renaming 'R0 Script' to 'Deterministic Script' in NightCrewPanel.tsx keeps UI copy compliant."
  - "MOVE pre-push DeploymentGate checks continuity/views/ anchored_sha against HEAD; always run compile_mission_control.py --format all after committing before git push."
---

# Gate-4 Receipt — `OI-night-crew-v2-scheduler`

- **Verdict:** `ACCEPT` (`reviewer_session_id: f57da6a8-ba03-4c76-bab0-90bfbf5d64c6` != `builder_session_id: 11e6eb76-e77f-4ec7-bec0-0e20023d5d08`)
- **Compliance Verified:**
  - MOVE `Rule 5` (no hardcoded model/provider routing in tracked Git files; abstract `lane` and `pool` identifiers only; optional `local_profile_hint` strictly in gitignored `continuity/.mc-local/`).
  - Strictly report-only off-hours safety (all 7 catalog tasks read-only; writes only to `workbench/outputs/MORNING_BRIEF.md` and `continuity/.mc-local/night-crew/`).
  - Zero-HTTP-`schtasks` boundary (`--install-schtasks` is CLI-only).

## Verification Evidence
- `py -3 -B -m unittest scripts/test_night_crew_scheduler.py scripts/test_night_crew_runner.py` → **13/13 PASS**
- `py -3 -B -m unittest apps/sync-tower-mvp/backend/tests/test_server.py -k night_crew` → **1/1 PASS**
- `apps/sync-tower-mvp/frontend`: `npm run build` (`tsc --noEmit && vite build`) → **PASS** (`✓ built in 2.64s`)
- `py -3 -B scripts/night_crew_scheduler.py --root . --preview` → **PASS** (pool-staggered across `r0_cpu`, `local_vram`, `cloud_quota`)
- `py -3 -B scripts/night_crew_scheduler.py --root . --install-schtasks --dry-run` → **PASS**
- `py -3 -B scripts/verify_move_contracts.py --root . --strict` → **PASS**
- **Live Browser QA (`http://127.0.0.1:8787`):** **0 console errors, 0 failed HTTP requests**; verified all 7 catalog tasks, `Time (Local)`, Execution Lane selectors, pool/duration badges, `Quiet Hours (Local)`, and `Auto-Schedule (Preview)` Mon–Sun pool timeline.
