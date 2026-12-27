# Venture & Delivery Pod Gate Template — Modality Pod 3: Commercial & Human-Service

> **Contract:** `templates/g4b/g4b-base.md` (MOVE 2.0, Canon `v1.1.3`)  
> **Pod:** Commercial & Human-Service (Pod 3)  
> **Scale rule:** Implement the pattern (Core Kernel + Modality Pod + Dynamic Domain SME), not rigid seat lists — pod composition may evolve.

---
project_id: "<slug>"
workspace_type: "organization"
modality_pod: "3"
seat_posture: "<All-AI | Hybrid | All-Human>"
---

## Seat Bindings

- **Core Kernel (always):** `davinci` (Strategic Direction), `solution-architect` (Topology), `implementation-guard` (Implementation Builder)
- **Pod 3 Foundational:** Org Design/Talent Architect, Revenue/GTM Strategist (`product-manager`)
- **Pod 3 Operational:** Capacity Manager, Client Success
- **Shared Specialists (as needed):** Legal/Risk/Compliance Auditor, Financial & Unit Economics Analyst, Dynamic Domain SME, `galileo` (Research), `scriba` (Git/Certification)

## Autonomy Rules (Pod 3 Defaults)

- **Org Design/Talent Architect:** `[AI-ASSIST]`
- **Revenue/GTM Strategist:** `[AI-ASSIST]`; `[HITL-GATE]` on pricing or customer commitments
- **Capacity Manager:** `[AI-AUTO]` on `operations/` capacity scheduling within baseline
- **Client Success:** `[AI-ASSIST]`; `[HITL-GATE]` on irreversible client commitments

## Pod 3 Specifics

Complete Sections 1–6 of `templates/g4b/g4b-base.md`, then apply Pod 3 specifics:

- **Commercial domain benchmarks (`galileo`):** Verified market/GTM findings land in `workbench/inbox/DOMAIN_RULES.md`.
- **Operations & Data Rooms:** Service delivery runbooks and capacity schedules live in `operations/`; client-facing proposals and commercial data rooms live in `data-rooms/`.
- **Financial baseline:** Unit economics and margin baseline verified before Gate-2 / Operational Readiness approval.
- **Continuous Learning Loop:** At `EVOLVE` (`session-closeout-sync`), harvest sales/service playbooks and client-delivery lessons per `governance/harvest-protocol.md` and emit `projection-delta.schema.json` deltas via `scriba`.
