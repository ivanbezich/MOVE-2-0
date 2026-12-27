---
corestream_state:
  item_id: "OI-artifact-inspection-links"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-artifact-inspection-links.md"
item_id: OI-artifact-inspection-links
phase: EVOLVE
gate_status: CLOSED
execution_mode: governed
privacy_tier: tier-0-public
plane: engine
workspace_id: move-common
milestone_id: M16
accountable_role: davinci
domain_lead: cap-ai-systems-engineer
builder_session_id: "527c0f02-b086-4a82-901d-b3a2e6ffe590"
reviewer_session_id: "0221a0cc-9509-47f6-a27f-241d6c271b26"
research_status: "UNVERIFIED — EXTERNAL RESEARCH SKIPPED (internal MOVE cross-harness artifact link UX using existing Sync-Tower Drafts UI; empirical desktop link-rendering spike planned as Phase 3 Slice 4 across Antigravity IDE, Hermes CLI, and Codex CLI)"
---

# Gate-2 Execution Blueprint — Cross-Harness Clickable Artifact Links & Quick Inspection UX (`OI-artifact-inspection-links`)

- **Source:** `continuity/items/OI-artifact-inspection-links.yaml` (Phase 1 Q1–Q4 locked in commit `b2592c5`; `ALLOWED_ROOTS` and minimal frontend URL hook rulings approved by Principal Ivan on `2026-12-27`).
- **Target Repo & Mode:** `C:\src\move` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency).
- **Privacy Tier & Plane:** `tier-0-public` | `engine`.
- **Execution Mode:** `governed` (5 Red Lines + Independent Implementation Review).
- **Status:** `CLOSED` — Gate-4 closed locally on `2026-12-27` after fresh-context Independent Implementation Review (`ACCEPT` with 3 bounded remediations; see `continuity/receipts/RECEIPT_OI-artifact-inspection-links.md`).
- **Fresh Phase-4 Reviewer:** `0221a0cc-9509-47f6-a27f-241d6c271b26` (`reviewer_session_id != builder_session_id`).

---

## 1. Locked Decisions & Approved Scope

### Phase 1 Locked Rulings (Q1–Q4, commit `b2592c5`)
1. **Q1 — Harness-adaptive links:** Every emitted artifact reference uses the repo-relative path as the universal anchor, paired with `file:///` in local desktop IDEs and a verified Sync-Tower URL for rendered preview when Sync-Tower is running.
2. **Q2 — Reuse existing Sync-Tower Drafts tab:** Target `/?tab=drafts&draft=<rel-path>` on the existing Sync-Tower Drafts UI; zero new backend routes while Sync-Tower Gate 2 stays parked.
3. **Q3 — Desktop MVP scope:** Target Antigravity IDE, Hermes CLI, and Codex CLI. Mobile and WhatsApp link UX are deferred until tunnel, auth, and privacy design is approved.
4. **Q4 — Graceful offline fallback:** Always emit the plain repo-relative path (plus IDE `file:///` when applicable); omit the `http://127.0.0.1:8787` preview link unless Sync-Tower is verified reachable.

### Principal Approvals (`2026-12-27`)
1. **Expand `ALLOWED_ROOTS` in `draft_service.py`:** Add `docs/architecture`, `docs/reference`, and `docs/knowledge` alongside existing `workbench`, `docs/blueprints`, and `continuity/receipts` (keeping `.env`, secrets, and all non-allowed roots blocked with HTTP 403).
2. **Include minimal 1-slice frontend query-param hook:** Parse `/?tab=drafts&draft=<rel-path>` in `apps/sync-tower/frontend/src/App.tsx` and forward the initial draft path to `DraftReviewPanel.tsx` inside `OI-artifact-inspection-links`, **without** unparking Sync-Tower Gate 2 (`OI-sync-tower-refactoring`).

---

## 2. Explicit Non-Goals

