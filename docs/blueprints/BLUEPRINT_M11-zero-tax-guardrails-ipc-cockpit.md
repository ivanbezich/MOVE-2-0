---
corestream_state:
  item_id: "M11-zero-tax-guardrails-ipc-cockpit"
  phase: "EVOLVE"
  subsystem: "COREpump"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "unassigned"
  artifact_pointer: "docs/blueprints/BLUEPRINT_M11-zero-tax-guardrails-ipc-cockpit.md"
  builder_session_id: "S-014 (82e0355..6365560)"
  reviewer_session_id: "2cf5e3f4-08af-44fb-b278-70e080deb818"
---

# Gate-2 Execution Blueprint — Zero-Tax `R0` Guardrails, Cross-Holon IPC & Cockpit Upgrades (`M11-zero-tax-guardrails-ipc-cockpit`)

- **Source:** Canonical Roadmap Milestone `M11` (`docs/ROADMAP.md`), `M10` Gate-4 Closure (`RECEIPT_M10-move-2-1-unification.md`), and Principal ruling in `S-014` to descope and archive `OI-participant-onboarding` and `OI-topic-handoff-pilot`.
- **Target Repo & Mode:** `C:\src\move` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency).
- **Privacy Tier & Plane:** `tier-0-public` | `engine` (`LAW-06` single-workspace isolation).
- **Harness-Agnostic Compute Plan (`009`-Compliant — Quota Conservation):**
  - Zero model/provider names hardcoded. Every slice below carries explicit `execution_hints` so **Slice `M11.0` runs on `light`** and **Slices `M11.1`–`M11.3` run on `standard`** across any `009`-compliant harness, reserving `deep` for `M11.4` (temp-holon smoke test + independent `DEC-06` verification).
- **Independent Verification (`DEC-06`):** Slice `M11.4` runs in a fresh reviewer context (`reviewer_session_id != builder_session_id`).

---

## 1. MVP Cutline

### In Scope (`M11`)
1. **Slice `M11.0` — M11 Kickoff, Active Sprint & Halted-Item Disposition (`fast-track` / `light`):**
   - Register `continuity/items/M11-zero-tax-guardrails-ipc-cockpit.yaml` and `continuity/sprints/SPRINT-M11-guardrails-cockpit.yaml`.
   - Apply Principal's approved **descope & archive** ruling to `continuity/items/OI-participant-onboarding.yaml` and `continuity/items/OI-topic-handoff-pilot.yaml` (superseded by MOVE 2.1 worktrees & Stage 3.5 Quarantine seals; clear `HALTED` / `needs_ivan` flags and update `continuity/current-state.yaml` `approved_decisions` + `open_items`).
   - Update `continuity/pickup.yaml` to retire the closed M10 Gate-2 authorization line and the two archived onboarding/pilot holds, and scope `pickup.yaml` to M11 execution.
2. **Slice `M11.1` — Zero-Tax `R0` Git Hooks, Verifier `--strict` Hardening & `security-audit` Layout (`governed` / `standard`):**
   - Create `scripts/install_git_hooks.py`: opt-in local `pre-commit` / `pre-push` hook installer with `--dry-run` and `--uninstall`, enforcing `<2s` secret hygiene, `LAW-05` `private-vault` push bans, `profile/` write approval guard, and `<150`-line entry `SKILL.md` budget on staged skills.
   - Create `scripts/test_git_hooks.py`: temp-repo unit tests for all 4 hook guards and `--uninstall`.
   - Harden `scripts/verify_move_contracts.py` so `--strict` is meaningful: promote entry `SKILL.md` `>150` lines, skill directory layout cleanliness, and strict schema/quarantine checks from advisory/skipped to hard failures under `--strict`.
   - Refactor `capabilities/skills/security-audit/` layout: move the 20+ flat companion `.md` guides and `report-schema.json` into `references/` (matching `SKILL.md`), and move `.cjs` scripts/tests plus subdirectories (`delegate/`, `deps/`, `diff-review/`, `examples/`, `unit-review/`) together into `scripts/` so internal relative `require("./...")` paths remain intact; verify any `report-schema.json` path reference and run `node --test`.
