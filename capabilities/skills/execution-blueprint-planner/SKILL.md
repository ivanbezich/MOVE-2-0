---
name: execution-blueprint-planner
capability_id: cap-execution-blueprint-planner
description: "Runs C.O.R.E. Phase 2 for MOVE under COREstream v1.1.3 after a S.E.E.D. Gate-1 task is approved, emitting a deterministic Gate-2 Blueprint for Phase 3 execution."
version: "0.1.1"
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
    tags: ['execution-blueprint-planner', 'core-pulse', 'organize', 'phase-2', 'blueprint']
    related_skills: ['concept-ideation', 'lifecycle-gate-router', 'implementation-guard', 'systems-analyst', 'solution-architect', 'product-manager', 'devops-pod', 'deployment-operations', 'ux-ui-engineer']
---

# C.O.R.E. Phase 2 — `ORGANIZE` Blueprint (Blueprint Planning)

> **Canon SoT:** `C:\src\move\governance\core-lifecycle.md`  
> **Ontology Lock (`DEC-05`):** `subsystem: "COREpulse"` · `orchestration_engine: "COREstream"` · **Max Fractal Depth = 2** (Macro C.O.R.E. → 4 Micro-stations; micro-stations never spawn sub-C.O.R.E. cycles) · **S.E.E.D. Incubator uses Ideation**  
> **Default Agents:** Active harness Architect (Harness-Owned Model Routing-compliant; frontier reasoning model paid ZDR for Tier-1 specs); deterministic script deterministic repo/schema checks  
> **Blueprint Storage Convention:** `C:\src\move\docs\blueprints\BLUEPRINT_<ID>-<slug>.md`  
> **Telemetry Anchor (emit on entry & Gate 2 only per `DEC-02`):** `[COREpulse | ORGANIZE | Gate 2 Pending]`

Converts a Gate-1 concept (`PROMOTION_BRIEF_<ID>.md`) or Commander-injected bounded task into a **deterministic Execution Blueprint** that leaves zero room for creative drift in Phase 3 (`RENDER` / Implementation).

---

## 0. Entry Gate & Scope Guardrails

1. **Require Bounded Input & Gate-1 `corestream_state`:** Confirm a Gate-1 `PROMOTION_BRIEF_<ID>.md` OR an explicit Commander-scoped `OI-*` / task exists.
   - **If coming from S.E.E.D. (`PROMOTION_BRIEF_<ID>.md`):** You **must** read and validate its Gate-1 `corestream_state` YAML header (`item_id`, `privacy_tier`, `gate_status`, `artifact_pointer`) before transitioning into Phase 2 (`ORGANIZE` / Blueprint Planning).
   - If the problem is still ambiguous or unquantified, **HALT** and route back to Phase 1 (**S.E.E.D.** incubator via **Ideation**).
2. **Never Write Production Code Here:** Phase 2 outputs a **validated blueprint only** — do not jump into Phase 3 (`RENDER` / Implementation) without explicit Commander **Gate 2** sign-off.
3. **Scope Protection:** Any unplanned feature idea discovered while organizing is cut out and logged to the optional external `seed-vault` (if configured):
   ```powershell
   python <SEED_PIPELINE_DIR>/scripts/seed.py --vault <SEED_VAULT_DIR> new "<idea>" --spark sporadic
   ```

---

## 1. Four-Station Micro-Loop (Blueprint Planning)

### Station 1 — `ANALYZE` *(Delegates to `systems-analyst`)*
- Invoke `systems-analyst` (`cap-systems-analyst`) to extract hard requirements, I/O contracts, dependencies, and non-goals.
- Classify **Privacy Tier** (`tier-0-public`, `tier-1-personal-private`, `tier-1-org-private`, or `tier-2-secrets`) and **Target Plane** (`engine | personal | organization` — never mix planes per Data Classification & Per-Plane Isolation). Blueprints saved to `docs/blueprints/` must be `tier-0-public` or `tier-1-personal-private` only.
- Run an deterministic script asset reuse scan (`capabilities/registry.yaml`, `scripts/`) and downstream consumer sweep for any contract/schema change.

