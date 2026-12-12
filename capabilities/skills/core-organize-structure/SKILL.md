---
name: core-organize-structure
capability_id: cap-core-organize-structure
description: C.O.R.E. Phase 2 (COREpulse) Station 2 worker — Information Architect (STRUCTURE). Callable by davinci or core-organize-blueprint to lock target repo/worktree, Compute Route (R0-R4), DEC-06 Builder vs Fresh Reviewer assignments, and secret/storage boundaries.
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
    - structure
    - information-architect
    - davinci-worker
    related_skills:
    - davinci
    - core-organize-blueprint
    - core-organize-analyze
    - core-organize-plan
    - move-resource-query
saying: Lock the repo, route the compute, isolate the reviewer.
---

# C.O.R.E. ORGANIZE — Information Architect (`STRUCTURE`)

> **Station:** 2 of 4 (`COREpulse` Micro-Lifecycle) · **Role:** Information Architect (Micro-Organize)  
> **Depth Cap:** Max Fractal Depth = 2 (never spawn sub-C.O.R.E. cycles)

## DAVINCI Worker Contract

- **Invoked by:** `davinci` (Strategic Director) or `core-organize-blueprint`
- **Execution Mode:** Architecture & routing lock (no production code)
- **Inputs:** Station 1 **Analyze Brief** + active harness routing policy (`009` & `P-02`)
- **Output Handoff:** Structured **Structure Lock** passed to `core-organize-plan` (Station 3)

## Procedure

1. **Assign Target Repo or Isolated Worktree:**
   - Select target sibling Git repo or isolated worktree under `C:\src\`
   - **Never** nest Git repos; enforce `core.longpaths true` and 1 active IDE/build per worktree
2. **Lock Compute Route (`R0 → R4`):**
   - Apply active harness routing policy (**Privacy Gate first, Cost Gate second**; no MOVE-owned `config/routing.yaml`)
   - Route `tier-1-personal-private` specs to `R4` paid ZDR (e.g., ChatGPT Plus or Antigravity Pro Architect); never route Tier-1 to free cloud APIs
3. **Lock Multi-Agent Fresh-Context Assignments (`DEC-06`):**
   - Assign explicit **Phase-3 Builder Agent (`COREpump`)** (e.g., Antigravity Pro IDE)
   - Assign separate **Fresh Phase-4 Reviewer Agent (`COREpurify`)** (fresh AGY Reviewer / Hermes Reconciler / ChatGPT Plus QA — **never** the same context that executed `COREpump`)
4. **Lock Secret & Storage Boundaries:**
   - `${VAR_NAME}` placeholders only in Git; **zero Tier-2 secrets**
   - Heavy binaries -> Google Drive (`MOVE ECOSYSTEM/MOVE-Assets`) by URL pointer only
   - `mode: private-vault` repos (`seed-vault`) never pushed/mirrored or copied as raw drafts into `docs/blueprints/`

## Output Format (Structure Lock)

```markdown
## Station 2 — Structure Lock (<ID>)
- **Target Repo / Worktree & Mode:** `<C:\src\...>` (`standard | public-engine | private-vault`)
- **Compute Route (`R0 → R4`):** ...
- **Phase-3 Builder (`COREpump`):** ...
- **Fresh Phase-4 Reviewer (`COREpurify`, DEC-06):** ...
- **Secret & Storage Boundaries:** `${VAR_NAME}` only | Drive pointers: <...> | Zero raw seed-vault drafts
```
