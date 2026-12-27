---
name: lifecycle-gate-router
capability_id: cap-lifecycle-gate-router
description: "COREstream governance router for MOVE. Use when thinking through new ideas/tasks crossing CONCEIVE, ORGANIZE, RENDER, or EVOLVE to enforce Macro-Gates, Depth-2 cap, and privacy rules."
version: "0.2.6"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: core-lifecycle
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: hermes
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-11-30"
  source_agent: ivan-bezich
  source_tool: skill_manage
  context: core-stream-governance
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
metadata:
  hermes:
    tags: ['lifecycle-gate-router', 'core-stream', 'governance', 'gates', 'macro-gates']
    related_skills: ['concept-ideation', 'execution-blueprint-planner', 'implementation-guard', 'session-closeout-sync', 'devops-pod', 'deployment-operations', 'ux-ui-engineer']
---

# C.O.R.E. Cross-Phase Gate Router (lifecycle engine v1.1.3 — Governance Rules Human Gate Approval Authority–Data Classification & Per-Plane Isolation)

> **Canon SoT:** `C:\src\move\governance\core-lifecycle.md`  
> **Subsystem Ontology (`DEC-05`):** **C.O.R.E.** = System | **COREstream** = Session-Orchestrated Workflow Engine | **Ideation / Blueprint Planning / Implementation / Independent Verification** (Ideation / Blueprint Planning / Implementation / Independent Verification) = Depth-2 Fractal Subsystems | **S.E.E.D.** = Optional long-term idea incubator utilizing Ideation (invisible to roadmap until promoted)  
> **Telemetry Anchor (emit at phase/gate transitions only):** `[<HOLON> | <PHASE> | <GATE STATUS>]`

Prevents silent phase-crossing and enforces MOVE 2.1's **Fast-Track vs. Governed Proportionality**, **5 Red Lines** (`governed`), and **Fresh-Context Gate Boundaries** across all AI participants.

---

## 0. Fast-Track vs. Governed Proportionality

- **`fast-track` (`<= 5` files, reversible, 0 Red Lines):** Localized fixes touching zero Red Lines (no secrets, no privacy-tier crossings, no schema/contract breaks, no external spend/push, no core governance rewrites) skip Blueprint Planning / Gate-2 Blueprinting and execute directly in Implementation with deterministic script verification + `dec06_waiver`.
- **`governed` (5 Red Lines + Independent Implementation Review Independent Implementation Review):** All architectural, schema, multi-file, or Red-Line work runs the 4-phase C.O.R.E. loop autonomously within an approved goal, pausing only at the **5 Red Lines** (Scope/Spend, Profile/Destructive Ops, Secrets/Privacy, External Release/Push, Final Gate-4 Acceptance/Dispute).
- **New-Topic & Method Entry Gate:** On any newly introduced non-trivial topic mid-session, run `cap-davinci`'s **5-line Task-Arrival Card** (`Lead & Domain · Priority · Method Path · Must-Load Inputs · Lines Plan`) using [docs/operational/workflow-menu.md](../../../docs/operational/workflow-menu.md) (`BIND` / `SPIKE` / `DEFINE-FIRST`).

---

## 1. Phase Identification & Routing Table

| Active Work Type | C.O.R.E. Phase | Subsystem / Skill to Load | Default Agent(s) | Hard Exit Gate (HITL Required) |
| :--- | :--- | :--- | :--- | :--- |
| Thinking through a new idea, fuzzy flow, skill, script, app, or S.E.E.D. spark | **Phase 1: `CONCEIVE`** | Ideation *(in-session default; optional S.E.E.D. save-point)* → `concept-ideation` | Harness frontier reasoning model Frontier or local/private model local (`seed.py` deterministic script if S.E.E.D.) | **Gate 1:** Quantified Concept Brief (inline fast-track to Blueprint Planning **or** `seed.py promote` → `PROMOTION_BRIEF_<ID>.md`; or park in `seed-vault` without roadmap impact) |
| Scoping requirements, schemas, file touchlists, `OI-*` | **Phase 2: `ORGANIZE`** | Blueprint Planning → `execution-blueprint-planner` | Harness frontier reasoning model Architect; deterministic script schema checks | **Gate 2:** Validated Execution Blueprint (`move/docs/blueprints/BLUEPRINT_<ID>-<slug>.md`) signed off by Commander |
| Writing code, scripts, skills, or configs per blueprint | **Phase 3: `RENDER`** | Implementation → `implementation-guard` *(+ `devops-pod` / `ux-ui-engineer` / `deployment-operations` for apps, UI, or services)* | Primary Builder (mid-tier model/frontier reasoning model per harness) + `R0–R2` support | **Gate 3:** Built strictly to spec; deterministic script lint/tests/secret-scan green; live callers wired & post-build deployment/health check passed (no shelfware); `git diff --stat` |
| Auditing QA/privacy, committing, pushing, Notion, Harvest | **Phase 4: `EVOLVE`** | Independent Verification → `session-closeout-sync` | **Fresh** Independent Implementation Reviewer (Independent Implementation Review, distinct from Builder); deterministic script Exit-Seal | **Gate 4:** Fresh QA passed + deterministic script Exit-Seal (`mission_control_handoff.py`); async `cap-harvest` |

