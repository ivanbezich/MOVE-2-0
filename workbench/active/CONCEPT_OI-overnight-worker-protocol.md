# Off-Hours Maintenance Catalog & Night Manager Policy — Concept Brief (v0.2)

- **Item:** `OI-overnight-worker-protocol` (`CONCEIVE` · `gate_status: PENDING`)
- **Reframed:** `2026-12-28` (`S-121`)
- **Lead:** `cap-ai-systems-engineer` (under `cap-davinci`)
- **Privacy Tier:** `tier-0-public`

> **Supersedes `2026-12-12` draft:** The earlier `cap-overnight-sync` skill, `OVERNIGHT_TASKS.md` queue, and `.worktrees/overnight-worker` code-edit daemon proposal are **obsolete and dropped**. Scheduling is handled manually via native harness/OS schedulers (`/schedule`, Task Scheduler, or `ollama-local` cooldown runner), and unattended code-edit daemons remain under the active Pickup Hold.

---

## 1. Objective

Define a lightweight, **1-page policy** (`docs/operational/` playbook, not a new skill) covering:
1. **What maintenance tasks are safe to run off-schedule** via manual crons (strictly **report-only**).
2. **How a "Night Manager" coordinates & surfaces results** in one morning review spot so failed or partial jobs never go silent (e.g., catching silent failures like the 6/7 failed jobs observed in `ollama-local`'s cooldown queue).

---

## 2. Candidate v1 Off-Hours Maintenance Catalog (Report-Only)

All candidate tasks reuse existing MOVE deterministic scripts or local queues and perform **zero repository mutations**:

| Task Class | Existing Surface / Command | Output / Signal | Unattended Safe? |
|---|---|---|---|
| **Contract & Hygiene Check** | `py -3 -B scripts/verify_move_contracts.py --root . --strict` | Pass/fail + first failing check | Yes (read-only) |
| **Docs Staleness Audit** | `py -3 -B scripts/docs_staleness.py` (or catalog staleness check) | Stale doc list | Yes (read-only) |
| **AI Bus Intake Peek** | `py -3 -B scripts/ai_bus.py intake-check --workspace-descriptor ... --allow-unconfigured` | Pending remote / staged counts | Yes (read-only) |
| **Ollama Cooldown Batch Triage** | `ollama-local` cooldown runner (`~/.gemini/ollama-jobs/queue.json`) | `RUN_SUMMARY.md` + per-job status (`done`/`failed`) | Yes (report-only; no repo writes) |
| **Quarantine Seal Audit Prep** | Read-only scan of `continuity/quarantine/` pending seals | Candidate `harvest` digest for daytime review | Yes (read-only; human approves `profile/` writes) |

---

## 3. Night Manager Boundary Policy

- **Strictly Report-Only:** Off-hours crons may write only to a designated report/summary surface (e.g., `workbench/outputs/`) or existing runtime logs (`~/.gemini/ollama-jobs/`).
- **Hard Bans (Respecting Pickup Hold & 5 Red Lines):**
  - **Zero** source code edits, worktree creation, `git commit`, `git merge`, or `git push`.
  - **Zero** writes to `continuity/`, `governance/`, `capabilities/`, or `profile/`.
  - **Zero** Tier-2 secret access or `tier-1-*` → `tier-0-public` crossings.
- **No Silent Failures:** Every off-hours run must emit an explicit `PASS` / `FAIL` / `SKIPPED` status line and surface failures on morning review.
- **Harness-Owned Routing (Rule 5):** MOVE defines *which task classes* are safe off-schedule; cron timing, model, and endpoint selection stay with the active harness / Principal.

---

## 4. Open Decisions to Lock v1 (3 Questions)

1. **Catalog Scope:** Which concrete report-only maintenance checks belong in the v1 Off-Hours Maintenance Catalog (start with the 5 above, or add/remove any)?
2. **Morning Landing Spot:** Where should the Night Manager's single morning summary land (e.g., `workbench/outputs/MORNING_BRIEF.md` or Sync-Tower Alerts/Inbox) so failed cron jobs never go silent?
3. **Review Trigger & Artifact Form:** How should morning review surface (e.g., `/session-start` HUD alert vs. manual morning check), and do you confirm shipping this as a lightweight `docs/operational/` playbook rather than a skill?
