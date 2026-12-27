# C.O.R.E. Lifecycle Governance

## 4-Phase Lifecycle

1. **CONCEIVE — Ideation (Ideation)** — Concept framing, problem definition, and Gate 1 approval (Concept Brief, `C05`).
2. **ORGANIZE — Blueprint Planning (Blueprint Planning)** — Systems analysis, structure, Gate-2 Execution Blueprint (`BLUEPRINT_<ID>-<slug>.md`), and QA validation.
3. **RENDER — Implementation (Implementation)** — `STAGE -> SCAFFOLD -> FABRICATE -> SMOKE-TEST` with blind adherence to the Gate-2 blueprint and deterministic script-tier (deterministic script) verification.
4. **EVOLVE — Independent Verification (Independent Verification)** — Independent Phase-4 verification, fresh-session continuation check (`M2-4a`), and Gate-3/4 closeout.

## Human Gate Approval Authority & Proportionality (MOVE 2.1)

- **Fast-Track Exemption (`execution_mode: "fast-track"`):** Localized `<= 5`-file, reversible patches touching zero 5 Red Lines (no secrets, no cross-workspace/privacy boundary changes, no schema/contract breaks, no external spend/push, no core governance rewrites) may execute directly with deterministic script-tier (deterministic script) verification and a `dec06_waiver` without a Gate-2 Blueprint.
- **Governed Mode (`execution_mode: "governed"`):** All architectural, schema, multi-file, or Red-Line work follows the 5 Red Lines and macro-gates:
  - **Gate 1:** Approves concept only (`CONCEIVE -> ORGANIZE`). Does not authorize blueprint build or repo creation.
  - **Gate 2:** Approves Execution Blueprint (`ORGANIZE -> RENDER`). Required before creating `C:\src\move\` or sibling workspace repos.
  - **Gate 3:** Approves Phase-3 build output (`RENDER -> EVOLVE`).
  - **Gate 4:** Approves release / promotion to authoritative status.

## Independent Implementation Review

- `builder_session_id != reviewer_session_id` is mandatory.
- Phase-4 verification and `M2-4a` fresh-session continuation must run in a fresh reviewer context separate from the Phase-3 Implementation builder, receiving only the authoritative continuity/blueprint/receipt artifacts (never raw builder chat history).