---

## 1.5 Skills-First Capability Check

Before declaring any tool, connector, or workflow unavailable—or defaulting to complex manual OAuth/CLI setup—perform a 30-second capability check:

1. **Check `capabilities/registry.yaml`** (plus personal workspace `skills/` when mounted) for an existing active capability covering the need.
2. **Inspect active harness tools, plugins, and MCP servers** and read the candidate skill's `SKILL.md` for prerequisites and exact commands.
3. **Verify live reachability** of any required local endpoint, CLI, or service before reporting readiness.
4. **Respect Rule #6 privacy tiers:** Never route `tier-1-personal-private` or `tier-2-secrets` workloads through free/logging web UIs or unapproved endpoints just because a connector is available.

---

## 1.6 Per-Phase Delegation Pre-Flight (Harness-Owned Model Routing + `config/delegation-scopes.yaml`)

Before starting any phase, check live supply (`local_owned -> always_free -> free -> payg_always_free -> trial_credit -> paid`; `tier-1-*` barred from free/logging endpoints) and delegate non-inline scopes instead of defaulting to paid parent-model credits:

| C.O.R.E. Phase | Abstract Scopes (`config/delegation-scopes.yaml`) | Inline vs. Delegate Rule |
| :--- | :--- | :--- |
| **Phase 1: `CONCEIVE`** | `triage`, `compression`, `bulk_synthesis` | **Delegate first** (`inline_allowed: false`) for framing summaries, inbox triage, and broad scans. |
| **Phase 2: `ORGANIZE`** | `deep_reasoning`, `drafting`, `bulk_synthesis` | **Delegate research/drafts**; Design Lead integrates trade-offs and locks the Blueprint. |
| **Phase 3: `RENDER`** | `coding` + `drafting` | `coding` inline allowed on approved harness; **delegate** boilerplate/tests/docstrings (`drafting`) and fan out 2+ disjoint slices via `cap-parallel-teamwork`. |
| **Phase 4: `EVOLVE`** | `compression` + fresh reviewer | **Delegate** log/diff distillation (`compression`); Independent Implementation Review **always** runs in a separate fresh session. |

If a harness lacks delegation tools or live free/local supply is unreachable, apply `inline_exemption` and tag outputs `[UNVERIFIED_INLINE]` for Independent Implementation Review.

---

## 2. Two-Tier Gate Policy, Depth-2 Cap & Fresh-Context Rule

1. **Macro-Gates 1–4 (`governed` mode):** Never cross `CONCEIVE → ORGANIZE`, `ORGANIZE → RENDER`, `RENDER → EVOLVE`, or `EVOLVE → Ship/Push` without explicit Commander sign-off (Human Gate Approval Authority, Human Gate Approval Authority; except `fast-track` patches, which require deterministic script verification + `dec06_waiver`). Inside an approved `governed` goal, execute autonomously within the 5 Red Lines.
2. **Adaptive Micro-Stations & Max Fractal Depth = 2:** Macro C.O.R.E. → 4 Micro-stations (`c→o→r→e`) only. Micro-stations **never** spawn sub-C.O.R.E. cycles. Inside `RENDER` and `EVOLVE`, fast-track deterministic deterministic script-verified micro-steps; pause on architecture ambiguity, destructive actions, or external writes.
3. **Independent Implementation Review Boundary:** Only the Gate artifact crosses Macro-Gates 1–4 (never raw chat transcripts). Independent Verification must execute in a fresh reviewer context separate from the Implementation builder.
4. **No Blind Sign-Offs (Show-Before-Gate):** Before requesting Commander sign-off at any Macro-Gate (1–4), the agent **must** either (a) render the Gate artifact inline (Gate 1: Concept Brief/Profile; Gate 2: Blueprint + touchlist; Gate 3: `git diff --stat` + checks; Gate 4: Fresh QA + Checkpoint Receipt), or (b) if large on disk, link the file + summarize it and explicitly offer *"Show full artifact before approving"* so Ivan can review, modify, or expand before locking.

---

## 2.5 Three-Way Mid-RENDER Escalation & Multi-Specialist Pods (Cap Depth, Expand Width)

- **Invariant:** `Max Fractal Depth = 2` remains strictly enforced. Parallel execution specialists inside `RENDER` (`FABRICATE`)—such as Backend, Frontend, or DevOps—resolve unknowns horizontally rather than spawning nested Depth-3+ `CONCEIVE → ORGANIZE → RENDER → EVOLVE` cycles.
- **3-Way Escalation Matrix:**

