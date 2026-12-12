---
corestream_state:
  item_id: "M06-move-tuneup-and-onboarding"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_M06-move-tuneup-and-onboarding.md"
  builder_session_id: "6fbd55ba-948d-4021-a9df-e967ba231968"
  reviewer_session_id: "15f32c3d-58ee-4e69-8874-06eab84833b4"
---

# Gate-2 Execution Blueprint — `M06-move-tuneup-and-onboarding`

- **Source:** MOVE 2.0 Self-Onboarding & Orchestration Evaluation (`30/50`) + Commander Design Decisions (Hybrid Org Layout + Continuous Learning Loop + `provision_workspace.py`)
- **Target Repo & Mode:** `C:\src\move\` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency)
- **Privacy Tier & Plane:** `tier-0-public` | `personal`
- **Compute Route:** `R0` (deterministic Python scripts, `verify_move_contracts.py --strict`, schema/YAML/regex checks) + isolated Phase-3 worktree (`core-render-worktree`)
- **Phase-3 Builder Agent (`COREpump`):** Antigravity Pro IDE (fresh Phase-3 session, distinct from Organizer and Reviewer)
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`):** Fresh AGY Reviewer / Hermes Reconciler (strictly `builder_session_id != reviewer_session_id`)

---

## 1. MVP Cutline

### IN Scope
1. **P0 — Realign `templates/g4b/`, Hybrid Org Layout, Continuous Learning & `provision_workspace.py`:**
   - Delete stale v0.12 `templates/g4b/g4b-move-2-0-davinci-refactor.md`.
   - Rewrite `templates/g4b/{g4b-base,g4b-digital-pod,g4b-commercial-pod,g4b-physical-pod}.md` to MOVE 2.0:
     - Hybrid org folder layout (`profile/`, `skills/`, `workbench/{inbox,active,outputs}/`, `continuity/`, `AGENTS.md`, `manifest.yaml`, plus `operations/` and `data-rooms/` for organizations).
     - C.O.R.E. lifecycle (`COREspark` → `COREpulse` → `COREpump` → `COREpurify`, Macro-Gates 1–4, `DEC-06`).
     - Built-in **Continuous Learning & Harvest Loop** (`governance/harvest-protocol.md` at `EVOLVE` so orgs, MOVE Common, `davinci`, `galileo`, and all major players learn; clean seam for future Obsidian/Karpathy-memory adapters).
     - Zero legacy drift (`davinci_runtime.py`, `S1_GROUND_TRUTH`, `mission-control/state.md`, `G1–G5`, `ORBIS`, `00-governance/`, `outbox/`).
   - Update `workspaces/_template/` (`workspace.yaml` supporting `user | organization`, plus starter `AGENTS.md`, `manifest.yaml`, `continuity/current-state.yaml`) and `config/schema/workspace.schema.json` (allow optional `operations` and `data_rooms` roots for `organization` workspaces).
   - Create `scripts/provision_workspace.py` (`R0` CLI) to deterministically scaffold `user` or `organization` sibling workspaces (with `operations/` and `data-rooms/` for organizations) and run contract checks.
2. **P0 — Harden `scripts/verify_move_contracts.py` (`R0`):**
   - Extend `SECRET_PATTERNS` to catch hyphenated keys (`sk-[A-Za-z0-9\-_]{20,}`).
   - Glob `continuity/receipts/RECEIPT_*.md` instead of hardcoding `RECEIPT_M01-galileo-007.md`.
   - Enforce `DEC-06` (`builder_session_id != reviewer_session_id` on `CLOSED` blueprints/receipts unless `dec06_waiver` is explicitly set).
   - Enforce `capabilities/registry.yaml` ↔ `SKILL.md` parity (file exists, `name`/`capability_id`/`privacy_tier` match, `related_skills` resolve to active skills).
   - Scan `templates/g4b/` for banned v0.12 drift tokens (`davinci_runtime.py`, `S1_GROUND_TRUTH`, `mission-control/state.md`, `ORBIS / MOVE-Assets`).
3. **P1 — Skill & Handoff Cleanup (`009`, `LAW-06`, `related_skills`):**
   - Standardize Tier-2 naming to `tier-2-secrets` (matching `governance/data-classification.md`) across `core-conceive-spark`, `core-gate-router`, `core-organize-analyze`, `core-organize-blueprint`, `move-resource-query`, `scriba`, and `systems-analyst`.
   - Wire `core-organize-plan` (`COREpulse` Station 3) to invoke/reference `solution-architect` (matching `core-organize-analyze` → `systems-analyst`).
   - Add `core-render-{worktree,tdd,debug,verify}` to `core-render-guard` `related_skills`; fix `core-gate-router` (`scriba-audit` → `scriba`), `davinci` & `core-organize-*` (`move-skill-builder` → `import-skill` / `antigravity`), and `move-workflow-diagrams` (`excalidraw`/`architecture-diagram` removed or marked external).
   - Replace hardcoded model/provider prescriptions (`qwen3:4b`, `qwen3:8b`, `ChatGPT Plus`, `Flash`, `Antigravity Pro`) in `core-gate-router`, `core-conceive-spark`, `core-organize-blueprint`, and `core-render-guard` with harness-owned `R0–R4` tier descriptions per `009` & `P-02`, and align canon version references to `v1.1.3`.
