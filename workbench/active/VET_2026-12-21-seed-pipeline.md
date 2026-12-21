## Pre-Canon Vetting Brief
- **Brief ID:** vet-2026-12-21-seed-pipeline
- **Mode:** Mode A (Single Source) + Mode B `vet_scan.py` R0 pre-screen (inline review; no separate air-gapped GALILEO subagent invoked)
- **Source(s):** `C:\src\seed-pipeline` (`f2e661d`, `mode: public-engine`) — excluding `C:\src\seed-vault` (`tier-1-personal-private`, not inspected in detail here)
- **Privacy Tier & Active Workspace:** `tier-0-public` | `C:\src\move`
- **R0 Verification:** `vet_scan.py` (0 nested `SKILL.md` skills, 0 secret-skipped) + `seed.py --vault C:\src\seed-pipeline lint` (`PASSED`, 0 errors) + `verify_move_contracts.py --strict` (to be confirmed below)
- **Status:** signed

### Findings / Disposition Table

| Item / Location | Conflict / Check | Tag | Disposition | Target Plane | Revisit Trigger |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `scripts/seed.py` L52 (`VALID_HOLONS`) | Includes legacy `"personal-intelligence"` holon | `CONTESTED` (Rule #4 / `LAW-06`) | **ADAPT** — replace with MOVE 2.0 holons (`move`, `personal`, `domain-advisory`, `standalone`, `portfolio`), retaining read-compat only if Ivan requests migrating existing vault drafts | `MOVE Common` / `seed-pipeline` | Before `cap-seed` promotion |
| `scripts/seed.py` L775–779 (`handoff_protocol_for`) | Emits instructions to stage items/ADRs in `personal-intelligence/memory/open-items.md` and `decisions/` | `VERIFIED` gap (Rule #4 + Mission Control) | **ADAPT** — point `move` / `personal` handoffs to `continuity/items/` (via `mc_transition.py` / `OI-*`) and `continuity/decisions/` | `seed-pipeline` | Included in Gate-2 Blueprint |
| `scripts/seed.py` L56 (`PROHIBITED_PRIVACY`) | Only blocks `tier-2-local-only`; does not block MOVE 2.0 `tier-2-secrets` | `VERIFIED` gap (Rule #7) | **ADAPT** — block both `tier-2-secrets` and `tier-2-local-only` | `seed-pipeline` | Included in Gate-2 Blueprint |
| `templates/promotion-brief.md` L55 & `examples/briefs/PROMOTION_BRIEF_SEED-001.md` L44 | Points Harvest reminder to `personal-intelligence/capabilities/registry.yaml` | `VERIFIED` gap (Rule #4) | **ADAPT** — point to `capabilities/registry.yaml` (MOVE Common) | `seed-pipeline` | Included in Gate-2 Blueprint |
| `AGENTS.md` L27, L42 & `scripts/seed.py` L579 | Prescribes specific model `qwen3:4b` for Layer 1 triage | `VERIFIED` gap (Rule #5 / `009`) | **ADAPT** — replace with harness-neutral wording (e.g., "small local model, harness-selected per `009`") | `seed-pipeline` | Included in Gate-2 Blueprint |
| `AGENTS.md` L48, L56 & `docs/architecture.md` L15,16,50 & `README.md` L19,37 | Legacy `tier-2-local-only`, `open-items.md`, and `personal-intelligence` prose references | `VERIFIED` gap (Rules #4, #7) | **ADAPT** — align docs with MOVE 2.0 terminology | `seed-pipeline` | Included in Gate-2 Blueprint |
| `C:\src\seed-pipeline` as capability | Not registered in `C:\src\move\capabilities\registry.yaml`; no thin `SKILL.md` wrapper | `VERIFIED` gap (Check 8) | **ADOPT (after adaptations)** — add thin `cap-seed` wrapper `capabilities/skills/seed/SKILL.md` + `registry.yaml` entry | `MOVE Common` | After Gate-2 approval |
| `C:\src\seed-vault` (`mode: private-vault`) | Strictly local-only private vault (`tier-1-personal-private`); already moved and lint-clean | `VERIFIED` aligned (`LAW-05`) | **KEEP SEPARATE** — never register in `registry.yaml`, never add Git remote, never copy raw drafts into `docs/blueprints/` | `Personal (local-only)` | None |

### Baseline Weakness Check
- S.E.E.D. fills a real gap: `LAW-03` (Scope Protection) and `core-conceive-spark` Mode B already rely on `seed.py new`, `index`, `lint`, and `promote`, but there is no registered `cap-seed` wrapper and `seed-pipeline` still emits `personal-intelligence` / `qwen3:4b` / `tier-2-local-only` references.
- **Note on `seed-vault`:** Because `seed-vault` contains existing drafts whose `target_holon` may be `personal-intelligence` or `move`, `scripts/seed.py` compatibility must be considered during Gate-2 review before removing `"personal-intelligence"` from `VALID_HOLONS` (recommend deprecation warning or explicit migration check rather than silently breaking existing drafts).

### Ivan Ruling & Signed Next Action
- **Ruling:** `Approved — Option B (COMPAT) executed in COREpump (8983af6) and ACCEPTed by fresh COREpurify reviewer 1215edb6-553a-4c62-9f67-805e1a13a150`
- **Permitted Next:** Closed per `continuity/receipts/RECEIPT_OI-seed-migration.md`.
