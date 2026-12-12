# G4b Blueprint — move-2-0-davinci-refactor

> **Contract:** DAVINCI Strategic Director Role Contract v0.1.0 §4 + MOVE 2.0 Addendum 02 §4  
> **Owner:** DAVINCI (L2 Strategic Director) — emits; Hermes (L1 Machinist) — materializes  
> **Status:** Draft — pending Ivan G4b sign-off (HITL-GATE)  
> **Actor-agnostic:** seat bindings work identically for All-AI / Hybrid / All-Human postures

---
project_id: "move-2-0-davinci-refactor"
venture_address: "30–39"
modality_pod: "1"
seat_posture: "Hybrid"
date: "2026-12-09"
author: "DAVINCI (Strategic Director, L2)"
---

## 1. Problem Frame & Scope Lock (G1)

- **Root cause:** MOVE v0.12 design rulings (P-06–P-29) lack operational verification; move-2.0-davinci-refactor stuck at S1_GROUND_TRUTH with all five gates false
- **Constraints:** Hermes sole authorized harness for bootstrap phase; Tier-1 data-to-free-cloud routing needs Ivan consultation (pending); $0/mo API budget; active harness decides model routing (`009` & `P-02`); Hermes isolated from `opusmorph` commercial plane; S1_FACTS_LOCKED.md cap: 500 tokens
- **Assets:** `C:\src\move\` common engine; `C:\src\users\ivan-bezich\` personal vault; `C:\src\move\scripts\verify_move_contracts.py`; Hermes personal profile
- **Raw inputs verified:** MOVE-2.0-unified-concept-review-v0.12.md; MOVE-2.0-checkpoint-v0.12-handoff.md; mission-control/state.md; mvp-architecture.md; review-concerns-backlog.md; sync-bus-protocol.md; BLOCKED s2-deep-research dispatches
- **G1_FACTS_LOCKED:** true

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

**V&V evidence base:** OpenAgentSafety agent safety framework (arXiv:2507.06134); SentinelOne AI Security Assessment 6-phase; PwC multi-agent validation; Dextralabs Agentic AI Safety Playbook 2025; Verified Tool Calls reliability (arXiv:2608.02645); Stanford AgentFlow tool-calling reliability; llms.blog production agent evaluation.

**Risk register base:** Adaptive Security AI governance risk assessment lifecycle; AI Governance playbook risk assessment method; RadarFirst AI system inventory/risk classification; SentinelOne AI risk assessment (NIST RMF/ISO); IAPP Privacy and AI Governance Report; Databricks AI governance best practices.

**Key risks:** Tier-1 data-to-free-cloud routing (pending Ivan consult); Hermes sole harness single point of failure during bootstrap; 14B model ban limiting local compute options; S1_FACTS_LOCKED.md 500-token cap limiting context anchor scope.

## 7. S5 Memory Commit Plan

- Sanitize PII/names/secrets from `DOMAIN_RULES.md` and `RISK_REGISTER.md`
- Commit generalized domain playbooks + failure modes to ORBIS / MOVE-Assets
- Future S2 deep research queries internal knowledge first

---

**Pending:** Ivan G4b sign-off (HITL-GATE). Flip `G4b_BLUEPRINT_EMITTED: true` in `mission-control/state.md` upon approval.
