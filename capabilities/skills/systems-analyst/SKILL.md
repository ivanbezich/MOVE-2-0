---
name: systems-analyst
capability_id: cap-systems-analyst
description: >-
  Standalone Systems Analyst capability decoupled from COREpulse. Extracts technical requirements, I/O contracts, dependencies, and explicit non-goals, classifies Privacy Tier & Target Plane (LAW-06), and performs R0 anti-recursion asset reuse scans across MOVE.
version: "0.1.1"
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
    tags: ['systems-analyst', 'requirements', 'io-contracts', 'law-06', 'asset-scan']
    related_skills: ['execution-blueprint-planner', 'product-manager', 'solution-architect', 'workspace-resource-query']
---

# Systems Analyst (`cap-systems-analyst`)

> **Role:** Technical decomposition, I/O contracts, dependency mapping, Data Classification & Per-Plane Isolation (`LAW-06`) classification, `execution_hints` sizing, and anti-recursion asset reuse scanning.  
> **Engine Separation:** Standalone capability callable across C.O.R.E. states (including `COREpulse` Station 1 via `execution-blueprint-planner`, `davinci`, or standalone technical scoping).

---

## 1. Procedure

1. **Extract Bounded Technical Scope:**
   - Translate product/task intent into numbered, testable technical requirements.
   - Specify **Inputs and Outputs** (schemas, files, APIs, CLI flags, triggers).
   - Map internal and external **Dependencies** (repos, tools, MCPs, scripts).
   - State explicit **Non-Goals** (what is out of scope for MVP).
2. **Classify Privacy Tier, Target Plane (`LAW-06`) & Proportionality:**
   - **Privacy Tier:** `tier-0-public`, `tier-1-personal-private`, `tier-1-org-private`, or `tier-2-secrets`.
   - **Target Plane:** `engine | personal | organization` — **never mix planes**.
   - **Execution Mode & `execution_hints` (`009`):** Tag `fast-track` (`<= 5` files, reversible, 0 Red Lines) vs. `governed` (5 Red Lines + `DEC-06`), plus `strength`, `locality`, `scheduling`, and `autonomy` without naming models/vendors.
3. **Anti-Recursion Asset Reuse Scan (`R0`):**
   - Inspect `C:\src\move\capabilities\registry.yaml`, `C:\src\move\scripts\`, and workspace descriptors (`workspace-resource-query`) for existing skills, scripts, or patterns to reuse.
   - Flag overlapping capabilities so downstream architecture (`solution-architect` / `execution-blueprint-planner`) reuses rather than duplicates.
   - For a new durable output or deliberate identity change, apply the [internal naming standard](../../../governance/internal-naming.md) within authorized sources. Compare the job, inputs, outputs and authority with nearby siblings. Return the closest equivalent, scope and any unresolved difference to the caller. Leave permanent naming to design. Skip this step for routine edits.

---

## 2. Output Format (Technical Analysis Brief)

```markdown
## Systems Analysis Brief (<ID>)
- **Technical Requirements:** ...
- **Inputs / Outputs (Contracts):** ...
- **Dependencies:** ...
- **Non-Goals:** ...
- **Privacy Tier & Target Plane (`LAW-06`):** `<tier-0-public | tier-1-personal-private | tier-1-org-private | tier-2-secrets>` | `<engine | personal | organization>`
- **Execution Mode & Hints (`009`):** `<fast-track | governed>` | `strength`, `locality`, `scheduling`, `autonomy`
- **Reusable MOVE Assets:** ...
```

---

## 3. Guardrails

- **Read-Only Analysis:** Run `R0` local search / `R3` read-only inspection only; do not mutate production code during analysis.
- **Zero `personal-intelligence` & Zero Tier-2 Secrets:** Never reference `personal-intelligence` or hardcode credentials.
