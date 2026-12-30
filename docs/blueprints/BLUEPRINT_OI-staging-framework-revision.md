---
item_id: "OI-staging-framework-revision"
title: "Immediate Revision of Staging Framework (Naming, Inbox->Card Bridge & Active Files UX)"
track: "sprint"
privacy_tier: "tier-0-public"
execution_mode: "governed"
impact_scope: "system_wide"
phase: "EVOLVE"
gate_status: "CLOSED"
anchored_sha: "ce7a90d"
author: "antigravity (S-151)"
decision_basis: "Option A approved by Principal in S-151 (keep disk paths, fix Sync-Tower UX & Inbox->Card bridge)"
source_note: "staging/inbox/2026-12-29-note-staging-framework-review.md"
research_ref: "UNVERIFIED — EXTERNAL RESEARCH SKIPPED (internal Sync-Tower UX/folder convention decision; no external architecture claim made)"
---

# Blueprint: `OI-staging-framework-revision` (Option A)

## 1. Objective & Locked Decision

Eliminate the Sync-Tower visibility black hole and naming friction around `staging/{inbox,active,outputs}/` **without breaking any disk path, CLI script, or bookmark**.

- **Locked Option A:** Keep `staging/inbox/`, `staging/active/`, and `staging/outputs/` on disk.
- **UI Reframe:** Display `staging/active/` in Sync-Tower as **Scratch / Active Files** (not *"Active Tasks"*) to distinguish working files on disk from tracked Mission Control cards (`continuity/items/OI-*.yaml`).
- **Staleness Guard (Anti-Rot Mitigation):** Flag files in `staging/active/` older than `7` days (`age_days >= 7`) with a compact amber badge (`Stale · Xd`) plus one-click **Promote to `OI-*` Card** and **Archive** actions so files cannot silently decay into a second inbox.

## 2. Clean 4-Step Lifecycle

1. **Capture** — Drop raw note/file into `staging/inbox/` (or via Sync-Tower Inbox).
2. **Iterate** — Move to `staging/active/` (**Scratch / Active Files**) to refine thoughts while remaining visible in Sync-Tower.
3. **Promote** — Click **Promote to `OI-*` Card** in Sync-Tower (invokes `scripts/mc_intake.py`, creates `continuity/items/OI-<slug>.yaml` with `source_note` linked, and archives the loose inbox/scratch copy to `staging/outputs/archive/`).
4. **Execute** — Track work on the `OI-*` card; write finished deliverables and handoffs to `staging/outputs/`.

## 3. Verified Baseline (SoT @ `08b85b4`)

- `apps/sync-tower-mvp/backend/app/inbox_service.py`:
  - `list_staging_inbox(limit=50)` lists `staging/inbox/` only (`ALLOWED_SUFFIXES = (".md", ".yaml", ".yml", ".json")`, `MAX_DEPTH = 3`).
  - `move_staging_item(rel_path, destination, *, on_conflict="error")` moves `staging/inbox/*` → `staging/active/` or `staging/outputs/archive/` with symlink/path-traversal guards (`403`/`404`/`409`).
- `apps/sync-tower-mvp/frontend/src/components/InboxPanel.tsx`:
  - Renders **Move to active** and **Archive** actions, with no view listing `staging/active/` and no **Promote to `OI-*` Card** action.
- `scripts/mc_intake.py`:
  - Existing deterministic 2-stage work-item intake CLI (`--item-id <OI-ID> --title "<title>" --track {sprint,runtime,ops}`).

## 4. Implementation Slices (Phase 3 — After Gate-2 Approval)

| Slice | Target Files | Exact Change |
| :--- | :--- | :--- |
| **S1 — Backend Active Files & Archive/Promote** | `apps/sync-tower-mvp/backend/app/inbox_service.py`, `apps/sync-tower-mvp/backend/app/server.py`, `apps/sync-tower-mvp/backend/tests/test_inbox_service.py` | Add `list_staging_active(limit=50)` (same traversal/suffix guards + `age_days` and `is_stale` for `>= 7d`), extend `move_staging_item` to support archiving from `staging/active/` → `staging/outputs/archive/`, and add `promote_staging_item(rel_path, item_id, title, track)` wrapping `scripts/mc_intake.py` (`subprocess.run`, strict arg validation, no shell interpolation). Expose `GET /api/inbox/staging/active` and `POST /api/inbox/staging/promote`. |
| **S2 — Frontend Scratch / Active Files UI** | `apps/sync-tower-mvp/frontend/src/components/InboxPanel.tsx`, `apps/sync-tower-mvp/frontend/src/api/client.ts`, `apps/sync-tower-mvp/frontend/src/types/mvp.ts` | Relabel **Move to active** → **Move to Scratch**, add compact **Scratch / Active Files** section/tab displaying `staging/active/` files with `age_days` (`Stale` badge at `>= 7d`), add **Open**, **Archive**, and **Promote to `OI-*` Card** modal/actions (defaulting `title` from extracted heading and slugified `OI-<slug>`). |
| **S3 — Snapshot/SSE Freshness & Docs** | `docs/operational/staging-lifecycle.md` *(new short ref, <=30L)*, `apps/sync-tower-mvp/backend/app/snapshot_service.py` | Trigger `SnapshotService.compile_snapshot()` after `promote_staging_item()` succeeds so the new `OI-*` card appears immediately without manual refresh. Document the 4-step lifecycle once. |

## 5. Non-Goals

- Renaming `staging/active/` on disk or migrating historical links/scripts.
- Modifying `continuity/items/*.yaml` schema.
- Auto-deleting or auto-archiving stale files without human click.

## 6. Verification & Rollback

- **Tests:** Backend `pytest` covering `list_staging_active` (`is_stale` boundary, traversal rejection, symlink block), archive from `staging/active/`, and `promote_staging_item` (creates card via mocked/temp `mc_intake.py`, rejects invalid `OI-` IDs, archives source). Frontend `npm --prefix apps/sync-tower-mvp/frontend run build` + typecheck. Repo `py -3 -B scripts/verify_move_contracts.py --root . --strict`.
- **Live Smoke Check:** Restart Sync-Tower (`stop` → `ensure`), verify [http://127.0.0.1:8787/?view=inbox](http://127.0.0.1:8787/?view=inbox) shows **Scratch / Active Files**, open a file, and confirm zero console errors.
- **Rollback:** Revert the S1–S3 commit; disk folders remain untouched and backward-compatible.

## 7. Independent Implementation Review & Gate-2 Sign-Off

- **Required before Gate-4 closure:** Fresh-session Independent Implementation Review (`builder_session_id != reviewer_session_id`) covering path-traversal safety in `promote_staging_item` and `list_staging_active`, plus live UI smoke check.
- **Note on `source_note`:** Recorded in `summary`/`next_action` prose via `scripts/mc_intake.py` to honor the non-goal of keeping `continuity/items/*.yaml` schema unchanged.
- **Gate-2 Status:** `GATE_2_APPROVED` — approved by Principal in S-151; Slices S1–S3 shipped at `4c73ebe`, P1/P2 review fixes applied in S-159.
