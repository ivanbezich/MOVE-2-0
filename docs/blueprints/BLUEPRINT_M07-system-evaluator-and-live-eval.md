---
corestream_state:
  item_id: "M07-system-evaluator-and-live-eval"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_M07-system-evaluator-and-live-eval.md"
  builder_session_id: "92fa383f-e541-4bfa-bdab-0caa1f1b5529"
  reviewer_session_id: "431caf77-bed2-4dfd-ac3a-f659daad34af"
---

# Gate-2 Execution Blueprint — `M07-system-evaluator-and-live-eval`

- **Source:** Gate-1 Concept Brief (`M07-system-evaluator-and-live-eval`, Gate 1 Cleared)
- **Target Repo & Mode:** `C:\src\move\` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency)
- **Privacy Tier & Plane:** `tier-0-public` | `personal`
- **Compute Route:** `R0` (`verify_move_contracts.py --strict`, schema/registry checks) + fresh-context subagents for the `007` Cold-Boot Test and Live Role-Handoff Dry Run
- **Phase-3 Builder Agent (`COREpump`):** Antigravity Pro IDE (fresh Phase-3 session, distinct from Organizer and Reviewer)
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`):** Fresh AGY Reviewer / Hermes Reconciler (strictly `builder_session_id != reviewer_session_id`)

---

## 1. MVP Cutline

### IN Scope
1. **Add `system-evaluator` (`cap-system-evaluator`):**
   - System-agnostic capability (works on MOVE 2.0 or any onboarded organization) defining:
     - **5-Dimension Before/After Scorecard** (Skill/Role Clarity, Role Handoff Integrity, `R0` Governance & Security, Onboarding & Docs Readiness, External & Adapter Readiness)
     - **`007` Cold-Boot Navigation Test** (fresh session reading repo docs & registry with zero prior chat)
     - **Live Role-Handoff Dry Run** (`product-manager → systems-analyst → solution-architect → technical-writer → scriba → folio` on a bounded test prompt, strictly non-destructive)
     - **Target-Specific Checks** (`verify_move_contracts.py --strict` for MOVE Common; `workspace.yaml` / `operations/` / `data-rooms/` / `harvest-protocol.md` for organizations).
2. **Structural Learning Enforcement:**
   - Update `capabilities/skills/session-closeout-sync/SKILL.md` to require `harvest_status` and `lessons_learned` in milestone receipts.
   - Update `scripts/verify_move_contracts.py` to require `harvest_status:` in `continuity/receipts/RECEIPT_*.md` (exempting historical `RECEIPT_M01-galileo-007.md`).
3. **First Post-`M06` Evaluation Run on `C:\src\move\`:**
   - Execute `system-evaluator` against `C:\src\move\`, recording the post-`M06` scorecard (vs. `30 / 50` baseline), the `007` cold-boot test result, and the bounded live role-handoff dry-run result in `docs/evaluations/EVAL_M07-move-2-0-post-m06.md` + `continuity/receipts/RECEIPT_M07-system-evaluator-and-live-eval.md`.

### OUT of Scope
- Creating a live GitHub `origin` remote, renaming `master` → `main`, or installing `gh` CLI globally.
- Provisioning `opusmorph` or `mariangeles-bezich` live repos.
- Implementing live Notion, Linear, Obsidian, or Karpathy-memory adapters.

---

## 2. Exact File Touchlist

| Action | Target Path | Responsibility |
| :--- | :--- | :--- |
| `[CREATE]` | `C:\src\move\capabilities\skills\system-evaluator\SKILL.md` | Define `cap-system-evaluator` (5-dimension Before/After Scorecard, `007` Cold-Boot Test, Live Role-Handoff Dry Run, target-specific checks). |
| `[EDIT]` | `C:\src\move\capabilities\registry.yaml` | Register `cap-system-evaluator` (`status: active`, `privacy_tier: tier-0-public`). |
| `[EDIT]` | `C:\src\move\capabilities\skills\session-closeout-sync\SKILL.md` | Require `harvest_status` and `lessons_learned` fields in milestone receipts (`RECEIPT_*.md`). |
| `[EDIT]` | `C:\src\move\scripts\verify_move_contracts.py` | Require `harvest_status:` in `continuity/receipts/RECEIPT_*.md` (exempting `RECEIPT_M01-galileo-007.md`). |
| `[EDIT]` | `C:\src\move\docs\architecture\MOVE_2_0_SYSTEM_MANUAL.md` | Document `system-evaluator` (`cap-system-evaluator`) in the capability roster. |
| `[CREATE]` | `C:\src\move\docs\evaluations\EVAL_M07-move-2-0-post-m06.md` | Record post-`M06` 5-dimension re-score (vs. `30 / 50` baseline), `007` cold-boot test output, and live role-handoff dry-run output. |
| `[CREATE]` | `C:\src\move\continuity\receipts\RECEIPT_M07-system-evaluator-and-live-eval.md` | Milestone receipt with `DEC-06` IDs, `harvest_status`, and `lessons_learned`. |

---

## 3. Data Contracts & Interfaces

1. **`system-evaluator` Input/Output Contract:**
   - **Inputs:** Target workspace root (`C:\src\move\` or org repo), optional prior baseline score.
   - **Outputs:** Structured `EVAL_<ID>.md` with 5 dimension scores (0–10 + `PASS/WARN/FAIL`), `before` vs `after` delta (when baseline exists), `007` cold-boot pass/fail, live handoff dry-run pass/fail, and ranked `P0/P1/P2` findings.
2. **Receipt `harvest_status` Contract (`verify_move_contracts.py`):**
   - Any `continuity/receipts/RECEIPT_*.md` other than `RECEIPT_M01-galileo-007.md` must include `harvest_status:` (`complete | deferred | none-needed`) and `lessons_learned` summary.

---

## 4. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. **MOVE Common Contract Gate (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict
   ```
2. **Registry & Skill Parity Check:**
   ```powershell
   rg -n "cap-system-evaluator" "C:\src\move\capabilities\registry.yaml"
   Test-Path "C:\src\move\capabilities\skills\system-evaluator\SKILL.md"
   ```
3. **Evaluation & Receipt Presence Check:**
   ```powershell
   Test-Path "C:\src\move\docs\evaluations\EVAL_M07-move-2-0-post-m06.md"
   Test-Path "C:\src\move\continuity\receipts\RECEIPT_M07-system-evaluator-and-live-eval.md"
   rg -n "harvest_status:" "C:\src\move\continuity\receipts\RECEIPT_M07-system-evaluator-and-live-eval.md"
   ```

---

## 5. `DEC-06` Builder vs. Fresh Reviewer Assignment

- **Phase-3 Builder (`COREpump`):** Fresh Antigravity Pro IDE session (`builder_session_id` recorded on execution). Authors `system-evaluator`, updates `session-closeout-sync` / `verify_move_contracts.py` / `registry.yaml` / `MOVE_2_0_SYSTEM_MANUAL.md`, runs the post-`M06` evaluation (including a fresh cold-boot check and bounded role-handoff dry run), and pauses at Gate 3.
- **Phase-4 Fresh Reviewer (`COREpurify`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`). Independently verifies `system-evaluator`, `verify_move_contracts.py --strict`, `EVAL_M07-move-2-0-post-m06.md`, and `RECEIPT_M07-system-evaluator-and-live-eval.md` before Gate 4 closeout.
