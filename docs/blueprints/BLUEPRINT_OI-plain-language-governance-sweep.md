---
blueprint_id: "BLUEPRINT_OI-plain-language-governance-sweep"
work_item_id: "OI-dec06-plain-language-cleanup"
phase: "ORGANIZE"
gate_status: "CLOSED"
status: "CLOSED"
execution_mode: "governed"
privacy_tier: "tier-0-public"
accountable_role: "davinci"
domain_lead: "cap-ai-systems-engineer"
builder_session_id: "e20dd044-b77b-49ba-8091-526de0380693"
reviewer_session_id: "827eb121-a1c8-46c7-9fa2-0fd677b54e1c"
method_path: "DEFINE-FIRST"
baseline_sha: "a67b169"
research_ref: "workbench/active/oi_plain_language_full_inventory.md"
spike_ref: "scripts/test_lint_plain_language.py"
created_at: "2026-12-27"
---

# Gate-2 Blueprint — Full Plain-Language Governance Sweep

## 1. Scope & Principal Ruling
- **Objective:** Replace opaque MOVE governance codes (`DEC-06`, `LAW-01`–`LAW-06`, bare `006` / `007` / `009`, `P-02`, `MC-TOPIC-01` / `MC-TRUST-01` / `MC-IDENTITY-01` / `MC1–6`, `R0`–`R4`, and `COREspark`/`COREpulse`/`COREpump`/`COREpurify`/`COREstream`) with plain-language functional names from [plain-language-glossary.yaml](../../governance/plain-language-glossary.yaml) across all active human-facing UIs, root rules, skills, templates, governance docs, and script help/prose.
- **Exempt (Kept Intact):**
  - `OI-*` durable work-item IDs (traceability keys)
  - `Gate 0–4b` numbered lifecycle stage names
  - `governance/plain-language-glossary.yaml` (single authoritative alias table)
  - Historical `continuity/receipts/`, `continuity/quarantine/`, `workbench/outputs/`, `workbench/active/`
  - Negative test fixtures that intentionally assert code detection (e.g., `scripts/test_internal_naming.py`, `config/naming-assurance-cases.yaml`)
  - Third-party virtualenvs (`.venv/`, `node_modules/`, `dist/`, `__pycache__/`)
- **Active-Surface Baseline (from [oi_plain_language_full_inventory.md](../../workbench/active/oi_plain_language_full_inventory.md)):**
  - `122` real active files (excluding `.venv/pygments/murphy.py`), `727` hits:
    - **Wave 1 (`apps/` + `AGENTS.md`):** `10` files, `36` hits
    - **Wave 2 (`capabilities/`, `governance/`, `templates/`):** `67` files, `519` hits
    - **Wave 3 (`scripts/`, `config/`):** `45` files, `172` hits

