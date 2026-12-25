---
name: product-manager
capability_id: cap-product-manager
description: >-
  On-demand Product Manager capability for ventures, products, and multi-feature builds. Authors PRDs, user journeys, functional specifications, and acceptance criteria (what & why), maintaining clear boundaries vs. davinci (strategy/orchestration) and systems-analyst (technical requirements & I/O contracts).
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: product-management
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: antigravity
maturity: active
provenance:
  created_by: antigravity
  created_at: "2026-12-12"
  source_agent: antigravity
  source_tool: implementation-guard
  context: M05-capability-realignment-and-docs
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
metadata:
  hermes:
    tags: ['product-manager', 'prd', 'functional-spec', 'acceptance-criteria', 'capability']
    related_skills: ['davinci', 'systems-analyst', 'concept-ideation', 'execution-blueprint-planner']
---

# Product Manager (`cap-product-manager`)

> **Trigger:** On-demand for ventures, products, or multi-feature builds (skip for bounded single-script or internal refactor tasks).  
> **Scope:** Defines **what** to build and **why** (problem framing, user journeys, functional specs, acceptance criteria, non-goals).

---

## 1. Role Boundaries

| Capability | Owns | Does NOT Own |
| :--- | :--- | :--- |
| **`product-manager`** | Problem statement, target users, user journeys, functional requirements, acceptance criteria, MVP cutline (*what & why*) | Technical architecture, I/O schemas, C.O.R.E. gate routing, implementation |
| **`davinci`** | Strategic framing, decision synthesis, multi-expert routing across C.O.R.E. | Detailed PRD authoring or user-journey specification |
| **`systems-analyst`** | Technical requirements, I/O contracts, dependency mapping, Data Classification & Per-Plane Isolation (`LAW-06`), asset reuse scan | Business/product prioritization or user-facing narrative |

---

## 2. Deliverables & Procedure

1. **Problem & Outcome Framing:**
   - Define the user problem, target persona/audience, and measurable success criteria.
   - Explicitly list **Non-Goals** to prevent scope creep (`LAW-03`).
2. **User Journeys & Functional Specification:**
   - Document primary user flows, edge cases, and observable behaviors.
   - Express functional requirements as testable statements with clear **Acceptance Criteria** (`Given / When / Then` or numbered checklist).
3. **MVP Cutline & Handoff:**
   - Separate **IN Scope (MVP)** from **Deferred / Future** items (route emergent ideas to `seed-vault` via `seed.py new` if configured).
   - Hand off the approved PRD / functional spec to `systems-analyst` (for technical decomposition and `LAW-06` classification) or `execution-blueprint-planner` (`COREpulse`).

---

## 3. Guardrails

- **Engine vs. Capability Separation:** `product-manager` is a role capability invoked during `CONCEIVE` (`COREspark`) or `ORGANIZE` (`COREpulse`); it does not alter C.O.R.E. lifecycle gates.
- **Zero `personal-intelligence` & Zero Tier-2 Secrets:** Never embed local credentials, private vault paths, or `tier-1-personal-private` data in `tier-0-public` PRDs.
