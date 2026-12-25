---
corestream_state:
  item_id: "M16-dual-deck-session-control"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  builder_session_id: "antigravity-a3261bff"
  reviewer_session_id: "hermes-hermai-ai-systems-engineer"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_M16-dual-deck-session-control.md"
---

# Gate-2 Execution Blueprint — Dual-Deck Architecture & Universal Session Control (Wave 1)

- **Source:** Gate-1 Approved `INLINE-dual-deck-session-control` (distilled from v2.3 raw proposal; adopted into MOVE 2.1/2.2 spirit)
- **Target Repo & Mode:** `C:\src\move` (`public-engine`)
- **Privacy Tier & Plane:** `tier-0-public` | `engine`
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + `DEC-06`) — slice-level `execution_hints` (`r0_deterministic`, `light`, `standard`, `deep`; zero vendor/model names)
- **Phase-3 Builder (`COREpump`) & Fresh Phase-4 Reviewer (`DEC-06`):** Builder session != independent fresh-context reviewer session (`system-evaluator` / fresh reviewer)
- **MVP Cutline:**
  - **IN (Wave 1, `1w` appetite):** Backwards-compatible Work Item schema extensions (`track`, `risk_tier`, `linked_intent_id`, `log_ref`, `"hotfix"`), new `work-intent.schema.json`, new `governance-policy.schema.json` + baseline `config/governance-policy.yaml`, deterministic Hotfix `R0` gate & `sprint_id` track guard in `scripts/mission_control_transition.py` + `scripts/compile_mission_control.py`, unit tests (`tests/test_dual_deck_policy.py`), and roster/deck doc alignment (`capabilities/skills/subsystem-manager/SKILL.md`, `capabilities/skills/davinci/SKILL.md`, `capabilities/skills/davinci/references/primary-council-roster.md`, `docs/ROADMAP.md`).
  - **OUT (Explicit Non-Goals):**
    - **Sync Tower Visualizer UI (`apps/sync-tower/frontend`):** Strictly untouched in Wave 1 — queued as the next topic right after Wave 1 lands.
    - **Wave 2 Runtime Hardening:** Hibernate-on-Gate checkpoints, extended tool-call idempotency ledger, and Island Mode on `mission_control_dispatch.py` / Hermes (sequenced as Wave 2).
    - External IDE harness turn interception (preserves `Rule 009`), enterprise cryptographic NHI vault, and `OI-four-pillar-design-core` (decoupled).

---

## 1. Architecture & Routing Diagrams

### Dual-Deck Topology (`Operations` vs. `Mission Control`) & `WorkIntent` Bridge

```mermaid
flowchart TD
    P["Principal (Human)"] --> DV["DaVinci (1-line Routing Stamp + 3-Question Rule)"]
    DV -->|"Express T0 (<=3 turns, 0 Red Lines)"| EXP["Boardless Chat (1 Specialist)"]
    EXP -.->|"Trips Red Line / T2 or max_turns"| OP
    DV -->|"Business / Deliverable (track: ops)"| OP["Upper Deck: Operations (Continuous Kanban)"]
    DV -->|"Engine / Module / Fix (track: sprint | runtime)"| MC["Lower Deck: Mission Control (Scrumban)"]

    subgraph OP_BOX["Operations Deck (Upper)"]
        OP --> OP_D["Advisory Design: business-org-architect"]
        OP --> OP_R["Execution: subsystem-manager (Deliverables & Installed Workflows)"]
    end

    subgraph MC_BOX["Mission Control Deck (Lower)"]
        MC --> L1["Lane 1: track: sprint (WIP 1-2) - Design -> Build -> Fresh DEC-06"]
        MC --> L2["Lane 2: track: runtime + 1 Reserved Hotfix Slot (WIP 2-3)"]
    end

    OP_R -->|"Downward WorkIntent (ops -> runtime)"| L2
    L2 -.->|"Upward Milestone / Blocked by System"| OP_R
```

### 3-Speed Routing & Risk-Tier Policy Flow (`T0` / `T1` / `T2`)

```mermaid
flowchart LR
    IN["Incoming Request"] -->|"T0: Read-only / <=3 turns"| S1["Speed 1: Express (Boardless, Auto-Approve)"]
    S1 -.->|"Trips T2 or >3 turns"| S3
    IN -->|"T1: <=2 non-kernel files, live blocker, 0 creep"| S2H["Speed 2a: Hotfix (Reserved Lane 2 Slot, R0 Gate)"]
    IN -->|"T1: Business deliverable or bounded <=5-file patch"| S2["Speed 2b: Standard Flow (Operations Kanban / Fast-Track)"]
    IN -->|"T2: 5 Red Lines / Schema / Core OS / Governed"| S3["Speed 3: Governed Sprint (DEC-06 + LAW-01 HITL Gate)"]
```

