---
corestream_state:
  item_id: "OI-project-and-business-onboarding"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "AWAITING_GATE_2"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  research_status: "UNVERIFIED — EXTERNAL RESEARCH SKIPPED: internal verified Git SoT (89ebb6f, 49788c0) and S-114 empirical spike only"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-project-and-business-onboarding-tier-a.md"
  supersedes: "workbench/active/CONCEPT_OI-project-and-business-onboarding.md (Gate-1 approved two-tier split)"
---

# Gate-2 Execution Blueprint — `OI-project-and-business-onboarding` (Tier A: Onboarding Projects)

> **Scope:** Ship the canonical, lean **Tier A — Onboarding Projects** operational chapter (`docs/operational/onboarding-projects.md`) with update-first cross-links. **Tier B (Onboarding Businesses)** stays explicitly held at `run-2-draft` in `workbench/active/WORKFLOW_business_holon_onboarding.md` until **Run #3** validates it on a second distinct onboarding.
>
> **Target Repo & Mode:** `C:\src\move` (`tier-0-public`, `standard`).

---

## 1. Verified Baseline (`main @ 49788c0`)

| Component | State | Verified Source |
| :--- | :--- | :--- |
| Sync-Tower private descriptor discovery | **Shipped & tested** | `apps/sync-tower-mvp/backend/app/workspace_service.py` (`89ebb6f`) + `tests/test_server.py` |
| Empirical Ollama 15.5 GB RAM + Oracle notes | **Shipped** | `docs/operational/ollama-fallback.md` (`49788c0`) |
| Tier B workflow card (`run-2-draft`) | **Staged** | `workbench/active/WORKFLOW_business_holon_onboarding.md` (`89ebb6f`) |
| Canonical Project Onboarding doc | **Missing** | Target: `docs/operational/onboarding-projects.md` |

---

## 2. Exact File Plan (Phase 3 — `RENDER`)

| # | Target File | Action | Content Summary |
| :--- | :--- | :--- | :--- |
| 1 | `docs/operational/onboarding-projects.md` | **Create** | Lean operational guide covering: (1) Plane & `LAW-06` sandbox lock before reading `tier-1-*` sources, (2) `scripts/provision_workspace.py` shell & placing private descriptors strictly under `<USER_WORKSPACE>/workbench/projects/` (never in `tier-0-public`), (3) live Sync-Tower discovery contract (`WorkspaceService._descriptor_roots()`, `move_root/workspaces/descriptors`, `<move_parent>/users/*/workbench/projects`, `MOVE_EXTRA_DESCRIPTOR_DIRS`), (4) `R0` verification sequence (`--check-compat`, `compile_mission_control.py`, `verify_move_contracts.py --strict`) + Rule 1 cutover, (5) empirical Windows/Drive/CLI guardrails (`.gdoc` stubs → `gdrive`/`gdocs`, `gsheets` `.cmd` shim `%` escaping, `gcalendar` existing-calendar constraint, link to `ollama-fallback.md`), and (6) conditional pointer to Tier B `run-2-draft` (`WORKFLOW_business_holon_onboarding.md`) noting Operations Deck gaps (recurring triggers, external-event → `workbench/inbox/` triage cards). |
| 2 | `docs/operational/ollama-fallback.md` | **Edit (1 line)** | Add concise cross-link pointing readers to `docs/operational/onboarding-projects.md` for broader Windows/Drive/project-onboarding guardrails. |
| 3 | `docs/catalog.yaml` *(if present & tracks `docs/operational/`)* | **Check / Edit only if required** | Register `docs/operational/onboarding-projects.md` only if `docs_staleness.py` / `catalog.yaml` indexes `docs/operational/`. |

### Explicit Non-Goals
- Zero changes to `apps/sync-tower-mvp/` (already shipped in `89ebb6f`).
- Zero changes to `capabilities/skills/`, `governance/`, or `profile/`.
- Zero new standalone onboarding skill (zero skill tax).
- Zero promotion of Tier B (`WORKFLOW_business_holon_onboarding.md`) until Run #3 passes.

---

## 3. Execution Hints & Verification

- **Delegation Scope:** `drafting` (1 concise doc + 1 cross-link; `inline_allowed` / reversible `<= 2`-file prose edit, `cost_justification: bounded_2_file_doc_write`).
- **Builder vs. Reviewer (DEC-06):** Any Phase-3 doc build is verified deterministically with `scripts/verify_move_contracts.py --root . --strict` and `scripts/docs_staleness.py` (if applicable); independent fresh-context review before final closure of `OI-project-and-business-onboarding`.
- **Rollback:** `git revert <commit>` (pure doc addition + 1-line link; zero schema or runtime state mutations).

---

## 4. Gate-2 Exit Check

Ready for Principal **Gate-2 Sign-Off** to execute Phase 3 (`docs/operational/onboarding-projects.md` + cross-link + strict verification).
