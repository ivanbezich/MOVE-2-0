---
blueprint_id: "BLUEPRINT_OI-evolve-feedback-loop"
item_id: "OI-evolve-feedback-loop"
workspace_id: "move-common"
privacy_tier: "tier-0-public"
phase: "EVOLVE"
gate_status: "AWAITING_GATE_3"
execution_mode: "governed"
domain_lead: "cap-ai-systems-engineer"
accountable_role: "davinci"
builder_session_id: "S-133"
reviewer_session_id: null
research_ref: "in-session GALILEO return_report (2026-12-29): ACE (Stanford/UC Berkeley/SambaNova), Anthropic Context Engineering, Mem0 recall interference, STALE framework, PRAXIS state-indexed recall"
created_at: "2026-12-29T12:54:00Z"
---

# Gate-2 Execution Blueprint — MOVE `EVOLVE` Feedback Loop (`OI-evolve-feedback-loop`)

> **Gate 1 Approved:** 2026-12-29 (Concept v0.1).  
> **Goal:** Replace the broken `git diff`-only rubber-stamp Harvest loop with a real, non-bloating, cross-harness **EVOLVE feedback loop** inspired by **ACE (Generator / Reflector / Curator)**, **progressive disclosure**, and **explicit conflict resolution (`supersedes[]`)** — while keeping closeout `<2s` and preserving `SCRIBA` vs. `Harvest` separation.

---

## 1. Architecture Summary

```text
In-session correction/trap ──► workbench/inbox/YYYY-MM-DD-lesson-<slug>.md
                                            │
Closeout (<2s, mission_control_handoff.py) ─┴─► continuity/quarantine/S-XXX.json
                                                 • auto-attaches staged lesson files
                                                 • optional method_trace + lesson_signal
                                                 • 0 candidates & no signal -> "none"
                                                 • >=1 candidate or signal -> "pending_audit"
                                            │
Harvest / Curator (cap-harvest, HITL-gated) ┴─► Incremental delta edits to:
                                                 • docs/knowledge/lessons.json (tier-0-public)
                                                 • <user>/workbench/active/lessons.json (tier-1)
                                                 • capabilities/skills/ | governance/ | profile/memory/
                                            │
Future session (progressive disclosure) ────┴─► lesson_store.py query --tags <domain>
                                                 • loads only matching active lessons
                                                 • AGENTS.md stays lean (<200 lines)
```

---

## 2. Rollout Slices (`RENDER`)

### Slice 1 — Schemas (Backwards-Compatible)
- **Create** `config/schema/lesson-delta.schema.json`:
  - Required fields: `lesson_id` (`L-XXX`), `rule`, `why` (concrete failure prevented), `scope_tags[]`, `source_session`, `source_type` (`correction | tool_failure | method_trace | reflector`), `evidence_ref`, `status` (`candidate | active | superseded | retired`), `supersedes[]`, `helpful_count`, `harmful_count`, `privacy_tier`, `created_at`, `updated_at`.
- **Extend** `config/schema/quarantine-seal.schema.json` (backwards-compatible with all existing seals):
  - Optional `lesson_signal` (`boolean`, default `false`).
  - Optional `method_trace` (`object`: `{ method, deviations, lesson }`).

### Slice 2 — Playbook Store & Deterministic CLI (`No DB, Stdlib Only`)
- **Create** `docs/knowledge/lessons.json` (empty initialized `tier-0-public` playbook, schema-validated).
- **Create** `scripts/lesson_store.py` (stdlib Python CLI):
  - `init --store <path> --tier <tier-0-public|tier-1-personal-private>`
  - `add --store <path> --rule ... --why ... --tags ... --source-session ... --source-type ... [--supersedes L-XXX]`
  - `query --store <path> [--tags a,b] [--status active]` *(progressive-disclosure retrieval)*
  - `supersede --store <path> --old L-XXX --new L-YYY`
  - `record-outcome --store <path> --id L-XXX --helpful | --harmful`
  - `retire --store <path> --id L-XXX --reason ...`
  - `validate --store <path>` *(checks schema, duplicate IDs, circular/dangling `supersedes[]`, tier hygiene)*
