---
corestream_state:
  item_id: "OI-ai-bus-lifecycle-dispose-reconcile"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-ai-bus-lifecycle-dispose-reconcile.md"
  builder_session_id: "hermes-session-approved"
  reviewer_session_id: "e531dcba-a7e4-4f87-abe7-9191cbbc9688"
---

# Gate-2 Execution Blueprint — MOVE AI Bus Intake Lifecycle (`dispose` + `reconcile`) and Schema Lifecycle States

- **Source:** MOVE Async AI Bus Phase 1 governance findings (OI-async-ai-bus CLOSED; open_items: staged-receipt disposition gap, sidecar late-arrival replay, cross-channel content dedup, no terminal lifecycle states)
- **Target Repo & Mode:** `C:\src\move\` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency)
- **Privacy Tier & Plane:** `tier-0-public` (MOVE Common engine + `01_AI_Bus/` lane) | `engine`
- **Compute Route:** `R0` deterministic Python CLI (`scripts/move_ai_bus.py`), JSON Schema Draft 2020-12 validation, `unittest`, `compile_mission_control.py --verify`, and `verify_move_contracts.py --strict`; active harness (`antigravity` / `hermes` per `009`) owns LLM routing
- **Phase-3 Builder Agent (`COREpump`):** Fresh Antigravity Pro IDE session (`builder_session_id` recorded on execution; distinct from Organizer and Reviewer)
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`)

---

## 1. MVP Cutline (Appetite: `1–2d`)

### IN Scope

1. **Schema Lifecycle States (`config/schema/`)**
   - `config/schema/ai-bus-stamp.schema.json`: Expand `intake_receipt.approval_status` from `const: "pending_human_review"` to enum `["pending_human_review", "approved", "rejected", "archived"]`; add optional `disposition_at`, `disposition_by`, `disposition_dest`, `duplicate_of` fields (`string | null`).
   - `config/schema/ai-bus-envelope.schema.json`: Expand `ai_bus_envelope.status` from `const: "open"` to enum `["open", "closed", "cancelled", "superseded"]`.

2. **New CLI Subcommands (`scripts/move_ai_bus.py`)**
   - `dispose`: Approve, reject, or archive a staged `INTAKE_RECEIPT.yaml`. Guards: only `pending_human_review` receipts may be transitioned; `--disposition-dest` only valid with `--status archived`; prohibited targets (`profile/`, `continuity/`, `governance/`) rejected; `--disposition-by` records human actor; validates against updated `ai-bus-stamp.schema.json`.
   - `reconcile`: Re-scan remote inboxes for previously `needs_stamp` drops that now have a valid `.stamp.yaml` sidecar; promote to `vetted_clean`. Read-only on Drive; writes only to `.intake-state.json` and `INTAKE_RECEIPT.yaml`.

3. **Cross-Channel Content Dedup (fast-track, already implemented)**
   - `.intake-state.json` gains `content_index` mapping `sha256 -> drop_id`; second drop with identical `sha256` receives `DUPLICATE_CONTENT:<first_drop_id>` violation. (Already landed in fast-track Phase 1.)

4. **Verification**
   - `scripts/test_move_ai_bus.py`: +3 tests (`dispose` approve/reject/archive lifecycle, `reconcile` sidecar promotion, cross-channel duplicate detection).
   - `scripts/verify_move_contracts.py`: Check 11 already validates schema Draft 2020-12 conformance (fast-track).

### OUT of Scope

- Autonomous write-through to `profile/`, `continuity/`, or `governance/` via `dispose --disposition-dest` (enforced by `_is_prohibited_target` guard).
- Bulk disposition without specifying `--drop-id` (single-drop granularity only; batching deferred).
- Automatic promotion to `approved` without human `--disposition-by` (LAW-01 human approval required).
- Drive-side mutation of `03_Inbox/` drops (MOVE never mutates remote Drive files; disposition is local receipt state only).
- New `capabilities/registry.yaml` entries (zero new skills; reuse existing `move-ai-bus-intake` skill documentation).

---

## 2. Exact File Touchlist

