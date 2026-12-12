---
name: core-gate-router
capability_id: cap-core-gate-router
description: >-
  Cross-phase C.O.R.E. governance router for the COREstream workflow engine in MOVE. Use at session start or whenever thinking through a new idea, flow, skill, script, or task that crosses between CONCEIVE (COREspark in-session or via S.E.E.D.), ORGANIZE (COREpulse), RENDER (COREpump), and EVOLVE (COREpurify) to enforce Macro-Gates 1-4, Depth-2 cap, Fresh-Context Gate boundaries, HALT rules, Scope Protection (seed.py new), and privacy-tier rules.
version: "0.2.3"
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
  context: core-stream-governance
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
metadata:
  hermes:
    tags: ['core-gate-router', 'core-stream', 'governance', 'gates', 'macro-gates']
    related_skills: ['core-conceive-spark', 'core-organize-blueprint', 'core-render-guard', 'session-closeout-sync']
---

# C.O.R.E. Cross-Phase Gate Router (`COREstream` v1.1.3 — `LAW-01`–`LAW-06`)

> **Canon SoT:** `C:\src\move\governance\core-lifecycle.md`  
> **Ontology (`DEC-05`):** **C.O.R.E.** = System | **COREstream** = Session-Orchestrated Workflow Engine | **`COREspark` / `COREpulse` / `COREpump` / `COREpurify`** = Depth-2 Fractal Subsystems | **S.E.E.D.** = Optional long-term idea incubator utilizing `COREspark` (invisible to roadmap until promoted)  
> **Telemetry Anchor (emit at phase/gate transitions only):** `[<HOLON> | <PHASE> | <GATE STATUS>]`

Prevents silent phase-crossing (e.g., drifting from brainstorming directly into production builds) and enforces MOVE's **Two-Tier Gate Policy** and **Fresh-Context Gate Boundaries** across all AI participants.

---

## 1. Phase Identification & Routing Table

| Active Work Type | C.O.R.E. Phase | Subsystem / Skill to Load | Default Agent(s) | Hard Exit Gate (HITL Required) |
| :--- | :--- | :--- | :--- | :--- |
| Thinking through a new idea, fuzzy flow, skill, script, app, or S.E.E.D. spark | **Phase 1: `CONCEIVE`** | `COREspark` *(in-session default; optional S.E.E.D. save-point)* → `core-conceive-spark` | ChatGPT Plus / Frontier or AGY; `seed.py` (`R0` if S.E.E.D.); `qwen3:4b` (`R2`) | **Gate 1:** Quantified Concept Brief (inline fast-track to `COREpulse` **or** `seed.py promote` → `PROMOTION_BRIEF_<ID>.md`; or park in `seed-vault` without roadmap impact) |
| Scoping requirements, schemas, file touchlists, `OI-*` | **Phase 2: `ORGANIZE`** | `COREpulse` → `core-organize-blueprint` | ChatGPT Plus or AGY Pro Architect; `R0` schema checks | **Gate 2:** Validated Execution Blueprint (`move/docs/blueprints/BLUEPRINT_<ID>-<slug>.md`) signed off by Commander |
| Writing code, scripts, skills, or configs per blueprint | **Phase 3: `RENDER`** | `COREpump` → `core-render-guard` | AGY Pro IDE (primary builder) + `R0–R3` support | **Gate 3:** Built strictly to spec; `R0` lint/tests/secret-scan green; `git diff --stat` |
| Auditing QA/privacy, committing, pushing, Notion, Harvest | **Phase 4: `EVOLVE`** | `COREpurify` → `session-closeout-sync` | **Fresh** AGY Reviewer / Hermes / ChatGPT Plus QA; `R0` sync bus | **Gate 4:** Fresh QA passed + 4-line Checkpoint Receipt + Harvest done |

---

## 2. Two-Tier Gate Policy, Depth-2 Cap & Fresh-Context Rule (`LAW-01`, `DEC-06`)

