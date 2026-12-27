---
item_id: "OI-workflow-first-no-improvisation"
phase: "CONCEIVE -> ORGANIZE (Revised v0.2)"
gate_status: "AWAITING_GATE_2"
execution_mode: "governed"
privacy_tier: "tier-0-public"
accountable_role: "cap-davinci"
domain_lead: "cap-ai-systems-engineer"
baseline_sha: "db6d8ee"
created_at: "2026-12-27"
external_research_status: "VERIFIED (Rule 12 via GALILEO return_report web benchmark)"
---

# Phase 1–2 Design Brief (v0.2) — `OI-workflow-first-no-improvisation`

**Leads:** `cap-davinci` (`v0.3.4`) + `cap-ai-systems-engineer` (`v0.2.0`) · **External Research:** `cap-galileo` (`v2.1.1`, `return_report`)  
**Folded-in Inputs:**
- [FOLLOWUP_workflow_first_no_improvisation.md](file:///c:/src/move/workbench/inbox/FOLLOWUP_workflow_first_no_improvisation.md)
- [CONDUCTOR_BRIEF_workflow_first_and_delegation_points.md](file:///c:/src/move/workbench/active/CONDUCTOR_BRIEF_workflow_first_and_delegation_points.md) (`DP-1`..`DP-5` committed at `db6d8ee`)
- [HARVEST_S-091_new_topic_intake_domain_and_matrix.md](file:///c:/src/move/workbench/inbox/HARVEST_S-091_new_topic_intake_domain_and_matrix.md) *(unconfirmed Harvest candidate — proposed update-first delta)*
- **Principal Friction Critique (2026-12-27):** Rejected literal *"never improvise"* wording; added **Bind / Spike / Define-First + Rule of Three**, **unified 5-line Task-Arrival Card**, **Must-Load Inputs Gate**, **3-line Method Trace**, and the **Friction Critique Loop**.

---

## 1. Critique of the Literal Directive & Root-Cause Split

Literal quote: *"When no defined workflow exists, the first thing is to define a workflow — and do not improvise. We watch the method so we learn."*

Why the literal wording breaks down:
1. **Unknown Terrain Trap:** For novel prototypes/integrations, pre-writing a full workflow yields fiction or paralysis.
2. **Misdiagnosis of `exp/sync-tower-mvp`:** `C.O.R.E. Phases 1–2` and `devops-pod` already existed. The real failure was **skipping required inputs** (Brand Guide, `DESIGN.md`, core view parity) and having **no pre-flight done-criteria**.
3. **Improvisation ≠ Chaos:** Bounded experimentation inside a sandbox is how workflows get discovered. Unbounded, unrecorded improvisation is the real risk.
4. **Watching only the plan fails:** Without **planned-vs-actual** comparison, upfront workflow docs turn into checkbox theater.
5. **Run-#1 canonization causes shelfware:** Promoting a workflow before it repeats bloats `templates/` and `skills/`.

---

## 2. Revised Architecture (5 Cohesive Pieces)

### A. Method Control: **Bind, Spike, or Define-First** (+ Rule of Three)
| Situation | Path | Upfront Contract | Improvisation? | What We Watch |
| :--- | :--- | :--- | :--- | :--- |
| **Known / repeated** *(bug fix, feature, research, skill edit, closeout)* | **BIND** | Attach to an existing workflow from the 1-screen Workflow Menu and load its required inputs | **No** skipping required gates or inputs | **Deviations** (skipped/added steps + why) |
| **Novel / uncharted** *(first-time MVP, new integration, exploration)* | **SPIKE** | 6-line **Experiment Contract**: Goal · Sandbox/branch · Time/turn box · Must-check invariants · Stop condition · Exit artifact | **Yes — inside sandbox** | **Actual path taken** + what worked/missed |
| **High-blast-radius / shared / irreversible** *(governance, schemas, privacy, external push, multi-session)* | **DEFINE-FIRST** | Blueprint + verification + rollback approved **before** execution | **No** | Blueprint vs. Independent Review receipt |

- **Rule of Three (zero shelfware):** Run #1 = `SPIKE` (record trace) → Run #2 = draft Workflow Card in `workbench/active/` → Run #3 = promote to canonical template via Harvest.

### B. Unified **5-Line Task-Arrival Card** (replaces 4 stacked rituals)
Collapses **Rule 13** (Lead), **`HARVEST_S-091`** (Domain + Weighted Matrix), **`DP-2`** (Delegation), and **Method Control** into **one compact pre-flight card** on any non-trivial new task (skipped for quick read-only questions, `/aside`, or tiny `<= 2`-file typo/doc edits):
1. **Lead & Domain:** Design Dispatch owner (`cap-ai-systems-engineer` / `cap-business-org-architect` / `cap-solution-architect` / `cap-devops-pod`).
2. **Priority:** `Now / Pair / Park` *(weighted matrix `30/25/20/15/10%` only when competing with live backlog — materiality threshold)*.
3. **Method Path:** `BIND:<workflow-id>` | `SPIKE` | `DEFINE-FIRST:<ref>`.
4. **Must-Load Inputs:** the 2–4 docs/contracts to read **before** editing (e.g., `PRODUCT.md`, `DESIGN.md`, Brand Guide, schema).
5. **Lines Plan:** delegate vs. inline across reachable tiers (`local_owned -> always_free -> free -> paid`).

### C. **1-Screen Workflow Menu** (`docs/operational/workflow-menu.md`)
A concise (~30 lines) index of all live canonical MOVE workflows (Session lifecycle, C.O.R.E. Phases 1–4, Fast-Track, GALILEO research, `devops-pod`, `parallel-teamwork`, `ai-bus-intake`, `routing-maintenance`) plus known gap archetypes that default to `SPIKE` (greenfield MVP spike, overnight autonomous branch test, emergency hotfix, incident recovery, data migration).

### D. **Planned-vs-Actual 3-Line Method Trace** (Closeout / Handoff)
Recorded in closeout/handoff markdown (or existing telemetry); **`quarantine-seal.schema.json` remains unchanged for 1 cycle** to avoid breaking older harnesses (`additionalProperties: false`):
- `Method:` `BIND:<id>` | `SPIKE` | `DEFINE-FIRST:<ref>`
- `Deviations:` steps skipped or added *(or `none`)*
- `Lesson:` one line for Harvest *(if anything surprised us)*

### E. **Friction Critique Loop** (Always-On Reflex — In-Session + Harvest)
Whenever the Principal or an agent flags a **friction, rule miss, workaround, or proposed rule**:
1. **Critique the literal premise** — Don't patch verbatim; identify where the proposed rule breaks down, adds bloat, or misdiagnoses the symptom.
2. **Split the root cause** — (a) missing capability/workflow, (b) skipped existing workflow/input, (c) stacked ritual fatigue, or (d) flawed assumption/model quirk.
3. **Propose the minimal proportional fix** — Prefer tightening/merging an existing gate over adding a new doc, rule, or schema field.
4. **Surface hidden gaps** — State what the current brief/plan missed (inputs, observability, cross-harness drift, rollback).

Wired into:
- **`davinci/SKILL.md`** (in-session trigger: pause and run the 4 steps before patching or adopting a new rule).
- **`harvest/SKILL.md`** (post-session trigger: run on every correction/friction seal before proposing updates).

---

## 3. External Research (Rule 12) & Schema Decision
- **Industry convergence (2025–2026):** Guided determinism (workflows anchor edges, bounded autonomy inside validated contracts) beats unconstrained ReAct planning; avoid checkbox theater (rigid SOPs forced onto novel work).
- **Schema decision:** Defer `bound_workflow_id` / `dp_evaluations` on `config/schema/quarantine-seal.schema.json` for 1 release cycle until real handoffs prove field stability.
- **No-Shelfware Operationalization:** Every new block references `docs/operational/workflow-menu.md` directly and is verified with `verify_move_contracts.py --strict` + fresh Independent Review (`builder_session_id != reviewer_session_id`).
