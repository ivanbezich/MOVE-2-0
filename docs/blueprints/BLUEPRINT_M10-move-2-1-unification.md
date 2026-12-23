---
corestream_state:
  item_id: "M10-move-2-1-unification"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "unassigned"
  artifact_pointer: "docs/blueprints/BLUEPRINT_M10-move-2-1-unification.md"
  builder_session_id: "S-011 (14b527d..78bbbb0)"
  reviewer_session_id: "ce11cd17-dfc3-4653-a4ea-74aaa275b3d4"
---

# Gate-2 Execution Blueprint — MOVE 2.1 Unification, Fast-Track Mode, Stage 3.5 Quarantine Seal & Skill Consolidation (`M10-move-2-1-unification`)

- **Source:** Principal-approved MOVE 2.1 Architecture Evaluation, `GALILEO-AUDIT-20261222-ROADMAP-OS` findings, and Stage 3.5 Session-Control Quarantine proposal (`docs/ROADMAP.md`).
- **Target Repo & Mode:** `C:\src\move` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency).
- **Privacy Tier & Plane:** `tier-0-public` | `engine` (`LAW-06` single-workspace isolation).
- **Harness-Agnostic Compute Plan (`009`-Compliant — Quota Conservation):**
  - Zero model/provider names hardcoded. Every slice below carries explicit `execution_hints` so **Slices `M10.0`–`M10.3` can be executed by `light` / `standard` models across any harness** (Antigravity lighter tiers, Hermes, Codex, or local/tunneled Ollama), reserving `deep` for the independent `M10.4` `DEC-06` review and saving `frontier` hours strictly for `LAW-04` 2-strike escalations.
- **Independent Verification (`DEC-06`):** Slice `M10.4` runs in a fresh reviewer context (`reviewer_session_id != builder_session_id`).

---

## 1. MVP Cutline

### In Scope (`M10`)
1. **Slice `M10.0` — Pickup Unlock, Active Sprint & Backlog Hygiene (`light`):**
   - Replace the stale `S-007` general engineering freeze in `continuity/pickup.yaml` with scoped `M10` authorization (retaining holds on unapproved spend, unattended code-edit daemons, and `OI-participant-onboarding`).
   - Register `continuity/items/M10-move-2-1-unification.yaml` and the first active sprint `continuity/sprints/SPRINT-M10-unification.yaml`.
   - Close already-shipped `OI-skill-candidates-catalog.yaml`, sync `docs/reference/SKILL_CANDIDATES_CATALOG.md`, and clean stale closed/missing `open_items` entries in `continuity/current-state.yaml` (pointing open-item tracking to `continuity/items/*.yaml` + `compile_mission_control.py` so dual-write drift stops).
2. **Slice `M10.1` — Fast-Track Patch Lane & `2.0 -> 2.1` Canon Unification (`standard`):**
   - Bump `manifest.yaml`, `capabilities/registry.yaml`, `AGENTS.md`, and `README.md` from `2.0.0-alpha.1` to `2.1.0` (linking `docs/ROADMAP.md` and `docs/architecture/MOVE_2_1_HOLONIC_ARCHITECTURE.md`).
   - Add optional backwards-compatible `milestone_id` and `execution_mode` (`"fast-track" | "governed"`) to `config/schema/work-item.schema.json` and optional `milestone_id` to `config/schema/sprint.schema.json`.
   - Align `governance/core-lifecycle.md`, `core-gate-router/SKILL.md`, `core-organize-blueprint/SKILL.md`, and `core-render-guard/SKILL.md` to MOVE 2.1 (**5 Red Lines** for `governed` work + **Fast-Track Exemption** for localized `<= 5`-file, reversible, zero-Red-Line patches).
   - Fix `scripts/verify_move_contracts.py` so `dec06_waiver` is honored consistently on `continuity/items/*.yaml` as well as `RECEIPT_*.md`.
