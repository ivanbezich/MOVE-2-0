---
corestream_state:
  item_id: "OI-move-ui-module"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  builder_session_id: "antigravity-fb527b51"
  reviewer_session_id: "2ad3bbfe-ce64-44aa-ba9e-fa12805e1b73"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-move-ui-module.md"
---

# Gate-2 Execution Blueprint — MOVE General-Purpose UX/UI Capability (`cap-ux-ui-engineer`)

- **Source:** `workbench/active/CONCEPT_OI-move-ui-module.md`, `workbench/active/SPIKE_OI-move-ui-module_impeccable-vs-ui-ux-pro-max.md`, and Ivan Gate-1 sign-off (`ux-ui-engineer` / `cap-ux-ui-engineer`, 2026-12-26).
- **Target Repo & Mode:** `C:\src\move` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency).
- **Privacy Tier & Plane:** `tier-0-public` | `engine`.
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + `DEC-06`) | `execution_hints` per slice below.
- **Fresh Phase-4 Reviewer (`DEC-06`):** Fresh context (`reviewer_session_id != builder_session_id`, zero prior builder edits on `OI-move-ui-module`).

---

## 1. MVP Cutline

### In Scope
1. **Slice `UI.1` — Core Skill & Adapted Playbooks (`standard`, `draft_patch`):**
   - Author `capabilities/skills/ux-ui-engineer/SKILL.md` (`<150` lines) defining the general-purpose UX/UI engineering role inside MOVE's Builder Software Delivery team, 4 surface modes (`Operate`, `Read`, `Persuade`, `Experience`), 5-stage workflow, 2-layer memory/learning loop, post-build handoff to `cap-deployment-operations`, and 5 Red Lines.
   - Author `references/craft-and-critique.md` (distilled Apache-2.0 craft floor, critique rubric, WCAG 2.2 baseline, Chrome DevTools MCP + `a11y-debugging` closed-loop QA; attributed to `pbakaus/impeccable` `db524262`).
   - Author `references/memory-and-handoff.md` (per-workspace `PRODUCT.md` + `DESIGN.md` + W3C DTCG `tokens.json` schema/template, `workbench/inbox/` → `harvest` learning loop, and deterministic `R0` post-build handoff contract to `cap-deployment-operations`).
2. **Slice `UI.2` — Vendored `R0` Pre-Code Lookup & W3C DTCG Generator (`standard`, `draft_patch`):**
   - Vendor Python 3 stdlib `search.py`, `core.py`, `design_system.py`, `reasoning_contract.py`, CSV datasets, and `LICENSE-MIT-ui-ux-pro-max.txt` from `nextlevelbuilder/ui-ux-pro-max-skill` (`05005b89`, MIT) into `capabilities/skills/ux-ui-engineer/{scripts,data}/`.
   - Create `scripts/test_ux_ui_engineer.py` (`unittest`) verifying stdlib-only execution, valid W3C DTCG JSON (`--tokens dtcg`), `<150`-line `SKILL.md` budget, and required frontmatter/sections.
3. **Slice `UI.3` — Operationalization & Roster Wiring (`light`, `draft_patch`):**
   - Register `cap-ux-ui-engineer` as `active` in `capabilities/registry.yaml`.
   - Create `.agents/skills/ux-ui-engineer` directory junction pointing to `C:\src\move\capabilities\skills\ux-ui-engineer`.
   - Bind `cap-ux-ui-engineer` into `capabilities/skills/davinci/references/primary-council-roster.md` (Digital/Software modality pod) and add `ux-ui-engineer` to `related_skills` in `capabilities/skills/deployment-operations/SKILL.md`.
4. **Slice `UI.4` — Independent `DEC-06` Review & Gate-4 Receipt (`deep`, `report_only`):**
   - Fresh-context `DEC-06` review (`reviewer_session_id != builder_session_id`) + `continuity/receipts/RECEIPT_OI-move-ui-module.md`.

