---
version: "1.1.3"
ecosystem: "move"
system: "C.O.R.E."
orchestration_engine: "COREstream"
status: "Canonized"
privacy_tier: "tier-0-public"
owner: "move-common"
---

# C.O.R.E. / `COREstream` — Unified Engine Model White Paper

> **Canonical Git SoT:** `C:\src\move\docs\architecture\CORE_COREstream_Engine_Whitepaper.md`  
> **Governance SoT:** [`core-lifecycle.md`](../../governance/core-lifecycle.md) *(full Gates 1–4 apply to the **Governed** lane; Express, Hotfix, and Mission Control `DAVINCI Takeover` follow the 3 Fast-Track Modes)* · [`data-classification.md`](../../governance/data-classification.md) · [`harvest-protocol.md`](../../governance/harvest-protocol.md)  
> **Lighthouse Ecosystem:** **MOVE** (*Model for Virtuous Operational Evolution*)

---

## 1. Executive Engine Model & Canonical Ontology Hierarchy (`DEC-05`)

**MOVE** is the personal AI operating ecosystem. Inside MOVE, **C.O.R.E.** is the 4-phase production lifecycle **system**, **`COREstream`** is the session-orchestrated **workflow engine** that moves work items across C.O.R.E. states and specialized agents, and **`COREspark`**, **`COREpulse`**, **`COREpump`**, and **`COREpurify`** are the four **depth-2 fractal subsystems** (**Max Fractal Depth = 2**; micro-stations never spawn sub-C.O.R.E. cycles).

| Layer | Name | Role |
| :--- | :--- | :--- |
| **Ecosystem** | **MOVE** | Personal AI operating ecosystem (Common Engine + isolated User/Org Vaults, privacy tiers) |
| **System** | **C.O.R.E.** | 4-phase production lifecycle ontology, 6 Governance Laws (`LAW-01`–`LAW-06`), Macro-Gates 1–4 |
| **Workflow Engine** | **`COREstream`** | Session-orchestrated state engine moving a work item across C.O.R.E. states & specialized agents |
| **Fractal Subsystems (Depth 2)** | `COREspark` · `COREpulse` · `COREpump` · `COREpurify` | The 4 phase subsystems, each executing its own 4-station `c→o→r→e` micro-cycle |
| **Optional Incubator** | **S.E.E.D.** (`seed-pipeline` + `seed-vault`) | Long-term persistent memory & CLI for unscheduled MOVE ideas; utilizes `COREspark` when parked |
| **Executors** | **Agents / Participants** | Specialized per subsystem/station with fresh-context handoffs across Macro-Gates (`DEC-06`) |

---

## 2. Master `COREstream` State-Flow & Subsystem Architecture

```mermaid
flowchart TD
    Entry["Frictionless Entry: Spark, Flow, Skill, Script, or Pain Point"] --> P1
    subgraph P1["Phase 1: CONCEIVE (COREspark v1.1.3)"]
        S1["1. CLARIFY (raw)"] --> S2["2. SHAPE (brainstormed)"] --> S3["3. FRAME (concept)"] --> S4["4. STABILIZE (ready)"]
    end
    S4 -->|"Exit A: Pause / Park at Any Station"| SEED["S.E.E.D. Incubator (seed-vault local-only, off roadmap)"]
    SEED -->|"Later: seed.py promote (Gate 1)"| G1{"Macro-Gate 1: Commander Sign-Off"}
    S4 -->|"Exit B: Ready Now (Inline Brief)"| G1
    G1 -->|"Approved + corestream_state"| P2
    subgraph P2["Phase 2: ORGANIZE (COREpulse v1.1.1)"]
        O1["1. ANALYZE"] --> O2["2. STRUCTURE"] --> O3["3. BLUEPRINT"] --> O4["4. VALIDATE"]
    end
    O4 --> G2{"Macro-Gate 2: Blueprint Signed Off"}
    G2 -->|"C:/src/move/docs/blueprints/BLUEPRINT_ID-slug.md"| P3
    subgraph P3["Phase 3: RENDER (COREpump v1.1.1)"]
        R1["1. STAGE"] --> R2["2. SCAFFOLD"] --> R3["3. FABRICATE (+ AI_PROMPTER)"] --> R4["4. SMOKE-TEST (R0 Green)"]
    end
    R3 -.->|"2 Consecutive R2/R3 Failures (LAW-04)"| HALT["HALT: <2K Handoff Packet to Commander"]
    R4 --> G3{"Macro-Gate 3: Build & R0 Verified"}
    G3 -->|"DEC-06 Fresh-Context Handoff"| P4
    subgraph P4["Phase 4: EVOLVE (COREpurify v1.1.1)"]
        E1["1. INSPECT (Step 0: DEC-06 Check)"] --> E2["2. REFINE"] --> E3["3. CERTIFY (4 Pillars + SCRIBA)"] --> E4["4. HARVEST"]
    end
    E4 --> G4{"Macro-Gate 4: Receipt + CLOSED"}
    G4 -->|"Emergent Sparks (LAW-03)"| SEED
```

