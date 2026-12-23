---
corestream_state:
  item_id: "OI-documentation-system"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "AWAITING_GATE_2"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-documentation-system.md"
---
# Gate-2 Execution Blueprint — MOVE Documentation Operating Model (`OI-documentation-system`)

- **Source:** Gate-1 Promotion Brief `PROMOTION_BRIEF_OI-documentation-system.md` (`docs/reference/`, promoted 2026-12-23) + candidate brief `workbench/inbox/2026-12-12-move-doc-operating-model.md`
- **Target Repo & Mode:** `C:\src\move` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency)
- **Privacy Tier & Plane:** `tier-0-public` | `engine` (reusable via `--root <ROOT>` across MOVE Common and bootstrapped `user` / `project` / `organization` workspaces under `LAW-06` single-workspace isolation)
- **Compute Route (`009`-compliant):** Active harness owns model routing (`009` neutrality; `config/routing.yaml` prohibited in `C:\src\move\`). All artifacts in this blueprint are deterministic: YAML/JSON files, Python scripts, `verify_move_contracts.py --strict`. No LLM-generated prose is committed to `docs/`.
- **Phase-3 Builder Agent (`COREpump`):** Fresh or designated Phase-3 Builder session executing this blueprint in `C:\src\move` (isolated worktree optional per Commander preference)
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`):** Separate fresh reviewer session (`reviewer_session_id != builder_session_id`) running `verify_move_contracts.py --strict`, schema validation, and `pytest`/`unittest` before Gate-4 closure

---

## 1. MVP Cutline

### IN Scope

1. **`docs/catalog.yaml` Living System Docs Staleness Catalog** (created at Gate-1; formalized here)
   - 4 live Living System Docs tracked: `MOVE_2_0_SYSTEM_MANUAL.md`, `MOVE_2_1_HOLONIC_ARCHITECTURE.md`, `CORE_COREstream_Engine_Whitepaper.md`, `ROADMAP.md`, plus `docs/knowledge/galileo-index.json` — each with `owner`, `watched_paths`, `last_verified_sha`
   - 5 Extended Ecosystem Role Packs registered as placeholders: Security/DPIA, AI/Prompt/Memory, QA/Evals, DevOps/SRE/FinOps, Operator & End-User Guides — status `placeholder`, awaiting content authorship

2. **Deterministic R0 Staleness Check** (`scripts/docs_staleness.py` or check added to `verify_move_contracts.py`)
   - Reads `docs/catalog.yaml`; for each entry with non-empty `watched_paths`, computes current git SHA of watched paths and compares against `last_verified_sha`
   - Mismatch = stale; emits `stale_docs[]` list in closeout report (a) docs created/updated this cycle, (b) docs flagged stale, (c) single link/count to `docs/catalog.yaml`
   - Runs at closeout (`session-closeout-sync`) as part of Stage 3.5 Exit-Seal; never mutates docs — report-only

3. **FOLIO Target Declaration** (`workspace.yaml` / descriptor `public_facing_platform` field)
   - Per-project `public_facing_platform` declared at onboarding in workspace descriptor (e.g., `notion`, `github-pages`, `google-docs`, `none`)
   - If unset when `folio` runs, `folio` asks Ivan once before staging (Human Publish Gate)
   - `projection-delta.schema.json` governs outward projection shape; `verify_move_contracts.py --strict` validates it

4. **Gate Contracts (Minimum Gate Floor)**
   - Gate 1: `PROMOTION_BRIEF_<ID>.md` (done — `PROMOTION_BRIEF_OI-documentation-system.md`)
   - Gate 2: `docs/blueprints/BLUEPRINT_OI-documentation-system-<slug>.md` (this blueprint)
   - Gate 3: Working artifact + green `R0` (`verify_move_contracts.py --strict` + docs staleness check)
   - Gate 4: `continuity/receipts/RECEIPT_OI-documentation-system.md` + `continuity/current-state.yaml` update

5. **Canon Cleanups (Gate-1 awareness carried forward)**
   - Scrub legacy names: `COREspark` (not `COREform`), `continuity/current-state.yaml` + compiled `mission-control-snapshot.json` (not `state.md`), `scriba` (not `ORBIS`)
   - Preserve `009` / `LAW-05`: model routing and spend/free-tier defaults owned by Layer 4 active harnesses; tier-1 data barred from free/logging endpoints
   - Preserve `DEC-06`: automated R0/smoke checks in Phase 3 (`RENDER`); independent fresh-context QA/QC audit in Phase 4 (`EVOLVE`, `builder_session_id != reviewer_session_id`)

