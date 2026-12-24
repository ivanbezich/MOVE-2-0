---
ai_bus_stamp:
  schema_version: "1.0"
  producer: "gemini-web"
  timestamp_utc: "2026-12-24T05:35:00Z"
  privacy_tier: "tier-0-public"
  artifact_type: "kernel-rfc"
  status: "draft-pending-batch-1-ground-truth"
  owner: "ivan-bezich"
  target_harnesses: ["hermes", "antigravity"]
  source_doc: "https://docs.google.com/document/d/1uRn_5VPMOztXxUac4LgNun7WFacBTeIyTtim_5V9D3E/edit"
---

# MOVE AI OS Architectural Proposal: 4-Pillar Design & Assurance Core and DAVINCI Roster Synchronization

**Document Status:** Proposed Kernel & Roster RFC (Baseline v0.12 / MOVE 2.1.0 SOT-Aligned — Batches 2–5 DRAFT PENDING BATCH 1 GROUND TRUTH)  
**Author / Accountable Owner:** Ivan Bezich (`ivan-bezich`)  
**Target Harnesses:** Hermes (`hermes-agent`), Antigravity  
**Execution Posture:** `execution_mode: governed | strength: deep | autonomy: report_only` (until Ivan Macro-Gate approval)  
**Context Note:** Supersedes prior out-of-repo session state; designed for clean ground-up verification and execution inside the authoritative MOVE repository root.

---

## 1. Problem Statement & Architectural Diagnosis

An audit of the current MOVE AI OS specialist skill layer (`origin_project: portable-specialist-skills`) identified a structural asymmetry between MOVE's constitutional governance documents and its installed executable skills:

1. **Single-Architect Overloading (`cap-solution-architect` v0.2.0):** Currently, `solution-architect` is the sole installed architectural skill. While its mandate is properly scoped to project- and workspace-level technical design (**"Make the design defensible and the handoff testable"**), MOVE's core kernel laws (`ai-os-systems-engineering.md`) were stored inside `capabilities/skills/solution-architect/references/`. Consequently, MOVE lacks a dedicated custodian authorized to evolve OS-wide schemas (`work-item.schema.json`, `quarantine-seal.schema.json`), state/IPC engines (`mc_transition.py`, `mc_handoff.py`), constitutional laws (`LAW-*`, `009`, `DEC-06`, 5 Red Lines), and cross-harness adapters without conflating OS kernel engineering with field integrations.
2. **Missing Business & Organizational Architecture Skill (`cap-business-org-architect`):** In DAVINCI's **Primary Council of Experts and Elastic Roster** (Foundational Menu), the **Business & Org Architect (`what/who`)** seat is defined conceptually (**process and value-stream maps, ownership, role boundaries, organigram, human/vendor SOPs**), and `cap-solution-architect` explicitly defers nontechnical ownership and Venture G4b operational design to specialist seats. However, no portable `SKILL.md` exists for this role, forcing DAVINCI either to simulate it as an ungrounded analytical lens or to allow technical architects to improvise business rules.
3. **Missing Independent V&V & Governance Auditor Skill (`cap-vv-auditor`):** Both `cap-solution-architect` (Step 7: **"Separate authorship from fresh-context independent review"**) and DAVINCI's Operational Menu (**QA & Drift Auditor**: **"Independent DEC-06 checks where required, recurring friction, and cap-harvest quarantine audits"**) require a strictly read-only, fresh-context auditor. Without a dedicated `cap-vv-auditor` skill, pre-gate reviews and Stage 3.5 quarantine exit-seals (`continuity/quarantine/<session-id>.json`) lack a standardized `R0`-first verification protocol.
4. **Coordinator Roster Synchronization Gap (`davinci`):** DAVINCI's Foundational Menu, Operational Menu, `related_skills` metadata, and council binding rules must be explicitly synchronized with the expanded 4-pillar capability registry—and this synchronization itself should be executed as the first governed test of `cap-ai-systems-architect` + `cap-vv-auditor`.

---

## 2. Target Architecture: The 4-Pillar Design & Assurance Core

To prevent constitutional drift and enforce strict separation of duties, MOVE divides design and assurance authority across **four non-overlapping capabilities** coordinated by **DAVINCI**, supported by **GALILEO** (research and memory/resource staging), and governed at macro gates by **Ivan**.

### 2.1 Capability Matrix & Blast-Radius Boundaries

| Pillar | Capability ID | Skill Path | Blast Radius | Primary Mandate & Deliverable | Default `execution_hints` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **1. OS Kernel Architect** | `cap-ai-systems-architect` | `capabilities/skills/ai-systems-architect/SKILL.md` | **Global OS Kernel** (`00_GOVERNANCE/kernel/`, `config/schema/`, `scripts/`, `davinci` routing) | Authors and evolves MOVE constitutional laws (`LAW-*`, `009`, `DEC-06`, 5 Red Lines), core schemas, state/IPC contracts, and cross-harness primitives via Kernel RFCs. | `mode: governed`, `strength: deep`, `locality: any_approved`, `autonomy: report_only` |
| **2. Business & Org Architect** | `cap-business-org-architect` | `capabilities/skills/business-org-architect/SKILL.md` | **Initiative / Venture (`what/who`)** (`<active_workspace>/org-specs/`) | Designs value-stream maps, functional seats, organigrams, RACI/decision boundaries, escalation paths, and actor-agnostic human/vendor SOPs prior to automation. | `mode: governed`, `strength: standard`, `locality: any_approved`, `autonomy: report_only` |
| **3. Field Solution Architect** | `cap-solution-architect` (existing v0.2.0) | `capabilities/skills/solution-architect/SKILL.md` | **Single Workspace (`how/tech`)** (`<active_workspace>/blueprints/`) | Consumes shared OS kernel laws (read-only) and Org Specs to produce `009`-compliant, builder-ready `R0` technical blueprints and `resources.json` integration plans. | `mode: fast-track\|governed`, `strength: standard\|deep`, `locality: any_approved`, `autonomy: report_only` |
| **4. Independent V&V Auditor** | `cap-vv-auditor` | `capabilities/skills/vv-auditor/SKILL.md` | **Read-Only Cross-Repo (`DEC-06` Gate)** (`outbox/audits/`) | Executes fresh-context `DEC-06` design/RFC audits, runs deterministic `R0` scripts first (`verify_move_contracts.py`), verifies workspace isolation, and audits Stage 3.5 quarantine seals. | `mode: governed`, `strength: deep`, `locality: any_approved`, `autonomy: report_only` |

