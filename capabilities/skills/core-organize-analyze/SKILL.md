---
name: core-organize-analyze
capability_id: cap-core-organize-analyze
description: C.O.R.E. Phase 2 (COREpulse) Station 1 worker — invokes the standalone systems-analyst capability (ANALYZE). Callable by davinci or core-organize-blueprint to extract requirements, I/O, dependencies, non-goals, classify Privacy Tier & Target Plane (LAW-06), and scan MOVE assets for reuse.
version: 0.1.0
author: ivan-bezich
license: MIT
platforms:
- windows
domain: core-lifecycle
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: antigravity
maturity: seed
provenance:
  created_by: antigravity
  created_at: '2026-12-11'
  source_agent: antigravity
  source_tool: move-skill-builder
  context: corepulse-davinci-worker-roster
  imported_from: null
compatible_participants:
- hermes
- ivan-bezich
- antigravity
- chatgpt
- ollama-local
metadata:
  hermes:
    tags:
    - core-organize
    - corepulse
    - analyze
    - systems-analyst
    - davinci-worker
    related_skills:
    - systems-analyst
    - davinci
    - core-organize-blueprint
    - core-organize-structure
    - move-resource-query
    - galileo
saying: Scope the truth, classify the tier, reuse before reinventing.
---

# C.O.R.E. ORGANIZE — Systems Analyst (`ANALYZE`)

> **Station:** 1 of 4 (`COREpulse` Micro-Lifecycle) · **Role:** `systems-analyst` (`cap-systems-analyst`) in `COREpulse` `ANALYZE`  
> **Depth Cap:** Max Fractal Depth = 2 (never spawn sub-C.O.R.E. cycles)

## DAVINCI Worker Contract

- **Invoked by:** `davinci` (Strategic Director) or `core-organize-blueprint`
- **Delegates to:** `systems-analyst` (`C:\src\move\capabilities\skills\systems-analyst\SKILL.md`) for role execution
- **Execution Mode:** Read-only analysis (`R0` local search / `R3` read-only research)
- **Inputs:** Gate-1 `PROMOTION_BRIEF_<ID>.md` (with `corestream_state`) OR Commander-scoped `OI-*` / bounded task (and optional `product-manager` PRD)
- **Output Handoff:** Structured **Analyze Brief** passed to `core-organize-structure` (Station 2)

## Procedure

1. **Extract Bounded Scope:**
   - Hard functional requirements (numbered, testable)
   - Inputs and outputs (schemas, files, APIs, triggers)
   - External/internal dependencies
   - Explicit **Non-Goals** (what is out of scope for MVP)
2. **Classify Privacy Tier & Target Plane (`LAW-06`):**
   - **Privacy Tier:** `tier-0-public`, `tier-1-personal-private`, or `tier-2-local-only`
   - **Target Plane:** `personal` vs. deferred `domain-advisory` — **never mix planes**
   - **Blueprint Gate:** Any blueprint saved to `docs/blueprints/` must be `tier-0-public` or `tier-1-personal-private` only
3. **Anti-Recursion Asset Scan (`R0`):**
   - Check `C:\src\move\capabilities\registry.yaml` and `C:\src\move\scripts\` for existing skills, scripts, or patterns to reuse
   - Flag any overlapping capabilities so Station 3 reuses rather than duplicates

## Output Format (Analyze Brief)

```markdown
## Station 1 — Analyze Brief (<ID>)
- **Requirements:** ...
- **Inputs / Outputs:** ...
- **Dependencies:** ...
- **Non-Goals:** ...
- **Privacy Tier & Target Plane:** `<tier-0-public | tier-1-personal-private | tier-2-local-only>` | `<personal | domain-advisory>`
- **Reusable MOVE Assets:** ...
```
