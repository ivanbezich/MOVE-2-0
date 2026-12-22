# Overnight Worker Protocol — Audit & Proposed Diffs

Nothing has been written to the repo yet. Approve (or amend) and I'll scaffold exactly what's below.

## 1. Audit findings and conflicts

| # | Your proposal | What the repo actually has | Conflict / risk | Proposed adjustment |
|---|---|---|---|---|
| A | `.agent/skills/overnight-sync/SKILL.md` | No `.agent/` dir. All skills live in `capabilities/skills/<name>/SKILL.md` and are listed in `capabilities/registry.yaml`. `verify_move_contracts.py` **Check 8** enforces registry ↔ frontmatter parity (`name`, `capability_id`, `privacy_tier`). | A `.agent/` skill would sit outside the registry, be invisible to Hermes's skill discovery, and split the skill tree in two. | `capabilities/skills/overnight-sync/SKILL.md` + `cap-overnight-sync` registry entry. |
| B | `.agent/rules/overnight-handoff.md` | No `.agent/rules/`. Root `AGENTS.md` now has **10 constitutional rules** (Rule 9 = Interactive Next-Step Options; Rule 10 = Proactive Session Hygiene). | A rule file outside `AGENTS.md` won't load automatically, and appending another rule edits the constitution unnecessarily (proposed "Rule 9" number is also taken). | **Drop the `AGENTS.md` edit.** Keep the morning check as a lightweight trigger/hook in `core-gate-router` or `hermes-reconcile-sync` referencing `capabilities/skills/overnight-sync/SKILL.md`. |
| C | Diff `main..overnight-worker` | Default branch is **`master`**. There's also `feat/oi-move-maintenance-visualizer` (worktree at `.worktrees/oi-visualizer`). | `main` doesn't exist, so the diff would fail. | Use `master..overnight-worker` everywhere. The base branch is a parameter in the skill. |
| D | Isolated branch `overnight-worker` | `.worktrees/` is already the convention and is already in `.gitignore`. | **Report-only tasks don't need a worktree at all**, while code-edit tasks collide if Hermes runs `git checkout overnight-worker` in `C:\src\move`. | **Split into two lanes:** (1) **Report-Only Lane** uses an isolated queue/output dir `workbench/outputs/overnight/<YYYY-MM-DD>/` (zero worktree, zero repo mutation — validated in the `2026-12-22` run); (2) **Code-Edit Lane** runs **only** in `C:\src\move\.worktrees\overnight-worker` and never runs `checkout` in the main tree. |
| E | `OVERNIGHT_TASKS.md` / `MORNING_REPORT.md` at repo root | Constitution Rule 2: autonomous writes are allowed only under `workbench/{inbox,active,outputs}/`. `workbench/` is tracked. | Root files written by Hermes would break the write boundary and clutter the root. | Queue goes in `workbench/active/OVERNIGHT_TASKS.md`. Report goes in `workbench/outputs/MORNING_REPORT.md`. |
| F | Both files edited by both agents | — | If you append to the queue on `master` while Hermes ticks boxes on `overnight-worker`, every morning merge conflicts. | **One writer per file per branch.** The queue is written only on `master` (by me); Hermes reads it with `git show master:<path>`. The report is written only on `overnight-worker` (by Hermes); I read it with `git show overnight-worker:<path>`. I update queue statuses on `master` during `/morning-sync`. |
| G | "Ollama on localhost:11434" | Rule 5: MOVE prescribes no model, provider, or fallback chain. `config/routing.yaml` is forbidden. | Naming a model or endpoint in MOVE files would break Rule 5. | The protocol only defines **task-size budgets**. Model and endpoint choice stays in Hermes's own config. |
| H | `/queue-overnight`, `/morning-sync` slash commands | Antigravity skills are picked by their description. Custom slash commands aren't registered from `SKILL.md`. | Typing `/queue-overnight` works as a phrase the skill description matches, but it won't appear in the slash menu. | One skill with three modes: `queue-overnight` (me), `overnight-run` (Hermes), `morning-sync` (me). Each mode name is a trigger phrase in the description. |
| I | Report-only tasks such as dead-code audits | — | A local model deleting "dead" code unattended is risky. | `dead-code-audit` and `log-summary` are **report-only**: they write findings under `workbench/outputs/overnight/` and never delete or edit source. |
| J | — | `master` has an untracked file, `docs/blueprints/BLUEPRINT_OI-move-maintenance-visualizer.md`. | Hermes branches from **committed** `master` only, so uncommitted daytime work is never visible to it or touched by it. | Documented in the skill. Commit anything you want Hermes to see. |