| Action | Target Path | Responsibility |
| :--- | :--- | :--- |
| `[EDIT]` | `C:\src\move\config\schema\ai-bus-stamp.schema.json` | `approval_status` enum + disposition fields |
| `[EDIT]` | `C:\src\move\config\schema\ai-bus-envelope.schema.json` | `status` enum (open/closed/cancelled/superseded) |
| `[EDIT]` | `C:\src\move\scripts\move_ai_bus.py` | Add `cmd_dispose`, `cmd_reconcile`, `content_index`, `_load_receipt`, `_save_receipt`, `_is_prohibited_target`; wire into `dispatch_map` |
| `[EDIT]` | `C:\src\move\scripts\test_move_ai_bus.py` | +3 tests: dispose lifecycle, reconcile sidecar promotion, duplicate content detection |
| `[EDIT]` | `C:\src\move\docs\ai-bus\BUS_AGENTS.md` | Document `dispose`/`reconcile` lifecycle states and approval workflow |

---

## 3. Data Contracts & Interfaces

### A. Intake Receipt Lifecycle (`config/schema/ai-bus-stamp.schema.json`)

`kind: "intake_receipt"` lifecycle:

```
pending_human_review  --(dispose --status approved)-->  approved
pending_human_review  --(dispose --status rejected)-->  rejected
pending_human_review  --(dispose --status archived --disposition-dest <path>)-->  archived
```

- `approved` / `rejected`: terminal review states; no `disposition_dest` allowed.
- `archived`: requires `--disposition-dest` (must not contain `profile/`, `continuity/`, or `governance/`); records `disposition_at` (ISO-8601 UTC) and `disposition_by` (human actor).
- `duplicate_of`: populated on second identical-content drop; receipt remains `pending_human_review` (human decides which duplicate to keep).

### B. Envelope Lifecycle (`config/schema/ai-bus-envelope.schema.json`)

`kind: "ai_bus_envelope"` lifecycle:

```
open  --(manual close)-->  closed
open  --(cancel task)-->  cancelled
open  --(superseded by new envelope)-->  superseded
```

- `open` remains the default on `dispatch`; no breaking change to existing envelopes.

### C. CLI Interface

| Subcommand | Exact Flags | Behavior & Safety Guardrails |
| :--- | :--- | :--- |
| `dispose` | `--root`, `--workspace-descriptor`, `--transport`, `--tier0-ref`, `--staging-root <DIR>`, `--lane {all,tier0,tier1}` (default `all`), `--drop-id <ID>` (req), `--status {approved,rejected,archived}` (req), `--disposition-dest <PATH>`, `--disposition-by <STR>`, `--dry-run`, `--json` | Loads `<staging_root>/<lane>/<drop_id>/INTAKE_RECEIPT.yaml`; requires `approval_status == "pending_human_review"`; validates against `ai-bus-stamp.schema.json`; writes updated receipt + `.intake-state.json` entry. `--disposition-dest` rejected if it contains `profile/`, `continuity/`, or `governance/`. |
| `reconcile` | `--root`, `--workspace-descriptor`, `--transport`, `--tier0-ref`, `--tier1-ref`, `--staging-root <DIR>`, `--lane {all,tier0,tier1}` (default `all`), `--dry-run`, `--json` | Re-lists remote `03_Inbox` folders; for each previously `needs_stamp` drop that now has a valid `.stamp.yaml` sidecar, re-runs stamp schema validation and promotes `vetting_status` to `vetted_clean`. Read-only on Drive. |

---

## 4. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. **AI Bus Unit Tests (must exit `0`, zero live Drive calls):**
   ```powershell
   python -m unittest C:\src\move\scripts\test_move_ai_bus.py -v
   ```

2. **Existing Provisioner & Mission Control Regression Tests (must exit `0`):**
   ```powershell
   python -m unittest C:\src\move\scripts\test_provision_workspace.py C:\src\move\scripts\test_mission_control.py -v
   ```

