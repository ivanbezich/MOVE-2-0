# MOVE Onboarding Artifact Audit Report (Reference Baseline)

**Auditor:** Technical Analyst
**Scope:** Existing MOVE Onboarding Artifacts (Tier A/Tier B)
**Status:** Reference Baseline Only (Not Locked Decisions)

---

## 1. Already Built & Shipped Artifacts

The following components and artifacts have been verified as shipped or staged in the current baseline:

| Artifact | Description | Commit/Version | Location |
| :--- | :--- | :--- | :--- |
| `apps/sync-tower-mvp/backend/app/workspace_service.py` | Sync-Tower private descriptor discovery logic (`WorkspaceService._descriptor_roots()`). | `89ebb6f` | `apps/sync-tower-mvp/backend/app/` |
| `WORKFLOW_business_holon_onboarding.md` | Tier B Business Holon Onboarding Protocol (Staged Draft). | `89ebb6f` | `staging/active/` |
| `docs/operational/ollama-fallback.md` | Empirical notes on local Ollama RAM constraints and fallback models. | `49788c0` | `docs/operational/` |
| `CONCEPT_OI-project-and-business-onboarding.md` | Gate-1 Concept Brief defining the Two-Tier Architecture. | N/A | `staging/active/` |
| `BLUEPRINT_OI-project-and-business-onboarding-tier-a.md` | Gate-2 Execution Blueprint for Tier A (Onboarding Projects). | N/A | `docs/blueprints/` |

## 2. Core Architectural Ideas Tried in S-114

The following architectural concepts were developed and tested during the S-114 spike and subsequent drafting:

*   **Two-Tier Split:** Implementation of a lean **Tier A (Onboarding Projects)** for general workspaces, and a conditional **Tier B (Onboarding Businesses)** for revenue-seeking ventures.
*   **Fractal Dual-Deck:** Requirement that every business pillar maintains an Upper Deck (`Operations` SOP/outcome) and a Lower Deck (`Mission Control` supporting tool).
*   **Two-Loop Separation:** Defining two distinct operational cycles: **Loop 1 (`M1`)** (manual-first baseline/startup) and **Loop 2 (`M2`/`M3`)** (friction-driven `UPGRADE_REQUEST` cycles leading to automation).
*   **Pre-Revenue Cutline:** Explicit separation of **True Pre-Revenue Blockers** (legal, governance, safety) from **Pre-Revenue Temptations** (custom websites, paid PMS, premature software).
*   **7-Step Protocol:** A defined, multi-stage process for Tier B onboarding, involving specialized council reviews (`cap-parallel-teamwork`) and dual-gate synthesis.

## 3. Empirical Friction & Tooling Traps Discovered

The following operational and tooling limitations were identified during the empirical spike and are documented as guardrails:

*   **Windows Drive File Stream (`.gdoc` stubs):** Using `Get-Content` on `*.gdoc` throws `IOException: Incorrect function`. The required workaround is `gdrive readonly ls` + `gdocs readonly read <DOC_ID> --comments=false` to avoid 403 rate bursts.
*   **`gsheets mutate write` on Windows `.cmd` shim:** Bare `%`