**Scope note:** this is a small, bounded scaffold (5 files, no code). I'm treating it as a direct task rather than running the full COREpulse blueprint. Tell me if you want it gated anyway.

## 2. Proposed diffs

### 2.1 `AGENTS.md` (no edit proposed)

Dropped the earlier proposal to append "Rule 9" to `AGENTS.md` (`AGENTS.md` already has Rules 9 and 10). Instead, wire the morning check as a session-start trigger in `core-gate-router` or `hermes-reconcile-sync` pointing to `capabilities/skills/overnight-sync/SKILL.md`.

### 2.2 `capabilities/registry.yaml` (append entry)

```diff
+  - id: "cap-overnight-sync"
+    name: "overnight-sync"
+    status: "active"
+    path: "capabilities/skills/overnight-sync/SKILL.md"
+    privacy_tier: "tier-0-public"
```

### 2.3 `capabilities/skills/overnight-sync/SKILL.md` (new)

````markdown
---
name: overnight-sync
capability_id: cap-overnight-sync
description: >-
  File-based Overnight Worker Protocol. Use for "queue-overnight" / "/queue-overnight" (daytime agent packs bounded routine subtasks into workbench/active/OVERNIGHT_TASKS.md), "overnight-run" (Hermes executes the queue in the .worktrees/overnight-worker worktree on a local model), and "morning-sync" / "/morning-sync" (daytime agent reviews workbench/outputs/MORNING_REPORT.md and the master..overnight-worker diff, then merges approved commits).
version: "0.1.0"
author: antigravity
license: MIT
platforms: ['windows']
domain: delegation
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: draft
provenance:
  created_by: antigravity
  created_at: "2026-12-12"
  source_agent: antigravity
  context: overnight-worker-protocol
  imported_from: null
compatible_participants: ['antigravity', 'hermes', 'ivan-bezich', 'ollama-local']
tags: ['overnight', 'delegation', 'quota', 'worktree', 'batch']
related_skills: ['hermes-reconcile-sync', 'session-closeout-sync', 'core-render-worktree', 'scriba']
---

# Overnight Sync

Moves routine, bounded work from paid daytime quota to Hermes running overnight on a local model. Three modes. One writer per file per branch.

| File | Written by | Lane / Branch | Read by |
|---|---|---|---|
| `workbench/outputs/overnight/<YYYY-MM-DD>/queue/` | Daytime agent | Report-only (no worktree, no git mutation) | Local runner / Hermes |
| `workbench/outputs/overnight/<YYYY-MM-DD>/outputs/` | Local runner / Hermes | Report-only (no worktree, no git mutation) | Daytime fresh reviewer (DEC-06) |
| `workbench/active/OVERNIGHT_TASKS.md` | Daytime agent | Code-edit (`master` only) | Hermes, via `git show master:workbench/active/OVERNIGHT_TASKS.md` |
| `workbench/outputs/MORNING_REPORT.md` | Hermes | Code-edit (`overnight-worker` only) | Daytime agent, via `git show overnight-worker:workbench/outputs/MORNING_REPORT.md` |

Constants: `BASE=master`, `BRANCH=overnight-worker`, `WT=C:\src\move\.worktrees\overnight-worker` (code-edit lane only).
The harness owns model and endpoint selection (Rule 5). This skill sets size budgets only.

