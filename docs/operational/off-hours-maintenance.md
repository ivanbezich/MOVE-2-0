# Off-Hours Maintenance Catalog & Night Manager Policy (v1)

- **Privacy Tier:** `tier-0-public`
- **Owner:** `cap-ai-systems-engineer` / `cap-davinci`
- **Status:** Active v1 (`S-121` · `OI-overnight-worker-protocol`)

## 1. Scheduling Rule

- **Manual crons only:** Configure off-hours schedules natively via `/schedule`, OS Task Scheduler, or the `ollama-local` cooldown runner (`run-cooldown-jobs.ps1`).
- **No dedicated skill or parallel queue:** Do not create `cap-overnight-sync`, `OVERNIGHT_TASKS.md`, or `.worktrees/overnight-worker` code-edit daemons.
- **Harness-owned routing (`Rule 5`):** MOVE defines *which task classes* are safe off-schedule; cron timing, model, and endpoint selection stay with the active harness / Principal.

## 2. v1 Off-Hours Maintenance Catalog (Strictly Report-Only)

All 5 v1 checks reuse existing MOVE deterministic scripts or local queues and perform **zero repository mutations**:

| # | Check | Command / Surface | Purpose |
| :--- | :--- | :--- | :--- |
| 1 | **Contract & Hygiene Check** | `py -3 -B scripts/verify_move_contracts.py --root . --strict` | Catch schema, registry parity, or secret-scan regressions |
| 2 | **Docs Staleness Audit** | `py -3 -B scripts/docs_staleness.py --catalog docs/catalog.yaml --root .` | Flag stale living docs against `docs/catalog.yaml` |
| 3 | **AI Bus Intake Peek** | `py -3 -B scripts/ai_bus.py intake-check --workspace-descriptor workspaces/descriptors/ivan-bezich.yaml --allow-unconfigured` | Surface pending remote or staged AI Bus items |
| 4 | **Ollama Cooldown Batch Triage** | Summarize `~/.gemini/ollama-jobs/queue.json` (`RUN_SUMMARY.md`) | Surface `done` / `failed` counts so failed jobs never go silent |
| 5 | **Quarantine Seal Audit Prep** | Read-only scan of `continuity/quarantine/` | Prepare pending-seal digest for daytime `harvest` review |

## 3. Morning Landing Spot & Template

Write one overwritten summary to **`workbench/outputs/MORNING_BRIEF.md`** (read manually or via Sync-Tower Artifacts):

```markdown
# Morning Brief

- **Run Timestamp:** YYYY-MM-DDTHH:MM:SSZ
- **Overall Status:** PASS | WARN | FAIL

| Check | Status | Summary / First Error |
| :--- | :--- | :--- |
| Contract & Hygiene Check | PASS / FAIL | ... |
| Docs Staleness Audit | PASS / WARN | ... |
| AI Bus Intake Peek | PASS / WARN | ... |
| Ollama Cooldown Batch Triage | PASS / WARN | done=N fail=N |
| Quarantine Seal Audit Prep | PASS / WARN | pending=N |

## Recommended Daytime Follow-ups
- ...
```

## 4. Night Manager Hard Boundaries (Pickup Hold & 5 Red Lines)

- **Strictly report-only:** Off-hours crons may write only to `workbench/outputs/MORNING_BRIEF.md` or existing runtime logs (`~/.gemini/ollama-jobs/`).
- **Zero repo mutations:** No source edits, worktree creation, `git commit`, `git merge`, or `git push`.
- **Zero protected writes:** Never write to `continuity/`, `governance/`, `capabilities/`, or `profile/`.
- **Zero secret / tier crossings:** Never access Tier-2 secrets or move `tier-1-*` data into `tier-0-public`.
- **No silent failures:** Every run must emit explicit `PASS` / `WARN` / `FAIL` status per check.
