---
corestream_state:
  item_id: "OI-seed-migration"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "CLOSED"
  builder_session_id: "5075fc98-55aa-43c2-bb82-18db5f0e1de3"
  reviewer_session_id: "1215edb6-553a-4c62-9f67-805e1a13a150"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-seed-migration-seed-onboarding.md"
---

# Gate-2 Execution Blueprint — S.E.E.D. (`seed-pipeline`) Onboarding & MOVE 2.0 Alignment

- **Source:** `OI-seed-migration` + `workbench/active/VET_2026-12-21-seed-pipeline.md` + Commander request ("run it through CORE, vet to guarantee alignment")
- **Target Repo & Mode:** `C:\src\seed-pipeline` (`mode: public-engine`) + `C:\src\move` (`tier-0-public` registry/skill registration). `C:\src\seed-vault` (`mode: private-vault`) stays strictly local-only and out of Common.
- **Privacy Tier & Plane:** `tier-0-public` | `personal` (engine & capability wrapper only; zero `tier-1-personal-private` drafts touched or copied)
- **Compute Route:** `R0` deterministic CLI/lint/contract checks + active harness execution (`009` neutral)
- **Phase-3 Builder Agent (`COREpump`):** Fresh builder session per active harness (assigned on Gate-2 sign-off)
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`):** Separate fresh reviewer session (`reviewer_session_id != builder_session_id`)
- **MVP Cutline:**
  - **In:** Remediate all `VET_2026-12-21-seed-pipeline.md` constitutional conflicts in `C:\src\seed-pipeline` (`Rule #4` `personal-intelligence`, `Rule #5`/`009` `qwen3:4b`, `Rule #7` `tier-2-secrets` enforcement, Mission Control `continuity/items/` handoff instructions), add thin `cap-seed` skill wrapper + `registry.yaml` entry in `C:\src\move`, and update `OI-seed-migration.yaml` status on completion.
  - **Out:** Modifying `C:\src\seed-vault` contents (other than optional read-only `lint` verification), building `seed.py` -> `mc_transition.py` runtime auto-creation, adding any Git remote to `seed-vault`, or refactoring `core-conceive-spark` / `core-gate-router` beyond optional `related_skills` parity.

## Exact File Touchlist