4. **P1 — Adapter Seam Schema:**
   - Create `config/schema/projection-delta.schema.json` defining the generic projection-delta contract (`delta_id`, `source_repo`, `anchored_sha`, `projection_hash`, `privacy_tier`, `target_adapter`, `mode`, `idempotency_key`) for `scriba` and future Notion/Linear/Obsidian/Karpathy-memory adapters.

### OUT of Scope
- Installing `gh` CLI globally, creating a live GitHub `origin` remote, or renaming local `master` to `main`.
- Provisioning live `C:\src\organizations\opusmorph\` or `C:\src\users\mariangeles-bezich\` repos (separate mandates).
- Implementing live Notion, Linear, Obsidian, or Karpathy-memory adapters.

---

## 2. Exact File Touchlist

| Action | Target Path | Responsibility |
| :--- | :--- | :--- |
| `[DELETE]` | `C:\src\move\templates\g4b\g4b-move-2-0-davinci-refactor.md` | Remove stale v0.12 point-in-time draft from active templates. |
| `[EDIT]` | `C:\src\move\templates\g4b\g4b-base.md` | Rewrite to MOVE 2.0 hybrid org layout (`profile/`, `skills/`, `workbench/`, `operations/`, `data-rooms/`), C.O.R.E. Gates 1–4, `DEC-06`, and built-in Harvest / Continuous Learning loop. |
| `[EDIT]` | `C:\src\move\templates\g4b\g4b-digital-pod.md` | Align to `g4b-base.md` v2.0, `workbench/inbox/`, harness-agnostic execution, and player learning loop. |
| `[EDIT]` | `C:\src\move\templates\g4b\g4b-commercial-pod.md` | Align to `g4b-base.md` v2.0, `workbench/inbox/`, `operations/`, and player learning loop. |
| `[EDIT]` | `C:\src\move\templates\g4b\g4b-physical-pod.md` | Align to `g4b-base.md` v2.0, `data-rooms/`, `operations/`, and player learning loop. |
| `[EDIT]` | `C:\src\move\config\schema\workspace.schema.json` | Support optional `operations` and `data_rooms` roots for `organization` workspaces. |
| `[CREATE]` | `C:\src\move\config\schema\projection-delta.schema.json` | JSON Schema for `scriba` adapter-agnostic projection deltas. |
| `[CREATE]` | `C:\src\move\workspaces\_template\AGENTS.md` | Starter workspace contract template (`{{WORKSPACE_ID}}`, `{{PRIVACY_TIER}}`). |
| `[CREATE]` | `C:\src\move\workspaces\_template\manifest.yaml` | Starter manifest template (`workspace_type`, `mode`, `privacy_tier`). |
| `[CREATE]` | `C:\src\move\workspaces\_template\continuity\current-state.yaml` | Starter continuity tracker template (`phase: CONCEIVE`, `gate_status: PENDING`). |
| `[CREATE]` | `C:\src\move\scripts\provision_workspace.py` | Deterministic `R0` CLI (`--type user|organization --id <slug> --dest <path>`) stamping the hybrid layout + running schema/contract checks. |
| `[EDIT]` | `C:\src\move\scripts\verify_move_contracts.py` | Add hyphenated `sk-` regex, glob `RECEIPT_*.md`, `DEC-06` check, `registry.yaml` ↔ `SKILL.md` + `related_skills` parity check, and `templates/g4b/` v0.12 drift scan. |
| `[EDIT]` | `C:\src\move\capabilities\skills\core-conceive-spark\SKILL.md` | `tier-2-local-only` → `tier-2-secrets`; remove hardcoded model names (`009`). |
| `[EDIT]` | `C:\src\move\capabilities\skills\core-gate-router\SKILL.md` | `tier-2-local-only` → `tier-2-secrets`; `scriba-audit` → `scriba`; remove hardcoded model names (`009`). |
| `[EDIT]` | `C:\src\move\capabilities\skills\core-organize-analyze\SKILL.md` | `tier-2-local-only` → `tier-2-secrets`; clean `provenance.source_tool`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\core-organize-blueprint\SKILL.md` | `tier-2-local-only` → `tier-2-secrets`; align canon `v1.1.3`; remove hardcoded model/provider names (`009`); add `systems-analyst`, `solution-architect`, `product-manager` to `related_skills`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\core-organize-plan\SKILL.md` | Wire Station 3 to invoke/reference `solution-architect`; clean `provenance.source_tool`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\core-organize-structure\SKILL.md` | Clean `provenance.source_tool`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\core-organize-validate\SKILL.md` | Clean `provenance.source_tool`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\core-render-guard\SKILL.md` | Align canon `v1.1.3`; remove hardcoded model/provider names (`009`); add `core-render-{worktree,tdd,debug,verify}` to `related_skills`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\davinci\SKILL.md` | Replace dangling `move-skill-builder` in `related_skills` with `import-skill`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\move-workflow-diagrams\SKILL.md` | Remove dangling `excalidraw` / `architecture-diagram` from `related_skills`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\move-resource-query\SKILL.md` | `tier-2-local-only` → `tier-2-secrets`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\scriba\SKILL.md` | `tier-2-local-only` → `tier-2-secrets`; reference `config/schema/projection-delta.schema.json`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\systems-analyst\SKILL.md` | `tier-2-local-only` → `tier-2-secrets`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\session-closeout-sync\SKILL.md` | Align canon `v1.1.3` and wire `harvest-protocol.md` player/org learning step cleanly. |
| `[EDIT]` | `C:\src\move\docs\architecture\MOVE_2_0_SYSTEM_MANUAL.md` | Update §5 (`templates/g4b/` 4 aligned templates) and document `provision_workspace.py` + `projection-delta.schema.json` + learning loop. |