3. **Slice `M11.2` — Cross-Holon Versioning & IPC Schema (`governed` / `standard`):**
   - Extend `config/schema/workspace.schema.json` with optional backwards-compatible `engine_version` and `min_engine_version` semver fields.
   - Update `scripts/provision_workspace.py` to stamp `engine_version` from `manifest.yaml` and add `--check-compat` compatibility check.
   - Create `config/schema/upgrade-request.schema.json` for `subsystem-manager` → `davinci` escalations and upgrade requests.
   - Extend `scripts/verify_move_contracts.py` to validate `upgrade-request.schema.json` and `engine_version` compatibility when present in workspace manifests.
   - Create `scripts/test_cross_holon_ipc.py` covering `engine_version` stamping/compat and `upgrade-request.schema.json`.
4. **Slice `M11.3` — Visual Cockpit & 1-Command Launcher Polish (`governed` / `standard`):**
   - Create `scripts/start_visualizer.ps1`: 1-command Windows PowerShell launcher for FastAPI (`127.0.0.1:8765`) + Vite (`127.0.0.1:5173`) with port checks and `-NoBrowser` flag.
   - Update `apps/visualizer/backend/app/{models.py,main.py,services/draft_service.py}` to expose `GET /api/quarantine` reading `continuity/quarantine/*.json` + summary, and pass through `milestone_id`, `execution_mode`, and `execution_hints`.
   - Update `apps/visualizer/frontend/src/{types/visualizer.ts,api/client.ts,App.tsx,components/ScrumbanBoard.tsx,components/DraftReviewPanel.tsx}` to add a Milestone (`M10–M12`) progress header, `fast-track`/`governed` & `execution_hints.strength` badges, and a Quarantine `pending_audit` view in `DraftReviewPanel`.
   - Add/update pytest coverage in `apps/visualizer/backend/tests/` for `/api/quarantine` and milestone/badge fields.
5. **Slice `M11.4` — Temp-Holon Smoke-Test + Fresh `DEC-06` Review & Gate-4 Pack (`governed` / `deep`):**
   - Create `scripts/test_holon_lifecycle_smoke.py`: automated non-destructive temp-dir `Bootstrap -> Ongoing -> Upgrade` smoke test.
   - Update `capabilities/skills/system-evaluator/SKILL.md` to wire the temp-holon smoke test into Station C (keeping `<120` lines).
   - Run fresh-context `DEC-06` verification (`reviewer_session_id != builder_session_id`), recompile `continuity/views/`, and emit `continuity/receipts/RECEIPT_M11-zero-tax-guardrails-ipc-cockpit.md`.

### Out of Scope (Deferred to `M12` & Parked Tail)
- `M12` real holon dogfooding (`opusmorph`, `mariangeles-bezich`), `OI-move-infra-layer0`, `OI-devops-capability`, and `OI-pr-ai-bus`.
- Parked backlog tail (`OI-overnight-worker-protocol`, `OI-gdrive-concept-intake-audit`, `OI-workspace-legacy-audit`, `OI-legacy-porting`, `OI-seven-layer-ai-os-concern`).

---

## 2. Slice Execution Matrix (Multi-Model / Multi-Harness Ready)

| Slice | Depends On | `execution_mode` | `execution_hints` (`009`-Compliant) | Est. Effort |
| :--- | :--- | :---: | :--- | :---: |
| **`M11.0`** M11 Kickoff, Sprint & Halted-Item Archive | — | `fast-track` | `strength: light`, `locality: any_approved`, `scheduling: interactive`, `autonomy: gated_interactive` | `xs` |
| **`M11.1`** Zero-Tax `R0` Hooks, Verifier `--strict` & `security-audit` | `M11.0` | `governed` | `strength: standard`, `locality: any_approved`, `scheduling: interactive`, `autonomy: draft_patch` | `m` |
| **`M11.2`** Cross-Holon Versioning & IPC Schema | `M11.1` | `governed` | `strength: standard`, `locality: any_approved`, `scheduling: deferrable`, `autonomy: draft_patch` | `s` |
| **`M11.3`** Visual Cockpit & 1-Command Launcher Polish | `M11.0` | `governed` | `strength: standard`, `locality: any_approved`, `scheduling: deferrable`, `autonomy: draft_patch` | `m` |
| **`M11.4`** Temp-Holon Smoke-Test + Fresh `DEC-06` Review & Gate-4 Pack | `M11.2`, `M11.3` | `governed` | `strength: deep`, `locality: any_approved`, `scheduling: interactive`, `autonomy: report_only` | `s` |

