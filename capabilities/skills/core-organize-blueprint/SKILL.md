---
name: core-organize-blueprint
capability_id: cap-core-organize-blueprint
description: >-
  Executes C.O.R.E. Phase 2 (ORGANIZE / COREpulse) for MOVE under COREstream canon v1.1.3. Use immediately after a S.E.E.D. (COREspark) Gate-1 PROMOTION_BRIEF or bounded OI-* task is approved to run ANALYZE -> STRUCTURE -> BLUEPRINT -> VALIDATE and emit a deterministic Gate-2 Execution Blueprint for blind Phase 3 (RENDER / COREpump) execution.
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: core-lifecycle
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: hermes
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-11-30"
  source_agent: ivan-bezich
  source_tool: skill_manage
  context: core-phase-2-organize
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
metadata:
  hermes:
    tags: ['core-organize-blueprint', 'core-pulse', 'organize', 'phase-2', 'blueprint']
    related_skills: ['core-conceive-spark', 'core-gate-router', 'core-render-guard', 'systems-analyst', 'solution-architect', 'product-manager']
---

# C.O.R.E. Phase 2 — `ORGANIZE` Blueprint (`COREpulse`)

> **Canon SoT:** `C:\src\move\governance\core-lifecycle.md`  
> **Ontology Lock (`DEC-05`):** `subsystem: "COREpulse"` · `orchestration_engine: "COREstream"` · **Max Fractal Depth = 2** (Macro C.O.R.E. → 4 Micro-stations; micro-stations never spawn sub-C.O.R.E. cycles) · **S.E.E.D. Incubator uses `COREspark`**  
> **Default Agents:** Harness-owned `R4` paid ZDR Architect (for Tier-1 specs); `R0` deterministic repo/schema checks  
> **Blueprint Storage Convention:** `C:\src\move\docs\blueprints\BLUEPRINT_<ID>-<slug>.md`  
> **Telemetry Anchor (emit on entry & Gate 2 only per `DEC-02`):** `[COREpulse | ORGANIZE | Gate 2 Pending]`

Converts a Gate-1 concept (`PROMOTION_BRIEF_<ID>.md`) or Commander-injected bounded task into a **deterministic Execution Blueprint** that leaves zero room for creative drift in Phase 3 (`RENDER` / `COREpump`).

---

## 0. Entry Gate & Scope Guardrails

1. **Require Bounded Input & Gate-1 `corestream_state`:** Confirm a Gate-1 `PROMOTION_BRIEF_<ID>.md` OR an explicit Commander-scoped `OI-*` / task exists.
   - **If coming from S.E.E.D. (`PROMOTION_BRIEF_<ID>.md`):** You **must** read and validate its Gate-1 `corestream_state` YAML header (`item_id`, `privacy_tier`, `gate_status`, `artifact_pointer`) before transitioning into Phase 2 (`ORGANIZE` / `COREpulse`).
   - If the problem is still ambiguous or unquantified, **HALT** and route back to Phase 1 (**S.E.E.D.** incubator via **`COREspark`**).
2. **Never Write Production Code Here:** Phase 2 outputs a **validated blueprint only** — do not jump into Phase 3 (`RENDER` / `COREpump`) without explicit Commander **Gate 2** sign-off (`LAW-01`).
3. **Scope Protection (`LAW-03`):** Any unplanned feature idea discovered while organizing is cut out and logged to the optional external `seed-vault` (if configured):
   ```powershell
   python <SEED_PIPELINE_DIR>/scripts/seed.py --vault <SEED_VAULT_DIR> new "<idea>" --spark sporadic
   ```

---

## 1. Four-Station Micro-Loop (`COREpulse`)

