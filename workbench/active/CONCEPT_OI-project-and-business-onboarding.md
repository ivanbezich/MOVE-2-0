---
title: "Gate-1 Concept Brief — MOVE Chapter: Onboarding Projects & Sub-Chapter: Onboarding Businesses"
item_id: "OI-project-and-business-onboarding"
phase: "CONCEIVE"
gate_status: "AWAITING_GATE_1"
execution_mode: "governed"
domain_lead: "cap-davinci"
privacy_tier: "tier-0-public"
anchored_sha: "49788c0"
source_artifacts:
  - "workbench/active/WORKFLOW_business_holon_onboarding.md"
  - "workbench/inbox/HARVEST_S-114_onboarding_chapter.md"
  - "apps/sync-tower-mvp/backend/app/workspace_service.py"
---

# Gate-1 Concept Brief — `OI-project-and-business-onboarding` (`AWAITING_GATE_1`)

> **Summary:** Standardizes onboarding into MOVE Common as **one lean base chapter (Tier A: Onboarding Projects)** plus **one conditional sub-chapter (Tier B: Onboarding Businesses)** so simple software/tooling projects stay lightweight while real ventures inherit Dual-Deck Fractal, 2-Loop, and Pre-Revenue Cutline guardrails.

---

## 1. Problem & Pushback Against One-Size-Fits-All

- **Single-pass onboarding fails at both ends:**
  - Plain software/tooling projects do not need a 3-seat business-org council or Pre-Revenue Cutline ceremony.
  - Real businesses/ventures fail if treated like pure code repos (premature websites, paid SaaS, and custom software built before customer #1).
- **Rule of Three discipline:** `WORKFLOW_business_holon_onboarding.md` (committed at `89ebb6f`) is currently **`run-2-draft`** (validated on 1 real physical+digital hybrid venture `SPIKE`). Tier B **must not** be promoted to `governance/` or canonical templates until **Run #3** validates it on a second distinct onboarding.

---

## 2. Proposed Two-Tier Architecture

### Tier A — Chapter: Onboarding Projects *(Lean Base — Ready to Promote Post-Gate-1/2)*
Applies to **every** new MOVE workspace/project (`user`, `project`, or `organization`).

1. **Plane & `LAW-06` Sandbox Lock:** Classify plane and privacy tier (`tier-0-public` / `tier-1-org-private` / `tier-1-personal-private`). Lock an isolated `<ArtifactDir>` sandbox **before** reading any private source docs when starting from `tier-0-public` MOVE Common.
2. **Provision Shell (`provision_workspace.py`):** Create the sibling repository and write its private descriptor strictly inside `<USER_WORKSPACE>/workbench/projects/` (never in `tier-0-public`).
3. **Sync-Tower Private-Descriptor Discovery *(already shipped at `89ebb6f`)*:**
   - `WorkspaceService._descriptor_roots()` in `apps/sync-tower-mvp/backend/app/workspace_service.py` scans:
     - `move_root/workspaces/descriptors` (and `engine_root/workspaces/descriptors` if distinct)
     - `<move_parent>/users/*/workbench/projects`
     - Optional `MOVE_EXTRA_DESCRIPTOR_DIRS` (`os.pathsep`-delimited)
   - Reads `root_path | local_path | external_repo_path` and `privacy_tier | isolation_tier` — zero `tier-1-*` paths committed to `tier-0-public`.
4. **`R0` Verification Baseline:** Run `--check-compat`, `compile_mission_control.py`, and `verify_move_contracts.py --strict`, then cut over subsequent sessions to the new workspace (MOVE Rule 1).
5. **Empirical Tooling Guardrails (Windows / Drive / Local Ollama):**
   - Cross-link `docs/operational/ollama-fallback.md` (updated at `49788c0` with 15.5 GB local RAM + Oracle cold-load CPU notes).
   - Document Windows `.gdoc` stub limitation (`gdrive readonly ls` + `gdocs readonly read`, never `Get-Content`), `gsheets mutate write` `.cmd` shim `%` escaping, and `gcalendar` existing-calendar constraint.

### Tier B — Sub-Chapter: Onboarding Businesses *(Conditional — Hold at `run-2-draft` Until Run #3)*
Applies **only** when onboarding a real revenue-seeking venture/business holon. Extends Tier A with:

1. **Two Decoupled Feedback Loops:**
   - **Loop 1 (`M1` Startup / Prepare):** Ships only isolated workspace shell, governance charter, physical/compliance blockers, and a **manual-first baseline** (spreadsheet + calendar + messaging templates).
   - **Loop 2 (`M2` Stabilize → `M3` Growth & Automation):** Operate 3–5 real customer cycles via `cap-subsystem-manager` (`Operations` Upper Deck, `track: ops`). Only repeated real-world friction emits `UPGRADE_REQUEST` tickets to `Mission Control` (`track: sprint`).
2. **Pre-Revenue Cutline:** Explicitly separates **True Pre-Revenue Blockers** (legal/tax/insurance, safety, minimum listing pack, manual ops/finance shell) from **Pre-Revenue Temptations** (custom website, social funnels, full brand suite, paid PMS/automation before customer #1, custom software).
3. **7-Step Protocol & Council (Update-First, Zero New Skill):** Reuse existing leads (`cap-davinci`, `cap-galileo`, `cap-parallel-teamwork`, `cap-product-manager`, `cap-business-org-architect`, `cap-systems-analyst`, `cap-solution-architect`, `cap-subsystem-manager`). Keep `WORKFLOW_business_holon_onboarding.md` staged until Run #3 passes.

---

## 3. Known Gaps & Non-Goals

- **Tracked Operations Deck Gaps (separate future `OI-*` candidates, not built inside this Gate 1):**
  1. Recurring time-based operational triggers (`/schedule` / cron) for periodic `cap-subsystem-manager` reviews.
  2. Automated external-event → `workbench/inbox/` triage cards (calendar, sheet, email, messaging).
- **Explicit Non-Goals:**
  - Zero new standalone onboarding skill (zero skill tax; update existing docs/leads only).
  - Zero changes to `profile/`, `private-vault` repos, or `tier-1-*` workspace contents.
  - Zero speculative re-implementation of Sync-Tower discovery (already landed & tested in `89ebb6f`).

---

## 4. Gate-1 Decision Requested from Principal

1. **Approve Two-Tier Split (Recommended):** Advance **Tier A (Onboarding Projects)** to a concise Gate-2 Blueprint targeting `docs/operational/onboarding-projects.md` (with update-first links from `docs/operational/ollama-fallback.md`), while keeping **Tier B (Onboarding Businesses)** staged as `run-2-draft` until Run #3 validates it on a second distinct onboarding.
2. **Approve Both Tiers Together (Waive Rule of Three):** Fold Tier B directly into the Gate-2 Blueprint without waiting for Run #3.
3. **Revise / Park:** Adjust scope, target path, or park `OI-project-and-business-onboarding` until Run #3 begins.