3. **Slice `M10.2` — Stage 3.5 Immutable Session Exit-Seal & Async Quarantine Harvest (`standard`):**
   - Add `config/schema/quarantine-seal.schema.json`.
   - Extend `scripts/mc_handoff.py` with `init` (captures `start_sha` in `continuity/.mc-local/session-start.json`) and `--start-sha` / `seal` support (writes `continuity/quarantine/<session-id>.json` with `start_sha`, `end_sha`, `touched_paths` via `git diff --name-only <start_sha>..<end_sha>`, `execution_mode`, and `harvest_status: "pending_audit" | "harvested" | "none"` alongside `HANDOFF_S-XXX_*.md`), remaining 100% backwards-compatible with existing `mc_handoff.py` CLI flags.
   - Update `scripts/compile_mission_control.py` (`--dashboard` and `--pickup`) to count `pending_audit` quarantine seals in `R0` and display a passive health advisory when `pending_audit >= 3`.
   - Slim `capabilities/skills/session-closeout-sync/SKILL.md` (`<130 lines`) so session close runs the `<2s` `R0` Exit-Seal and stages raw candidates in `workbench/inbox/` (`status: unconfirmed`), decoupling Harvest into on-demand/cooldown batch runs in `capabilities/skills/harvest/SKILL.md` + `governance/harvest-protocol.md` grounded in `git diff <start_sha>..<end_sha>`.
   - Add unit tests in `scripts/test_mc_quarantine.py`.
4. **Slice `M10.3` — Skill Consolidation (`41 -> 37`) & AI-OS Systems Engineer Alignment (`standard`):**
   - Retire the 4 redundant station wrappers (`core-organize-analyze`, `core-organize-structure`, `core-organize-plan`, `core-organize-validate`) from `capabilities/skills/` and `capabilities/registry.yaml` (and `.hermes/skills/` if mirrored), consolidating clean delegation inside `core-organize-blueprint/SKILL.md` with zero hardcoded model/vendor names (`009`).
   - Upgrade `capabilities/skills/solution-architect/SKILL.md` (`maturity: seed` → `active`, `<120 lines`) and add `references/ai-os-systems-engineering.md` (runtime vs. policy enforcement, state/IPC contracts, `execution_hints` workload sizing, governance-tax pruning) + `references/roadmap-architecture.md` (`M*` milestone & `SPRINT-*` sequencing).
   - Realign `systems-analyst/SKILL.md` (`engine | personal | organization` planes + `execution_hints`), `system-evaluator/SKILL.md` (MOVE 2.1 3 Core Leads + Fast-Track proportionality + quarantine check), `davinci` (`SKILL.md` + `references/` MOVE 2.0 cleanup + Fast-Track/Roadmap routing), and `galileo/SKILL.md` (consuming `continuity/quarantine/*.json` diff ranges during batch Harvest verification).
5. **Slice `M10.4` — Independent `DEC-06` Verification & Recompile (`deep`):**
   - Fresh reviewer session executes full `R0` test/contract suite, verifies 37-skill registry parity, recompiles `continuity/views/`, and prepares Gate-4 closure package for Ivan.

### Out of Scope (Deferred to `M11` & `M12`)
- Local git `pre-commit`/`pre-push` hook installer, `engine_version` workspace schema check, `upgrade-request.schema.json`, `security-audit` folder refactor, and React UI changes in `apps/visualizer/` (all scheduled in `M11`).
- Provisioning `opusmorph` / `mariangeles-bezich` or Layer-0 cloud infra (scheduled in `M12`).

---

## 2. Slice Execution Matrix (Multi-Model / Multi-Harness Ready)

| Slice | Depends On | `execution_mode` | `execution_hints` (`009`-Compliant) | Est. Effort |
| :--- | :--- | :---: | :--- | :---: |
| **`M10.0`** Pickup, Sprint & Backlog Hygiene *(DONE in `S-010`)* | — | `fast-track` | `strength: light`, `locality: any_approved`, `scheduling: interactive`, `autonomy: gated_interactive` | `xs` |
| **`M10.1`** Fast-Track & `2.1` Canon Unification | `M10.0` | `governed` | `strength: standard`, `locality: any_approved`, `scheduling: interactive`, `autonomy: draft_patch` | `s` |
| **`M10.2`** Stage 3.5 Quarantine Exit-Seal | `M10.1` | `governed` | `strength: standard`, `locality: any_approved`, `scheduling: deferrable`, `autonomy: draft_patch` | `m` |
| **`M10.3`** Skill Prune (`41->37`) & AI-OS Lens | `M10.1` | `governed` | `strength: standard`, `locality: any_approved`, `scheduling: deferrable`, `autonomy: draft_patch` | `m` |
| **`M10.4`** Fresh `DEC-06` Review & Gate-4 Pack | `M10.2`, `M10.3` | `governed` | `strength: deep`, `locality: any_approved`, `scheduling: interactive`, `autonomy: report_only` | `xs` |