## 2. Glossary-Driven Linter Design (Single Source of Truth)
- **New Script:** `scripts/lint_plain_language.py` (+ `scripts/test_lint_plain_language.py`)
  - Reads **only** `governance/plain-language-glossary.yaml` to build its match rules (no duplicate banned-word list).
  - Skips code blocks (`` ``` ``), inline code spans where flagged as machine identifiers, URLs, `.venv/`, `node_modules/`, `dist/`, `receipts/`, `quarantine/`, `outputs/`, `workbench/`, and explicit `# plain-language: allow-code` / `<!-- plain-language: allow-code -->` escape comments (used only for intentional fixture/alias lines).
  - Supports `--root`, `--paths`, `--format text|json`, and `--strict`.
- **Verifier Wiring:** Wire `check_plain_language()` into `scripts/verify_move_contracts.py`:
  - **Waves 1–2:** Report as **advisory warning** (non-strict) so active work is not blocked mid-migration.
  - **End of Wave 3:** Promote to **strict error** under `--strict` once baseline active-surface hits reach `0` (excluding allowlisted fixtures/aliases).

## 3. Phased Migration Waves

### Wave 1 — Linter + User-Facing UI + Root Rules (`10` files + new linter)
- Build `scripts/lint_plain_language.py` + `scripts/test_lint_plain_language.py` and wire warning-mode check into `scripts/verify_move_contracts.py`.
- Replace all opaque codes in `apps/sync-tower/` UI labels, components, and `DESIGN.md` (`9` real files, `28` hits):
  - `ScrumbanBoard.tsx`, `GatesPanel.tsx`, `TransitionModal.tsx`, `OutboxDrawer.tsx`, `visualizer.ts`, `DESIGN.md`, `backend/app/models.py`, `backend/app/config.py`, `backend/tests/conftest.py`.
  - Use plain labels (`Independent Review Ready`, `Human Gate Approval`, `Ideation / Blueprint / Build / Review`, etc.).
- Update `AGENTS.md` (`8` hits) to plain-language rule names.
- **Verification:** `py -3 -m unittest scripts/test_lint_plain_language.py`, frontend typecheck + build, backend pytest, `py -3 -B scripts/verify_move_contracts.py --root . --strict`.

### Wave 2 — Skills, Templates & Governance Prose (`67` files, `519` hits)
- **Batch 2A (Top 6 high-density skills — `227` hits):** `lifecycle-gate-router`, `implementation-guard`, `execution-blueprint-planner`, `concept-ideation`, `session-closeout-sync`, `davinci`.
- **Batch 2B (Remaining `61` files — `292` hits):** Remaining `capabilities/skills/`, `templates/g4b/`, and `governance/` docs.
- **Delegation Split (when executing):**
  - Draft per-file replacement diffs in disjoint batches via `local_owned` (`qwen3:8b`) / `always_free` (`qwen3:30b-a3b`).
  - Verify zero semantic drift on governance rules (no dropped Red Lines, approval gates, or privacy tiers).
- **Verification:** Linter hit count drops to Wave-3-only files; `verify_move_contracts.py --root . --strict` passes.

### Wave 3 — Scripts, CLI Aliases, Schemas & Strict Flip (`45` files, `172` hits)
- **1-Cycle Backward-Compatible Deprecation Aliases (no abrupt breaks for `move-infra` / `opusmorph`):**
  | Legacy Surface | New Canonical Name | 1-Cycle Alias Behavior |
  | :--- | :--- | :--- |
  | `--dec06-waiver` | `--review-waiver` | Accept both; emit `stderr` deprecation warning when legacy flag is used |
  | `dec06_waiver` (JSON/YAML) | `review_waiver` | Accept both; schema marks legacy `"deprecated": true` |
  | `dec06_violations` (snapshot JSON) | `review_violations` | Emit/keep legacy alias key for 1 cycle; schema marks `"deprecated": true` |
  | `dec06Ready` (UI/TS state) | `reviewReady` | Internal UI rename in Wave 1/3 |
  | `DEC_06_SELF_REVIEW_FORBIDDEN` | `SELF_REVIEW_FORBIDDEN` | Update error message + tests atomically (retain code token only if external callers match it) |
- Clean up docstrings, CLI `--help` text, and schema descriptions across `scripts/` and `config/`.
- Annotate intentional fixture files (`test_internal_naming.py`, `naming-assurance-cases.yaml`) with explicit `allow-code` markers.
- Flip `check_plain_language()` in `scripts/verify_move_contracts.py --strict` from **warning** to **error**.
- **Verification:** Full `unittest` suite across `scripts/test_*.py`, visualizer backend pytest + frontend build, `compile_mission_control.py --root . --verify`, `verify_move_contracts.py --root . --strict`, and fresh-session Independent Implementation Review (`reviewer_session_id != builder_session_id`).

## 4. Compatibility, Risk & Rollback
- **Strongest Failure Case:** Regex/prose replacement accidentally alters a machine key, regex pattern, or governance meaning (e.g., turning a negative policy statement into a positive one, or breaking cross-holon `upgrade-request` / `snapshot` readers).
- **Mitigation:**
  - Wave-isolated commits (each wave is independently revertable via `git revert`).
  - Linter skips code blocks/machine identifiers by default; Wave 3 uses explicit 1-cycle aliases + JSON Schema `"deprecated": true`.
  - Independent Implementation Review runs in a **fresh session** after Wave 3 (no self-certification).
- **Rollback Trigger:** Any failure in `verify_move_contracts.py --strict`, `compile_mission_control.py --verify`, or existing unit tests reverts the affected wave commit immediately.

## 5. Assignments
- **Phase-3 Builder:** Current session (`S-096`) + bounded `local_owned`/`always_free` drafting helpers.
- **Fresh Independent Reviewer:** Separate fresh session (`!= S-096`) required before Gate-4 closure.