### 2.2 System Topology Diagram

```text
+-----------------------------------------------------------------------------------+
|                        IVAN (HITL / Macro Gate Authority)                         |
|         Holds C.O.R.E. Macro Gates, DEC-06 Waivers & Final Release Approval       |
+-----------------------------------------+-----------------------------------------+
                                          | Approves Gates
                                          v
+-----------------------------------------------------------------------------------+
|               DAVINCI (Coordinator / Primary Council & Elastic Roster)            |
|        Standing Research & Resource/Memory Partner: GALILEO (Read/Stage)          |
+---------------+-------------------------+-------------------------+---------------+
                |                         |                         |
     [OS Kernel Change]        [Venture / Workspace]       [Fresh-Context V&V]
                v                         v                         v
+-------------------------------+ +-----------------------+ +-----------------------+
|   cap-ai-systems-architect    | | cap-business-org-arch | |     cap-vv-auditor    |
|   (Kernel RFCs & Schemas)     | | (What/Who: SOPs/Org)  | | (DEC-06 & Seal V&V)   |
+---------------+---------------+ +-----------+-----------+ +-----------+-----------+
                |                             |                         |
                |                             v                         |
                |                 +-----------------------+             |
                |                 | cap-solution-architect|             |
                |                 | (How/Tech: R0 Design) |             |
                |                 +-----------+-----------+             |
                | Writes (Governed)           | Reads                   | Reads & Runs R0
                v                             v                         v
+-----------------------------------------------------------------------------------+
|   SHARED OS KERNEL (00_GOVERNANCE/kernel/ai-os-systems-engineering.md)            |
|   Core Schemas (config/schema/)  |  State Engine (scripts/mc_transition.py)       |
|   Quarantine Exit-Seals (continuity/quarantine/<session-id>.json)                 |
+-----------------------------------------------------------------------------------+
```

### 2.3 End-to-End Execution, Fresh-Context Audit & Harvest Lifecycle

```text
[1. Commission] ──► DAVINCI convenes minimal sufficient roster by blast radius:
                     • OS Laws / Schemas / IPC / Harness ──► cap-ai-systems-architect
                     • Org / Process / Roles / SOPs      ──► cap-business-org-architect
                     • Tech Stack / Data Flow / Tools    ──► cap-solution-architect
                     • Evidence / Claims / Staging       ──► galileo
                                                                │
[2. Draft]      ◄───────────────────────────────────────────────┘
   Emits declarative Kernel RFC, Org Spec, or R0 Blueprint
   (Strict read-only posture; zero production code or state mutation)
                                                                │
[3. DEC-06 Audit] ──► Spawn FRESH Hermes Subagent (cap-vv-auditor):
                       Step A: Verify session independence from author
                       Step B: Run R0 scripts (verify_move_contracts.py, schema check)
                       Step C: Audit 5 Red Lines, 009 hints, tier-1-* isolation
                       Step D: Emit signed verdict -> PASS | BLOCK
                                                                │
[4. Macro Gate] ──► Ivan reviews package + V&V Verdict ──► APPROVE
                                                                │
[5. Build & Seal] ─► Bounded Builder implements against approved blueprint ──►
                     scripts/mc_handoff.py writes immutable exit-seal to
                     continuity/quarantine/<session-id>.json (status: pending_audit)
                                                                │
[6. Harvest V&V] ──► Fresh cap-vv-auditor audits seal + git diff ──► VERIFIED
                     (Sequential consumption by cap-harvest)
```

---

## 3. Constitutional Invariants Preserved Across All Skills

Every new skill and refactor in this proposal enforces MOVE's non-negotiable engineering laws:

1. **`R0` Deterministic Enforcement Over Prompt Prose:** Any rule verifiable via Python scripts (`verify_move_contracts.py`, `mc_transition.py`, `compile_mission_control.py`), JSON Schema (`config/schema/*.schema.json`), or `git diff` boundary checks is enforced deterministically before LLM judgment.
2. **Lean `SKILL.md` (`<150` lines) with Progressive Disclosure:** Each `SKILL.md` stays strictly under 150 lines; detailed audit checklists, schema tables, and routing matrices live in `references/`.
3. **Single-Threaded State & Stage 3.5 Quarantine Seals:** All work-item mutations flow exclusively through `scripts/mc_transition.py` (lease + CAS + `idempotency_key` + `DEC-06` + `LAW-01`). Execution runs seal diffs (`start_sha..end_sha`, `touched_paths`, `execution_mode`, `harvest_status`) via `scripts/mc_handoff.py` into `continuity/quarantine/<session-id>.json`.
4. **`009` & `P-02` Model-Agnostic Abstraction (`execution_hints`):** Zero hardcoded model, provider, or endpoint names in skills, RFCs, or blueprints. All work items specify abstract `strength` (`r0_deterministic|light|standard|deep|frontier`), `locality` (`local_only|remote_private_tunneled|any_approved`), `scheduling` (`interactive|deferrable|cooldown_preferred`), and `autonomy` (`report_only|draft_patch|gated_interactive`).
5. **Hard Context Isolation (`DEC-06`):** In Hermes, `cap-vv-auditor` must always execute in a **newly spawned subagent context** separate from the session that authored the Kernel RFC, Org Spec, or Field Blueprint.
6. **Privacy & Workspace Isolation (`tier-0-public` vs. `tier-1-*`):** `tier-1-*` workspaces are barred from free/logging endpoints and never auto-include external/public registers without explicit authorization. Newly surfaced resources are staged via `scripts/resource_register.py stage` or routed to `davinci`, never silently promoted to `active`.