*(Note: `M11.1` and `M11.2` both edit `scripts/verify_move_contracts.py`, so run `M11.1 -> M11.2` sequentially. `M11.3` touches disjoint `apps/visualizer/` and `scripts/start_visualizer.ps1` files and may run in parallel with `M11.1`/`M11.2`.)*

---

## 3. Exact File Touchlist

### Slice `M11.0`
- `[CREATE]` `continuity/items/M11-zero-tax-guardrails-ipc-cockpit.yaml` — Master work item tracking `M11` (`sprint_id: "SPRINT-M11-guardrails-cockpit"`, `blueprint_ref: "docs/blueprints/BLUEPRINT_M11-zero-tax-guardrails-ipc-cockpit.md"`).
- `[CREATE]` `continuity/sprints/SPRINT-M11-guardrails-cockpit.yaml` — Active sprint definition conforming to `config/schema/sprint.schema.json`.
- `[EDIT]` `continuity/items/OI-participant-onboarding.yaml` — Descope & archive (`lane: done` / archived disposition, clear `HALTED` and `needs_ivan: false`).
- `[EDIT]` `continuity/items/OI-topic-handoff-pilot.yaml` — Descope & archive (`lane: done` / archived disposition, clear `HALTED`).
- `[EDIT]` `continuity/current-state.yaml` — Record M11 Gate-2 + halted-item descope decision in `approved_decisions`; remove `OI-participant-onboarding` and `OI-topic-handoff-pilot` from `open_items` and `permitted_next` holds.
- `[EDIT]` `continuity/pickup.yaml` — Retire closed M10 Gate-2 authorization line and archived onboarding/pilot holds; scope `pickup.yaml` to M11 execution.

### Slice `M11.1`
- `[CREATE]` `scripts/install_git_hooks.py` — Opt-in local `pre-commit` / `pre-push` hook installer (`--dry-run`, `--uninstall`) enforcing `<2s` secret scan, `LAW-05` `private-vault` push ban, `profile/` approval guard, and `<150`-line entry `SKILL.md` budget.
- `[CREATE]` `scripts/test_git_hooks.py` — Temp-repo unit tests for all 4 hook guards and `--uninstall`.
- `[EDIT]` `scripts/verify_move_contracts.py` — Promote entry `SKILL.md` `>150` lines, skill directory layout cleanliness, and strict schema/quarantine checks to hard failures when `--strict` is passed.
- `[MOVE/EDIT]` `capabilities/skills/security-audit/` — Move companion `.md` guides + `report-schema.json` into `references/` and move `.cjs` scripts/tests + subdirs (`delegate/`, `deps/`, `diff-review/`, `examples/`, `unit-review/`) together into `scripts/` so relative `require("./...")` paths remain intact; update any `report-schema.json` reference and verify `node --test`.

### Slice `M11.2`
- `[EDIT]` `config/schema/workspace.schema.json` — Add optional backwards-compatible `engine_version` and `min_engine_version` semver fields.
- `[EDIT]` `scripts/provision_workspace.py` — Stamp `engine_version` from `manifest.yaml` and add `--check-compat`.
- `[CREATE]` `config/schema/upgrade-request.schema.json` — JSON Schema for `subsystem-manager` → `davinci` escalations and upgrade requests.
- `[EDIT]` `scripts/verify_move_contracts.py` — Validate `upgrade-request.schema.json` and `engine_version` compatibility when present in workspace manifests.
- `[CREATE]` `scripts/test_cross_holon_ipc.py` — Unit tests for `engine_version` stamping/compat and `upgrade-request.schema.json`.

