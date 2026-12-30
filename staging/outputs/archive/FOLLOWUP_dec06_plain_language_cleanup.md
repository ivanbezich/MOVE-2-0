# Follow-Up Item — Eliminate Residual `DEC-06` Jargon Across MOVE Common & UIs

- **Captured:** 2026-12-27 (via `/aside` Mode B during `exp/sync-tower-mvp` morning review)
- **Priority:** `P1-high` (immediate attention — requested by Ivan)
- **Status:** `promoted -> continuity/items/OI-dec06-plain-language-cleanup.yaml`
- **Privacy Tier:** `tier-0-public`

## Problem Statement

Despite `OI-governance-plain-language-naming` closing in `S-055` (`4ff7760`), the opaque legacy code `DEC-06` / `dec06` still appears **126 times across 34 files** in MOVE Common (`scripts`: 58, `capabilities`: 45, `apps/sync-tower`: 15, `governance`: 8). Because skills and `DESIGN.md` still carry `DEC-06`, new agents and UIs (including `exp/sync-tower-mvp`) keep re-introducing `DEC-06` into user-facing labels, badges, and navigation instead of plain human language (**Independent Review** / **Reviewed**).

## Scope of Cleanup

1. **User-Facing Surfaces (Immediate):** Replace all `DEC-06` / `LAW-01` / internal rule-code labels in UIs (`apps/sync-tower/`, `apps/sync-tower-mvp/`), session banners, and prompts with plain-language labels (e.g., `Independent Review`, `Reviewed`, `Principal Approval`).
2. **Skills & Governance Docs (`capabilities/`, `governance/`):** Remove parenthetical `(DEC-06)` repetition from skill prompts and headers so future sessions stop parroting the legacy code; keep a single historical alias entry in the glossary if needed for old receipts.
3. **Contract & Guardrail (`scripts/`):** Add a lint/check in `verify_move_contracts.py` or `tests/test_plain_language_glossary.py` preventing `DEC-06` from re-entering user-facing UI strings or new skill titles (while preserving backwards compatibility for existing `continuity/receipts/` and `--dec06-waiver` CLI flags until a clean schema migration).

## Proposed Next Step

Promote to a `P1-high` Mission Control item on `main` right after the `exp/sync-tower-mvp` review wraps up.