### Lessons from `2026-12-22` Isolated Report-Only Run
- **Report-only lane validated (`3/3 done`, zero paid credits, zero repo mutations).** Keep report-only batches out of `.worktrees/overnight-worker`.
- **DEC-06 fresh-reviewer check is mandatory.** Local models ran cleanly but missed real code paths (`continuity/receipts/` vs `receipts/`), missed receipt frontmatter gaps, and echoed stale rule numbers. Never auto-promote local outputs without verification.
- **Throughput & power baseline:** `qwen3-hermes:8b` ran at `5.7–5.9 tok/s` (~6–7 min/job), `deepseek-r1:14b` at `2.7 tok/s` (~10.5 min/job), with a 6h 10m gap between jobs 2 and 3 (sleep/suspend). Verify power/sleep policy and keep initial code-edit tasks tightly capped (≤ 1–2 files + mandatory automated R0 test gate).

## Size budget (Ollama-safe; every task must pass all of these)

- **Files:** ≤ 3 explicit repo-relative paths. No globs, no directories.
- **Size:** each target file ≤ 400 lines; total target content ≤ ~6k tokens (estimate: bytes ÷ 4).
- **Instruction:** ≤ 120 words, self-contained, with no reference to chat history.
- **Output:** edits stay inside the listed files. `report-only` tasks write only to `workbench/outputs/overnight/<ID>.md`.
- **Acceptance:** one R0 command (e.g. `python -m pytest scripts/test_x.py -q`) or an objective check.
- **Never queue:** cross-file refactors, API or schema changes, new dependencies, deletions, or anything touching `AGENTS.md`, `governance/`, `config/`, `capabilities/registry.yaml`, `continuity/`, `profile/`, `.github/`, secrets, or another repo or workspace.

Allowed types: `unit-tests`, `docstrings`, `formatting`, `log-summary` (report-only), `dead-code-audit` (report-only), `small-fix` (≤ 20 changed lines, one file).

## Mode 1: queue-overnight (daytime agent)

1. Pick unfinished subtasks from this session that are routine, non-urgent, and **committed** on `master` (uncommitted files are invisible to Hermes).
2. Split each one until it passes the size budget. If it can't pass, don't queue it; tell Ivan why.
3. Measure the target files (`(Get-Content <f>).Count`, file byte size) and record the token estimate.
4. Append one block per task under `## Queue` using the template in the file. ID format: `ON-YYYYMMDD-NN`. Status `[ ]`.
5. Show Ivan the appended blocks. Commit on `master` after he approves: `chore(overnight): queue ON-...`.

## Mode 2: overnight-run (Hermes)

1. **Preflight (abort and write the report if any step fails):**
   - If `WT` is missing: `git -C C:\src\move worktree add .worktrees/overnight-worker -B overnight-worker master`.
   - If `BRANCH` has commits not yet in `master` (`git log master..overnight-worker`), the previous night is unreviewed: **stop**. Don't stack nights.
   - Otherwise, reset to the latest base: `git -C $WT reset --hard master`.
   - Never run `checkout`, `reset`, or `commit` in `C:\src\move` itself.
2. Read the queue with `git show master:workbench/active/OVERNIGHT_TASKS.md`. Process `[ ]` tasks in ID order.
3. For each task:
   - Re-check the size budget against the files in `WT`. Over budget → SKIPPED.
   - Load only the listed files plus the instruction. Apply the edit in `WT`.
   - Verify edits are confined to the listed paths (`git -C $WT diff --name-only`). Out-of-scope edits → `git -C $WT checkout -- .` and FAILED.
   - Run the acceptance command in `WT`. On failure, revert and mark FAILED with the last 20 lines of output.
   - On pass, one commit per task: `overnight(ON-...): <type> <short summary>`.
4. Run `python scripts/verify_move_contracts.py --root $WT --strict`. If it fails, record that in the report. Don't try to fix it.
5. Overwrite `workbench/outputs/MORNING_REPORT.md` in `WT` using the template. Commit it as `overnight: morning report YYYY-MM-DD`.
6. **Never** merge, push, rebase `master`, edit the queue file, or touch anything outside `WT`.

## Mode 3: morning-sync (daytime agent)