- **Sync-Tower Gate 2 (`OI-sync-tower-refactoring`) remains parked.** This Blueprint authorizes only the minimal `ALLOWED_ROOTS` allowlist expansion and the 1-slice `?tab=drafts&draft=<rel-path>` URL parser.
- **Zero new backend API routes** in `apps/sync-tower/backend/app/main.py` or routers.
- **Zero mobile / WhatsApp link support** until tunnel, authentication, and privacy-tier design are separately scoped and approved.
- **Zero changes to `ALLOWED_SUFFIXES`** (`{".md", ".yaml", ".yml", ".json"}`).
- **Zero relaxation of `_resolve_sandboxed`** or secret/path-traversal protections.
- **Zero remote `git push`** or silent `profile/` writes.

---

## 3. Phase 3 Implementation Slices

1. **Slice 1 — `ALLOWED_ROOTS` Expansion & Security Unit Tests (`standard`, `draft_patch`):**
   - Update `ALLOWED_ROOTS` in `apps/sync-tower/backend/app/services/draft_service.py` from:
     `("workbench", "docs/blueprints", "continuity/receipts")`
     to:
     `("workbench", "docs/blueprints", "docs/architecture", "docs/reference", "docs/knowledge", "continuity/receipts")`.
   - Update the 403 `detail` error message in `_resolve_sandboxed` to match the updated allowlist (and update `DraftEntry.root` typing in `apps/sync-tower/backend/app/models.py` only if required by typecheck/tests).
   - Add/extend unit tests under `apps/sync-tower/backend/tests/` verifying:
     - Read/list access succeeds for files inside `docs/architecture`, `docs/reference`, and `docs/knowledge` with allowed suffixes.
     - Access returns HTTP 403 for `.env`, secret-bearing paths, non-allowed `docs/` subdirectories, absolute paths, and `..` traversal attempts (e.g., `docs/blueprints/../../.env`).
     - Non-allowed suffixes remain excluded from `list_drafts`.

2. **Slice 2 — Frontend `?tab=drafts&draft=<rel-path>` Initial-State Parser (`standard`, `draft_patch`):**
   - In `apps/sync-tower/frontend/src/App.tsx`: initialize `activeTab` from `window.location.search` (defaulting to `"board"`; recognizing `tab=drafts`, `tab=gates`, `tab=board`) and extract an optional `draft` query parameter (`<rel-path>`).
   - Pass the initial `draft` path prop to `<DraftReviewPanel key={activeWorkspaceId} ... />` in `apps/sync-tower/frontend/src/components/DraftReviewPanel.tsx` so navigating directly to `http://127.0.0.1:8787/?tab=drafts&draft=<rel-path>` selects and loads that draft on mount.
   - Ignore invalid/empty `tab` or `draft` parameters safely without crashing (backend `_resolve_sandboxed` remains the authoritative access gate).
   - Verify with frontend typecheck/build (`npm --prefix apps/sync-tower/frontend run build`).

3. **Slice 3 — Shared Link-Formatting Helper / Convention & Contract Verification (`standard`, `draft_patch`):**
   - Define the canonical harness-adaptive link formatting convention (or small zero-dependency helper) implementing Q1 + Q4:
     - Always emit plain repo-relative path as the universal anchor.
     - Include `file:///` link for local desktop IDE contexts.
     - Include `http://127.0.0.1:8787/?tab=drafts&draft=<url-encoded-rel-path>` only when Sync-Tower is verified reachable and the path sits inside an allowed root with an allowed suffix.
   - Run `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict` to confirm contract hygiene.

4. **Slice 4 — Desktop Clickable-Link Empirical Spike (`standard`, `report_only`):**
   - Test actual clickable-link rendering and click-through behavior across the three MVP desktop harnesses:
     1. **Antigravity IDE** (`file:///`, repo-relative link, verified `http://127.0.0.1:8787/?tab=drafts&draft=...`).
     2. **Hermes CLI** (terminal hyperlink / plain repo-relative path / verified Sync-Tower URL).
     3. **Codex CLI** (terminal link rendering / plain repo-relative path / verified Sync-Tower URL).
   - Record concrete pass/fail/fallback behavior in the Phase 3 verification note or Gate-4 receipt so emitted format matches real harness behavior rather than assumptions.

