---
name: systems-analyst
capability_id: cap-systems-analyst
description: >-
  Standalone Systems Analyst capability decoupled from COREpulse. Extracts technical requirements, I/O contracts, dependencies, and explicit non-goals, classifies Privacy Tier & Target Plane (LAW-06), and performs R0 anti-recursion asset reuse scans across MOVE.
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: systems-analysis
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: antigravity
maturity: active
provenance:
  created_by: antigravity
  created_at: "2026-12-12"
  source_agent: antigravity
  source_tool: core-render-guard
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
    tags: ['systems-analyst', 'requirements', 'io-contracts', 'law-06', 'asset-scan']
    related_skills: ['core-organize-analyze', 'product-manager', 'solution-architect', 'move-resource-query']
---

# Systems Analyst (`cap-systems-analyst`)

> **Role:** Technical decomposition, I/O contracts, dependency mapping, `LAW-06` classification, and anti-recursion asset reuse scanning.  
> **Engine Separation:** Standalone capability callable across C.O.R.E. states (including `COREpulse` Station 1 via `core-organize-analyze`, `davinci`, or standalone technical scoping).

---

## 1. Procedure

1. **Extract Bounded Technical Scope:**
   - Translate product/task intent into numbered, testable technical requirements.
   - Specify **Inputs and Outputs** (schemas, files, APIs, CLI flags, triggers).
   - Map internal and external **Dependencies** (repos, tools, MCPs, scripts).
   - State explicit **Non-Goals** (what is out of scope for MVP).
2. **Classify Privacy Tier & Target Plane (`LAW-06`):**
   - **Privacy Tier:** `tier-0-public`, `tier-1-personal-private`, or `tier-2-local-only`.
   - **Target Plane:** `personal` vs. deferred `domain-advisory` — **never mix planes**.
   - **Blueprint Gate:** Any blueprint saved to `docs/blueprints/` must be `tier-0-public` or `tier-1-personal-private` only.
3. **Anti-Recursion Asset Reuse Scan (`R0`):**
   - Inspect `C:\src\move\capabilities\registry.yaml`, `C:\src\move\scripts\`, and workspace descriptors (`move-resource-query`) for existing skills, scripts, or patterns to reuse.
   - Flag overlapping capabilities so downstream architecture (`solution-architect` / `core-organize-plan`) reuses rather than duplicates.

---

## 2. Output Format (Technical Analysis Brief)

```markdown
## Systems Analysis Brief (<ID>)
- **Technical Requirements:** ...
- **Inputs / Outputs (Contracts):** ...
- **Dependencies:** ...
- **Non-Goals:** ...
- **Privacy Tier & Target Plane (`LAW-06`):** `<tier-0-public | tier-1-personal-private | tier-2-local-only>` | `<personal | domain-advisory>`
- **Reusable MOVE Assets:** ...
```

---

## 3. Guardrails

- **Read-Only Analysis:** Run `R0` local search / `R3` read-only inspection only; do not mutate production code during analysis.
- **Zero `personal-intelligence` & Zero Tier-2 Secrets:** Never reference `personal-intelligence` or hardcode credentials.
