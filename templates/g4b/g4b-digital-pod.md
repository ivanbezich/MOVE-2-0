# Venture & Delivery Pod Gate Template — Modality Pod 1: Digital & Software

> **Contract:** `templates/g4b/g4b-base.md` (MOVE 2.0, Canon `v1.1.3`)  
> **Pod:** Digital & Software (Pod 1)  
> **Scale rule:** Implement the pattern (Core Kernel + Modality Pod + Dynamic Domain SME), not rigid seat lists — pod composition may evolve.

---
project_id: "<slug>"
workspace_type: "<user | organization>"
modality_pod: "1"
seat_posture: "<All-AI | Hybrid | All-Human>"
---

## Seat Bindings

- **Core Kernel (always):** `davinci` (Strategic Direction), `solution-architect` (Topology), `implementation-guard` (Implementation Builder)
- **Pod 1 Foundational:** Product/UX Designer (`product-manager`), Systems/Software Engineer, Security & QA Tester
- **Pod 1 Operational:** SRE, Product Analytics
- **Shared Specialists (as needed):** Legal/Risk/Compliance Auditor, Financial & Unit Economics Analyst, Dynamic Domain SME, `galileo` (Research), `scriba` (Git/Certification)

## Autonomy Rules (Pod 1 Defaults)

- **Systems/Software Engineer:** `[AI-AUTO]` within approved Gate-2 blueprint; `[HITL-GATE]` on deployment or production change
- **Security & QA Tester (Independent Implementation Review fresh reviewer):** `[AI-ASSIST]`; `[HITL-GATE]` on security sign-off
- **SRE:** `[AI-AUTO]` on `operations/` runbooks; `[HITL-GATE]` on infrastructure change
- **Product Analytics / Product-UX Designer:** `[AI-ASSIST]`

## Pod 1 Specifics

Complete Sections 1–6 of `templates/g4b/g4b-base.md`, then apply Pod 1 specifics:

- **Digital domain benchmarks (`galileo`):** Verified research findings land in `workbench/inbox/DOMAIN_RULES.md` under `galileo`'s 3-permission boundary.
- **Workbench & CI flow:** Active builds run in `workbench/active/` (or isolated Git worktrees via `git-worktree-isolation`); verified artifacts land in `workbench/outputs/`.
- **Continuous Learning Loop:** At `EVOLVE` (`session-closeout-sync`), harvest reusable scripts, skills, and failure modes per `governance/harvest-protocol.md` and emit `projection-delta.schema.json` deltas via `scriba` for `davinci`, `galileo`, and org memory.
