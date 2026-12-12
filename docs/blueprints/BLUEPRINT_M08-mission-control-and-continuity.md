---
corestream_state:
  item_id: "M08-mission-control-and-continuity"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_M08-mission-control-and-continuity.md"
  builder_session_id: "c3432913-f19e-4b9a-b3e9-4f7f66def38a"
  reviewer_session_id: "c4a6d418-869d-4298-a62e-32cdb33494ff"
---

# Gate-2 Execution Blueprint — `M08-mission-control-and-continuity`

- **Source:** Gate-1 Concept Brief (`M08-mission-control-and-continuity`, Gate 1 Cleared) + GALILEO / PM+Systems Analyst / Solution Architect Mission Control Proposal
- **Target Repo & Mode:** `C:\src\move\` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency)
- **Privacy Tier & Plane:** `tier-0-public` | `personal`
- **Compute Route:** `R0` (deterministic Python compiler, transition CLI, unit/smoke tests, `verify_move_contracts.py --strict`) + fresh-context subagent for `007` Cold-Boot verification
- **Phase-3 Builder Agent (`COREpump`):** Antigravity Pro IDE (fresh Phase-3 session, distinct from Organizer and Reviewer)
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`):** Fresh AGY Reviewer / Hermes Reconciler (strictly `builder_session_id != reviewer_session_id`)

---

## 1. MVP Cutline

### IN Scope
1. **3 Canonical Schemas (`config/schema/`):**
   - `work-item.schema.json` (Scrumban card: `item_id`, `layer`, `workspace_id`, `plane`, `privacy_tier`, `title`, `lane`, `phase`, `gate_status`, `wip_weight`, `accountable_role`, `needs_ivan`, `builder_session_id`, `reviewer_session_id`, `blueprint_ref`, `receipt_ref`, `depends_on`, `updated_at`, `version`).
   - `continuity-event.schema.json` (append-only event: `event_id`, `timestamp`, `item_id`, `workspace_id`, `event_type`, `expected_prior_state`, `new_state`, `actor_role`, `harness`, `session_id`, `anchored_sha`, `idempotency_key`, `gate_authority`).
   - `mission-control-snapshot.schema.json` (decoupled read contract: `schema_version`, `compiled_at`, `source_repo`, `anchored_sha`, `projection_hash`, `wip_limits`, `wip_summary`, `wip_warnings`, `items`, `needs_ivan_queue`, `active_leases`, `health_checks`).
2. **Git-Ignored Derived Views & Leases (`.gitignore`):**
   - Create `C:\src\move\.gitignore` ignoring `continuity/views/`, `continuity/leases/`, `scripts/__pycache__/`, and `.worktrees/` (and add the same `.gitignore` to `workspaces/_template/`).