---

## 3. The Four Depth-2 Fractal Subsystems (Unified Specification)

### Phase 1 — `CONCEIVE` (`COREspark` `v1.1.3`)
- **Micro-Cycle:** `CLARIFY` *(Philosopher / Analyst)* → `SHAPE` *(Structural Ideator)* → `FRAME` *(Modeler)* → `STABILIZE` *(Validator — Dynamic 2–3 Lens Committee)*.
- **Socratic Default (`CLARIFY → SHAPE` `decision-interview` Contract):** Inspect repo/environment facts first (`decision-interview` Rule 1), ask **1 blocking question per turn** with `(Recommended)` first + brief trade-offs + `Other` when consequential decisions remain unresolved (`decision-interview` Rules 2–3), fast-forward immediately to `FRAME` when pre-bounded or clear (`decision-interview` Rule 4), and adapt to clickable choices, numbered plain-chat options, or `[HALT — Commander Input Required]` in non-interactive runs (`agy -p`; ref: `C:\src\move\capabilities\skills\decision-interview\SKILL.md`).
- **Mode A — Standalone / In-Session (Default):** Triggered whenever thinking through a new idea, fuzzy flow, process, skill, script, or app live in-session — **zero upfront `S.E.E.D.` overhead**.
- **Mode B — Optional `S.E.E.D.` Save-Point (`C:\src\seed-vault`):** Park unfinished or unscheduled MOVE ideas at any station (`CLARIFY → raw`, `SHAPE → brainstormed`, `FRAME → concept`, `STABILIZE → ready`). Ideas in `seed-vault` stay strictly local-only (`mode: private-vault`, never pushed to GitHub or mirrored to Notion) and remain **off** personal roadmaps until promoted at Gate 1 (`seed.py promote`).
- **Exits:** **Exit A** (park locally in `seed-vault`) or **Exit B** (Direct Fast-Track via compact inline Gate-1 Concept Brief + `corestream_state` straight to `COREpulse`, or `seed.py promote` → `briefs/PROMOTION_BRIEF_<ID>.md`).