*(Note: `M10.2` and `M10.3` touch disjoint file sets and can run sequentially on a single `standard` worker or in parallel isolated git worktrees.)*

---

## 3. Exact File Touchlist

### Slice `M10.0`
- `[EDIT]` `continuity/pickup.yaml` — Update `holds`, `scope`, and `decisions_due` for `M10` execution while preserving spend, unattended-daemon, and `OI-participant-onboarding` holds.
- `[CREATE]` `continuity/items/M10-move-2-1-unification.yaml` — Master work item tracking `M10` (`sprint_id: "SPRINT-M10-unification"`, `blueprint_ref: "docs/blueprints/BLUEPRINT_M10-move-2-1-unification.md"`).
- `[CREATE]` `continuity/sprints/SPRINT-M10-unification.yaml` — Active sprint definition conforming to `config/schema/sprint.schema.json`.
- `[EDIT]` `continuity/items/OI-skill-candidates-catalog.yaml` — Transition/close with reference to `docs/reference/SKILL_CANDIDATES_CATALOG.md` (`dec06_waiver` or verified reviewer).
- `[EDIT]` `continuity/current-state.yaml` — Remove closed items from `open_items`, reference `continuity/views/mission-control-snapshot.json` as canonical live queue, and update technical baseline summary to `MOVE 2.1 (M10 active)`.

### Slice `M10.1`
- `[EDIT]` `manifest.yaml` — Bump `version: "2.1.0"`.
- `[EDIT]` `AGENTS.md` — Update header `Version: 2.1.0`, add concise **Fast-Track vs. Governed** rule, and update Closeout rule #10 to use the fast `R0` Exit-Seal (`mc_handoff.py`).
- `[EDIT]` `README.md` — Update version to `2.1.0` and add `docs/ROADMAP.md` + `docs/architecture/MOVE_2_1_HOLONIC_ARCHITECTURE.md` to Repository Map.
- `[EDIT]` `docs/architecture/MOVE_2_1_HOLONIC_ARCHITECTURE.md` — Add §6.1 **Fast-Track Patch Exemption** and §6.2 **Stage 3.5 Session Exit-Seal & Quarantine**.
- `[EDIT]` `config/schema/work-item.schema.json` — Add optional `milestone_id` (`string | null`) and `execution_mode` (`"fast-track" | "governed" | null`).
- `[EDIT]` `config/schema/sprint.schema.json` — Add optional `milestone_id` (`string | null`).
- `[EDIT]` `governance/core-lifecycle.md` — Align macro-gate rules with MOVE 2.1 **5 Red Lines** (`governed`) and **Fast-Track** (`fast-track`).
- `[EDIT]` `capabilities/skills/core-gate-router/SKILL.md` — Route eligible `<= 5`-file zero-Red-Line edits to `fast-track` and `governed` tasks through the 5-Red-Lines autonomous loop (`<140 lines`).
- `[EDIT]` `capabilities/skills/core-render-guard/SKILL.md` — Allow `fast-track` patches without a Gate-2 Blueprint while keeping strict Gate-2 adherence for `governed` items (`<130 lines`).
- `[EDIT]` `scripts/verify_move_contracts.py` — Honor `dec06_waiver` on `continuity/items/*.yaml` when closing Fast-Track or Commander-waived items.

