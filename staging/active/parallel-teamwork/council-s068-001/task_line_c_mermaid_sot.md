# Task Contract: `line_c_mermaid_sot` (`OI-mermaid-sot-convention`)

- **run_id:** `council-s068-001`
- **trace_id:** `tr-s068-pt-council-001`
- **task_id:** `line_c_mermaid_sot`
- **privacy_tier:** `tier-0-public`
- **depth:** `2 (atomic)`
- **mode:** `council` (strictly read-only; zero file edits; zero secret injection)
- **allow_paid_escalation:** `false`

## Context & Approved Gate-1 Convention (`OI-mermaid-sot-convention`, Rank #3, `ORGANIZE` / `GATE_1_APPROVED`, `fast-track`)
- Gate 1 SOT convention for Mermaid diagrams in MOVE 2.1.0: **BOTH** (status quo):
  - Standalone `.mmd` files are the SOT for cross-cutting/aggregate views not owned by a single doc (baseline: `continuity/views/roadmap.mmd`, 60 lines).
  - Inline fenced ```` ```mermaid ```` blocks are the SOT for doc-local illustrations adjacent to prose (baseline: 7 blocks across `docs/ROADMAP.md` x2, `MOVE_2_1_HOLONIC_ARCHITECTURE.md` x2, `CORE_COREstream_Engine_Whitepaper.md` x1, `BLUEPRINT_M16-dual-deck-session-control.md` x2).
- Rule: never duplicate the same diagram in both forms; standalone `.mmd` must be wrapped in a fenced block (temp `.md`) for `@sysid/mmdlint` v0.5.0 R0 validation since the linter parses `.md` fenced blocks only.
- Wiring `mmdlint` into CI/Gate 1.5 is **deferred** (`verify_move_contracts.py` has zero mermaid references today; `mmdlint` not installed locally).
- Current working tree already has uncommitted edits in `capabilities/skills/workflow-diagrams/SKILL.md` (v0.2.0) and `.gitignore`.

## Deliverable & Acceptance Criteria
Return a concise Markdown **`fast-track` Organize & Delivery Checklist** (<= 400 words) containing:
1. Exact files to inspect/finalize (e.g., `capabilities/skills/workflow-diagrams/SKILL.md`, `.gitignore`, `continuity/items/OI-mermaid-sot-convention.yaml`, and any doc/index touchpoints).
2. Deterministic `R0` checks required before closing (`verify_move_contracts.py --strict`, `compile_mission_control.py --verify`).
3. Concrete Gate-4 / `fast-track` closure criteria and explicit non-goals (confirming CI `mmdlint` remains deferred).
