# PROMOTION_BRIEF_OI-documentation-system

**Gate:** 1 (Concept Brief) · **Status:** PROMOTED (candidate → Gate-1 mandate) · **Date:** 2026-12-23  
**Item:** OI-documentation-system · **Lane:** backlog → CONCEIVE · **Gate status:** PENDING → GATE-1  
**Accountable role:** davinci · **Needs Ivan:** yes (authorized 2026-12-23)

## Purpose
Establish the MOVE 2.0 Documentation Operating Model as a formal Gate-1 capability, replacing the staged candidate brief with a promoted mandate that gates all documentation work through Minimum Gate Floor, Proportionality Tiers, Phase-Entry Readiness Pull, BLOCKING_GAP/NON_BLOCKING_DOC triage, Living System Docs with deterministic R0 staleness detection, and unidirectional Git→platform projection with a per-project FOLIO target.

## Source
Candidate brief staged at `workbench/inbox/2026-12-12-move-doc-operating-model.md` (DRAFT, not previously a mandate). Zero writes to `profile/` or `C:/src/move/` were made during drafting.

## Six Components (promoted as Gate-1 mandate)

1. **Minimum Gate Floor (always on)**
   - Gate 1: Inline or short concept brief (`PROMOTION_BRIEF_<ID>.md`)
   - Gate 2: `docs/blueprints/BLUEPRINT_<ID>-<slug>.md`
   - Gate 3: Working artifact + green `R0` verification (`verify_move_contracts.py --strict`)
   - Gate 4: `continuity/receipts/RECEIPT_<ID>.md` + `continuity/current-state.yaml` update
   - Participant reports: invoked specialists (`galileo`, `solution-architect`, `system-evaluator`, `scriba`, etc.) save bounded evidence reports without heavy whitepapers.

2. **Guidelines, not rigid rules (3 Proportionality Tiers)**
   - Lite: bounded `OI-*`
   - Standard: subsystem
   - Venture/Enterprise: full spec
   - Ivan or any phase may pull a detailed whitepaper, diagram, or spec early when needed.

3. **Pre-Gate Forward Prompt & Phase-Entry Readiness Pull**
   - At each gate, davinci asks: "Is there anything else we need to produce for the next phase?"
   - At phase start, lifecycle verifies input readiness. Missing inputs kick back at most 1 time automatically within the same phase.
   - 2nd kickback or any kickback crossing an already signed-off Gate HALTs (LAW-04) and escalates to Lead / Ivan.

4. **BLOCKING_GAP vs NON_BLOCKING_DOC (LAW-03 scope protection)**
   - BLOCKING_GAP (e.g., missing API contract required to build): pauses current phase, escalates to Lead as priority pending topic.
   - NON_BLOCKING_DOC (e.g., portfolio writeup, enterprise pack polish): does not pause RENDER; queues into End-of-Cycle / Late-Night Document Production Queue (`ollama-local` cooldown / `OI-overnight-worker-protocol`).

5. **Ephemeral vs Living System Docs + deterministic R0 staleness detection**
   - Ephemeral per-initiative docs (Phase 0–4): Spark, Ingestion Brief, Blueprint, Smoke Logs, Receipt, Post-Mortem.
   - Living System Docs (persistent in Git `docs/`): System Manual, Architecture Diagrams, 5 Extended Ecosystem Role Packs (Security/DPIA, AI/Prompt/Memory, QA/Evals, DevOps/SRE/FinOps, Operator & End-User Guides).
   - Track Living Docs in `docs/catalog.yaml` (`owner`, `watched_paths`, `last_verified_sha`) so a deterministic R0 check flags stale docs at closeout.
   - Closeout reports show only: (a) docs created/updated this cycle, (b) docs flagged stale, (c) single link/count to `docs/catalog.yaml`.

6. **Unidirectional Git → Platform projection & per-project FOLIO target**
   - Git (`docs/`) is always the only editable Source of Truth (prevents Git ↔ Notion split-brain).
   - `public_facing_platform` declared at onboarding in project/workspace descriptor; if unset when FOLIO runs, FOLIO asks Ivan once before staging.
   - Outward publishing flows via `projection-delta.schema.json` under `verify_move_contracts.py --strict` and the Human Publish Gate.

## Canon cleanups (Gate-1 awareness)
- Scrub legacy names: `COREspark` (not `COREform`), `continuity/current-state.yaml` + compiled `mission-control-snapshot.json` (not `state.md`), `scriba` (not `ORBIS`).
- Preserve `009` / `LAW-05`: model routing and spend/free-tier defaults owned by Layer 4 active harnesses; tier-1 data barred from free/logging endpoints.
- Preserve `DEC-06`: automated R0/smoke checks in Phase 3 (RENDER); independent fresh-context QA/QC audit in Phase 4 (EVOLVE, `builder_session_id != reviewer_session_id`).
- Notion reconciliation: 8 public portfolio & extended ecosystem role pages published 2026-12-12 under MOVE 2.0 — Portfolio & Progress; reconcile canonical Markdown into Git `docs/` and project outward via scriba → folio after Gate-1 approval.

## Open questions (carried to Gate-2 blueprint)
- Exact schema fields for `docs/catalog.yaml` and whether R0 staleness runs inside `verify_move_contracts.py` or a dedicated closeout script.
- How Late-Night Document Production Queue integrates with `OI-overnight-worker-protocol` without duplicate queues.
- Reconciling 8 Notion pages into `C:/src/move/docs/` as canonical Git SoT.
