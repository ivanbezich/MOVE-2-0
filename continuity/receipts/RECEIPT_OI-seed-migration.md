---
receipt_id: "RECEIPT_OI-seed-migration"
task_id: "OI-seed-migration"
item_id: "OI-seed-migration"
phase: "EVOLVE"
subsystem: "COREpurify"
gate_status: "CLOSED"
status: "CLOSED"
privacy_tier: "tier-0-public"
builder_session_id: "5075fc98-55aa-43c2-bb82-18db5f0e1de3"
reviewer_session_id: "1215edb6-553a-4c62-9f67-805e1a13a150"
blueprint_ref: "docs/blueprints/BLUEPRINT_OI-seed-migration-seed-onboarding.md"
vet_brief_ref: "workbench/active/VET_2026-12-21-seed-pipeline.md"
harvest_status: "complete"
harvest_audit:
  skill_workflow: "Created thin cap-seed wrapper (capabilities/skills/seed/SKILL.md) and registered in capabilities/registry.yaml."
  prompt_pattern: "No new prompt pattern; reused precanon-vet + COREpulse + COREpump + COREpurify."
  template_boilerplate: "Aligned seed-pipeline/templates/promotion-brief.md to capabilities/registry.yaml."
  decision_lesson: "Option B deprecation warning (DEPRECATED_HOLONS) keeps existing private seed-vault drafts green during Rule #4 alignment."
  identity_context: "none-needed (no profile/ writes; tier-0-public engine onboarding only)."
findings_vs_decisions:
  findings:
    - "Migrated seed-pipeline and local-only seed-vault from C:\\Workspace to C:\\src sibling layout."
    - "Remediated Rules #4, #5/009, and #7 in seed-pipeline (commit 8983af6) and registered cap-seed in MOVE Common."
    - "Fresh-context COREpurify reviewer 1215edb6-553a-4c62-9f67-805e1a13a150 returned ACCEPT with 0 blocking issues."
  approved_decisions:
    - "OI-seed-migration Gate 2 approved with Option B (keep 'personal-intelligence' as deprecated lint-warning alias)."
    - "OI-seed-migration Gate 4 signed off by Ivan on 2026-12-21."
  open_items:
    - "Optional cleanup of pi:ADR-012 comment example in C:\\src\\seed-pipeline\\docs\\architecture.md:56."
    - "Private migration of SEED-006 target_holon in C:\\src\\seed-vault (currently emits non-blocking deprecation warning)."
    - "Deferred seed.py promote <-> mc_transition.py runtime integration."
  permitted_next:
    - "Keep C:\\src\\seed-vault strictly local-only (LAW-05); archive remaining non-Git items in C:\\Workspace separately if desired."
lessons_learned: "Option B deprecation warning in seed.py (DEPRECATED_HOLONS) prevents breaking existing private seed-vault drafts during MOVE 2.0 onboarding while enforcing Rule #4 for new concepts."
closed_at: "2026-12-21T00:05:00-06:00"
---

# Gate-4 Receipt — `OI-seed-migration` (S.E.E.D. Migration & Onboarding)

## Summary
- Migrated `C:\Workspace\seed-pipeline` → `C:\src\seed-pipeline` (`mode: public-engine`) and `C:\Workspace\seed-vault` → `C:\src\seed-vault` (`mode: private-vault`, local-only, no remote).
- Committed untracked `SEED-012..015` locally in `seed-vault` (`da6bcbc`), updated `AGENTS.md` paths (`0544b47`), and verified `seed-vault.bundle`.
- Remediated all `VET_2026-12-21-seed-pipeline.md` constitutional alignment conflicts in `C:\src\seed-pipeline` (commit `8983af6`):
  - Rule #4: Replaced active `personal-intelligence` references with MOVE 2.0 `continuity/items/` and `capabilities/registry.yaml`; kept `"personal-intelligence"` in `VALID_HOLONS` as a deprecated alias emitting a lint warning (Option B).
  - Rule #5 / `009`: Removed `qwen3:4b` model prescription from `AGENTS.md` and `seed.py` comment.
  - Rule #7: Added `"tier-2-secrets"` to `PROHIBITED_PRIVACY` alongside `"tier-2-local-only"`.
- Registered thin `tier-0-public` wrapper `cap-seed` (`capabilities/skills/seed/SKILL.md`) in `capabilities/registry.yaml` (`LAW-05` preserved: `seed-vault` is never registered, pushed, or mirrored).
- Updated live `whatsapp-baileys` skill and `whatsapp-bridge-data\settings.json` S.E.E.D. paths to `C:\src\`.

## Independent `DEC-06` Review
- **Verdict:** `ACCEPT`
- **Builder Session ID:** `5075fc98-55aa-43c2-bb82-18db5f0e1de3`
- **Reviewer Session ID:** `1215edb6-553a-4c62-9f67-805e1a13a150`
- **Privacy Boundary:** `C:\src\seed-vault` draft contents were not inspected by the reviewer or copied into `C:\src\move`.

## Deterministic `R0` Verification
- `python C:\src\seed-pipeline\scripts\seed.py --vault C:\src\seed-pipeline lint` → `PASSED: 0 errors, 0 warning(s) [mode=public-engine]`
- `python C:\src\seed-pipeline\scripts\seed.py --vault C:\src\seed-pipeline\examples lint` → `PASSED: 0 errors, 0 warning(s) [mode=example-vault]`
- `python C:\src\seed-pipeline\scripts\seed.py --vault C:\src\seed-vault lint` → `PASSED: 0 errors, 1 warning(s) [mode=private-vault]` (expected Option B deprecation warning on `SEED-006`)
- `python -B C:\src\move\scripts\verify_move_contracts.py --root C:\src\move --strict` → `MOVE CONTRACT VERIFICATION PASSED (strict=True)`
- `python -B C:\src\move\capabilities\skills\precanon-vet\scripts\vet_scan.py --target C:\src\seed-pipeline --canon-root C:\src\move --format json` → `0` flags, `0` secret-skipped

## Deferred / Non-Blocking Follow-Ups
- `C:\src\seed-pipeline\docs\architecture.md:56` comment example `pi:ADR-012` (cleanup in next docs sweep).
- `SEED-006` in `C:\src\seed-vault` emits a deprecation warning for `target_holon: personal-intelligence` (migrate privately when convenient).
- `seed.py promote` ↔ `mc_transition.py` runtime auto-creation remains out of scope for this onboarding.
