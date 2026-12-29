# 1-Screen Workflow Menu (`Bind / Spike / Define-First`)

Pick the **method path** proportional to novelty and blast radius before starting any non-trivial task. Do **not** improvise outside a sandbox, and do **not** write a full workflow for run #1 of a novel task (**Rule of Three**).

## 1. Unified Lane × Method Lookup

Pick the **lane** (ceremony & sign-off) from [core-lifecycle.md](../../governance/core-lifecycle.md) and the **method path** (novelty & blast radius) below. Do **not** write a full workflow for run #1 of a novel task (**Rule of Three**).

| Lane | Typical Method Path | Sandbox / Review / Stop Point |
| :--- | :--- | :--- |
| **1. Express** (`fast-track`) | `BIND:Fast-Track` | Reversible `<= 2` non-contract files, `<= 3` turns. Quick check / `SCRIBA L1`. |
| **2. Hotfix** (`hotfix`) | `BIND:Fast-Track` | Rollback-first live fix + targeted test / `SCRIBA L1`. |
| **3. DAVINCI Takeover** (`fast-track`, **Mission Control only**) | `BIND:<workflow>` or `SPIKE` | Locked Spec/EPIC → team dispatch per sprint plan inside sandbox/staging → Spec/Blueprint + docs + live QA + **`SCRIBA L2`** + short Session Report → **stops at Sign-Off Gate** → Principal promotes to versioned beta (`SCRIBA L3`), closes, & harvests. *(Operations Takeover deferred until first real Operations project runs as a `SPIKE`.)* |
| **4. Governed** (`governed`) | `DEFINE-FIRST` | Full C.O.R.E. Blueprint + fresh Independent Review + Gate 4. |

### The 3 Method Paths

| Situation | Path | Upfront Contract | Improvisation? | What We Watch |
| :--- | :--- | :--- | :--- | :--- |
| Known / repeated work | **BIND** | Pick a workflow below and load its Must-Load Inputs | No skipping gates/inputs | Deviations (skipped/added steps + why) |
| Novel / uncharted work | **SPIKE** | 6-line **Experiment Contract** (below) | Yes, inside sandbox/branch | Actual path taken + misses |
| High-blast-radius / shared / irreversible | **DEFINE-FIRST** | Gate-2 Blueprint + rollback + verification approved first | No | Blueprint vs. Independent Review |

**Rule of Three (zero shelfware):** Run #1 = `SPIKE` (record trace) → Run #2 = draft Workflow Card in `workbench/active/` → Run #3 = promote to a canonical template via `cap-harvest`.

## 2. Live Canonical Workflows (`BIND`)

| Workflow | When to Pick It | Must-Load Inputs |
| :--- | :--- | :--- |
| **Session Lifecycle** (`session-start` → `reconcile` → `closeout` → `handoff`) | Starting, resuming, or closing a session | `continuity/pickup.yaml`, latest `HANDOFF_S-*.md`, `current-state.yaml` |
| **C.O.R.E. Governed** (`concept-ideation` → `execution-blueprint-planner` → `implementation-guard` → fresh review + `session-closeout-sync`) | Schema, governance, multi-file, or 5 Red Line changes | Item YAML, active Blueprint, `governance/core-lifecycle.md` |
| **Fast-Track** (Phase 3 direct + `R0` checks + waiver) | `<= 2` non-contract files, zero Red Lines, zero High-Blast-Radius Surfaces (see [core-lifecycle.md](../../governance/core-lifecycle.md)) | Target files + test/contract verifier |
| **DevOps Pod** (`cap-devops-pod` Gates A–D) | Apps, UIs, sidecars, launchers, deployable services | Approved Blueprint, `PRODUCT.md`, `DESIGN.md`, Brand Guide, core view parity |
| **GALILEO Research** (`cap-galileo`: `return_report` / `file_approved_finding` / `adopt_as_authoritative`) | Any research, source comparison, or external benchmark | `task_envelope.allowed_sources`, `governance/galileo-charter.md` |
| **Parallel Teamwork / Aside** (`cap-parallel-teamwork` / `cap-aside`) | 2+ disjoint workstreams/council lenses or tiny read-only side-question | Exact disjoint file/lens scope |
| **AI Bus / Routing Maintenance** (`cap-ai-bus-intake` / `cap-routing-maintenance`) | Async package intake or live model/quota drift checks | Active workspace descriptor / `resources.json` |

## 3. Known Gap Archetypes (Default to `SPIKE` Until Rule of Three)

- **Greenfield App / MVP Spike** (still load Brand Guide + `DESIGN.md` + core view parity invariants!)
- **Overnight Autonomous Branch Test** (worktree-isolated, pre-declared stop condition)
- **Emergency Hotfix** (rollback-first, post-hoc Independent Review)
- **Incident Recovery / Outage Diagnostics**
- **Data / Schema Migration** (dual-read compat + backup + rollback trigger)

## 4. 6-Line Experiment Contract (for `SPIKE`)

- **Goal:** *(one sentence)*
- **Sandbox / Branch:** *(isolated worktree or `workbench/active/` path)*
- **Box:** *(time or turn cap)*
- **Must-Check Invariants:** *(e.g. Brand Guide, tests, privacy tier, Red Lines)*
- **Stop Condition:** *(when to halt/pivot)*
- **Exit Artifact:** *(what proves done or teaches us)*

## 5. Planned-vs-Actual 3-Line Method Trace (Closeout / Handoff)

- **Method:** `BIND:<id>` | `SPIKE` | `DEFINE-FIRST:<ref>`
- **Deviations:** *(skipped or added steps + why, or `none`)*
- **Lesson:** *(one line for `cap-harvest`, only if something surprised us)*