### Phase 2 — `ORGANIZE` (`COREpulse` `v1.1.1`)
- **Micro-Cycle:** `ANALYZE` *(Systems Analyst)* → `STRUCTURE` *(Information Architect)* → `BLUEPRINT` *(Solutions Architect)* → `VALIDATE` *(Devil's Advocate / QA Lead)*.
- **Canonical Blueprint Storage:** `C:\src\move\docs\blueprints\BLUEPRINT_<ID>-<slug>.md` (or `<target-repo>/docs/blueprints/BLUEPRINT_<ID>-<slug>.md`).
- **Mandatory Contracts:** Embeds the `corestream_state` YAML frontmatter header, classifies Privacy Tier (`tier-0-public` or `tier-1-personal-private`; zero Tier-2 secrets, `${VAR_NAME}` placeholders only; never stores raw `seed-vault` drafts), locks deterministic `R0` verification commands, and assigns both the **Phase-3 Builder Agent (`COREpump`)** and **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`)**.
- **Exit Gate (Gate 2):** Commander-validated blueprint with zero creative ambiguity for Phase 3.

### Phase 3 — `RENDER` (`COREpump` `v1.1.1`)
- **Micro-Cycle (Adaptive Micro-Gates):** `STAGE` *(Build Engineer)* → `SCAFFOLD` *(Systems Integrator)* → `FABRICATE` *(Production Builder)* → `SMOKE-TEST` *(Test Engineer / Conformance Auditor)*.
- **Blind Execution:** Strictly forbidden to invent features or mutate the Gate-2 blueprint. Verifies Gate-2 `corestream_state` + `artifact_pointer` on entry.
- **`AI_PROMPTER` Prompt-Worker Module:** Hosted inside `FABRICATE` to render prompt, `SKILL.md`, or template artifacts deterministically from Gate-2 Data Contracts and MVP Cutline (`${VAR_NAME}` placeholders, zero Tier-2 secrets, `R0` schema validation).
- **Guardrails:** `LAW-03` Scope Protection routes any emergent idea to `seed.py new`; `LAW-04` triggers immediate **HALT** after 2 consecutive failed fix attempts (emitting a `<2K` Handoff Packet to Commander).
- **Exit Gate (Gate 3):** Rendered artifact built to spec, `R0` lint/tests/secret-scan green, `git diff --stat` matches touchlist, and Gate-3 `corestream_state` emitted for a fresh `COREpurify` reviewer.

### Phase 4 — `EVOLVE` (`COREpurify` `v1.1.1`)
- **Micro-Cycle (Adaptive Micro-Gates):** `INSPECT` *(QA Auditor / Security Reviewer)* → `REFINE` *(Reliability Engineer)* → `CERTIFY` *(Release Manager)* → `HARVEST` *(Knowledge Steward / Systems Evolver)*.
- **`DEC-06` Fresh-Context Reviewer Check (Step 0 of `INSPECT`):** Verifies the QA reviewer is a fresh session, subagent, or participant distinct from the `COREpump` builder (if running in the same session, emits `[DEC-06 Warning: Same-Session Self-Review]` and requests a fresh reviewer or explicit Commander waiver).
- **4-Pillar Closeout (`CERTIFY`):**
  1. **Git:** Policy-gated commit + push with MOVE trailers (`Agent:`, `Item:`, `Handoff-To:`, `Sync-Needed:`).
  2. **Local Continuity:** Update `C:\src\move\continuity\current-state.yaml` / `C:\src\users\<user>\workbench\` and mark active blueprint `corestream_state.gate_status: CLOSED`.
  3. **Contract Verification:** Run `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict`.
  4. **Projection Deltas (`SCRIBA`):** Emit adapter-agnostic projection deltas conforming to `config/schema/projection-delta.schema.json` (with Option B Drift Guard) and record sync receipts in `C:\src\move\continuity\receipts\`.
- **Harvest & Receipt (`HARVEST`):** Run the 5-question `C:\src\move\governance\harvest-protocol.md` check, route next-cycle sparks to `seed-vault`, and emit the mandatory 4-line **Checkpoint Receipt**.

---

## 4. `COREstream` State Machine Contract

Any work item crossing a session or agent boundary carries this minimal YAML header (no heavy runtime daemon required):

```yaml
corestream_state:
  item_id: "OI-XXX | SEED-XXX | INLINE-<slug>"
  phase: "CONCEIVE | ORGANIZE | RENDER | EVOLVE"
  subsystem: "COREspark | COREpulse | COREpump | COREpurify"
  gate_status: "IN_PROGRESS | AWAITING_GATE_1 | AWAITING_GATE_2 | AWAITING_GATE_3 | AWAITING_GATE_4 | HALTED | CLOSED"
  privacy_tier: "tier-0-public | tier-1-personal-private | tier-2-local-only"
  active_agent: "antigravity | chatgpt-plus | hermes | ollama-local | copilot-tier0"
  artifact_pointer: "inline | briefs/PROMOTION_BRIEF_SEED-XXX.md | docs/blueprints/BLUEPRINT_<ID>-<slug>.md"
```

---

## 5. Agent-to-Subsystem Routing & Fresh-Context Matrix (`DEC-06`)

The active harness decides model routing (`009` & `P-02`).

| Phase & Subsystem | Primary Agent(s) | Supporting / `R0` Deterministic Checks | Gate Handoff Artifact |
| :--- | :--- | :--- | :--- |
| **1. `CONCEIVE` (`COREspark`)** | ChatGPT Plus / Frontier Architect or Antigravity | `seed.py` (`R0` if `S.E.E.D.`) | **Gate 1:** Inline Concept Brief or `PROMOTION_BRIEF_<ID>.md` |
| **2. `ORGANIZE` (`COREpulse`)** | ChatGPT Plus or Antigravity Pro Architect | `execution-blueprint-planner`, `R0` schema/repo checks | **Gate 2:** `docs/blueprints/BLUEPRINT_<ID>-<slug>.md` |
| **3. `RENDER` (`COREpump`)** | Antigravity Pro IDE (primary builder) | `R0` checks (`verify_move_contracts.py --strict`) | **Gate 3:** Rendered artifact + green `R0` + `git diff --stat` |
| **4. `EVOLVE` (`COREpurify`)** | **Fresh** Antigravity Reviewer / Hermes / ChatGPT Plus QA | `R0` contract & secret-scan verification | **Gate 4:** 4-line Checkpoint Receipt + Harvest + `CLOSED` state |

---

## 6. Canonized Governance Laws & Locked Decisions

- **Laws (`LAW-01`–`LAW-06`):** `LAW-01` HITL Macro-Gate Sovereignty (Gates 1–4 blocked by default; adaptive micro-stations); `LAW-02` Zero-Trust Input Scrutiny; `LAW-03` Scope Protection (`seed.py new` sink); `LAW-04` HALT & Anti-Rework Protocol (2-attempt fix limit); `LAW-05` Privacy-First & Anti-Recursion Alignment (`Tier 0/1/2`, `seed-vault` local-only, `[HOLON | STAGE | HITL GATE]` at transitions only); `LAW-06` Commercial Plane Isolation (`personal` vs. `opusmorph`).
- **Decisions (`DEC-01`–`DEC-06`):** `DEC-01` Two-Tier Gate Policy; `DEC-02` Lean Telemetry Cadence (`<8K` friendly); `DEC-03` Git SoT + Historical Archive; `DEC-04` Phase 4 Skill Consolidation (`session-closeout-sync`); `DEC-05` Ontology Lock (`C.O.R.E.` System / `COREstream` Engine / 4 Depth-2 Subsystems / `S.E.E.D.` Optional Incubator); `DEC-06` Multi-Agent Routing & Fresh-Context Isolation.

---

## 7. Executable Skill Suite & `R0` Tooling Map

| Component | Version | Canonical Path |
| :--- | :--- | :--- |
| **`lifecycle-gate-router`** | `0.2.2` | `C:\src\move\capabilities\skills\lifecycle-gate-router\SKILL.md` |
| **`concept-ideation`** | `0.2.2` | `C:\src\move\capabilities\skills\concept-ideation\SKILL.md` |
| **`execution-blueprint-planner`** | `0.2.0` | `C:\src\move\capabilities\skills\execution-blueprint-planner\SKILL.md` |
| **`implementation-guard`** | `0.2.0` | `C:\src\move\capabilities\skills\implementation-guard\SKILL.md` |
| **`session-closeout-sync`** | `0.3.1` | `C:\src\move\capabilities\skills\session-closeout-sync\SKILL.md` |
| **`scriba` (`SCRIBA`)** | `0.5.0` | `C:\src\move\capabilities\skills\scriba\SKILL.md` |
| **`R0` Contract Verifier** | `0.1.0` | `C:\src\move\scripts\verify_move_contracts.py` |
| **`R0` `S.E.E.D.` CLI** | `0.1.0` | `C:\src\seed-pipeline\scripts\seed.py` |