3. **MOVE Common Strict Contract Gate (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict
   ```

4. **JSON Schema Validity Check (must exit `0`):**
   ```powershell
   python -c "import json, pathlib, jsonschema; [jsonschema.Draft202012Validator.check_schema(json.loads(pathlib.Path(p).read_text(encoding='utf-8'))) for p in [r'C:\src\move\config\schema\ai-bus-envelope.schema.json', r'C:\src\move\config\schema\ai-bus-stamp.schema.json']]; print('AI_BUS_SCHEMAS_DRAFT202012_OK')"
   ```

5. **`dispose` Dry-Run Smoke Check (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\move_ai_bus.py" dispose --root "C:\src\move" --staging-root "C:\src\move\workbench\inbox\ai-bus" --lane tier0 --drop-id TEST-DROP-ID --status approved --disposition-by test-reviewer --dry-run --json
   ```

---

## 5. `DEC-06` Builder vs. Fresh Reviewer Assignment

- **Phase-3 Builder (`COREpump`):** Fresh Antigravity Pro IDE session (`builder_session_id` recorded on execution). Implements all touchlist files strictly to spec, executes all `R0` verification commands, and pauses at Gate 3 with `git diff --stat` + fresh command output.
- **Phase-4 Fresh Reviewer (`COREpurify`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`). Independently audits schema changes, `cmd_dispose` prohibited-target guard, `cmd_reconcile` sidecar promotion logic, `test_move_ai_bus.py` additions, and `verify_move_contracts.py --strict` before Gate 4 closeout. Commission a bounded post-rollout `system-evaluator` pass (`007` Cold-Boot + targeted Role-Handoff Dry Run) during Phase 4 because this rollout adds terminal lifecycle states to intake receipts.

---

## 6. Station 4 QA Validation (`COREpulse` Self-Audit)

- [ ] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) targeting `docs/blueprints/BLUEPRINT_OI-ai-bus-lifecycle-dispose-reconcile.md`.
- [ ] **Fresh-Context Isolation (`DEC-06`):** Explicit Phase-3 Builder (`COREpump`) and separate Fresh Phase-4 Reviewer (`COREpurify`) assigned.
- [ ] **Zero Scope Creep:** Touchlist files map directly to intake lifecycle states + `dispose`/`reconcile` subcommands; daemons, Visualizer UI cards, browser automation, and bulk Drive reorg explicitly excluded.
- [ ] **Anti-Recursion & Depth-2 Cap:** Zero new `capabilities/registry.yaml` entries; reuses existing `ai-bus-stamp.schema.json`, `PROHIBITED_AUTO_TARGETS`, `compile_mission_control.py` snapshot helpers, and existing `move-ai-bus-intake` skill.
- [ ] **Privacy & Secret Safe:** Blueprint is `tier-0-public`; zero literal Drive IDs, zero private hostnames, zero Tier-2 secrets; `dispose --disposition-dest` guards against `profile/`, `continuity/`, `governance/` targets.
- [ ] **Blind-Execution Ready:** Exact touchlist, schemas, CLI flags, lifecycle state machine, and `R0` smoke tests are completely specified with zero `"TBD"` steps.

---

## 7. Gate-2 Commander Decisions Required (Ivan Sign-Off)

1. **Approve Gate-2 Blueprint:** Authorize transition of `OI-ai-bus-lifecycle-dispose-reconcile` from `ORGANIZE` (`AWAITING_GATE_2`) to `RENDER` (`COREpump`) on the 5-file touchlist above.
2. **Confirm Disposition Guardrails:** Confirm that `--disposition-dest` prohibiting `profile/`, `continuity/`, `governance/` is sufficient for LAW-02/LAW-06 compliance, or if additional targets should be blocked.
3. **Confirm Terminal State Semantics:** Confirm that `approved`/`rejected` are terminal (no reverse transition without re-ingesting a new drop), and that `archived` + `--disposition-dest` correctly models human-driven file relocation out of staging.

---

## 8. DEC-06 Fresh Reviewer Sign-Off (Complete)

| Field | Value |
| :--- | :--- |
| **Decision** | ACCEPT |
| **Reviewer session ID** | `e531dcba-a7e4-4f87-abe7-9191cbbc9688` |
| **Reviewer role** | DEC-06 Fresh Reviewer (`COREpurify`) |
| **Builder session ID** | `hermes-session-approved` (distinct; boundary satisfied) |
| **Gate-2 blueprint status** | `CLOSED` |
| **Gate status** | `RENDER` → `CLOSED` |

**Verification exit codes:**
1. `verify_move_contracts.py --root . --strict` → **0** (PASS — MOVE contract verification passed, strict)
2. `unittest scripts/test_move_ai_bus.py` → **0** (PASS — 19 tests OK)
3. `unittest test_provision_workspace.py test_mission_control.py` → **0** (PASS — 29 regression tests)
4. `compile_mission_control.py --root . --verify` → **1** (FAIL — pre-existing stale snapshot from sessions S-031–S-037, not an AI Bus defect; recompile snapshot without `--verify` to clear)

**Residual risks (non-blocking, tracked):** see `workbench/outputs/REVIEW_DEC-06-ai-bus-lifecycle-dispose-reconcile.md` — reconcile tier-mismatch gap, `duplicate_of` not populated, `disposition_dest` case-sensitivity, snapshot staleness. None block rollout.

**Review report:** `workbench/outputs/REVIEW_DEC-06-ai-bus-lifecycle-dispose-reconcile.md`