---

## 3. Data Contracts & Interfaces

1. **`provision_workspace.py` CLI Contract:**
   - `python scripts/provision_workspace.py --type <user|organization> --id <slug> --display-name "<Name>" --dest <path> [--dry-run]`
   - Creates `profile/{identity,memory}`, `skills/`, `workbench/{inbox,active,outputs}/`, `continuity/receipts/`, `AGENTS.md`, `manifest.yaml`, `workspace.yaml`, `continuity/current-state.yaml`, and (when `--type organization`) `operations/` and `data-rooms/`.
2. **`projection-delta.schema.json` Contract:**
   - JSON Schema (`draft-07` / `2020-12` compatible) requiring `delta_id`, `source_repo`, `anchored_sha`, `projection_hash`, `privacy_tier`, `target_adapter` (`notion | linear | obsidian | karpathy-memory | custom`), `mode`, and `idempotency_key`.
3. **`verify_move_contracts.py --strict` Extended Contract:**
   - Must validate `registry.yaml` ↔ `SKILL.md` parity, resolve every `related_skills` entry to an active skill in `registry.yaml`, enforce `DEC-06` (`builder_session_id != reviewer_session_id` on `CLOSED` items), catch hyphenated `sk-` keys, and reject banned v0.12 drift tokens in `templates/g4b/`.

---

## 4. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. **MOVE Common Contract Gate (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict
   ```
2. **`provision_workspace.py` Dry-Run / Temp Org Smoke Test (must exit `0` and clean up temp dir):**
   ```powershell
   python -c "import tempfile, subprocess, pathlib, shutil; d = pathlib.Path(tempfile.mkdtemp()) / 'test-org'; r = subprocess.run(['python', r'C:\src\move\scripts\provision_workspace.py', '--type', 'organization', '--id', 'test-org', '--display-name', 'Test Org', '--dest', str(d)], check=True); assert (d / 'operations').is_dir() and (d / 'data-rooms').is_dir() and (d / 'workspace.yaml').is_file(); shutil.rmtree(d.parent); print('PROVISION_ORG_OK')"
   ```
3. **JSON Schema Validity Check:**
   ```powershell
   python -c "import json, pathlib; [json.loads(pathlib.Path(p).read_text()) for p in [r'C:\src\move\config\schema\workspace.schema.json', r'C:\src\move\config\schema\projection-delta.schema.json']]; print('SCHEMAS_OK')"
   ```
4. **Zero Tier-2 Split / Zero Dangling Refs / Zero `009` Hardcoded Models Check:**
   ```powershell
   rg -n "tier-2-local-only|davinci_runtime\.py|S1_GROUND_TRUTH|scriba-audit|move-skill-builder" "C:\src\move\capabilities" "C:\src\move\templates"
   ```

---

## 5. `DEC-06` Builder vs. Fresh Reviewer Assignment

- **Phase-3 Builder (`COREpump`):** Fresh Antigravity Pro IDE session (`builder_session_id` recorded on execution). Executes the touchlist and runs all `R0` verification commands, pausing at Gate 3.
- **Phase-4 Fresh Reviewer (`COREpurify`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`). Independently verifies `templates/g4b/`, `provision_workspace.py`, `verify_move_contracts.py`, `projection-delta.schema.json`, and all updated `SKILL.md` files before Gate 4 closeout.