---

## 2. Final Locked MOVE Roster (`DEC-06` Intact, Zero New Standing Seats)

| Layer / Deck | Role (`capabilities/registry.yaml`) | Display Label | Accountable Ownership |
| :--- | :--- | :--- | :--- |
| **Cross-Deck** | `davinci` | DaVinci (Chief of Staff) | Front door, 1-line Routing Stamp, Discovery council, 5 Red Lines choreography |
| **Cross-Deck** | `galileo` | Galileo (Research & SoT) | Internal/external research, True Seeker contradiction checks, `006` index/citations |
| **Operations (Upper)** | `business-org-architect` | Business & Org Architect | Advisory design: ownership, decision rights, SOPs, handoffs |
| **Operations (Upper)** | `subsystem-manager` | Subsystem Manager (Holon Ops Manager) | Execution: runs daily workflows & installed modules, deliverables, `WorkIntent` dispatch |
| **Mission Control (Lower)** | `ai-systems-engineer` | AI Systems Engineer | Advisory design (Engine): MOVE core contracts, schemas, runtime boundaries, policy |
| **Mission Control (Lower)** | `solution-architect` | Solution Architect | Advisory design (Workspace): technical architecture, integrations, blueprints |
| **Mission Control (Lower)** | `implementation-guard` + `test-driven-development` | Builder | Execution: OS sprints, module builds, and urgent hotfixes against approved blueprints |
| **On-Demand (2-Hop Max)** | `product-manager`, `systems-analyst`, `deployment-operations`, `security-audit`, `technical-writer`, `scriba`, `folio` | On-Demand Specialists | PRDs, I/O contracts, packaging/health, security, docs & publishing (+ elastic SMEs) |
| **Independent Assurance** | `system-evaluator` + Fresh `DEC-06` Reviewer | Independent Reviewer | Behavioral evaluation & fresh-context verification (`builder_session_id != reviewer_session_id`) |

*(Topics `MC-TOPIC-01` remain untouched with `0` new attributes.)*

---

## 3. Exact File Touchlist (Wave 1 Slices `M16.1`–`M16.4`)

### Slice `M16.1` — Schemas & Policy Contract (`execution_hints`: `strength: standard`, `locality: local_preferred`)
- `[EDIT]` `config/schema/work-item.schema.json` — Add optional `track` (`ops | sprint | runtime`), `risk_tier` (`T0 | T1 | T2`), `linked_intent_id` (`string | null`), `log_ref` (`string | null`), and allow `"hotfix"` in `execution_mode`.
- `[CREATE]` `config/schema/work-intent.schema.json` — Declarative `WorkIntent` contract (`intent_id`, `source_item_id`, `workspace_id`, `owner_role`, `goal`, `risk_tier`, `budget_envelope`, `status`, `linked_runtime_item_id`, `upward_badge`, `created_at`).
- `[CREATE]` `config/schema/governance-policy.schema.json` — JSON Schema for `config/governance-policy.yaml` (`risk_tiers` `T0`/`T1`/`T2`, `circuit_breakers`, `hotfix_gate`, `scope_jail`, `log_streams`).
- `[CREATE]` `config/governance-policy.yaml` — Canonical MOVE baseline mapping `T0` (autonomous read/scratchpad), `T1` (`fast-track` bounded), `T2` (5 Red Lines HITL), Hotfix 3-rule criteria (`max_files: 2`, `non_kernel_only: true`, `blocking_live_work: true`, `zero_scope_creep: true`), and Boardless-to-Boarded promotion thresholds (`max_turns: 3`).

### Slice `M16.2` — Deterministic `R0` Engine Guards (`execution_hints`: `strength: standard`, `locality: local_preferred`)
- `[EDIT]` `scripts/mission_control_transition.py` — Enforce `sprint_id` only on `track == "sprint"` (or legacy items with `track is None`), validate `risk_tier`/`track` when provided, and add deterministic Hotfix eligibility check (`<=2` non-kernel files, blocking live work, zero scope creep) for `execution_mode == "hotfix"`.
- `[EDIT]` `scripts/compile_mission_control.py` — Surface optional `track`, `risk_tier`, `linked_intent_id`, `log_ref` in compiled snapshot items and track-filtered counts (`ops`, `sprint`, `runtime`) while preserving full backwards compatibility with existing `continuity/items/*.yaml`.

