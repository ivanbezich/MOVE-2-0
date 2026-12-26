---
corestream_state:
  item_id: "OI-builder-devops-pod"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  builder_session_id: "antigravity-fb527b51"
  reviewer_session_id: "5d0fa9ce-eefe-4498-9a63-d6dcb6af726c"
  research_ref: "workbench/active/RESEARCH_OI-builder-devops-pod_agentic-devops.md"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-builder-devops-pod.md"
---

# Gate-2 Execution Blueprint — Builder Software Delivery / DevOps Pod (`cap-devops-pod`)

- **Source:** `continuity/items/OI-builder-devops-pod.yaml`, `workbench/active/RESEARCH_OI-builder-devops-pod_agentic-devops.md`, `continuity/receipts/RECEIPT_OI-move-ui-module.md`, and Ivan Gate-1 naming sign-off (`devops-pod` / `cap-devops-pod`, 2026-12-26).
- **Target Repo & Mode:** `C:\src\move` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency).
- **Privacy Tier & Plane:** `tier-0-public` | `engine`.
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + `DEC-06`) | `execution_hints` per slice below.
- **Fresh Phase-4 Reviewer (`DEC-06`):** Fresh context (`reviewer_session_id != builder_session_id`).

---

## 1. MVP Cutline

### In Scope
1. **Slice `DP.1` — Core Skill & Stage Handoff Contracts (`standard`, `draft_patch`):**
   - Author `capabilities/skills/devops-pod/SKILL.md` (`<150` lines, `capability_id: cap-devops-pod`) defining MOVE's Builder-phase Software Delivery / DevOps team coordinator across 4 seats:
     - **UX/UI:** `cap-ux-ui-engineer`
     - **Application Build:** `cap-solution-architect`, `cap-implementation-guard`, `cap-test-driven-development`, `cap-systematic-debugging` (using `cap-git-worktree-isolation` for multi-file/risky builds)
     - **Post-Build Deployment Operations:** `cap-deployment-operations`
     - **Verification & Release:** `cap-completion-verifier`, `cap-security-audit`, `cap-scriba`, fresh `DEC-06`
   - Bake in the **4 research-backed Agentic DevOps guardrails** (`RESEARCH_OI-builder-devops-pod_agentic-devops.md`):
     1. **Policy-Before-Action:** Fail-closed `R0` stage gates; zero silent skipping.
     2. **Spec-Grounded CIV QA:** Verify against `BLUEPRINT_*.md` + `PRODUCT.md` + `DESIGN.md` (eliminating "Green-But-Broken"), never self-reviewing (`DEC-06`).
     3. **GitOps Safety Anchor & "Anatomy of a Good Pause":** No direct-to-prod mutations; every Red Line pause surfaces exact diff + deterministic pre-check output + explicit rollback plan.
     4. **Agent Intent Logs & Hard Circuit Breakers:** Record *why* key choices were made (`DESIGN.md` / `RECEIPT_*.md` / `continuity/events.jsonl`) and enforce `LAW-04` 2-strike retry cap + Skill-Mount-First (90%) vs. `cap-parallel-teamwork` (10%).
   - Author `capabilities/skills/devops-pod/references/stage-handoff-contracts.md` specifying deterministic `R0` stage-to-stage handoff gates, pause-packet template, and intent-log rules across UX/UI ↔ Build ↔ Post-Build `deployment-operations` ↔ Verification/Release.
2. **Slice `DP.2` — Operationalization Wiring & Unit Tests (`light`, `draft_patch`):**
   - Create `scripts/test_devops_pod.py` (stdlib `unittest`) verifying `<150`-line budget, frontmatter, references, and active registration of all coordinated seat capabilities in `capabilities/registry.yaml`.
   - Register `cap-devops-pod` in `capabilities/registry.yaml` and create `.agents/skills/devops-pod` directory/junction parity.
   - Add `cap-devops-pod` row to `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md` §4.
   - Bind `cap-devops-pod` in `capabilities/skills/davinci/references/primary-council-roster.md` and add `devops-pod` to `related_skills` in `ux-ui-engineer/SKILL.md` and `deployment-operations/SKILL.md`.
3. **Slice `DP.3` — Fresh `DEC-06` Independent Implementation Review & Gate-4 Receipt (`deep`, `report_only`):**
   - Fresh reviewer (`reviewer_session_id != builder_session_id`) verifies all `R0` checks and emits `continuity/receipts/RECEIPT_OI-builder-devops-pod.md`.

### Out of Scope
- Executing `OI-sync-tower-dual-deck-alignment` (runs immediately after `cap-devops-pod` Gate-4 QA as the full-team proving ground).
- Implementing `OI-enforce-rule12-research-gate` in `verify_move_contracts.py` (tracked separately in `continuity/items/OI-enforce-rule12-research-gate.yaml`).
- Remote `git push` (Red Line #4).

---

## 2. Exact File Touchlist

- `[CREATE]` `capabilities/skills/devops-pod/SKILL.md` — `<150`-line Builder DevOps pod coordinator (`cap-devops-pod`).
- `[CREATE]` `capabilities/skills/devops-pod/references/stage-handoff-contracts.md` — Deterministic `R0` stage gates, pause-packet template, and intent-log rules across UX/UI, Build, `deployment-operations`, and Verification/Release.
- `[CREATE]` `scripts/test_devops_pod.py` — Stdlib `unittest` suite for `cap-devops-pod` contracts and seat parity.
- `[EDIT]` `capabilities/registry.yaml` — Register `cap-devops-pod` (`status: active`, `privacy_tier: tier-0-public`).
- `[CREATE]` `.agents/skills/devops-pod` — Directory/junction pointing to `C:\src\move\capabilities\skills\devops-pod`.
- `[EDIT]` `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md` — Add `cap-devops-pod` row to §4.
- `[EDIT]` `capabilities/skills/davinci/references/primary-council-roster.md` — Bind `cap-devops-pod` as Builder Digital/Software pod coordinator.
- `[EDIT]` `capabilities/skills/ux-ui-engineer/SKILL.md` & `capabilities/skills/deployment-operations/SKILL.md` — Add `devops-pod` to `related_skills`.
- `[CREATE]` `continuity/receipts/RECEIPT_OI-builder-devops-pod.md` — Fresh `DEC-06` review receipt at Gate-4.

---

## 3. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. `py -3 -B -m unittest scripts/test_devops_pod.py scripts/test_ux_ui_engineer.py -v`
2. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`