1. `git -C C:\src\move log --oneline master..overnight-worker`. If empty, say "no overnight work" and stop.
2. Read `git show overnight-worker:workbench/outputs/MORNING_REPORT.md`. Summarize DONE, FAILED, and SKIPPED, plus any contract-check result.
3. For each DONE commit: `git show --stat <sha>`, then `git show <sha>`. Review the diff (DEC-06: the daytime agent is the fresh reviewer). Flag scope creep or low-quality output.
4. Present a merge plan to Ivan: cherry-pick the approved SHAs onto `master` (plus the report commit), or merge the whole branch if everything is clean. **Merge only after Ivan approves.**
5. After merging, on `master`: set queue statuses (`[x]` merged, `[!]` failed, `[-]` dropped), move closed blocks to `## Closed`, re-queue fixed or split failures, and run `verify_move_contracts.py --strict`.
6. Discarded commits stay on `overnight-worker` until the next preflight resets it. Tell Ivan before that happens.
````

### 2.4 `workbench/active/OVERNIGHT_TASKS.md` (new)

````markdown
# Overnight Task Queue

> Written only on `master` by the daytime agent. Hermes reads it via `git show master:workbench/active/OVERNIGHT_TASKS.md` and never edits it.
> Budget: ≤ 3 files, each ≤ 400 lines, ≤ ~6k tokens total, instruction ≤ 120 words, one acceptance command. Protocol: `capabilities/skills/overnight-sync/SKILL.md`.
> Status: `[ ]` queued · `[x]` merged · `[!]` failed · `[-]` dropped

## Queue

<!-- Template: copy one block per task
- [ ] **ON-YYYYMMDD-NN** · `type` · est ~N tokens
  - **Files:** `path/one.py` (L lines), `path/two.py` (L lines)
  - **Instruction:** <≤120 words, self-contained>
  - **Acceptance:** `<single R0 command or objective check>`
  - **Queued by:** antigravity · <session/date>
-->

## Closed
````

### 2.5 `workbench/outputs/MORNING_REPORT.md` (new)

````markdown
# Morning Report

> Written only by Hermes on `overnight-worker` and overwritten each night. Read via `git show overnight-worker:workbench/outputs/MORNING_REPORT.md`.

- **Night of:** YYYY-MM-DD
- **Base:** `master` @ `<sha>` → **Branch tip:** `overnight-worker` @ `<sha>`
- **Preflight:** OK | ABORTED (<reason>)
- **Contract check (`verify_move_contracts.py --strict`):** PASS | FAIL (<first error>)
- **Totals:** done N · failed N · skipped N · runtime ~Hh Mm

## Done
| Task | Commit | Files | Acceptance result | Notes |
|---|---|---|---|---|
| ON-YYYYMMDD-NN | `<sha>` | `path` | PASS | |

## Failed
| Task | Stage | Error (last lines) |
|---|---|---|

## Skipped
| Task | Reason (e.g. over budget, file missing, out-of-scope edit) |
|---|---|

## Report-only artifacts
- `workbench/outputs/overnight/ON-YYYYMMDD-NN.md` (<one-line summary>)
````

## 3. Verification after scaffolding

- `python scripts/verify_move_contracts.py --root C:\src\move --strict` must pass (Check 8 registry parity, secret scan).
- Commit on `master`: `feat(overnight): add cap-overnight-sync protocol, queue and report templates`.
- No worktree or branch is created now. Hermes creates `overnight-worker` on its first run.

## 4. Decisions needed

1. **Morning trigger location:** confirm dropping any `AGENTS.md` edit (Rules 9 and 10 already exist) and triggering `morning-sync` from `core-gate-router` / `hermes-reconcile-sync` instead.
2. **Two-lane separation & locations:** keep report-only batches in `workbench/outputs/overnight/<YYYY-MM-DD>/` (no worktree, validated `2026-12-22`) and reserve `.worktrees/overnight-worker` + `workbench/active/OVERNIGHT_TASKS.md` strictly for bounded code-edit runs.
3. **Code-edit readiness gate:** tune budgets against `2026-12-22` throughput (`2.7–5.9 tok/s`, ≤ 1–2 files + automated R0 test gate for v0.1) and check machine sleep settings before enabling the first dry-run code-edit task.
4. Should `hermes-reconcile-sync` call `overnight-run` automatically? I'd leave that out of this first version.