### Slice `M16.3` — Unit Tests & Contract Verification (`execution_hints`: `strength: standard`, `locality: local_preferred`)
- `[CREATE]` `tests/test_dual_deck_policy.py` — Validate `work-item.schema.json` backwards compatibility + new fields, `work-intent.schema.json`, `governance-policy.yaml` against `governance-policy.schema.json`, Hotfix 3-rule pass/fail cases, and `sprint_id` on `track: ops` rejection.

### Slice `M16.4` — Roster, Routing Stamp & Roadmap Alignment (`execution_hints`: `strength: light`, `locality: local_preferred`)
- `[EDIT]` `capabilities/skills/subsystem-manager/SKILL.md` — Sharpen Upper-Deck (`Operations`) execution ownership: deliverable production, workflow/module running, `WorkIntent` dispatch to Lower Deck (never building software on Upper Deck), keeping `<150` lines.
- `[EDIT]` `capabilities/skills/davinci/SKILL.md` — Add the 1-line **Routing Stamp** (`[Workspace | Deck/Track | Lead | Speed | Milestone]`) and 3-Question intake rule, keeping `<150` lines.
- `[EDIT]` `capabilities/skills/davinci/references/primary-council-roster.md` — Align deck labels (`Operations` & `Mission Control`) and locked roster symmetry.
- `[EDIT]` `docs/ROADMAP.md` — Update §4 Dual-Deck labels (`Operations` vs. `Mission Control`) and add `M16` (Wave 1 Architecture & Session Control Contracts; Wave 2 Runtime Hardening; Next Topic: Sync Tower Visualizer UI).

---

## 4. Data Contracts / Interfaces

1. **`config/schema/work-item.schema.json` (Additive Optional Fields):**
   - `track`: `["string", "null"]`, `enum: ["ops", "sprint", "runtime", null]`
   - `risk_tier`: `["string", "null"]`, `enum: ["T0", "T1", "T2", null]`
   - `linked_intent_id`: `["string", "null"]`, `pattern: "^INT-[A-Za-z0-9._-]+$"`
   - `log_ref`: `["string", "null"]`
   - `execution_mode`: `enum: ["fast-track", "governed", "hotfix", null]`
2. **`config/schema/work-intent.schema.json`:**
   - Required: `intent_id` (`^INT-[A-Za-z0-9._-]+$`), `source_item_id`, `workspace_id`, `owner_role`, `goal`, `risk_tier` (`T0 | T1 | T2`), `status` (`queued | active | blocked | completed | failed`), `created_at`.
   - Optional: `linked_runtime_item_id`, `output_schema`, `budget_envelope` (`max_turns`, `max_tokens`, `max_wall_time_sec`), `upward_badge`.
3. **`config/governance-policy.yaml`:**
   - `risk_tiers` (`T0_autonomous`, `T1_bounded`, `T2_critical` mapped to 5 Red Lines), `circuit_breakers` (`express_boardless.max_turns: 3`, `standard_runtime`), `hotfix_gate` (`max_files: 2`, `non_kernel_only: true`, `blocking_live_work: true`, `zero_scope_creep: true`), `scope_jail` (`denied_write_paths_for_runtime`), and `log_streams` (5 append-only streams).

---

## 5. Deterministic Verification Commands (`R0` for Phase 3 `SMOKE-TEST`)

1. `py -3 -B -m unittest tests/test_dual_deck_policy.py scripts/test_mission_control.py scripts/test_mission_control_ranker.py scripts/test_mission_control_router.py -v`
2. `py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --verify`
3. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`

---

## 6. Station 4 (`VALIDATE`) QA Checklist

- [x] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "EVOLVE"`, `subsystem: "COREpurify"`, `gate_status: "CLOSED"`) saved at `docs/blueprints/BLUEPRINT_M16-dual-deck-session-control.md`.
- [x] **Fresh-Context Isolation (`DEC-06`):** Explicit Phase-3 Builder (`COREpump`) and separate Fresh Phase-4 Reviewer (`COREpurify`) assigned.
- [x] **Zero Scope Creep:** Every file in the touchlist maps directly to Wave 1 (`M16.1`–`M16.4`); Visualizer UI (`apps/sync-tower/frontend`) and Wave 2 runtime hardening are excluded.
- [x] **Anti-Recursion & Depth-2 Cap:** Reuses `work-item.schema.json`, `mission_control_transition.py`, `compile_mission_control.py`, and existing roster slugs with zero duplicate skills.
- [x] **Privacy & Secret Safe:** `tier-0-public` only; zero Tier-2 secrets; zero `personal-intelligence` references.
- [x] **Blind-Execution Ready & Fallback Clear:** Phase 3 (`COREpump`) can execute the exact touchlist and `R0` verification commands without inventing design decisions.