### OUT of Scope (Explicitly Deferred)

- Notion → Git docs reconciliation of the 8 public portfolio/ecosystem pages published 2026-12-12 (requires Notion access or Ivan-supplied Markdown; deferred to Gate-3 content work)
- Outward projection execution via `scriba → folio` to the declared `public_facing_platform` (Red Line 4 — Ivan approval required for any outward publish or `git push` to shared remotes)
- `Late-Night Document Production Queue` / `OI-overnight-worker-protocol` integration (deferred; `OI-overnight-worker-protocol` is a separate P3 backlog item)
- Role Pack content authoring (Security/DPIA, AI/Prompt/Memory, QA/Evals, DevOps/SRE/FinOps, Operator & End-User Guides remain placeholders; content is Gate-3+ work under `folio`/`technical-writer`)
- `docs/catalog.yaml` R0 check wired into `verify_move_contracts.py` vs standalone script (decision deferred to Gate-2 build; either acceptable)

---

## 2. Exact File Touchlist

| Action | Target Path | Responsibility |
|:---|:---|:---|
| `[CREATE]` | `C:\src\move\docs\blueprints\BLUEPRINT_OI-documentation-system.md` | This blueprint (COREpulse / ORGANIZE) |
| `[CREATE]` | `C:\src\move\scripts\docs_staleness.py` | Deterministic R0 staleness checker: `docs-staleness-check` CLI (`validate` subcommand), reads `docs/catalog.yaml`, compares `watched_paths` git SHAs vs `last_verified_sha`, emits `stale_docs[]` |
| `[CREATE]` | `C:\src\move\scripts\test_docs_staleness.py` | `unittest` suite for `docs_staleness.py` (stale vs fresh detection, missing watched_path handling, catalog schema validation) |
| `[EDIT]` | `C:\src\move\scripts\verify_move_contracts.py` | Optionally add docs-staleness check (Check 12) — decision left to builder; either standalone script or verifier integration acceptable |
| `[EDIT]` | `C:\src\move\continuity/current-state.yaml` | Update `OI-documentation-system` summary (done at Gate-1; confirm phase → `ORGANIZE`, gate_status → `AWAITING_GATE_2`) |
| `[CREATE]` | `C:\src\move\continuity/receipts/RECEIPT_OI-documentation-system-G2.md` | Gate-2 receipt (written at Gate-4 closeout after DEC-06 verification) |
| `[EDIT]` | `C:\src\move\docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md` | Document the Documentation Operating Model, `docs/catalog.yaml` staleness check, and FOLIO target contract |
| `[CREATE]` | `capabilities/skills/docs-staleness/SKILL.md` | Canonical `<150-line`, `tier-0-public`, `009`-compliant read-only skill wrapping `scripts/docs_staleness.py` |
| `[EDIT]` | `capabilities/registry.yaml` | Register `cap-docs-staleness` (`name: docs-staleness`, `status: active`, `privacy_tier: tier-0-public`) |

---

## 3. Data Contracts & Interfaces

### A. `docs/catalog.yaml` Schema (enforced at R0)

- `catalog_version` (`"1.0"`), `generated_at` (ISO-8601), `accountable_role`
- `living_system_docs[]`: each entry requires `id`, `name`, `owner`, `privacy_tier` (`tier-0-public`), `watched_paths[]` (git-relative paths), `last_verified_sha` (git SHA or `null`), `status` (`active` | `placeholder`), `notes`
- `role_packs[]`: each entry requires `id`, `name`, `owner`, `privacy_tier`, `watched_paths[]`, `last_verified_sha`, `status` (`active` | `placeholder`), `notes`
- `projection`: `default_public_facing_platform`, `schema` (`projection-delta.schema.json`), `gate` (`human_publish_gate`), `direction` (`unidirectional_git_to_platform`)

### B. Staleness Check Contract (`scripts/docs_staleness.py`)

- `validate --catalog docs/catalog.yaml --root <ROOT>` — for each entry with non-empty `watched_paths`:
  - If `last_verified_sha` is `null`: mark `unverified` (not stale; first baseline)
  - Else compute current git SHA of `watched_paths`; if mismatch vs `last_verified_sha` → `stale`
- Output: JSON with `catalog_hash`, `entries_checked`, `stale_docs[]` (each: `id`, `name`, `owner`, `watched_paths`, `last_verified_sha`, `current_sha`), `unverified[]`, `summary_counts`
- Exit 0 always (report-only; never blocks on staleness — closeout decides action)