### Slice `M11.3`
- `[CREATE]` `scripts/start_visualizer.ps1` — 1-command Windows PowerShell launcher for FastAPI (`127.0.0.1:8765`) + Vite (`127.0.0.1:5173`) with port checks and `-NoBrowser` flag.
- `[EDIT]` `apps/visualizer/backend/app/models.py` — Add Quarantine summary/seal response models and `milestone_id` / `execution_mode` / `execution_hints` pass-through fields.
- `[EDIT]` `apps/visualizer/backend/app/services/draft_service.py` — Read `continuity/quarantine/*.json` and compute summary for `GET /api/quarantine`.
- `[EDIT]` `apps/visualizer/backend/app/main.py` — Expose `GET /api/quarantine`.
- `[EDIT]` `apps/visualizer/frontend/src/types/visualizer.ts` — Add Quarantine types and `milestone_id` / `execution_mode` / `execution_hints` fields.
- `[EDIT]` `apps/visualizer/frontend/src/api/client.ts` — Add `getQuarantine()` API client method.
- `[EDIT]` `apps/visualizer/frontend/src/App.tsx` — Render Milestone (`M10–M12`) progress header.
- `[EDIT]` `apps/visualizer/frontend/src/components/ScrumbanBoard.tsx` — Render `fast-track`/`governed` and `execution_hints.strength` badges.
- `[EDIT]` `apps/visualizer/frontend/src/components/DraftReviewPanel.tsx` — Add Quarantine `pending_audit` view.
- `[EDIT/CREATE]` `apps/visualizer/backend/tests/` — Add pytest coverage for `/api/quarantine` and milestone/badge fields.

### Slice `M11.4`
- `[CREATE]` `scripts/test_holon_lifecycle_smoke.py` — Automated non-destructive temp-dir `Bootstrap -> Ongoing -> Upgrade` smoke test.
- `[EDIT]` `capabilities/skills/system-evaluator/SKILL.md` — Wire temp-holon smoke test into Station C (`<120` lines).
- `[EDIT]` `continuity/views/mission-control-snapshot.json`, `continuity/views/board.md`, `continuity/views/roadmap.mmd` — Recompiled via `compile_mission_control.py --root .`.
- `[CREATE]` `continuity/receipts/RECEIPT_M11-zero-tax-guardrails-ipc-cockpit.md` — Consolidated Gate-4 review receipt stamped by fresh `DEC-06` reviewer session.

---

## 4. `R0` Verification Commands & Exit Criteria

Every builder slice and the final `M11.4` `DEC-06` reviewer must run and pass:

```powershell
# 1. Recompile derived views & verify snapshot determinism
py -3 -B scripts/compile_mission_control.py --root "C:\src\move"
py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --verify

# 2. Run all R0 unit tests (hooks, IPC, quarantine, ranker, smoke test)
py -3 -B -m unittest discover -s scripts -p "test_*.py"

# 3. Verify security-audit Node tests after layout refactor
node --test capabilities/skills/security-audit/scripts/*.test.cjs

# 4. Verify Visualizer backend & frontend build
py -3 -B -m pytest apps/visualizer/backend/tests
npm --prefix apps/visualizer/frontend run build

# 5. Run full MOVE contract, strict layout, schema & registry parity verification
py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict
```

---

## 5. Red Lines & Gate-2 Sign-Off

- **5 Red Lines:** Zero unapproved secrets/credentials, zero `LAW-05` `private-vault` remote pushes, zero silent `profile/` writes, zero cross-workspace/privacy boundary violations (`LAW-01`/`LAW-06`), and zero unapproved external spend or unattended code-edit daemons.
- **Gate-2 Status:** `GATE_2_APPROVED` — Principal approved `BLUEPRINT_M11` on `2026-12-22` (`S-014`); Slices `M11.0`–`M11.4` authorized within the 5 Red Lines.
