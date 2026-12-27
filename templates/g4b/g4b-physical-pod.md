# Venture & Delivery Pod Gate Template — Modality Pod 2: Physical Operations & Assets

> **Contract:** `templates/g4b/g4b-base.md` (MOVE 2.0, Canon `v1.1.3`)  
> **Pod:** Physical Operations & Assets (Pod 2)  
> **Scale rule:** Implement the pattern (Core Kernel + Modality Pod + Dynamic Domain SME), not rigid seat lists — pod composition may evolve.

---
project_id: "<slug>"
workspace_type: "organization"
modality_pod: "2"
seat_posture: "<All-AI | Hybrid | All-Human>"
---

## Seat Bindings

- **Core Kernel (always):** `davinci` (Strategic Direction), `solution-architect` (Topology), `implementation-guard` (Implementation Builder)
- **Pod 2 Foundational:** Permitting/Regulatory Specialist, Capital/Facility Estimator, Supply/Vendor Sourcing
- **Pod 2 Operational:** Field/Vendor Coordinator, Asset Maintenance
- **Shared Specialists (as needed):** Legal/Risk/Compliance Auditor, Financial & Unit Economics Analyst, Dynamic Domain SME, `galileo` (Research), `scriba` (Git/Certification)

## Autonomy Rules (Pod 2 Defaults)

- **Permitting/Regulatory Specialist:** `[AI-ASSIST]`; `[HITL-GATE]` on permit submission
- **Capital/Facility Estimator:** `[AI-ASSIST]`
- **Supply/Vendor Sourcing:** `[AI-ASSIST]`; `[HITL-GATE]` on vendor contract execution
- **Field/Vendor Coordinator:** `[AI-AUTO]` on `operations/` field dispatch within SOP
- **Asset Maintenance:** `[AI-AUTO]` on preventive maintenance; `[HITL-GATE]` on capital repair

## Pod 2 Specifics

Complete Sections 1–6 of `templates/g4b/g4b-base.md`, then apply Pod 2 specifics:

- **Physical domain benchmarks (`galileo`):** Verified regulatory and engineering benchmarks land in `workbench/inbox/DOMAIN_RULES.md`.
- **Operations & Data Rooms:** Field SOPs and maintenance logs live in `operations/`; permitting, compliance, and vendor records live in `data-rooms/`.
- **Continuous Learning Loop:** At `EVOLVE` (`session-closeout-sync`), harvest field SOP refinements, vendor lessons, and compliance checklists per `governance/harvest-protocol.md` and emit `projection-delta.schema.json` deltas via `scriba`.