---

## 4. Exact File Touchlist (Planned for Phase 3)

- `[EDIT]` `apps/sync-tower/backend/app/services/draft_service.py` — Expand `ALLOWED_ROOTS` and align 403 detail string.
- `[EDIT]` `apps/sync-tower/backend/app/models.py` — Only if `DraftEntry.root` `Literal` union needs the 3 new roots.
- `[EDIT/CREATE]` `apps/sync-tower/backend/tests/test_draft_service.py` (or existing draft test file) — Allowlist & traversal regression tests.
- `[EDIT]` `apps/sync-tower/frontend/src/App.tsx` — Parse `?tab=drafts&draft=<rel-path>` from `window.location.search` for initial tab & draft state.
- `[EDIT]` `apps/sync-tower/frontend/src/components/DraftReviewPanel.tsx` — Accept optional initial draft path prop and auto-select on mount.
- `[CREATE/EDIT]` Shared link-formatting helper or doc convention (exact path confirmed at Gate-2 sign-off).
- `[CREATE]` `continuity/receipts/RECEIPT_OI-artifact-inspection-links.md` — Fresh Independent Implementation Review receipt at Gate 4.

---

## 5. Security & Path-Traversal Guardrails

- **`_resolve_sandboxed` remains mandatory** on every draft read/diff/list operation.
- **No absolute paths:** `Path(rel_path).is_absolute()` continues to raise HTTP 403.
- **No `..` escape:** Resolution via `(self.move_root / rel_path).resolve()` followed by `candidate.is_relative_to(allowed_base)` ensures symlinks and `..` segments cannot escape `ALLOWED_ROOTS`.
- **Suffix allowlist unchanged:** `ALLOWED_SUFFIXES = {".md", ".yaml", ".yml", ".json"}` continues to block binaries, scripts, `.env`, keys, and arbitrary source files.
- **Secrets & non-allowed roots blocked:** `.env`, credentials, `.git/`, `profile/`, and `docs/` subdirectories outside `docs/blueprints`, `docs/architecture`, `docs/reference`, and `docs/knowledge` remain HTTP 403.
- **Frontend never widens access:** The `?tab=drafts&draft=<rel-path>` parser passes the parameter through the existing backend endpoint; a malicious or unauthorized query string only triggers a standard 403/404 response.

---

## 6. Verification Matrix & Rollback Plan

### Verification Matrix

| Slice | Check | Expected Result |
| :--- | :--- | :--- |
| Slice 1 | `apps/sync-tower/backend/.venv/Scripts/python -B -m pytest apps/sync-tower/backend/tests -q` | All tests pass, including new `docs/architecture`, `docs/reference`, `docs/knowledge` allow cases and `.env` / `..` / absolute-path 403 deny cases. |
| Slice 2 | `npm --prefix apps/sync-tower/frontend run build` | `tsc -b && vite build` exits 0 with zero type or bundle errors; direct navigation to `/?tab=drafts&draft=<rel-path>` selects the requested draft. |
| Slice 3 | `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict` | Exits 0 with zero contract violations. |
| Slice 4 | Manual/logged spike across Antigravity IDE, Hermes CLI, Codex CLI | Pass/fail matrix recorded for repo-relative path, `file:///`, and verified `http://127.0.0.1:8787/?tab=drafts&draft=...`. |

### Rollback Plan

- Every slice is a localized, reversible change in Git with zero database migrations, zero new backend routes, and zero schema-breaking contract changes.
- To roll back any slice before Gate 4, revert the corresponding commit (`git revert <sha>`) and re-run backend `pytest` + frontend `build` + `verify_move_contracts.py --strict`.
- Because Q4 already makes the Sync-Tower URL optional and conditional on reachability, reverting Slice 1 or Slice 2 degrades cleanly to plain repo-relative paths + IDE `file:///`.