| Trigger Condition | Scope Impact | Required Routing Action | Governance Gate |
| :--- | :--- | :--- | :--- |
| **Case 1: Implementation Detail** *(CLI flag, YAML field, env var, or library syntax for a component already named in the signed Gate-2 Blueprint)* | Zero impact on signed Blueprint or Touchlist. | **Horizontal `GALILEO` Lookup:** Invoke `GALILEO` strictly read-only (Research Authority Boundary `return_report` permission only; zero filing/adoption), bounded by Anti-Rework Escalation Rule (Anti-Rework Escalation Rule: 2 failed attempts → mandatory `HALT`). Resume `FABRICATE` immediately. | None (covered by signed Macro-Gate 2). |
| **Case 2: Unresolved Design Choice for Current Project** *(alters stack, boundary, or contract in this project)* | Alters *this* project's Blueprint or Touchlist. | **Step Back to `ORGANIZE`:** `HALT` `FABRICATE` (write no unapproved files), invoke `GALILEO` horizontally for trade-offs, and return to `ORGANIZE` (Blueprint Planning) with options. | **Macro-Gate 2** approval required before resuming `RENDER`. |
| **Case 3: Missing Shared Prerequisite / Cross-Project Infra** *(crosses project boundaries; needs its own Touchlist & rollback boundary)* | Cross-project dependency outside this vertical. | **Spawn New Depth-1 Sibling Vertical:** `HALT` current vertical, transition parent via `mission_control_transition.py --event-type blocked` (`lane: "blocked"`, `gate_status: "HALTED"`, `depends_on: ["<new-vertical-id>"]`, `needs_ivan: true`), queue `<new-vertical-id>` in `backlog` / `S.E.E.D.` (Scope Protection, Scope Protection), and **stop for Human Gate Approval Authority** before initializing `<new-vertical-id>` at Depth 1 (`CONCEIVE`). | **Macro-Gate 1 & Macro-Gate 2** required on the new vertical; parent resumes only after sibling closes `EVOLVE / done`. |

- **Multi-Specialist `RENDER` Pod Guardrails:**
  1. **No Self-Authorized Exceptions (Human Gate Approval Authority, Human Gate Approval Authority):** Agents in `RENDER` may never treat an architectural gap as an inline fix; touching any file outside the signed Gate-2 Touchlist requires mandatory `HALT`.
  2. **Read-Only `GALILEO` Boundary:** When invoked from `RENDER`, `GALILEO` operates strictly under `return_report` (read-only verification/fact-gathering; no file edits, blueprint approvals, or vertical spawning).
  3. **Clean Handover State:** A paused vertical preserves its micro-station checkpoint and Touchlist lock under `lane: "blocked"` + `gate_status: "HALTED"` + `depends_on` until the blocking sibling reaches `EVOLVE / done`.

---

## 3. Canonical lifecycle engine State Contract & Blueprint Location

Any work item crossing a session or agent boundary carries this YAML header (stored in the Gate-1 Brief, canonical Gate-2 Blueprint at `C:\src\move\docs\blueprints\BLUEPRINT_<ID>-<slug>.md`, or Handoff Packet):

```yaml
corestream_state:
  item_id: "OI-XXX | SEED-XXX"
  phase: "CONCEIVE | ORGANIZE | RENDER | EVOLVE"
  subsystem: "COREspark | COREpulse | COREpump | COREpurify"
  gate_status: "IN_PROGRESS | AWAITING_GATE_1 | AWAITING_GATE_2 | AWAITING_GATE_3 | AWAITING_GATE_4 | HALTED | CLOSED"
  privacy_tier: "tier-0-public | tier-1-personal-private | tier-2-secrets"
  active_agent: "antigravity | chatgpt-plus | hermes | ollama-local | copilot-tier0 | claude-cowork | codex | unassigned"
  artifact_pointer: "<repo-relative path to Promotion Brief, Blueprint, or Diff/PR>"
  # Optional Independent Implementation Review (DEC-06) fresh-context provenance (validated by scriba when both are set):
  builder_session_id: "<optional COREpump builder session/conversation ID>"
  reviewer_session_id: "<optional COREpurify fresh reviewer session/conversation ID (!= builder_session_id)>"
```

---

## 4. Anti-Rework Escalation & Mandatory HALT Triggers

Trigger **`[HALT — Commander Input Required]`** immediately if any of these occur:
- **Runaway Phase-Skipping / Depth Violation:** Agent begins writing production code without a Gate-2 blueprint, attempts >2 fractal depth, or creates an unregistered Git repo under `C:\src\`.
- **Blueprint Mutation / Scope Creep:** New feature proposed mid-`ORGANIZE`, `RENDER`, or `EVOLVE`.
- **Anti-Rework Threshold:** **2 consecutive failed fix attempts** on local local/private model/mid-tier model → emit a compact `<2K` Handoff Packet to frontier reasoning model/Commander.
- **Privacy / Secret Violation:** Tier-2 secret in diff, Tier-1 data routed to free cloud / Copilot work-safe, or any attempt to push/mirror a `mode: private-vault` repo (`seed-vault`).

---

## 5. Scope Protection Sink

Whenever an unplanned idea surfaces during Phases 2–4, reject it from the active blueprint and capture it cleanly in the optional external `seed-vault` (if configured) so nothing is lost:
```powershell
python <SEED_PIPELINE_DIR>/scripts/seed.py --vault <SEED_VAULT_DIR> new "<idea title>" --spark sporadic --note "<1-2 line context>"
```
