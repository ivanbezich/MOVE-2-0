---
corestream_state:
  item_id: "OI-enforce-rule12-research-gate"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  builder_session_id: "35a52500-4cae-4390-9c83-b745141173e7"
  reviewer_session_id: "688151ce-fb10-4bc7-b33e-47d9fb1ae8b9"
  research_ref: "workbench/active/RESEARCH_OI-enforce-rule12-research-gate.md"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-enforce-rule12-research-gate.md"
---

# Gate-2 Execution Blueprint — Enforce Rule 12 Pre-Design Research Gate (`OI-enforce-rule12-research-gate`)

- **Source:** `continuity/items/OI-enforce-rule12-research-gate.yaml`, `workbench/active/RESEARCH_OI-enforce-rule12-research-gate.md`, and Gate-1 approval (2026-12-26).
- **Target Repo & Mode:** `C:\src\move` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency).
- **Privacy Tier & Plane:** `tier-0-public` | `engine`.
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + `DEC-06`) | `execution_hints` per slice below.
- **Fresh Phase-4 Reviewer (`DEC-06`):** Fresh context (`reviewer_session_id != builder_session_id`).

---

## 1. MVP Cutline

### In Scope
1. **Slice `R12.1` (`standard`, `draft_patch`) — `scripts/verify_move_contracts.py`:**
   - Add frozen `LEGACY_BLUEPRINTS_NO_RESEARCH_GATE` set containing the exact 35 pre-existing `BLUEPRINT_*.md` filenames (all 36 audited blueprints except `BLUEPRINT_OI-builder-devops-pod.md`).
   - Add `check_rule12_research_gate(root: Path, target: list[str]) -> None` wired into `main()` alongside `check_strict_skill_and_quarantine(root, errors if args.strict else warnings)` so `--strict` fails closed (exit `1`) and non-strict emits warnings.
   - For every `docs/blueprints/BLUEPRINT_*.md` not in `LEGACY_BLUEPRINTS_NO_RESEARCH_GATE`:
     - Parse frontmatter (`parse_frontmatter(bp_path)`) and inspect both top-level `fm` and `corestream_state`.
     - Pass if either:
       1. `research_ref` or `spike_ref` is a non-empty relative path string (not a placeholder such as `tbd`, `todo`, `n/a`, `none`, `null`; no `..` traversal; no absolute host paths like `C:\`, `C:/`, `/Users/`, `/home/`). If it starts with a tracked repo prefix (`docs/`, `continuity/`, `governance/`, `capabilities/`, `scripts/`, `config/`, `apps/`), verify `(root / ref).is_file()` exists. If it starts with `workbench/`, accept without requiring disk presence in CI.
       2. OR `research_status` / `research_waiver` contains `UNVERIFIED — EXTERNAL RESEARCH SKIPPED` (or ASCII `UNVERIFIED - EXTERNAL RESEARCH SKIPPED`) with a non-empty reason (either inline after the marker or in `research_waiver_reason` / `unverified_reason`).
     - Otherwise append `[Strict/Rule12] {bp_path}: ...` to `target`.
2. **Slice `R12.2` (`standard`, `draft_patch`) — `capabilities/skills/execution-blueprint-planner/SKILL.md`:**
   - Add `research_ref` (and optional `spike_ref` / `research_status` guidance) to the Station 3 YAML frontmatter template and align the Station 4 Rule 12 checkbox with the enforced contract. Keep file strictly `<150` lines (currently `122` lines).
3. **Slice `R12.3` (`standard`, `draft_patch`) — `scripts/test_rule12_research_gate.py`:**
   - Add stdlib `unittest` suite covering: pass with `workbench/` `research_ref`, pass with existing tracked `docs/` `spike_ref`, fail on missing tracked `docs/` file, fail on absolute path / `..` traversal, pass with `UNVERIFIED — EXTERNAL RESEARCH SKIPPED` + reason, fail on placeholder (`TBD`) or missing both, pass on grandfathered legacy blueprint, and live repo `--strict` pass.
4. **Slice `R12.4` (`deep`, `report_only`) — Fresh `DEC-06` Independent Implementation Review & Gate-4 Receipt:**
   - Fresh reviewer (`reviewer_session_id != builder_session_id`) verifies all `R0` commands and writes `continuity/receipts/RECEIPT_OI-enforce-rule12-research-gate.md`.

### Out of Scope
- Retrofitting the 35 grandfathered legacy blueprints.
- Enforcing Rule 12 on `fast-track` patches that do not create a `BLUEPRINT_*.md`.
- Remote `git push` (Red Line #4).

---

## 2. Exact File Touchlist

- `[EDIT]` `scripts/verify_move_contracts.py` — Add `LEGACY_BLUEPRINTS_NO_RESEARCH_GATE` + `check_rule12_research_gate(root, target)` wired into `main()`.
- `[EDIT]` `capabilities/skills/execution-blueprint-planner/SKILL.md` — Align Station 3 frontmatter template and Station 4 Rule 12 check (`<150` lines).
- `[CREATE]` `scripts/test_rule12_research_gate.py` — Unit tests for Rule 12 blueprint frontmatter enforcement.
- `[CREATE]` `continuity/receipts/RECEIPT_OI-enforce-rule12-research-gate.md` — Fresh `DEC-06` review receipt at Gate-4.

---

## 3. Data Contracts / Interfaces

- **Blueprint Frontmatter Keys (top-level or `corestream_state`):**
  - `research_ref` / `spike_ref`: non-empty relative path string (e.g. `workbench/active/RESEARCH_<ID>.md` or `docs/...`). Tracked repo prefixes (`docs/`, `continuity/`, `governance/`, `capabilities/`, `scripts/`, `config/`, `apps/`) must resolve to an existing file under `root`.
  - `research_status` / `research_waiver`: `UNVERIFIED — EXTERNAL RESEARCH SKIPPED` (or ASCII `-`) with non-empty reason (inline or via `research_waiver_reason` / `unverified_reason`).
- **Frozen Legacy Allowlist (`35` files):**
  - `BLUEPRINT_M02-agy-core-wiring.md`, `BLUEPRINT_M03-remaining-skills.md`, `BLUEPRINT_M04-consolidate-and-clean.md`, `BLUEPRINT_M05-capability-realignment-and-docs.md`, `BLUEPRINT_M06-move-tuneup-and-onboarding.md`, `BLUEPRINT_M07-system-evaluator-and-live-eval.md`, `BLUEPRINT_M08-mission-control-and-continuity.md`, `BLUEPRINT_M10-move-2-1-unification.md`, `BLUEPRINT_M11-zero-tax-guardrails-ipc-cockpit.md`, `BLUEPRINT_M12-real-holon-dogfooding-and-layer0.md`, `BLUEPRINT_M16-dual-deck-session-control.md`, `BLUEPRINT_OI-a2a-acp-inter-agent-protocol.md`, `BLUEPRINT_OI-ai-bus-lifecycle-dispose-reconcile.md`, `BLUEPRINT_OI-async-ai-bus.md`, `BLUEPRINT_OI-backlog-intake-and-triage.md`, `BLUEPRINT_OI-davinci-holon-and-soul.md`, `BLUEPRINT_OI-documentation-system.md`, `BLUEPRINT_OI-galileo-holon-gdrive-index.md`, `BLUEPRINT_OI-governance-plain-language-naming.md`, `BLUEPRINT_OI-internal-naming-phase-1.md`, `BLUEPRINT_OI-internal-naming-phase-2-2.md`, `BLUEPRINT_OI-internal-naming-phase-2-3.md`, `BLUEPRINT_OI-internal-naming-phase-2-4.md`, `BLUEPRINT_OI-internal-naming-phase-2-5.md`, `BLUEPRINT_OI-internal-naming-phase-2-6-remediation.md`, `BLUEPRINT_OI-internal-naming-phase-2-6.md`, `BLUEPRINT_OI-internal-naming-phase-2.md`, `BLUEPRINT_OI-mcp-router-model-rules-vetting.md`, `BLUEPRINT_OI-move-maintenance-visualizer.md`, `BLUEPRINT_OI-move-ui-module.md`, `BLUEPRINT_OI-participant-onboarding.md`, `BLUEPRINT_OI-routing-maintenance-and-resource-audit.md`, `BLUEPRINT_OI-seed-migration-seed-onboarding.md`, `BLUEPRINT_OI-sync-tower-dual-deck-alignment.md`, `BLUEPRINT_OI-topic-handoff-pilot.md`.

---

## 4. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. `py -3 -B -m unittest scripts/test_rule12_research_gate.py -v`
2. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`
3. `py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --verify`