3. **Layer 1 Seed (`C:\src\move\continuity\`):**
   - Seed `continuity/items/` (`M07-system-evaluator-and-live-eval.yaml`, `M08-mission-control-and-continuity.yaml`, `OI-future-repos.yaml`, `OI-legacy-porting.yaml`) and `continuity/events.jsonl`.
4. **`R0` Compiler & Transition CLI (`scripts/`):**
   - `scripts/compile_mission_control.py`: deterministic `R0` compiler (`--root`, `--verify`, `--format json|md|mermaid|all`) emitting `continuity/views/mission-control-snapshot.json`, `continuity/views/board.md`, and `continuity/views/roadmap.mmd` with soft `wip_warnings`.
   - `scripts/mc_transition.py`: deterministic `R0` transition & lease CLI (`claim`, `release`, `transition`) enforcing CAS (`--expected-version`), `--idempotency-key` replay safety, short-lived lease conflict blocking, `DEC-06` (`builder_session_id != reviewer_session_id` on `review -> done`), and `LAW-01` (`gate_approved` requires `harness == human-ivan` or signed receipt).
5. **Contract, Template & Docs Integration:**
   - Extend `scripts/verify_move_contracts.py` to validate `continuity/items/*.yaml` and `continuity/events.jsonl` (required fields, `DEC-06` parity, monotonic event versions).
   - Update `workspaces/_template/` (`continuity/events.jsonl`, `continuity/items/.gitkeep`, `.gitignore`) and `scripts/provision_workspace.py` to scaffold them.
   - Document `compile_mission_control.py` and `mc_transition.py` in `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md` and `capabilities/skills/scriba/SKILL.md` / `capabilities/skills/system-evaluator/SKILL.md`.
6. **Tests (`scripts/test_mission_control.py` + `007` Cold-Boot Check):**
   - Automated `unittest` covering CAS mismatch, `idempotency_key` replay no-op, `DEC-06` self-review rejection, `LAW-01` unauthorized gate approval rejection, lease conflict, and soft `wip_warning`.
   - Fresh `007` cold-boot test confirming a fresh session reads `continuity/current-state.yaml` + compiled `continuity/views/mission-control-snapshot.json` cleanly.

### OUT of Scope
- Federated Layer 2 cross-workspace roll-up (`M09+`).
- Interactive HTML dashboard (`mission-control.html`, `M09+`).
- Live Notion, Linear, Obsidian, or Karpathy-memory adapters (`M09+`).

---

## 2. Exact File Touchlist

| Action | Target Path | Responsibility |
| :--- | :--- | :--- |
| `[CREATE]` | `C:\src\move\.gitignore` | Ignore `continuity/views/`, `continuity/leases/`, `scripts/__pycache__/`, `.worktrees/`. |
| `[CREATE]` | `C:\src\move\config\schema\work-item.schema.json` | JSON Schema for Scrumban work items. |
| `[CREATE]` | `C:\src\move\config\schema\continuity-event.schema.json` | JSON Schema for append-only `events.jsonl` transitions. |
| `[CREATE]` | `C:\src\move\config\schema\mission-control-snapshot.schema.json` | JSON Schema for decoupled `mission-control-snapshot.json`. |
| `[CREATE]` | `C:\src\move\continuity\events.jsonl` | Seed append-only event log for Layer 1 (`M07`, `M08`, `OI-*`). |
| `[CREATE]` | `C:\src\move\continuity\items\M07-system-evaluator-and-live-eval.yaml` | Closed Layer 1 work item (`done`, `CLOSED`). |
| `[CREATE]` | `C:\src\move\continuity\items\M08-mission-control-and-continuity.yaml` | Active Layer 1 work item (`in-progress`, `GATE_2_APPROVED`). |
| `[CREATE]` | `C:\src\move\continuity\items\OI-future-repos.yaml` | Open mandate work item (`backlog`, `PENDING`). |
| `[CREATE]` | `C:\src\move\continuity\items\OI-legacy-porting.yaml` | Open mandate work item (`backlog`, `PENDING`). |
| `[CREATE]` | `C:\src\move\scripts\compile_mission_control.py` | Deterministic `R0` compiler emitting `mission-control-snapshot.json`, `board.md`, and `roadmap.mmd` with soft `wip_warnings`. |
| `[CREATE]` | `C:\src\move\scripts\mc_transition.py` | Deterministic `R0` transition & lease CLI (`claim`, `release`, `transition`) enforcing CAS, `idempotency_key`, `DEC-06`, and `LAW-01`. |
| `[CREATE]` | `C:\src\move\scripts\test_mission_control.py` | `unittest` suite for compiler + transition guardrails. |
| `[EDIT]` | `C:\src\move\scripts\verify_move_contracts.py` | Validate `continuity/items/*.yaml` and `continuity/events.jsonl` (`DEC-06`, schema fields, monotonic versions). |
| `[CREATE]` | `C:\src\move\workspaces\_template\.gitignore` | Template `.gitignore` for derived views/leases. |
| `[CREATE]` | `C:\src\move\workspaces\_template\continuity\events.jsonl` | Empty starter append-only event log for provisioned workspaces. |
| `[CREATE]` | `C:\src\move\workspaces\_template\continuity\items\.gitkeep` | Starter items directory for provisioned workspaces. |
| `[EDIT]` | `C:\src\move\scripts\provision_workspace.py` | Scaffold `continuity/items/`, `continuity/events.jsonl`, and `.gitignore` when provisioning user/org workspaces. |
| `[EDIT]` | `C:\src\move\docs\architecture\MOVE_2_0_SYSTEM_MANUAL.md` | Document `M08` Mission Control data plane, `compile_mission_control.py`, and `mc_transition.py`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\scriba\SKILL.md` | Reference `mission-control-snapshot.json` as input to `projection-delta.schema.json`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\system-evaluator\SKILL.md` | Include `compile_mission_control.py --verify` and `mission-control-snapshot.json` in `007` Cold-Boot check. |

---

## 3. Data Contracts & Interfaces

1. **Unidirectional Flow:** `Git SoT (items/*.yaml + events.jsonl + current-state.yaml + receipts/*.md)` → `compile_mission_control.py (R0)` → `continuity/views/mission-control-snapshot.json` + `board.md` + `roadmap.mmd`.
2. **Transition Safety (`mc_transition.py`):**
   - `claim`: writes `continuity/leases/<ITEM_ID>.lease.json` (`ttl` seconds); rejects if unexpired lease belongs to a different `session_id`.
   - `transition`: requires `--expected-version` matching `item.version` and `--idempotency-key`; duplicate `idempotency_key` in `events.jsonl` exits `0` as safe no-op; `gate_approved` requires `--harness human-ivan` (or `--receipt` path); `review -> done` requires `builder_session_id != reviewer_session_id`.
3. **Soft WIP Warnings:** Default soft WIP caps (e.g., `in-progress: 3`, `review: 3`) emit structured entries in `wip_warnings[]` without blocking transitions.

---

## 4. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. **Mission Control Unit Tests (must exit `0`):**
   ```powershell
   python -m unittest C:\src\move\scripts\test_mission_control.py -v
   ```
2. **Compiler & Verify Check (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\compile_mission_control.py" --root "C:\src\move" --format all
   python "C:\src\move\scripts\compile_mission_control.py" --root "C:\src\move" --verify
   ```
3. **MOVE Common Contract Gate (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict
   ```
4. **JSON Schema Validity Check (must exit `0`):**
   ```powershell
   python -c "import json, pathlib; [json.loads(pathlib.Path(p).read_text()) for p in [r'C:\src\move\config\schema\work-item.schema.json', r'C:\src\move\config\schema\continuity-event.schema.json', r'C:\src\move\config\schema\mission-control-snapshot.schema.json']]; print('M08_SCHEMAS_OK')"
   ```

---

## 5. `DEC-06` Builder vs. Fresh Reviewer Assignment

- **Phase-3 Builder (`COREpump`):** Fresh Antigravity Pro IDE session (`builder_session_id` recorded on execution). Implements `M08`, runs all 4 `R0` verification commands + a fresh `007` cold-boot test on the compiled snapshot, and pauses at Gate 3.
- **Phase-4 Fresh Reviewer (`COREpurify`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`). Independently verifies all schemas, `compile_mission_control.py`, `mc_transition.py`, `test_mission_control.py`, `verify_move_contracts.py --strict`, and `007` cold-boot evidence before Gate 4 closeout.