### 3.1 Runtime Guardrails & Anti-Fragmentation Rules

1. **Topology by Trust Boundary, Not Org Chart (Anti-Fragmentation):** Keep `cap-business-org-architect` (`what/who`) and `cap-solution-architect` (`how/tech`) as distinct capability lenses and artifact schemas, but only spawn separate agent contexts when crossing a trust or policy boundary (Kernel vs. Workspace, or Author vs. Auditor). For standard workspace design, execute `what/who` -> `how/tech` as staged artifacts inside a single bounded flow unless context size forces a split.
2. **Harness-Enforced Least Agency (No Repo-Only Security):** Treat `capabilities/registry.yaml` permission blocks (`read`, `write`, `terminal_r0_only`) as declarative metadata, not a security boundary. Enforce tool allowlists, read-only worktrees/mounts (for `cap-vv-auditor`), and write-path restrictions at the harness/OS runtime layer outside the repository.
3. **Raw-Artifact-Only Auditor Input (Anti-Transitive Trust):** When DAVINCI spawns `cap-vv-auditor`, pass only immutable repository coordinates (`base_sha`, `commit_range`, and repo-relative file paths)—never DAVINCI's prose summary or framing of what the RFC or blueprint "intends" to do.
4. **External Circuit Breakers & Escalation Exit States:** Enforce hard max-turn, max-retry, and wall-clock timeout caps outside the model at harness dispatch. All architectural skills must support an explicit `ESCALATE / ASK_IVAN` exit state rather than guessing when ground-truth inputs or constraints are missing.
5. **Deterministic Macro-Gate Diff Package (Anti-Consent Laundering):** Every Macro-Gate approval package presented to Ivan at Step 4 must include a script-generated `R0` diff summary (exact files touched, schema keys added/removed, and red-line grep output)—never an LLM-written executive summary alone.

---

## 4. Target Directory Layout

```text
<move-repo-root>/
├── 00_GOVERNANCE/
│   └── kernel/                                # (verify in Batch 1)
│       └── ai-os-systems-engineering.md       # Extracted from solution-architect (shared read-only law)
├── capabilities/
│   ├── registry.yaml                          # Registers all 4 pillars + davinci + galileo
│   └── skills/
│       ├── ai-systems-architect/
│       │   └── SKILL.md                       # NEW: cap-ai-systems-architect
│       ├── business-org-architect/
│       │   └── SKILL.md                       # NEW: cap-business-org-architect
│       ├── solution-architect/
│       │   ├── SKILL.md                       # UPDATED: points to 00_GOVERNANCE/kernel/
│       │   └── references/
│       │       ├── design-and-handoff.md      # Existing
│       │       └── roadmap-architecture.md    # Existing
│       ├── vv-auditor/
│       │   ├── SKILL.md                       # NEW: cap-vv-auditor
│       │   └── references/
│       │       └── dec06-audit-checklist.md   # NEW: R0 + Red-Line + Quarantine audit checklist
│       ├── davinci/                           # UPDATED in Batch 5 via Kernel RFC + DEC-06 audit
│       └── galileo/                           # Existing standing research & staging partner
├── config/
│   └── schema/
│       ├── work-item.schema.json              # Existing
│       └── quarantine-seal.schema.json        # Existing
├── continuity/
│   └── quarantine/                            # Stage 3.5 exit-seals audited by cap-vv-auditor
├── outbox/
│   ├── kernel-rfc/                            # (verify in Batch 1)
│   └── audits/                                # (verify in Batch 1)
└── scripts/
    ├── verify_move_contracts.py
    ├── mc_transition.py
    ├── mc_handoff.py
    ├── compile_mission_control.py
    └── resource_register.py
```

---

## 5. Complete Artifact Specifications (Ready for Installation)

### 5.1 Shared Kernel Reference: `00_GOVERNANCE/kernel/ai-os-systems-engineering.md`

