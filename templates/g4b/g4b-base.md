# G4b Base Template — Holistic Execution Blueprint (all Modality Pods)

> **Contract:** DAVINCI Strategic Director Role Contract v0.1.0 §4 + MOVE 2.0 Addendum 02 §4  
> **Owner:** DAVINCI (L2 Strategic Director) — emits; Hermes (L1 Machinist) — materializes  
> **Status:** Template — fields in `<angle brackets>` are completed by DAVINCI at mount time  
> **Actor-agnostic:** seat bindings below work identically for All-AI / Hybrid / All-Human postures

---
project_id: "<isolated-project-slug>"
venture_address: "<00–59 coordinate, e.g. 30–39 for a Venture>"
modality_pod: "<1 | 2 | 3 | micro>"
seat_posture: "<All-AI | Hybrid | All-Human>"
date: "<YYYY-MM-DD>"
author: "DAVINCI (Strategic Director, L2)"
---

## 1. Problem Frame & Scope Lock (G1)

- **Root cause:** `<verified root cause — not the symptom>`
- **Constraints:** `<budget, timeline, privacy tier, regulatory>`
- **Assets:** `<inventory of reusable capabilities, tools, data>`
- **Raw inputs verified:** `<list of inputs DAVINCI verified directly>`
- **G1_FACTS_LOCKED:** `<false | true>`

## 2. Logical Information Domains → Physical Folders

| Logical domain | Physical folder under `workspaces/<project_id>/` | Contents |
|---|---|---|
| Internal Strategy / Governance | `00-governance/` | AGENTS.md, STATE.md, AUTONOMY.md, decisions |
| Live Operations | `01-live-operations/` | runbooks, KPI dashboards, fulfillment logs |
| External / Stakeholder Data Rooms | `02-external-data-rooms/` | partner/vendor comms, shared artifacts |

## 3. Governance & Ledgers

- AGENTS.md — workspace contract for all workers
- STATE.md — CORE gate state (booleans G1–G5, stage, dispatch status)
- RISK_REGISTER.md — risks, owners, mitigations (zero-stub check)
- `ledgers/master-asset-entity-ledger.md` — master asset/entity ledger
- `00-governance/domain-checklist.md` — domain-specific checklist

## 4. Hybrid Human-AI Autonomy Rules

Classifications per seat/action: **[AI-AUTO]** autonomous execution | **[AI-ASSIST]** async human review | **[HITL-GATE]** hard execution pause requiring explicit human approval (Ivan bookend).

| Seat | Action | Classification |
|---|---|---|
| Business & Org Architect | workflow design | [AI-ASSIST] |
| Solution Architect | technical topology | [AI-ASSIST] |
| Builder | code/config within approved blueprint | [AI-AUTO] |
| Builder | irreversible change / release | [HITL-GATE] |
| Ivan (Governor) | G4b sign-off; irreversible release | [HITL-GATE] |
| Dynamic Domain SME | vertical rules | [AI-ASSIST] |

## 5. Three-Tier Workflows

- **Meta:** state updates via `davinci_runtime.py parse-state`; escalation back to DAVINCI (L2)
- **Technical:** ingestion, naming, gating; queue `outbox/ → in_progress/ → inbox/ → archive/ | dead_letter/`
- **Operational:** daily ops pulse, KPI scorecards, escalation management

## 6. V&V Audit Plan + Risk Register (G4)

5-point V&V: (1) decision framing verified, (2) alternatives compared, (3) acceptance checks defined, (4) risk register complete, (5) independent review separate from design authorship (DEC-06 fresh-context discipline).

## 7. S5 Memory Commit Plan

- Sanitize PII/names/secrets from `DOMAIN_RULES.md` and `RISK_REGISTER.md`
- Commit generalized domain playbooks + failure modes to ORBIS / MOVE-Assets
- Future S2 deep research queries internal knowledge first
