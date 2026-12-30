---
task_id: "OI-staging-framework-revision"
item_id: "OI-staging-framework-revision"
status: "CLOSED"
title: "Immediate Revision of Staging Framework (Naming, Inbox->Card Bridge & Active Files UX)"
phase: "EVOLVE"
gate_status: "CLOSED"
closed_at: "2026-12-30T03:51:30Z"
builder_session_id: "S-152"
reviewer_session_id: "4307787b-e588-418f-b7c5-116aadf17947"
remediation_session_id: "S-159"
ui_smoke_subagent_id: "1bc39c8a-59f2-4225-99bd-0b4da170a454"
implementation_commit: "4c73ebe"
blueprint_ref: "docs/blueprints/BLUEPRINT_OI-staging-framework-revision.md"
privacy_tier: "tier-0-public"
---

# Gate-4 Receipt — `OI-staging-framework-revision`

## Outcome
**CLOSED (Gate-4 Approved by Principal in `S-159`).** Option A (keep `staging/{inbox,active,outputs}/` on disk; relabel UI to **Scratch / Active Files** + add **Promote to `OI-*` Card** bridge + 7-day staleness guard) is live in Sync-Tower ([http://127.0.0.1:8787/?view=inbox](http://127.0.0.1:8787/?view=inbox)).

## Timeline & DEC-06 Separation
- **S-149:** UX critique raised (`staging/outputs/archive/2026-12-29-note-staging-framework-review.md`).
- **S-151:** Principal approved Option A & Gate-2 (`docs/blueprints/BLUEPRINT_OI-staging-framework-revision.md`).
- **S-152 (Builder):** Shipped Slices S1–S3 at commit `4c73ebe`.
- **S-159 (Independent Review + Remediation):**
  - Fresh-context read-only review (`4307787b-e588-418f-b7c5-116aadf17947`, `!= S-152`): **`ACCEPT_WITH_FIXES`** (`0 P0`, `1 P1`, `4 P2`).
  - Read-only browser UI smoke check (`1bc39c8a-59f2-4225-99bd-0b4da170a454`): **PASSED** (0 console errors, 0 4xx/5xx; caught horizontal overflow on narrow `Staging Inbox` card).
  - Applied all P1/P2 fixes and added missing test coverage:
    - `apps/sync-tower-mvp/frontend/src/components/InboxPanel.tsx`: Fixed overlay Promote modal (`role="dialog"`, Escape/backdrop close), inline error display, client-side `^OI-[a-z0-9][a-z0-9-]{1,62}$` regex validation, 1-char stem padding in `slugifyItemId`, and `min-w-0 max-w-full` wrapping fix for `Staging Inbox` action buttons.
    - `apps/sync-tower-mvp/backend/app/inbox_service.py`: Intermediate symlink check along parent chain in `_resolve_staging_source`; `409 Conflict` when `mc_intake.py` reports an existing `OI-*` item.
    - `apps/sync-tower-mvp/backend/app/server.py`: Log warning and include `snapshot_warning` if `SnapshotService.compile_snapshot()` fails after promote.
    - `apps/sync-tower-mvp/backend/tests/test_inbox_service.py`: Added `test_staging_active_boundaries_security_and_inbox_promote` (exact `6d`/`7d` staleness boundary, `.env`/depth>3 exclusions, traversal & flag-injection rejection, `409` duplicate ID, `staging/inbox/` promote, optional symlink guard).
    - `docs/blueprints/BLUEPRINT_OI-staging-framework-revision.md`: Synced `Gate-2 Status` line and noted `source_note` lives in `summary`/`next_action` prose (no schema change).

## Fresh Verification Output (`S-159`)
- `pytest apps/sync-tower-mvp/backend/tests/test_inbox_service.py -v` → **5 passed in 3.72s** (note: one prior run hit a transient flake on existing `test_oracle_intake_scrubs_pii_caches_in_ram_and_handles_errors` where `.888` appeared in a file timestamp; passed cleanly on rerun).
- `tsc --noEmit` + `vite build` (`apps/sync-tower-mvp/frontend`) → **built in 7.04s** (`dist/assets/index-B_Ei6S4K.js`).
- `scripts/sync_tower.py stop` → `ensure` → **live at `http://127.0.0.1:8787` (pid 32192)**.
- `scripts/verify_move_contracts.py --root . --strict` → **PASSED (`strict=True`)**.

## Residual Notes / Holds
- P1/P2 remediation edits are currently uncommitted in the working tree (ready for `cap-scriba` commit; remote push remains held).
- Live UI check ran on `4c73ebe` before the modal/wrapping rebuild; optional quick visual spot-check on the rebuilt modal can be done anytime in Sync-Tower.