### In `C:\src\seed-pipeline` (`mode: public-engine`)
- `[EDIT]` `C:\src\seed-pipeline\scripts\seed.py` — Add `"tier-2-secrets"` to `PROHIBITED_PRIVACY`, replace `personal-intelligence` references in `handoff_protocol_for()` with MOVE 2.0 `continuity/items/` + `continuity/decisions/`, make L579 comment harness-neutral, and handle `"personal-intelligence"` in `VALID_HOLONS` (either replace with `"personal"` or emit deprecation warning if Ivan wants existing `seed-vault` drafts to keep passing lint until migrated).
- `[EDIT]` `C:\src\seed-pipeline\templates\promotion-brief.md` — Replace `personal-intelligence/capabilities/registry.yaml` with `capabilities/registry.yaml`.
- `[EDIT]` `C:\src\seed-pipeline\examples\briefs\PROMOTION_BRIEF_SEED-001.md` — Align Harvest reminder with `capabilities/registry.yaml`.
- `[EDIT]` `C:\src\seed-pipeline\AGENTS.md` — Replace `qwen3:4b` with harness-neutral wording (`009`), replace `tier-2-local-only` with `tier-2-secrets` (noting legacy alias), and replace `open-items.md` with `continuity/items/`.
- `[EDIT]` `C:\src\seed-pipeline\docs\architecture.md` — Replace legacy `personal-intelligence` references with MOVE 2.0 terminology.
- `[EDIT]` `C:\src\seed-pipeline\README.md` — Replace legacy `personal-intelligence` / old path prose with MOVE 2.0 `C:\src\` sibling layout.

### In `C:\src\move` (`tier-0-public`)
- `[CREATE]` `C:\src\move\capabilities\skills\seed\SKILL.md` — Thin `tier-0-public` wrapper (`capability_id: cap-seed`, `dependencies: "zero personal-intelligence dependency"`) exposing `seed.py` commands via `<SEED_PIPELINE_DIR>` / `<SEED_VAULT>` placeholders, `LAW-03` Scope Protection, and `LAW-05` private-vault rules.
- `[EDIT]` `C:\src\move\capabilities\registry.yaml` — Register `cap-seed` (`status: "active"`, `path: "capabilities/skills/seed/SKILL.md"`, `privacy_tier: "tier-0-public"`).
- `[EDIT]` `C:\src\move\continuity\items\OI-seed-migration.yaml` — Advance phase/gate status after Gate-3/Gate-4 completion (with `blueprint_ref`, `receipt_ref`).

## Data Contracts / Interfaces
- **CLI placeholders (no hardcoded private paths in MOVE Common):** `<SEED_PIPELINE_DIR>` (e.g., `C:\src\seed-pipeline`), `<SEED_VAULT>` (e.g., `C:\src\seed-vault`, set via `--vault` or `$env:SEED_VAULT`).
- **Privacy enforcement in `seed.py`:** `PROHIBITED_PRIVACY = {"tier-2-secrets", "tier-2-local-only"}`.
- **Registry entry (`capabilities/registry.yaml`):**
  ```yaml
  - id: "cap-seed"
    name: "seed"
    status: "active"
    path: "capabilities/skills/seed/SKILL.md"
    privacy_tier: "tier-0-public"
  ```
- **Open Decision for Ivan at Gate 2 (`VALID_HOLONS`):**
  - **Option A (Strict):** Remove `"personal-intelligence"` from `VALID_HOLONS` and replace with `"personal"`. (May require migrating any legacy `target_holon: personal-intelligence` headers in `C:\src\seed-vault` in a separate private step.)
  - **Option B (Compat, Recommended for MVP):** Add `"personal"` to `VALID_HOLONS` and keep `"personal-intelligence"` temporarily with a lint **warning** (`deprecated target_holon`), so `seed-vault` stays `0 errors` immediately.

## Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)
1. `python C:\src\seed-pipeline\scripts\seed.py --vault C:\src\seed-pipeline lint`
2. `python C:\src\seed-pipeline\scripts\seed.py --vault C:\src\seed-pipeline\examples lint`
3. `python C:\src\seed-pipeline\scripts\seed.py --vault C:\src\seed-vault lint` *(read-only compatibility check; expect `0 errors`)*
4. `python -B C:\src\move\scripts\verify_move_contracts.py --root C:\src\move --strict`
5. `python -B C:\src\move\capabilities\skills\precanon-vet\scripts\vet_scan.py --target C:\src\seed-pipeline --canon-root C:\src\move --format json`

## QA Gate Checklist (Station 4 — `VALIDATE`)
- [x] **Canonical State & Path:** Valid `corestream_state` YAML header saved at `docs/blueprints/BLUEPRINT_OI-seed-migration-seed-onboarding.md`.
- [x] **Fresh-Context Isolation (`DEC-06`):** Separate Phase-3 Builder (`COREpump`) and Fresh Phase-4 Reviewer (`COREpurify`) assigned upon sign-off.
- [x] **Zero Scope Creep:** Touchlist maps 1:1 to `VET_2026-12-21-seed-pipeline.md` + `cap-seed` registration.
- [x] **Anti-Recursion & Depth-2 Cap:** Thin wrapper reusing `C:\src\seed-pipeline\scripts\seed.py` (zero duplicated CLI code).
- [x] **Privacy & Secret Safe:** `tier-0-public` only; zero Tier-2 secrets; zero raw `seed-vault` drafts copied into `docs/blueprints/`.
- [x] **Blind-Execution Ready & Fallback Clear:** Exact files and `R0` verification commands specified; awaits only Option A vs B ruling on `VALID_HOLONS`.