1. **Macro-Gates 1–4 are BLOCKED BY DEFAULT:** Never cross from `CONCEIVE → ORGANIZE`, `ORGANIZE → RENDER`, `RENDER → EVOLVE`, or `EVOLVE → Ship/Push` without explicit Commander sign-off.
2. **Adaptive Micro-Stations & Max Fractal Depth = 2:** Macro C.O.R.E. → 4 Micro-stations (`c→o→r→e`) only. Micro-stations **never** spawn sub-C.O.R.E. cycles. Inside `RENDER` and `EVOLVE`, fast-track deterministic `R0`-verified micro-steps; pause on architecture ambiguity, destructive actions, or external writes.
3. **Fresh-Context Gate Boundary (`DEC-06`):** Only the Gate artifact crosses Macro-Gates 1–4 (never raw chat transcripts). `COREpurify` must execute in a fresh reviewer context separate from the `COREpump` builder.
4. **No Blind Sign-Offs (Show-Before-Gate):** Before requesting Commander sign-off at any Macro-Gate (1–4), the agent **must** either (a) render the Gate artifact inline (Gate 1: Concept Brief/Profile; Gate 2: Blueprint + touchlist; Gate 3: `git diff --stat` + checks; Gate 4: Fresh QA + Checkpoint Receipt), or (b) if large on disk, link the file + summarize it and explicitly offer *"Show full artifact before approving"* so Ivan can review, modify, or expand before locking.

---

## 3. Canonical `COREstream` State Contract & Blueprint Location

Any work item crossing a session or agent boundary carries this YAML header (stored in the Gate-1 Brief, canonical Gate-2 Blueprint at `C:\src\move\docs\blueprints\BLUEPRINT_<ID>-<slug>.md`, or Handoff Packet):

```yaml
corestream_state:
  item_id: "OI-XXX | SEED-XXX"
  phase: "CONCEIVE | ORGANIZE | RENDER | EVOLVE"
  subsystem: "COREspark | COREpulse | COREpump | COREpurify"
  gate_status: "IN_PROGRESS | AWAITING_GATE_1 | AWAITING_GATE_2 | AWAITING_GATE_3 | AWAITING_GATE_4 | HALTED | CLOSED"
  privacy_tier: "tier-0-public | tier-1-personal-private | tier-2-local-only"
  active_agent: "antigravity | chatgpt-plus | hermes | ollama-local | copilot-tier0 | claude-cowork | codex | unassigned"
  artifact_pointer: "<repo-relative path to Promotion Brief, Blueprint, or Diff/PR>"
  # Optional DEC-06 fresh-context provenance (validated by scriba-audit when both are set):
  builder_session_id: "<optional COREpump builder session/conversation ID>"
  reviewer_session_id: "<optional COREpurify fresh reviewer session/conversation ID (!= builder_session_id)>"
```

---

## 4. Mandatory HALT Triggers (`LAW-04`)

Trigger **`[HALT — Commander Input Required]`** immediately if any of these occur:
- **Runaway Phase-Skipping / Depth Violation:** Agent begins writing production code without a Gate-2 blueprint, attempts >2 fractal depth, or creates an unregistered Git repo under `C:\src\`.
- **Blueprint Mutation / Scope Creep:** New feature proposed mid-`ORGANIZE`, `RENDER`, or `EVOLVE`.
- **Anti-Rework Threshold:** **2 consecutive failed fix attempts** on local `R2`/`R3` → emit a compact `<2K` Handoff Packet to `R4`/Commander.
- **Privacy / Secret Violation:** Tier-2 secret in diff, Tier-1 data routed to free cloud / Copilot work-safe, or any attempt to push/mirror a `mode: private-vault` repo (`seed-vault`).

---

## 5. One-Line Scope Protection Sink (`LAW-03`)

Whenever an unplanned idea surfaces during Phases 2–4, reject it from the active blueprint and capture it cleanly in the optional external `seed-vault` (if configured) so nothing is lost:
```powershell
python <SEED_PIPELINE_DIR>/scripts/seed.py --vault <SEED_VAULT_DIR> new "<idea title>" --spark sporadic --note "<1-2 line context>"
```