### Slice `M10.2`
- `[CREATE]` `config/schema/quarantine-seal.schema.json` — JSON Schema for `continuity/quarantine/<session-id>.json`.
- `[EDIT]` `scripts/mc_handoff.py` — Add `--init` (writes `continuity/.mc-local/session-start.json` with `start_sha`, `started_at`, `harness`) and extend handoff/seal emission with `--start-sha`, `--execution-mode`, and `--harvest-status`, automatically computing `touched_paths` (`git diff --name-only <start_sha>..<end_sha>`) and writing `continuity/quarantine/<session_id>.json`.
- `[EDIT]` `scripts/compile_mission_control.py` — Add `quarantine_summary` (`pending_audit_count`, `pending_sessions[]`, advisory alert when `>= 3`) to snapshot and `--dashboard` output.
- `[EDIT]` `capabilities/skills/session-closeout-sync/SKILL.md` — Slim to `<130 lines`; replace mandatory synchronous 5-question Harvest blockade with fast `R0` Exit-Seal (`mc_handoff.py`) + autonomous candidate staging in `workbench/inbox/`.
- `[EDIT]` `capabilities/skills/harvest/SKILL.md` & `governance/harvest-protocol.md` — Consume `continuity/quarantine/*.json` (`pending_audit`) sequentially against `git diff <start_sha>..<end_sha>`, auto-allowing only `galileo-index.json` `return_report` updates and batching `capabilities/` / `profile/` / `governance/` diffs for Principal approval.
- `[CREATE]` `scripts/test_mc_quarantine.py` — Unit tests covering `mc_handoff.py --init`, seal generation, `start_sha..end_sha` `touched_paths`, `start_sha == end_sha` (`harvest_status: "none"`), and `--dashboard` quarantine alert threshold.

### Slice `M10.3`
- `[DELETE]` `capabilities/skills/core-organize-analyze/SKILL.md` (and `.hermes/skills/core-organize-analyze/` if present)
- `[DELETE]` `capabilities/skills/core-organize-structure/SKILL.md` (and `.hermes/skills/core-organize-structure/` if present)
- `[DELETE]` `capabilities/skills/core-organize-plan/SKILL.md` (and `.hermes/skills/core-organize-plan/` if present)
- `[DELETE]` `capabilities/skills/core-organize-validate/SKILL.md` (and `.hermes/skills/core-organize-validate/` if present)
- `[EDIT]` `capabilities/skills/core-organize-blueprint/SKILL.md` — Remove references to the 4 retired sub-wrappers; delegate analysis to `systems-analyst` and design to `solution-architect`; ensure `0` hardcoded vendor/model names (`<130 lines`).
- `[EDIT]` `capabilities/skills/solution-architect/SKILL.md` — Promote `maturity: active`, `version: "0.2.0"`, `<120 lines`, linking two new progressive-disclosure reference packs:
  - `[CREATE]` `capabilities/skills/solution-architect/references/ai-os-systems-engineering.md`
  - `[CREATE]` `capabilities/skills/solution-architect/references/roadmap-architecture.md`
- `[EDIT]` `capabilities/skills/systems-analyst/SKILL.md` — Align target planes (`engine | personal | organization`), `Fast-Track vs. Governed` sizing, and `execution_hints` tagging (`<100 lines`).
- `[EDIT]` `capabilities/skills/system-evaluator/SKILL.md` — Align Stations B & C to MOVE 2.1 (`MOVE_2_1_HOLONIC_ARCHITECTURE.md`, 3 Core Leads + `subsystem-manager`, Governance-Tax & Quarantine check, `<110 lines`).
- `[EDIT]` `capabilities/skills/davinci/SKILL.md` & `capabilities/skills/davinci/references/{primary-council-roster,evaluation-and-dispatch}.md` — Add `docs/ROADMAP.md` + `Fast-Track` dispatch + `R0` Exit-Seal; clean legacy MOVE 2.0 `Gates 1–4` / `Venture VP/PM` drift.
- `[EDIT]` `capabilities/skills/galileo/SKILL.md` — Document consuming `continuity/quarantine/<session-id>.json` (`start_sha..end_sha`) during trace-grounded Harvest fact checks (`<95 lines`).
- `[EDIT]` `capabilities/registry.yaml` — Bump `registry_version: "2.1.0"`, remove the 4 retired `core-organize-*` entries (`41 -> 37` capabilities), and clean any `related_skills` pointers across remaining `SKILL.md` files so Check #12 in `verify_move_contracts.py` passes cleanly.
- `[EDIT]` `docs/reference/SKILL_CANDIDATES_CATALOG.md` — Sync active registry count to `37` capabilities.