*(Promoted verbatim from `capabilities/skills/solution-architect/references/ai-os-systems-engineering.md` to serve as MOVE's single constitutional engineering reference)*

```markdown
# AI-OS Systems Engineering Reference (MOVE Shared Kernel)

## 1. Runtime vs. Policy Enforcement
- **Prefer `R0` Deterministic Enforcement over Prompt Prose:** Whenever a rule can be checked by a script (`verify_move_contracts.py`, `compile_mission_control.py`, JSON Schema validation, unit tests), enforce it in Python/CI rather than relying on LLM memory.
- **Keep `SKILL.md` Lean (`<150 lines`):** Put deep reference tables, schemas, and checklists in `references/` (progressive disclosure).

## 2. State, IPC & Quarantine Contracts
- **Single-Threaded State Engine:** All work-item mutations flow through `scripts/mc_transition.py` (lease + CAS + `idempotency_key` + `DEC-06` + `LAW-01`). Derived views compile via `scripts/compile_mission_control.py`.
- **Stage 3.5 Quarantine Exit-Seal:** `scripts/mc_handoff.py` records immutable session diffs (`start_sha..end_sha`, `touched_paths`, `execution_mode`, `harvest_status`) in `continuity/quarantine/<session-id>.json` (`config/schema/quarantine-seal.schema.json`). Asynchronous `cap-harvest` consumes `pending_audit` seals sequentially against `git diff`.

## 3. `009`-Compliant Workload Sizing (`execution_hints`)
Never hardcode model, provider, or endpoint names in blueprints or work items (`009` & `P-02`). Tag work items/slices with abstract `execution_hints` (`config/schema/work-item.schema.json`):
- **`strength`:** `r0_deterministic | light | standard | deep | frontier` (reserve `deep` for `DEC-06` review/architecture; `frontier` for `LAW-04` escalations).
- **`locality`:** `local_only | remote_private_tunneled | any_approved` (`tier-1-*` barred from free/logging endpoints).
- **`scheduling`:** `interactive | deferrable | cooldown_preferred`.
- **`autonomy`:** `report_only | draft_patch | gated_interactive`.

## 4. Governance-Tax Pruning (Fast-Track vs. Governed)
- **`fast-track`:** `<= 5` files, reversible, zero 5 Red Lines -> skip `COREpulse`/Gate-2 Blueprint, execute with `R0` verification + `dec06_waiver`.
- **`governed`:** Architectural, schema, multi-file, or Red-Line work -> full Gate-2 Blueprint + 5 Red Lines + independent `DEC-06` review.
```

### 5.2 Skill 1: `capabilities/skills/ai-systems-architect/SKILL.md`

```markdown
---
name: ai-systems-architect
capability_id: cap-ai-systems-architect
description: "Use for MOVE OS kernel, schema, IPC, and cross-harness architecture."
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: ai-systems-architecture
privacy_tier: tier-0-public
dependencies: "MOVE governance baseline and R0 contract validators"
origin: hermes
maturity: draft
saying: "Protect the kernel invariants; let the field adapt."
compatible_participants: [hermes, antigravity, ivan-bezich]
origin_project: portable-specialist-skills
provenance:
  created_by: hermes
  source_agent: hermes-agent
  source_tool: skill_manage
  context: user-authorized-local-build-no-repository-promotion
metadata:
  hermes:
    tags: [kernel, ai-os, schemas, invariants, ipc]
    related_skills: [solution-architect, business-org-architect, vv-auditor, davinci, galileo]
---
# AI Systems Architect

## When to Use
Use when a proposed change touches MOVE's constitutional laws (`LAW-*`, `009`, `DEC-06`, 5 Red Lines), core schemas (`config/schema/`), state/IPC engine (`mc_transition.py`, `mc_handoff.py`), memory/quarantine lifecycles, coordinator routing contracts (`davinci`), or cross-harness portability (Hermes, Antigravity). Commissioned by Ivan or DAVINCI.

Do not activate for single-workspace project tech designs (`cap-solution-architect`) or business/org SOPs (`cap-business-org-architect`).

## Mandate and Authority
Author defensible Kernel RFCs, schema evolutions, and system-invariant specifications. Own kernel coherence, context budgets, and entropy control. Never implement production code, mutate `mc_transition.py` state directly, waive `DEC-06`, or approve macro gates. All kernel work defaults to `execution_mode: governed` and `strength: deep`.

## Procedure
1. **Verify Kernel Baseline:** Inspect current laws (`00_GOVERNANCE/kernel/ai-os-systems-engineering.md`), `config/schema/`, `capabilities/registry.yaml`, and `R0` scripts (`verify_move_contracts.py --help`). Separate verified facts from hypotheses.
2. **Assess Blast Radius & Invariants:** Identify affected schemas, state transitions, harness adapters, and backward-compatibility risks. Verify compliance with `LAW-01`, `LAW-04`, `P-02`, and `009` model-agnostic abstraction.
3. **Prefer `R0` Deterministic Enforcement:** Design every new invariant so it can be enforced by Python validators, JSON Schema, or CI checks rather than prompt prose.
4. **Author Kernel RFC Package:** Specify exact schema/contract diffs, migration/rollback path, affected `R0` test updates, `execution_hints`, and acceptance criteria.
5. **Submit for Fresh-Context `DEC-06` Audit:** Hand off the RFC to `cap-vv-auditor` in a clean context window, then present the RFC + audit verdict to DAVINCI and Ivan for macro-gate approval.
```

### 5.3 Skill 2: `capabilities/skills/business-org-architect/SKILL.md`

```markdown
---
name: business-org-architect
capability_id: cap-business-org-architect
description: "Use for business operations, value-stream mapping, org design, role boundaries, and SOPs."
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: business-and-org-architecture
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: hermes
maturity: draft
saying: "Clarify ownership and value flow before automating."
compatible_participants: [hermes, antigravity, ivan-bezich]
origin_project: portable-specialist-skills
provenance:
  created_by: hermes
  source_agent: hermes-agent
  source_tool: skill_manage
  context: user-authorized-local-build-no-repository-promotion
metadata:
  hermes:
    tags: [business-architecture, org-design, workflows, sop, value-stream]
    related_skills: [solution-architect, ai-systems-architect, vv-auditor, davinci, galileo]
---
# Business & Org Architect

## When to Use
Use during `CONCEIVE`, `ORGANIZE`, or Venture G4b when an initiative needs process/value-stream mapping, role boundaries, organigrams, decision rights, or human/vendor SOPs before technical architecture or automation is designed. Commissioned by Ivan or DAVINCI.

Do not activate for technical stack selection, schema design, or code implementation—hand off technology design to `cap-solution-architect` and OS kernel rules to `cap-ai-systems-architect`.

## Mandate and Authority
Own the `what/who` operational and organizational design: value streams, seat charters, RACI/authority boundaries, handoff rules, and actor-agnostic SOPs. Never select software stacks, write code, commit changes, invent legal/financial sign-off, or approve macro gates.

## Procedure
1. **Establish Operational Scope:** Confirm business outcome, stakeholders, constraints, workspace privacy tier, and whether the scope is foundational setup or ongoing operations. Separate verified operational facts from assumptions.
2. **Map Value Streams & Friction:** Document end-to-end workflows, inputs/outputs, bottlenecks, and manual vs. candidate-automated handoffs without prescribing specific software tools.
3. **Define Seats, Ownership & Escalation:** Specify functional seats, decision authority, human-in-the-loop (HITL) approval points, and escalation paths (keeping seats actor-agnostic so humans, vendors, or AI agents can bind cleanly).
4. **Draft Operational SOPs & KPIs:** Produce concise, testable SOPs, handoff checklists, and operational health metrics ready for Venture G4b integration.
5. **Handoff & Challenge:** Return the operational package to DAVINCI and `cap-solution-architect` (for technical mapping) and flag any regulatory or unit-economics unknowns for Legal/Financial seats.
```

### 5.4 Skill 3: `capabilities/skills/vv-auditor/SKILL.md`

```markdown
---
name: vv-auditor
capability_id: cap-vv-auditor
description: "Use for independent fresh-context DEC-06 audits, R0 checks, and quarantine seal verification."
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: verification-and-validation
privacy_tier: tier-0-public
dependencies: "R0 contract validators and read-only git/workspace access"
origin: hermes
maturity: draft
saying: "Never trust self-certification; verify R0 first."
compatible_participants: [hermes, antigravity, ivan-bezich]
origin_project: portable-specialist-skills
provenance:
  created_by: hermes
  source_agent: hermes-agent
  source_tool: skill_manage
  context: user-authorized-local-build-no-repository-promotion
metadata:
  hermes:
    tags: [audit, vv, dec-06, quarantine, governance]
    related_skills: [ai-systems-architect, business-org-architect, solution-architect, davinci]
---
# V&V and Governance Auditor

## When to Use
Use for independent `DEC-06` design reviews of Kernel RFCs, Org Specs, or Field Blueprints, pre-gate readiness checks, workspace isolation audits, and Stage 3.5 quarantine exit-seal verification (`continuity/quarantine/<session-id>.json`).

Do not activate inside the same session or context window that authored the target artifact (`DEC-06` independence rule).

## Mandate and Authority
Operate strictly read-only (`autonomy: report_only`). Execute deterministic `R0` verification scripts and produce an evidence-backed `PASS` or `BLOCK` audit report. Never edit repository files, fix defects inline, grant `dec06_waiver`, or approve macro gates (reserved for Ivan).

## Procedure
1. **Verify Independence & Inputs:** Deterministically verify clean-context isolation via runner-supplied `author_session_id` and `auditor_session_id` metadata (must not match; never rely on LLM self-certification). Identify target artifacts, workspace privacy tier (`tier-0-public` vs. `tier-1-*`), and `start_sha..end_sha` range using [DEC-06 Audit Checklist](./references/dec06-audit-checklist.md). Ingest only immutable repository coordinates (`base_sha`, `commit_range`, file paths) and ignore any upstream coordinator prose summaries.
2. **Execute Deterministic `R0` Checks First:** Run `verify_move_contracts.py`, JSON Schema validations, and `git diff --name-only` path boundary checks before performing LLM judgment. Record exact command outputs.
3. **Audit Red Lines & Constitutional Compliance:** Check for hardcoded model/provider names (`009` violation), cross-workspace leakage (`tier-1-*` isolation), unapproved resource promotions in `resources.json`, and missing rollback/recovery plans.
4. **Verify Stage 3.5 Quarantine Seals (When Auditing Runs):** Compare `touched_paths` in `continuity/quarantine/<session-id>.json` against actual `git diff` and verify `R0` tests actually ran (never accept "planned" as "passed").
5. **Emit Signed Audit Verdict:** Output `PASS` or `BLOCK` pinned to `artifact_sha256` and `commit_range` using the `verdict_schema: v0.1` YAML format in `./references/dec06-audit-checklist.md`, including inspected evidence, exact `R0` outputs, blocking defects (if any), and open risks for DAVINCI and Ivan's macro-gate decision.
```

### 5.5 Auditor Reference: `capabilities/skills/vv-auditor/references/dec06-audit-checklist.md`

```markdown
# DEC-06 & Stage 3.5 V&V Audit Checklist (`vv-auditor`)

## 1. Pre-Audit Independence Gate (`DEC-06`)
- [ ] Deterministically verify clean-context isolation: confirm `auditor_session_id != author_session_id` from runner/harness-supplied metadata.
- [ ] Verify target artifact paths, workspace `privacy_tier` (`tier-0-public` vs. `tier-1-*`), and `start_sha..end_sha` commit range are explicitly declared.

## 2. Deterministic `R0` Gate (Run Before LLM Judgment)
- [ ] Run `scripts/verify_move_contracts.py` and capture exact exit code and stdout/stderr.
- [ ] Validate any modified JSON/YAML files against `config/schema/*.schema.json`.
- [ ] Run `git diff --name-only <start_sha>..<end_sha>` and verify zero out-of-scope file mutations.
- [ ] Deterministically verify `009` / `P-02` model-agnosticism (denylist/regex check for hardcoded model, provider, or endpoint names) and confirm kernel RFC sessions only wrote to `outbox/kernel-rfc/`.

## 3. Constitutional & 5 Red Lines Audit
- [ ] **`009` / `P-02` Model Agnosticism:** Zero hardcoded model, provider, or endpoint names in blueprints, RFCs, or work items (only abstract `execution_hints`).
- [ ] **Workspace & Privacy Isolation:** Zero cross-workspace variable leakage; `tier-1-*` workspaces never auto-include external/public registers or unapproved cloud endpoints.
- [ ] **Resource Register Hygiene:** Any newly surfaced tool/resource is `staged` (`scripts/resource_register.py stage`), never silently promoted to `active`.
- [ ] **Reversibility & Blast Radius:** `fast-track` (`<= 5` files, reversible, zero Red Lines) vs. `governed` classification matches actual diff size and risk.
- [ ] **No Fake Verification:** Tests or `R0` checks not actually executed are labeled `planned`, never `passed`.

## 4. Stage 3.5 Quarantine Exit-Seal Check (When Auditing Execution Runs)
- [ ] Inspect `continuity/quarantine/<session-id>.json` against `config/schema/quarantine-seal.schema.json`.
- [ ] Confirm `touched_paths` matches `git diff --name-only` exactly.
- [ ] Confirm `harvest_status` is ready for sequential `cap-harvest` ingestion without dual-write conflicts.

## 5. Verdict Format
```yaml
verdict_schema: v0.1
audit_id: "audit-<YYYYMMDD>-<short-id>"
audit_stage: "design_rfc | quarantine_seal"
base_sha: "<repo HEAD sha at audit start>"
target_artifact: "<repo-relative path or RFC id>"
artifact_sha256:
  "<repo-relative-path-1>": "<sha256>"
commit_range: "<start_sha>..<end_sha>"
privacy_tier: "tier-0-public | tier-1-*"
author_session_id: "<session-id>"
auditor_session_id: "<must differ from author_session_id>"
r0_commands:
  - cmd: "python scripts/verify_move_contracts.py"
    exit_code: 0
    summary: "<verbatim stdout/stderr tail>"
verdict: "PASS | BLOCK"
blocking_defects: []   # Must be empty for PASS; format: {file, line, law_id, reason}
non_blocking_risks: []
```
```

**`R0` Note:** To avoid prompt-prose drift, promote this schema to `config/schema/audit-verdict.schema.json` with a `verify_move_contracts.py` hook once Batch 1 confirms repo schema conventions.

### 5.6 Refactor Target: `capabilities/skills/solution-architect/SKILL.md` (Targeted Update)

Update two lines in `capabilities/skills/solution-architect/SKILL.md` (preserving all existing v0.2.0 rules verbatim):

1. **Frontmatter `related_skills`:** Update `[davinci, galileo]` → `[ai-systems-architect, business-org-architect, vv-auditor, davinci, galileo]`.
2. **Step 6 Reference Pointer:** Update `./references/ai-os-systems-engineering.md` → `../../../00_GOVERNANCE/kernel/ai-os-systems-engineering.md` (read-only shared kernel reference), and note `cap-business-org-architect` as the upstream owner of `what/who` operational designs.

### 5.7 Registry Additions: `capabilities/registry.yaml`

*(Schema-aligned entries to add alongside `cap-solution-architect`, `davinci`, and `galileo`)*

```yaml
  - capability_id: cap-ai-systems-architect
    skill_path: capabilities/skills/ai-systems-architect/SKILL.md
    domain: ai-systems-architecture
    blast_radius: global_kernel
    privacy_tier: tier-0-public
    execution_hints:
      execution_mode: governed
      strength: deep
      locality: any_approved
      autonomy: report_only
    permissions:
      read: ["00_GOVERNANCE/", "config/schema/", "capabilities/", "scripts/"]
      write: ["outbox/kernel-rfc/"]

  - capability_id: cap-business-org-architect
    skill_path: capabilities/skills/business-org-architect/SKILL.md
    domain: business-and-org-architecture
    blast_radius: workspace
    privacy_tier: tier-0-public
    execution_hints:
      execution_mode: governed
      strength: standard
      locality: any_approved
      autonomy: report_only
    permissions:
      read: ["00_GOVERNANCE/kernel/", "capabilities/", "<active_workspace>/"]
      write: ["<active_workspace>/org-specs/"]

  - capability_id: cap-vv-auditor
    skill_path: capabilities/skills/vv-auditor/SKILL.md
    domain: verification-and-validation
    blast_radius: read_only_cross_repo
    privacy_tier: tier-0-public
    requires_fresh_context: true
    execution_hints:
      execution_mode: governed
      strength: deep
      locality: any_approved
      autonomy: report_only
    permissions:
      read: ["*"]
      write: ["outbox/audits/"]
      terminal_r0_only: ["scripts/verify_move_contracts.py", "git diff", "git status"]
```

### 5.8 DAVINCI Elastic Roster Synchronization Patch (Batch 5 Target)

Once `cap-ai-systems-architect` is installed, it will audit DAVINCI and propose the following Kernel RFC patch to DAVINCI's **Primary Council of Experts and Elastic Roster**:

```markdown
## Foundational menu: establish or change the system
| Seat | Mandate and deliverable |
|---|---|
| AI Systems Architect — kernel/OS (`cap-ai-systems-architect`) | MOVE constitutional laws (`LAW-*`, `009`, `DEC-06`), core schemas, IPC/quarantine contracts, and cross-harness primitives; governed kernel RFCs only |
| Business & Org Architect — what/who (`cap-business-org-architect`) | Process and value-stream maps, ownership, role boundaries, organigram, actor-agnostic human/vendor SOPs |
| Solution Architect — how/technology (`cap-solution-architect`) | Project/venture technical architecture, data flows, automation design, tool environment and `R0` blueprint; separate from DAVINCI |
| Builder — implementation | Working artifacts, code/configuration and tested integrations against approved designs |
| V&V & Drift Auditor — assurance/gates (`cap-vv-auditor`) | Fresh-context `DEC-06` design/blueprint audits, `R0` contract checks, workspace isolation verification, and Stage 3.5 quarantine seal audits |
| Legal, Risk & Compliance — when needed | Jurisdiction-specific legal/permit/compliance analysis and risk register; qualified human review where required |
| Financial & Unit Economics — when needed | Evidence-backed setup budget, cost/revenue assumptions, unit economics and financial risks |
| Dynamic Domain SME — when needed | Vertical rules, standards, benchmarks and failure modes within demonstrated expertise |

## Operational menu: run the accepted system (MOVE 2.1 `ONGOING` Holons)
| Seat | Recurring responsibility/evidence |
|---|---|
| `subsystem-manager` (`SUBSYSTEM_MANAGER.md`) | Owns accepted `project` or `organization` holon continuity, operations pulse, KPI scorecards, and typed A2A upgrade requests to DAVINCI |
| Delivery & Fulfillment | Dispatch, fulfillment logs, quality/SLA checks |
| Stakeholder & Client Communications | Intake/tickets, onboarding and authorized communications |
| Financial Controller | Cash flow, payables/receivables, budget variance and invoice controls |
| V&V & Drift Auditor (`cap-vv-auditor`) | Independent fresh-context `DEC-06` checks where required, `R0` contract verification, recurring friction, and `cap-harvest` quarantine audits |

## Binding, deliberation and remount (Rule 2a Addition)
2a. **Kernel vs. Org vs. Field & Fresh-Context V&V Binding:** Bind `cap-ai-systems-architect` whenever a proposal alters MOVE OS schemas, laws, or IPC contracts; bind `cap-business-org-architect` for `what/who` workflows, ownership, and SOPs; bind `cap-solution-architect` for `how/tech` workspace designs. Never bind the authoring session to `V&V & Drift Auditor` (`cap-vv-auditor`)—always bind `cap-vv-auditor` in a fresh, read-only context window.
```

---

## 6. Ground-Up Execution Roadmap & Batched Tracker

Because this execution starts fresh inside the authoritative MOVE repository root, **Batch 1** performs full read-only ground-truth verification before any file writes occur.

- **Bootstrap Rule (Batches 2–4):** Because `cap-vv-auditor` cannot audit its own installation before it exists, Ivan + deterministic `scripts/verify_move_contracts.py` (and/or existing `cap-system-evaluator` if confirmed in Batch 1) hold `DEC-06` verification for Batches 2–4; `cap-vv-auditor` takes over live at Batch 5.
- **Mission Control Anchor (`OI-*`):** Before executing Batch 2, anchor this refactor to a tracked `OI-*` work item (either registering a new work item or linking to an existing backlog item such as `OI-seven-layer-ai-os-concern`, based on Batch 1's `mc_transition.py` inspection).

### Batch 1: In-Repo Ground-Truth Discovery & Verification (Read-Only)
- [ ] **B1.1 — Verify Repository Root & Paths:** Confirm current working directory is the MOVE repository root and verify exact paths for `00_GOVERNANCE/`, `config/schema/`, `scripts/`, `continuity/quarantine/`, and `capabilities/skills/`.
- [ ] **B1.2 — Verify Existing Skills State:** Check whether any files from prior attempts exist in `capabilities/skills/ai-systems-architect/`, `capabilities/skills/business-org-architect/`, or `capabilities/skills/vv-auditor/`, and verify `capabilities/skills/solution-architect/` contents.
- [ ] **B1.3 — Verify `R0` CLI Flags:** Run `--help` on `scripts/verify_move_contracts.py`, `scripts/mc_transition.py`, `scripts/mc_handoff.py`, `scripts/compile_mission_control.py`, and `scripts/resource_register.py` to record exact flags and exit codes.
- [ ] **B1.4 — Inspect Registry & Coordinator Files:** Read `capabilities/registry.yaml`, `davinci` skill/roster files, and `galileo` contract to capture exact schema structure and any hardcoded roster references.
- [ ] **B1.5 — Audit Overlapping Live Capabilities (SOT De-Duplication Check):** Inspect `SKILL.md` frontmatter and mandates for the 7 potentially overlapping active capabilities in `MOVE_CORE_DIGEST.md` (`cap-core-render-verify`, `cap-security-audit`, `cap-precanon-vet`, `cap-system-evaluator`, `cap-product-manager`, `cap-systems-analyst`, `cap-author-skill`) to confirm whether each proposed pillar should be created new, delegated/wrapped, or merged into an existing skill.
- [ ] **B1.6 — Verify Harness Session-ID Mechanics & `OI-*` Registration Path:** Verify whether Hermes and Antigravity expose immutable runner-supplied session IDs (for non-spoofable `DEC-06` independence), verify exact paths for `00_GOVERNANCE/kernel/`, `outbox/kernel-rfc/`, `outbox/audits/`, and `capabilities/registry.yaml`, confirm whether `scripts/mc_transition.py` supports creating new `OI-*` work items or requires a separate registration path, and verify whether Hermes/Antigravity can enforce per-subagent tool allowlists, read-only mounts, and max-turn/retry circuit breakers at the runtime layer outside the repo.
- [ ] **B1.7 — Gate 1 Report:** Present verified path map, CLI outputs, and any discrepancies to Ivan before writing or modifying files.

### Batch 2: Kernel Extraction & `cap-solution-architect` Refactor (DRAFT — PENDING BATCH 1 GROUND TRUTH)
- [ ] **B2.1 — Promote Shared Kernel Reference:** Create `00_GOVERNANCE/kernel/ai-os-systems-engineering.md` (Section 5.1) and remove/replace the local copy inside `capabilities/skills/solution-architect/references/` per repository conventions.
- [ ] **B2.2 — Update `cap-solution-architect`:** Apply Section 5.6 updates to `capabilities/skills/solution-architect/SKILL.md` (`related_skills` and Step 6 kernel pointer).
- [ ] **B2.3 — Run `R0` Contract Check:** Execute `scripts/verify_move_contracts.py` to confirm zero broken links or contract errors.

### Batch 3: Install the 3 New Specialist Skills & Audit Checklist (DRAFT — PENDING BATCH 1 GROUND TRUTH)
- [ ] **B3.1 — Install `cap-ai-systems-architect`:** Write `capabilities/skills/ai-systems-architect/SKILL.md` (Section 5.2, `<150` lines).
- [ ] **B3.2 — Install `cap-business-org-architect`:** Write `capabilities/skills/business-org-architect/SKILL.md` (Section 5.3, `<150` lines).
- [ ] **B3.3 — Install `cap-vv-auditor` & Checklist:** Write `capabilities/skills/vv-auditor/SKILL.md` (Section 5.4, `<150` lines) and `capabilities/skills/vv-auditor/references/dec06-audit-checklist.md` (Section 5.5).

### Batch 4: Capability Registry Integration (DRAFT — PENDING BATCH 1 GROUND TRUTH)
- [ ] **B4.1 — Register Capabilities:** Add `cap-ai-systems-architect`, `cap-business-org-architect`, and `cap-vv-auditor` to `capabilities/registry.yaml` (Section 5.7), matching verified schema conventions.
- [ ] **B4.2 — Validate Registry:** Run `scripts/verify_move_contracts.py` to verify schema and registry compliance.

### Batch 5: First Live Smoke Test — `cap-ai-systems-architect` Audits & Updates DAVINCI (DRAFT — PENDING BATCH 1 GROUND TRUTH)
- [ ] **B5.1 — Commission Kernel Audit of DAVINCI:** Invoke `cap-ai-systems-architect` (`governed` mode, `strength: deep`) to inspect `davinci` and its Primary Council / Elastic Roster against the 4-pillar architecture.
- [ ] **B5.2 — Emit DAVINCI Sync RFC / Patch:** Draft exact diffs for DAVINCI's Foundational Menu, Operational Menu, `related_skills`, and Binding Rule 2a (Section 5.8).
- [ ] **B5.3 — Fresh-Context `DEC-06` Audit:** Spawn a **new, isolated Hermes subagent** running `cap-vv-auditor` to audit the DAVINCI patch and run `scripts/verify_move_contracts.py`.
- [ ] **B5.4 — Macro Gate & 4-Scenario Triage Dry-Run:** Present RFC + V&V `PASS` verdict to Ivan. After approval and application, test DAVINCI's routing across 4 prompts:
  1. **OS schema/IPC change** → routes to `cap-ai-systems-architect`
  2. **Org workflow/SOP design** → routes to `cap-business-org-architect`
  3. **Workspace tech integration** → routes to `cap-solution-architect`
  4. **Pre-gate review / quarantine seal** → spawns fresh-context `cap-vv-auditor`

---

## 7. Ready-to-Use Hermes Prompts (Run Inside Repo Root)

### Prompt A: Kick Off Batch 1 (In-Repo Ground-Truth Verification)

```text
Verify you are operating inside the authoritative MOVE repository root (`pwd` and `git status`).
Execute Batch 1 (Read-Only Ground-Truth Discovery) of the MOVE 4-Pillar Proposal:
1. Verify exact directory paths for `00_GOVERNANCE/` (and `00_GOVERNANCE/kernel/`), `config/schema/`, `scripts/`, `continuity/quarantine/`, `outbox/` (`kernel-rfc/`, `audits/`), `capabilities/registry.yaml`, and `capabilities/skills/`.
2. Check if any files exist under `capabilities/skills/ai-systems-architect/`, `capabilities/skills/business-org-architect/`, or `capabilities/skills/vv-auditor/`, and verify `capabilities/skills/solution-architect/` contents.
3. Run `--help` on `scripts/verify_move_contracts.py`, `scripts/mc_transition.py`, `scripts/mc_handoff.py`, `scripts/compile_mission_control.py`, and `scripts/resource_register.py` (specifically noting how new `OI-*` work items are created/registered).
4. Inspect `capabilities/registry.yaml`, `capabilities/skills/davinci/` roster files, and `capabilities/skills/galileo/` contract.
5. Read the frontmatter and mandates of the 7 potentially overlapping active skills (`core-render-verify`, `security-audit`, `precanon-vet`, `system-evaluator`, `product-manager`, `systems-analyst`, `author-skill`) and report any overlap with the 3 proposed pillars.
6. Check how Hermes (and Antigravity, if adapter docs exist) exposes session IDs to subagents so we know whether `auditor_session_id != author_session_id` can be enforced deterministically without prompt spoofing. Also verify whether Hermes/Antigravity supports harness-enforced per-subagent tool allowlists, read-only mounts, and max-turn/retry circuit breakers outside the repo.
7. Do NOT write or modify any files yet. Return the complete Gate 1 Verification Report for Ivan's approval.
```

### Prompt B: Kick Off Batch 5 (Once Batches 2–4 Pass R0)

```text
Load `cap-ai-systems-architect` in `governed` mode (`strength: deep`).

Commission:
1. Inspect `capabilities/skills/davinci/SKILL.md`, its Primary Council / Elastic Roster documentation, and `capabilities/registry.yaml`.
2. Identify every place where DAVINCI's roster, `related_skills`, or council binding rules are missing `cap-ai-systems-architect` (kernel/OS), `cap-business-org-architect` (what/who org & SOPs), or `cap-vv-auditor` (fresh-context DEC-06 & quarantine seal audits).
3. Draft a Kernel RFC / Patch Spec that:
   - Adds `AI Systems Architect`, `Business & Org Architect`, and `V&V & Drift Auditor` to DAVINCI's Foundational Menu with explicit capability IDs.
   - Aligns the Operational Menu's audit seat to `cap-vv-auditor`.
   - Adds Binding Rule 2a enforcing blast-radius routing (Kernel vs. Org vs. Field) and mandatory fresh-context isolation for `cap-vv-auditor` (`DEC-06`).
   - Updates `davinci` frontmatter `related_skills` to list `[ai-systems-architect, business-org-architect, solution-architect, vv-auditor, galileo]`.
4. Do NOT edit `davinci` directly. Output the exact patch diff so a fresh-context `cap-vv-auditor` subagent can audit it before Ivan's macro-gate approval.
```