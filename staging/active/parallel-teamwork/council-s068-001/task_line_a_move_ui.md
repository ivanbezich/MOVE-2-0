# Task Contract: `line_a_move_ui` (`OI-move-ui-module`)

- **run_id:** `council-s068-001`
- **trace_id:** `tr-s068-pt-council-001`
- **task_id:** `line_a_move_ui`
- **privacy_tier:** `tier-0-public`
- **depth:** `2 (atomic)`
- **mode:** `council` (strictly read-only; zero file edits; zero secret injection)
- **allow_paid_escalation:** `false`

## Context & Settled Framing (`OI-move-ui-module`, Rank #1, `CONCEIVE` / `PENDING`, `governed`, `needs_ivan: true`)
- Proposal to create a MOVE-native UI capability toolset (`cap-move-ui`) composed atop existing skills (`impeccable`, `claude-design`, `design-md`, `galileo`) with SyncTower as the reference implementation.
- Full lifecycle: conceive (research + framing), design (composition before cosmetics), build (React/Vite/Tailwind under `apps/sync-tower/frontend/src`), deploy (localhost-only via `scripts/sync_tower.py ensure`), test (typecheck, build, `verify_move_contracts`, `impeccable` slop re-audit).
- Five Red Lines apply; governed mode requires Gate-2 Blueprint + `DEC-06` fresh reviewer before any capability registration.
- Note: `OI-move-ui-module` unblocks `OI-sync-tower-dual-deck-alignment`.

## Open Questions to Answer
1. Who is the UI for: human-ivan only, or also harness participants (Hermes/Antigravity/Codex)?
2. Which workspaces consume it: `move-common` only, or also `move-infra` and `opusmorph` as sibling instances?
3. Read-only by default (Monitor surface) or read-write transitions/dispatch through `mc_transition.py`/outbox endpoints?
4. Design system tokens: exportable via `design-md` for sibling workspace branding, or fixed to SyncTower's copper/stone theme?

## Deliverable & Acceptance Criteria
Return a concise Markdown **Gate-1 Concept Brief** (<= 450 words) containing:
1. Recommended answers (with 1-sentence rationale each) for all 4 open questions.
2. Explicit Non-Goals (at least 3).
3. `LAW-01` (one active workspace per session), `LAW-06` (privacy-tier isolation), and 5 Red Lines guardrails.