### Station 2 — `STRUCTURE` *(Information Architect)*
- Assign target sibling Git repo (or isolated worktree under `C:\src\`; never nest Git repos; enforce `core.longpaths true` and 1 active IDE/build per worktree).
- Apply the [internal naming standard](../../../governance/internal-naming.md) only to new durable identities and intentional changes. Check local paths and labels inline. For shared, registered or exposed identities, reuse the design decision unless the role, ownership, siblings or exposure changed. Specify affected consumers, verification and rollback. Return unresolved choices to the coordinator. Routine edits require no naming section or extra gate.
- Lock **Compute Route, Delegation Scope & `execution_hints`:** Tag every slice with an abstract scope from `config/delegation-scopes.yaml` (`compression | triage | drafting | bulk_synthesis | deep_reasoning | coding`), `inline_allowed` status, and `strength`/`locality`/`scheduling`/`autonomy` hints (never hardcode model/provider names; bar `tier-1-*` from free/logging endpoints; mark 2+ disjoint slices for `cap-parallel-teamwork`).
- Lock **Multi-Agent Fresh-Context Assignments:** Assign an explicit **Phase-3 Builder (Implementation)** and a separate **Fresh Phase-4 Reviewer (Independent Verification)** (never the same context).
- Lock **Secret & Storage Boundaries:** `${VAR_NAME}` placeholders only in Git; zero Tier-2 secrets; `mode: private-vault` repos (`seed-vault`) never pushed/mirrored or copied into `docs/blueprints/`.

### Station 3 — `BLUEPRINT` *(Delegates to `solution-architect`)*
Invoke `solution-architect` (`cap-solution-architect`) to save the **Gate-2 Execution Blueprint** to **`C:\src\move\docs\blueprints\BLUEPRINT_<ID>-<slug>.md`** (or `<target-repo>/docs/blueprints/BLUEPRINT_<ID>-<slug>.md`):

```markdown
---
corestream_state:
  item_id: "<OI-XXX | SEED-XXX | MXX>"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "AWAITING_GATE_2"
  privacy_tier: "<tier-0-public | tier-1-personal-private>"
  active_agent: "<active-harness-or-unassigned>"
  research_ref: "staging/active/RESEARCH_<ID>.md"  # or spike_ref, or research_status: "UNVERIFIED — EXTERNAL RESEARCH SKIPPED: <reason>"
  artifact_pointer: "docs/blueprints/BLUEPRINT_<ID>-<slug>.md"
---

# Gate-2 Execution Blueprint — <Title>
- **Source:** <SEED-XXX (PROMOTION_BRIEF_<ID>.md) / OI-NNN / Commander Request>
- **Target Repo & Mode:** `<C:\src\...>` (`standard | public-engine | private-vault`)
- **Privacy Tier & Plane:** `<tier-0-public | tier-1-personal-private>` | `<engine | personal | organization>`
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + `DEC-06`) | `execution_hints` per slice
- **Fresh Phase-4 Reviewer (`DEC-06`):** `<fresh reviewer session != builder_session_id>`
- **MVP Cutline (In / Out):** <1-2 bullets each>
- **Live Callers / Operationalization (No Shelfware):** <orchestrator/entrypoint/CLI wired to invoke this component; for apps/UI/services, specify `cap-devops-pod` / `cap-ux-ui-engineer` / `cap-deployment-operations` handoff and live health check>

## Exact File Touchlist
- `[CREATE|EDIT|DELETE]` `<path>` — <1-line responsibility>

## Caller Wiring Table (Required Before Phase 3 — No Shelfware)
| New Flag / Doc / Rule | Exact Existing Caller File | Check That Fails If Unwired |
| :--- | :--- | :--- |
| `<flag/doc/rule>` | `<live entrypoint/SKILL.md/script>` | `<test or verifier check>` |

*(Any row without a live caller is cut before building.)*

## Data Contracts / Interfaces
- <Key schemas, CLI flags, YAML fields, or `${VAR_NAME}` placeholders>
- <Only for applicable shared changes: Naming — job and owner · current → proposed identity and native representation · closest sibling and distinction · decision evidence · outstanding compatibility or approval. Omit this line otherwise.>

## Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)
1. `<exact lint/test/check command>`
2. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`
```

### Station 4 — `VALIDATE` *(Devil's Advocate / QA Lead)*
Audit the blueprint with deterministic script deterministic repo/schema checks and 6 mandatory QA gates before presenting Gate 2:
- [ ] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) saved at `docs/blueprints/BLUEPRINT_<ID>-<slug>.md`.
- [ ] **Fresh-Context Isolation:** Explicit Phase-3 Builder (Implementation) and separate Fresh Phase-4 Reviewer (Independent Verification) agents assigned.
- [ ] **Zero Scope Creep:** Every file in the touchlist maps directly to the MVP cutline.
- [ ] **Anti-Recursion & Depth-2 Cap:** Smallest useful artifact; max fractal depth = 2; no duplicate meta-framework or skill overlap.
- [ ] **Privacy & Secret Safe:** `tier-0-public` or `tier-1-personal-private` only; zero Tier-2 secrets (`${VAR_NAME}` placeholders only); no raw `seed-vault` drafts; Tier-1 excluded from free/logging endpoints.
- [ ] **Blind-Execution Ready & Fallback Clear:** Phase 3 (Implementation) can execute the touchlist and deterministic script commands without inventing design decisions; if unviable, **HALT** and loop back to `ANALYZE` (or Phase 1 S.E.E.D. / Ideation).
- [ ] **Delegation Pre-Flight (`config/delegation-scopes.yaml`):** Every slice declares an abstract scope (zero hardcoded model/provider names) and 2+ disjoint slices are marked for parallel/delegated execution.
- [ ] **Operationalization & Deployment Wiring (No Shelfware):** Blueprint includes a 3-column **Caller Wiring Table** (no orphan rows) naming live callers/entrypoints and a check that fails if unwired; for apps/UI/services, assigns `cap-devops-pod` (`cap-ux-ui-engineer` + `cap-deployment-operations`) post-build packaging, launcher/auth boundaries, and live health probe.
- [ ] **Rule 12 Pre-Design Research:** Non-legacy governed blueprints declare non-empty `research_ref` or `spike_ref` (or explicit `research_status: "UNVERIFIED — EXTERNAL RESEARCH SKIPPED: <reason>"`) enforced by `verify_move_contracts.py --strict`.

---

## 2. Gate 2 Handoff (Commander Sign-Off Required)

Present the saved `BLUEPRINT_<ID>-<slug>.md` artifact (never raw chat transcripts, per Independent Implementation Review) with `[COREpulse | ORGANIZE | Gate 2 Ready]` and **stop for Commander authorization** before entering Phase 3 (`RENDER` / Implementation). On Gate 4 (Independent Verification) completion, the blueprint's `corestream_state.gate_status` is updated to `CLOSED`.