### Station 1 — `ANALYZE` *(Systems Analyst)*
- Extract hard functional requirements, inputs/outputs, and non-goals.
- Classify **Privacy Tier** (`tier-0-public`, `tier-1-personal-private`, or `tier-2-secrets`) and **Target Plane** (`personal` vs. deferred `domain-advisory` — never mix planes per `LAW-06`). Blueprints saved to `docs/blueprints/` must be `tier-0-public` or `tier-1-personal-private` only.
- Identify existing MOVE assets to reuse (`C:\src\move\capabilities\registry.yaml`, `C:\src\move\scripts\`) to uphold the **Anti-Recursion Guardrail**.
- **Downstream Consumer & Dependency Sweep:** When changing an existing capability's I/O, schema, or handoff contract, scan `capabilities/registry.yaml`, `related_skills`, and downstream consumer skills/scripts—either include their alignment in the Gate-2 touchlist or explicitly record them as deferred follow-ups in the blueprint.

### Station 2 — `STRUCTURE` *(Information Architect)*
- Assign target sibling Git repo (or isolated worktree under `C:\src\`; never nest Git repos; enforce `core.longpaths true` and 1 active IDE/build per worktree).
- Lock **Compute Route (`R0 → R4`)** per active harness routing (`009` & `P-02`: Privacy Gate first, Cost Gate second; route Tier-1 specs to `R4` paid ZDR; never route Tier-1 to free cloud APIs).
- Lock **Multi-Agent Fresh-Context Assignments (`DEC-06`):** Assign an explicit **Phase-3 Builder Agent (`COREpump`)** and a separate **Fresh Phase-4 Reviewer Agent (`COREpurify`)** (never the same context that executed `COREpump`).
- Lock **Secret & Storage Boundaries**: `${VAR_NAME}` placeholders only in Git; zero Tier-2 secrets; heavy binaries → Google Drive `MOVE ECOSYSTEM/MOVE-Assets` by URL pointer; `mode: private-vault` repos (`seed-vault`) never pushed/mirrored or copied as raw drafts into `docs/blueprints/`.

### Station 3 — `BLUEPRINT` *(Solutions Architect)*
Save the **Gate-2 Execution Blueprint** to the canonical path **`C:\src\move\docs\blueprints\BLUEPRINT_<ID>-<slug>.md`** (or `<target-repo>/docs/blueprints/BLUEPRINT_<ID>-<slug>.md`) using this exact schema with the embedded `corestream_state` YAML header:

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
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`):** `<fresh reviewer session != builder_session_id>`
- **MVP Cutline (In / Out):** <1-2 bullets each>

## Exact File Touchlist
- `[CREATE|EDIT]` `<path>` — <1-line responsibility>

## Data Contracts / Interfaces
- <Key schemas, CLI flags, YAML fields, or `${VAR_NAME}` placeholders>

## Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)
1. `<exact lint/test/check command>`
2. `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict`
```

### Station 4 — `VALIDATE` *(Devil's Advocate / QA Lead)*
Audit the blueprint with `R0` deterministic repo/schema checks and 6 mandatory QA gates before presenting Gate 2:
- [ ] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) saved at `docs/blueprints/BLUEPRINT_<ID>-<slug>.md`.
- [ ] **Fresh-Context Isolation (`DEC-06`):** Explicit Phase-3 Builder (`COREpump`) and separate Fresh Phase-4 Reviewer (`COREpurify`) agents assigned.
- [ ] **Zero Scope Creep:** Every file in the touchlist maps directly to the MVP cutline.
- [ ] **Anti-Recursion & Depth-2 Cap:** Smallest useful artifact; max fractal depth = 2; no duplicate meta-framework or skill overlap.
- [ ] **Privacy & Secret Safe:** `tier-0-public` or `tier-1-personal-private` only; zero Tier-2 secrets (`${VAR_NAME}` placeholders only); no raw `seed-vault` drafts; Tier-1 excluded from free cloud / Copilot work-safe.
- [ ] **Blind-Execution Ready & Fallback Clear:** Phase 3 (`COREpump`) can execute the touchlist and `R0` commands without inventing design decisions; if unviable, **HALT** and loop back to `ANALYZE` (or Phase 1 S.E.E.D. / `COREspark`).

---

## 2. Gate 2 Handoff (Commander Sign-Off Required)

Present the saved `BLUEPRINT_<ID>-<slug>.md` artifact (never raw chat transcripts, per `DEC-06`) with `[COREpulse | ORGANIZE | Gate 2 Ready]` and **stop for Commander authorization** before entering Phase 3 (`RENDER` / `COREpump`). On Gate 4 (`COREpurify`) completion, the blueprint's `corestream_state.gate_status` is updated to `CLOSED`.
