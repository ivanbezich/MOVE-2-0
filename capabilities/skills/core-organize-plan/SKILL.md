---
name: core-organize-plan
capability_id: cap-core-organize-plan
description: C.O.R.E. Phase 2 (COREpulse) Station 3 worker — Solutions Architect (BLUEPRINT). Callable by davinci or core-organize-blueprint to author deterministic Gate-2 Execution Blueprints (BLUEPRINT_<ID>-<slug>.md) with corestream_state, MVP cutline, touchlist, data contracts, and R0 verification commands.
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
  source_tool: import-skill
  context: corepulse-davinci-worker-roster
  imported_from: https://github.com/obra/superpowers/tree/main/skills/writing-plans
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
    - blueprint
    - solutions-architect
    - davinci-worker
    related_skills:
    - davinci
    - core-organize-blueprint
    - core-organize-structure
    - core-organize-validate
    - core-render-guard
    - solution-architect
saying: Zero ambiguity for the builder; every file, interface, and check pinned.
---

# C.O.R.E. ORGANIZE — Solutions Architect (`BLUEPRINT`)

> **Station:** 3 of 4 (`COREpulse` Micro-Lifecycle) · **Role:** Solutions Architect (Micro-Render)  
> **Depth Cap:** Max Fractal Depth = 2 (never spawn sub-C.O.R.E. cycles)

## DAVINCI Worker Contract

- **Invoked by:** `davinci` (Strategic Director) or `core-organize-blueprint`
- **Delegates / References:** `solution-architect` (`cap-solution-architect`) for technical topology & trade-off comparison
- **Execution Mode:** Blueprint authoring only (never write production code)
- **Inputs:** Station 1 **Analyze Brief** + Station 2 **Structure Lock**
- **Output Handoff:** Saved `BLUEPRINT_<ID>-<slug>.md` passed to `core-organize-validate` (Station 4)

## Canonical Output Path & Schema

Save to `C:\src\move\docs\blueprints\BLUEPRINT_<ID>-<slug>.md` (or `<target-repo>/docs/blueprints/BLUEPRINT_<ID>-<slug>.md`):

```markdown
---
corestream_state:
  item_id: "<OI-XXX | SEED-XXX>"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "AWAITING_GATE_2"
  privacy_tier: "<tier-0-public | tier-1-personal-private>"
  active_agent: "<antigravity | chatgpt-plus>"
  artifact_pointer: "docs/blueprints/BLUEPRINT_<ID>-<slug>.md"
---

# Gate-2 Execution Blueprint — <Title>
- **Source:** <SEED-XXX (PROMOTION_BRIEF_<ID>.md) / OI-NNN / Commander Request>
- **Target Repo & Mode:** `<C:\src\...>` (`standard | public-engine | private-vault`)
- **Privacy Tier & Plane:** `<tier-0-public | tier-1-personal-private>` | `personal`
- **Compute Route:** `<R0/R1/R2/R3/R4 assignment>`
- **Phase-3 Builder Agent (`COREpump`):** `<fresh Phase-3 builder session per active harness>`
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per DEC-06):** `<fresh reviewer session != builder_session_id>`
- **MVP Cutline (In / Out):** <1-2 bullets each>

## Exact File Touchlist
- `[CREATE|EDIT]` `<path>` — <1-line responsibility>

## Data Contracts / Interfaces
- <Exact signatures, schemas, CLI flags, YAML fields, or `${VAR_NAME}` placeholders — never TBD>

## Review Focus (Edge Cases & Failure Modes)
- <Input classes or failure modes implied by the spec that tests must pin>

## Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)
1. `<exact lint/test/check command>`
2. `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict`
```

## Deterministic Authoring Rules (Adapted from `writing-plans`)

- **Blind-Execution Standard:** Write for a Phase-3 builder who has zero prior chat context. Pin exact file paths, function/CLI signatures, and test commands—never leave `"TBD"` or `"handle edge cases"`.
- **Single-Responsibility Touchlist:** Each `[CREATE|EDIT]` file has one clear responsibility and maps strictly to the MVP Cutline.
- **Proportion Check:** A blueprint is the set of decisions the builder cannot make alone—do not write full production code blocks inside the blueprint unless an algorithm or exact copy requires it.