### Slice `M10.4`
- `[EDIT]` `continuity/views/mission-control-snapshot.json`, `continuity/views/board.md`, `continuity/views/roadmap.mmd` — Recompiled via `compile_mission_control.py --root .`.
- `[CREATE]` `continuity/receipts/RECEIPT_M10-move-2-1-unification.md` — Consolidated Gate-4 review receipt stamped by fresh `DEC-06` reviewer session.

---

## 4. Data Contracts & Schemas

### 4.1 Work Item & Sprint Schema Additions (`work-item.schema.json`, `sprint.schema.json`)
All additions optional (`additionalProperties: true` preserved; zero breaking changes to existing 28 items):
```json
"milestone_id": {
  "type": ["string", "null"],
  "pattern": "^M[0-9]{2,3}(?:-[A-Za-z0-9._-]+)?$",
  "description": "Optional canonical roadmap milestone anchor (e.g. M10, M11, M12)."
},
"execution_mode": {
  "type": ["string", "null"],
  "enum": ["fast-track", "governed", null],
  "description": "Governance proportionality lane: fast-track (<=5 files, reversible, 0 Red Lines) or governed (5 Red Lines + DEC-06)."
}
```

### 4.2 Stage 3.5 Quarantine Session Seal (`config/schema/quarantine-seal.schema.json`)
Written deterministically to `continuity/quarantine/<session_id>.json` by `mc_handoff.py`:
```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://move.local/config/schema/quarantine-seal.schema.json",
  "title": "MOVE 2.1 Stage 3.5 Session Quarantine Seal",
  "type": "object",
  "required": [
    "session_id",
    "workspace_id",
    "harness",
    "start_sha",
    "end_sha",
    "touched_paths",
    "execution_mode",
    "harvest_status",
    "candidate_paths",
    "created_at"
  ],
  "additionalProperties": false,
  "properties": {
    "session_id": { "type": "string", "pattern": "^S-[0-9]{3,}$" },
    "workspace_id": { "type": "string", "minLength": 1 },
    "harness": { "type": "string", "minLength": 1 },
    "stream": { "type": "string", "default": "default" },
    "start_sha": { "type": "string", "minLength": 7 },
    "end_sha": { "type": "string", "minLength": 7 },
    "touched_paths": {
      "type": "array",
      "items": { "type": "string" }
    },
    "execution_mode": {
      "type": "string",
      "enum": ["fast-track", "governed", "exploratory"]
    },
    "harvest_status": {
      "type": "string",
      "enum": ["pending_audit", "harvested", "none"]
    },
    "candidate_paths": {
      "type": "array",
      "items": { "type": "string" },
      "description": "Unconfirmed candidate artifacts staged under workbench/inbox/ during this session."
    },
    "created_at": { "type": "string", "minLength": 1 },
    "harvested_at": { "type": ["string", "null"] },
    "harvest_receipt_ref": { "type": ["string", "null"] }
  }
}
```
- **Deterministic Rule:** If `start_sha == end_sha` and `candidate_paths` is empty, `mc_handoff.py` automatically sets `harvest_status: "none"` so pure Q&A sessions never clutter the Harvest queue.

---

## 5. Deterministic `R0` Verification Suite (Required Before `M10` Gate-4 Closure)

Every builder slice and the final `M10.4` `DEC-06` reviewer must run and pass:

```powershell
# 1. Recompile derived views & verify snapshot determinism
py -3 -B scripts/compile_mission_control.py --root "C:\src\move"
py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --verify

# 2. Run Quarantine, Ranker & Storage unit tests
py -3 -B -m unittest discover -s scripts -p "test_*.py"

# 3. Verify Visualizer backend compatibility with updated schemas/snapshot
py -3 -B -m pytest apps/visualizer/backend/tests

# 4. Run full MOVE contract, secret, schema & registry<->SKILL.md parity verification
py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict

# 5. Verify Dashboard & Quarantine summary render cleanly in read-only mode
py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --dashboard --top 5
```