### Out of Scope
- Executing `OI-sync-tower-dual-deck-alignment` itself (runs immediately after Gate-4 closure as Proving Ground #1).
- `OI-builder-devops-pod` (tracked separately in `continuity/items/OI-builder-devops-pod.yaml`).
- `impeccable` Rust binary/CLI shim and `api.impeccable.style` account/telemetry surface.
- Remote `git push` (Red Line #4).

---

## 2. Slice Execution Matrix (`009`-Compliant)

| Slice | Depends On | `execution_mode` | `execution_hints` | Est. Effort |
| :--- | :--- | :---: | :--- | :---: |
| **`UI.1`** Core Skill & Adapted Playbooks | — | `governed` | `strength: standard`, `locality: any_approved`, `scheduling: interactive`, `autonomy: draft_patch` | `m` |
| **`UI.2`** Vendored `R0` Lookup + DTCG + Tests | `UI.1` | `governed` | `strength: standard`, `locality: any_approved`, `scheduling: interactive`, `autonomy: draft_patch` | `m` |
| **`UI.3`** Registry, Junction & Roster Wiring | `UI.1`, `UI.2` | `governed` | `strength: light`, `locality: any_approved`, `scheduling: interactive`, `autonomy: draft_patch` | `xs` |
| **`UI.4`** Fresh `DEC-06` Review & Receipt | `UI.3` | `governed` | `strength: deep`, `locality: any_approved`, `scheduling: interactive`, `autonomy: report_only` | `s` |

---

## 3. Exact File Touchlist

- `[CREATE]` `capabilities/skills/ux-ui-engineer/SKILL.md` — `<150`-line entry contract (`capability_id: cap-ux-ui-engineer`, modes, workflow, 2-layer memory, `deployment-operations` handoff, 5 Red Lines).
- `[CREATE]` `capabilities/skills/ux-ui-engineer/references/craft-and-critique.md` — Distilled Apache-2.0 craft floor, critique rubric, WCAG 2.2 baseline, and Chrome DevTools MCP + `a11y-debugging` closed-loop QA.
- `[CREATE]` `capabilities/skills/ux-ui-engineer/references/memory-and-handoff.md` — Per-workspace `PRODUCT.md` + `DESIGN.md` + W3C DTCG `tokens.json` pattern, `workbench/inbox/` → `harvest` learning loop, and `R0` post-build handoff contract to `cap-deployment-operations`.
- `[CREATE]` `capabilities/skills/ux-ui-engineer/scripts/{search.py,core.py,design_system.py,reasoning_contract.py}` — Vendored MIT Python stdlib lookup & DTCG generator (`05005b89`).
- `[CREATE]` `capabilities/skills/ux-ui-engineer/data/*.csv` — Vendored MIT design-intelligence CSV datasets (`05005b89`).
- `[CREATE]` `capabilities/skills/ux-ui-engineer/LICENSE-MIT-ui-ux-pro-max.txt` — Upstream MIT license attribution.
- `[CREATE]` `scripts/test_ux_ui_engineer.py` — Stdlib `unittest` suite for `search.py`, DTCG export, and `SKILL.md` contract/line-budget checks.
- `[EDIT]` `capabilities/registry.yaml` — Register `cap-ux-ui-engineer` (`status: active`, `privacy_tier: tier-0-public`).
- `[CREATE]` `.agents/skills/ux-ui-engineer` — Windows directory junction to `C:\src\move\capabilities\skills\ux-ui-engineer`.
- `[EDIT]` `capabilities/skills/davinci/references/primary-council-roster.md` — Bind `cap-ux-ui-engineer` in Digital/Software pod.
- `[EDIT]` `capabilities/skills/deployment-operations/SKILL.md` — Add `ux-ui-engineer` to `metadata.hermes.related_skills`.
- `[CREATE]` `continuity/receipts/RECEIPT_OI-move-ui-module.md` — Fresh `DEC-06` review receipt at Gate-4.

---

## 4. Data Contracts, Naming & Interfaces

- **Naming (`internal-naming` 1.0.0):** Job & owner: general-purpose UX discovery, design-system memory, frontend build, and visual/a11y QA owned by `move-common` inside the Builder Software Delivery team · `none → ux-ui-engineer` (`cap-ux-ui-engineer`, kebab-case folder) · closest siblings: `cap-product-manager` (what/why PRDs), `cap-deployment-operations` (post-build packaging, launchers, tunnels, live reliability), `cap-ai-systems-engineer` (MOVE kernel) · decision evidence: Ivan Gate-1 pick (`ux-ui-engineer`) · no unresolved compatibility blockers.
- **Per-Workspace UI Memory:** `PRODUCT.md`, `DESIGN.md`, and optional `tokens.json` (W3C DTCG 2025.10 `$schema`, `$value`, `$type`), isolated per holon (`LAW-01` / `LAW-06`).
- **Post-Build Handoff Contract (`ux-ui-engineer` → `deployment-operations`):** Static build (`tsc` + `vite build`) pass, visual/a11y QA pass, `application-naming.yaml` parity, and explicit runtime contract (`port`, `health` endpoint, `${VAR_NAME}` env placeholders).

---

## 5. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. `py -3 -B -m unittest scripts/test_ux_ui_engineer.py -v`
2. `py -3 -B capabilities/skills/ux-ui-engineer/scripts/search.py "developer mission control dashboard dark" --design-system --tokens dtcg -p "SyncTower"`
3. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`

---

## 6. Station 4 (`VALIDATE`) 6-Point QA Checklist

- [x] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) at `docs/blueprints/BLUEPRINT_OI-move-ui-module.md`.
- [x] **Fresh-Context Isolation (`DEC-06`):** Separate fresh Phase-4 reviewer (`reviewer_session_id != builder_session_id`) assigned.
- [x] **Zero Scope Creep:** Touchlist maps strictly to MVP cutline; Sync-Tower execution and `OI-builder-devops-pod` excluded.
- [x] **Anti-Recursion & Depth-2 Cap:** Max depth 2; `<150`-line `SKILL.md` + modular `references/`.
- [x] **Privacy & Secret Safe:** `tier-0-public`, zero Tier-2 secrets, zero `personal-intelligence`, zero telemetry/cloud account surface.
- [x] **Blind-Execution Ready & Fallback Clear:** Exact touchlist and `R0` verification commands specified; fallback to `ANALYZE` on blocker.