### C. Closeout Report Contract

At session closeout (`session-closeout-sync`, Stage 3.5 Exit-Seal), the closeout report shows only:
- (a) docs created/updated this cycle
- (b) docs flagged stale (from `docs_staleness.py` output)
- (c) single link/count to `docs/catalog.yaml` (no full-list bloat)

### D. FOLIO / Outward Projection Contract

- `public_facing_platform` declared in workspace descriptor at onboarding
- If unset when `folio` runs: `folio` pauses and asks Ivan once before staging (Human Publish Gate)
- Outward projection flows via `projection-delta.schema.json` under `verify_move_contracts.py --strict` + Human Publish Gate
- **Red Line 4:** Outward publishing / `git push` to shared remotes requires explicit Ivan approval

---

## 4. Deterministic Verification Commands (R0 for Phase 3 SMOKE-TEST)

1. `python scripts/docs_staleness.py validate --catalog docs/catalog.yaml --root .` — must exit 0; report `unverified` entries where `last_verified_sha` is `null`
2. `python -m unittest scripts/test_docs_staleness.py -v` — must exit 0
3. `python scripts/verify_move_contracts.py --root . --strict` — must exit 0
4. `python scripts/compile_mission_control.py --root . --verify` — must exit 0
5. `python scripts/compile_mission_control.py --root . --pickup` — must exit 0

---

## 5. `DEC-06` Builder vs. Fresh Reviewer Assignment

- **Phase-3 Builder (`COREpump`):** Fresh session (`builder_session_id` recorded on execution). Implements all touchlist items, runs all R0 verification commands, writes `docs/catalog.yaml` baselines (`last_verified_sha` from current git SHAs), pauses at Gate 3.
- **Phase-4 Fresh Reviewer (`COREpurify`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`). Independently verifies `docs_staleness.py`, `test_docs_staleness.py`, `docs/catalog.yaml`, `verify_move_contracts.py --strict`, and `MOVE_2_0_SYSTEM_MANUAL.md` updates before Gate-4 closeout.

---

## 6. Station 4 QA Validation (`COREpulse` Self-Audit)

- [ ] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) saved at `docs/blueprints/BLUEPRINT_OI-documentation-system.md`
- [ ] **Fresh-Context Isolation (`DEC-06`):** Explicit Phase-3 Builder (`COREpump`) and separate Fresh Phase-4 Reviewer (`COREpurify`) assigned; `builder_session_id != reviewer_session_id`
- [ ] **Zero Scope Creep:** Every touchlist file maps to the MVP cutline; Notion reconciliation, outward projection execution, overnight-queue integration, and Role Pack content explicitly deferred
- [ ] **Anti-Recursion & Depth-2 Cap:** Reuses `verify_move_contracts.py`, `compile_mission_control.py`, `session-closeout-sync`; single modular `docs_staleness.py` + thin `<150-line` skill; max depth = 2
- [ ] **Privacy & Secret Safe:** `tier-0-public` only in `C:\src\move\`; zero Tier-2 secrets; zero `personal-intelligence` dependency; zero model routing (`009`); zero raw `seed-vault` drafts
- [ ] **Blind-Execution Ready:** Touchlist, staleness contract, R0 commands, and QA checklist fully specified; zero open design decisions blocking Phase 3

---

## 7. Gate-2 Commander Decisions Required (Ivan Sign-Off)

1. **Approve Gate-2 Blueprint:** Authorize transition of `OI-documentation-system` from `CONCEIVE` (Gate-1 promoted) to `ORGANIZE` (`AWAITING_GATE_2`) → `RENDER` (`COREpump`).
2. **Staleness Check Placement:** Decide whether `docs_staleness.py` runs as a standalone script invoked at closeout, or is wired into `verify_move_contracts.py --strict` (builder's default recommendation: standalone script invoked by `session-closeout-sync`, keeping `verify_move_contracts.py` focused on repo contracts).
3. **Notion Reconciliation Path:** Confirm how the 8 Notion portfolio/ecosystem pages (published 2026-12-12) will be reconciled into Git `docs/` — Ivan-supplied Markdown export, public web extract, or deferred to Gate-3 content work.
4. **Red Line 4 Hold Acknowledged:** Outward projection via `scriba → folio` to the declared `public_facing_platform` and any `git push` to shared remotes remain held pending explicit Ivan approval at Gate-4 / publish time.
