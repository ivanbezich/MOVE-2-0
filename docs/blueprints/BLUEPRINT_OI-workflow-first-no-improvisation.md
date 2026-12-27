---
corestream_state:
  item_id: "OI-workflow-first-no-improvisation"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-workflow-first-no-improvisation.md"
  builder_session_id: "9d913684-de2d-43f8-8689-85e29daba51b"
  reviewer_session_id: "62bed2da-ed3c-45b2-b801-2855254a1f24"
execution_mode: "governed"
baseline_sha: "db6d8ee"
accountable_role: "cap-davinci"
domain_lead: "cap-ai-systems-engineer"
source_brief: "workbench/active/DESIGN_BRIEF_OI-workflow-first-no-improvisation.md"
research_ref: "workbench/active/DESIGN_BRIEF_OI-workflow-first-no-improvisation.md#3-external-research-rule-12--schema-decision"
spike_ref: "workbench/active/CONDUCTOR_BRIEF_workflow_first_and_delegation_points.md"
created_at: "2026-12-27"
---

# Gate-2 Execution Blueprint — `OI-workflow-first-no-improvisation`

## 1. Objective & Scope

Replace ad-hoc improvisation and stacked intake rituals with a lean, proportional governance loop across MOVE Common (`tier-0-public`):
1. **Method Control (`Bind / Spike / Define-First` + Rule of Three)** — replaces the literal *"never improvise"* wording.
2. **Unified 5-Line Task-Arrival Card** — collapses Rule 13 (Lead), `HARVEST_S-091` (Domain + Weighted Backlog Matrix with materiality threshold), `DP-2` (Delegation), and Method Path into one compact pre-flight card.
3. **1-Screen Workflow Menu** (`docs/operational/workflow-menu.md`) — single index of live workflows and gap archetypes that default to `SPIKE`.
4. **Must-Load Inputs Gate** (`devops-pod` Gate A) — blocks UI/code builds until `PRODUCT.md`, `DESIGN.md`, Brand Guide, and core view parity are loaded.
5. **Planned-vs-Actual 3-Line Method Trace** — recorded in closeout/handoff markdown (**schema change deferred** on `config/schema/quarantine-seal.schema.json` for 1 cycle).
6. **Friction Critique Loop (Always-On Reflex)** — 4-step critique triggered whenever the Principal or an agent flags friction, a correction, or a proposed rule (`davinci/SKILL.md` in-session + `harvest/SKILL.md` post-session).

## 2. Explicit Non-Goals (Deferred)
- **No** edits to `config/schema/quarantine-seal.schema.json` or `scripts/mission_control_handoff.py` (defer for 1 cycle to preserve cross-harness compatibility with `additionalProperties: false`).
- **No** new `.move/` state directory.
- **No** premature canonical templates for all 5 gap archetypes on run #1 (enforce **Rule of Three**; `workflow-menu.md` routes them to `SPIKE` first).
- **No** edits to `profile/`, secrets, or remote git push.

## 3. Exact Touchlist (6 Files — Reversible)

| # | File | Action | Planned Delta |
| :--- | :--- | :--- | :--- |
| 1 | `docs/operational/workflow-menu.md` | **Create** | ~35-line 1-screen Workflow Menu: live workflows (`BIND`), gap archetypes (`SPIKE` + Rule of Three), `DEFINE-FIRST` triggers, and 6-line Experiment Contract template. |
| 2 | `AGENTS.md` | **Edit** | Add concise **Rule 14: Bind / Spike / Define-First & Friction Critique Loop** (3–4 lines) + 1-line link under On-Demand Operational Conventions to `docs/operational/workflow-menu.md`. |
| 3 | `capabilities/skills/davinci/SKILL.md` | **Edit** | Bump `version: "0.3.5"`; replace stacked pre-flight notes with the unified **5-line Task-Arrival Card** (folding in `HARVEST_S-091` Domain + Weighted Matrix materiality threshold, `DP-2`, Method Path, Must-Load Inputs) + **Friction Critique Loop** (4 steps). Keep total length `<150 lines` (move detail to `docs/operational/workflow-menu.md` if tight). |
| 4 | `capabilities/skills/lifecycle-gate-router/SKILL.md` | **Edit** | Bump `version: "0.2.6"`; add 2-line cross-ref pointing mid-session new topics to the **5-line Task-Arrival Card** & **Workflow Menu**. |
| 5 | `capabilities/skills/devops-pod/references/stage-handoff-contracts.md` | **Edit** | Tighten **Gate A** to explicitly require `Method Path (BIND/SPIKE/DEFINE-FIRST)` + **Must-Load Inputs** (`PRODUCT.md`, `DESIGN.md`, Brand Guide, core view parity checklist for UI builds). |
| 6 | `capabilities/skills/harvest/SKILL.md` | **Edit** | Bump `version: "0.2.3"`; add **Friction Critique Loop** before proposing rule/skill edits + 3-line **Method Trace** check (`Method / Deviations / Lesson`) during seal triage. |

*(No `capabilities/registry.yaml` capability additions — version bumps only if mirrored in registry; verify via `verify_move_contracts.py --strict`.)*

## 4. Phase-3 Verification Plan (`R0` + Operationalization / No Shelfware)

1. `py -3 -B scripts/verify_move_contracts.py --root . --strict` — must PASS (zero broken links, frontmatter/registry parity, line limits, secret scan).
2. `py -3 -B scripts/compile_mission_control.py --root . --verify` — check snapshot hygiene.
3. Verify `davinci/SKILL.md` stays `<150 lines` (progressive-disclosure cap).
4. Verify all cross-references resolve (`workflow-menu.md` linked from `AGENTS.md`, `davinci/SKILL.md`, `lifecycle-gate-router/SKILL.md`, `devops-pod`).
5. Run **fresh Independent Review** (`builder_session_id != reviewer_session_id`) before Gate-4 closure.

## 5. Rollback Trigger & Recovery
- **Trigger:** Two consecutive valid tasks stall on the Task-Arrival Card or Friction Critique overhead visibly slows short sessions.
- **Recovery:** `git checkout -- <affected files>` / `git revert <commit_sha>` and delete `docs/operational/workflow-menu.md`. Zero schema or state migration involved.

## 6. Post-Completion State Updates (Phase 4)
- Mark `OI-workflow-first-no-improvisation` `done` with `RECEIPT_OI-workflow-first-no-improvisation.md` and fresh reviewer ID.
- Archive/mark `workbench/inbox/HARVEST_S-091_new_topic_intake_domain_and_matrix.md` and `workbench/inbox/FOLLOWUP_workflow_first_no_improvisation.md` as folded/promoted.
- Record the **3-line Method Trace** in the closeout handoff.