- **Create** `scripts/test_lesson_store.py` (unit tests covering CRUD, tag query, supersede cycle detection, tier isolation, outcome counters, and schema validation).

### Slice 3 — Live Wiring (`No Shelfware`)
- **Modify** `scripts/mission_control_handoff.py`:
  - Auto-discover unclosed `workbench/inbox/` files matching `*lesson*.md` or `CANDIDATE_*.md` (in addition to explicit `--candidate`).
  - Support optional `--lesson-signal` and `--method-trace`.
  - Flip default `harvest_status`: `"pending_audit"` **only** when `eff_candidates` is non-empty or `lesson_signal` is true; otherwise `"none"`.
- **Modify** `scripts/test_mission_control_quarantine.py`:
  - Verify diff-only session with `0` candidates → `"none"`.
  - Verify auto-discovered `workbench/inbox/*lesson*.md` → attached to `candidate_paths` + `"pending_audit"`.
- **Modify** `capabilities/skills/session-closeout-sync/SKILL.md`:
  - Remove stale `git diff`-based Harvest wording; align Stage 3.5 with `SCRIBA` (Git SoT) vs. `Harvest` (`Curator`).
- **Modify** `capabilities/skills/harvest/SKILL.md`:
  - Wire **ACE Curator** actions to `scripts/lesson_store.py` (`add`, `supersede`, `record-outcome`, `retire`) under Proposal-Before-Edit approval.
- **Modify** `AGENTS.md` *(1-2 lines in Rule 10, keeping root file lean)*:
  - Add in-the-moment capture cue (`workbench/inbox/YYYY-MM-DD-lesson-<slug>.md`) and tag-based lookup cue (`lesson_store.py query --tags ...`).
- **Update** `scripts/verify_move_contracts.py`:
  - Validate `docs/knowledge/lessons.json` when present (reusing `lesson_store.py validate`).

### Slice 4 — Optional Async `Reflector` (Local Ollama Only — *Decide at Gate 2*)
- **Optional / Phase 2:** `scripts/lesson_reflector.py` — reads *real session transcripts* (never `git diff`) on `local_owned` Ollama **only** when a session is flagged high-friction, and stages candidate notes in `workbench/inbox/`. Zero paid credits, zero auto-promotion, never blocks closeout.

---

## 3. Invariants, Verification & Rollback
- **Invariants:**
  1. `tier-1-personal-private` lessons never enter `docs/knowledge/lessons.json`.
  2. Zero silent writes to `active` lessons, `capabilities/`, `governance/`, or `profile/memory/` (all promotions HITL-gated).
  3. Every active lesson records `why` (failure prevented) and `scope_tags[]`.
  4. `supersedes[]` graphs are acyclic with zero dangling references.
  5. Closeout stays `<2s` with zero false `pending_audit` seals.
- **Verification suite:**
  - `py -3 -B -m unittest scripts/test_lesson_store.py scripts/test_mission_control_quarantine.py`
  - `py -3 -B scripts/compile_mission_control.py --root . --pickup`
  - `py -3 -B scripts/verify_move_contracts.py --root . --strict`
- **Fresh Independent Review (`DEC-06`):** Mandatory (`builder_session_id != reviewer_session_id`) before Gate 4 closure because this changes shared schemas, lifecycle behavior, and `mission_control_handoff.py`.
- **Rollback:** All schema additions are optional/additive; revert the `RENDER` commits cleanly if any regression appears without breaking existing `S-011`–`S-131` seals.

## 4. Non-Goals / Explicitly Out of Scope
- Vector databases / embeddings infrastructure.
- Autonomous unapproved edits to `AGENTS.md`, `governance/`, or `profile/`.
- Paid cloud API scanning of session transcripts.
- Replacing `SCRIBA` Git SoT truth or contract checks.
