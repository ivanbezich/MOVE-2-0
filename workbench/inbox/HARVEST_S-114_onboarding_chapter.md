---
title: "Harvest Audit — S-114 Business Holon Onboarding Spike & Onboarding Chapter Intake"
privacy_tier: "tier-0-public"
origin_session: "S-114"
source_quarantine: "continuity/quarantine/S-114.json"
source_artifact: "workbench/active/WORKFLOW_business_holon_onboarding.md"
target_work_item: "continuity/items/OI-project-and-business-onboarding.yaml"
status: "staged_for_principal_review"
---

# Harvest Audit — S-114 (`tier-0-public`)

> **Trace Grounding Note:** Audited from `continuity/quarantine/S-114.json` (`workspace_id: move`, `stream: business-holon-onboarding-spike`, `execution_mode: exploratory`, `harvest_status: pending_audit`, `start_sha: 04584a5`, `end_sha: f79617a`, `touched_paths: [docs/blueprints/BLUEPRINT_OI-sync-tower-refactoring.md, scripts/mc_move.py]`, `candidate_paths: [workbench/active/WORKFLOW_business_holon_onboarding.md]`). `WORKFLOW_business_holon_onboarding.md` currently exists as an untracked `run-2-draft` candidate in `workbench/active/`; `S-114.json` remains `pending_audit` (unmodified) until Principal Gate review. All content below is strictly `tier-0-public` (zero private family names, private project names, emails, locations, or PII).

---

## 1. The 5 `cap-harvest` Questions

### Q1. Skill / Workflow — *Repeatable procedure worth capturing or tightening in `capabilities/skills/`?*
- **Finding:** `workbench/active/WORKFLOW_business_holon_onboarding.md` captures a repeatable **7-Step Business Holon Onboarding Protocol**:
  1. Intake & `LAW-06` Sandbox Lock (`cap-davinci`, locking `<ArtifactDir>` before reading private sources from `tier-0-public`).
  2. `cap-galileo` Extraction (`return_report`) + local Ollama compression (`node="local"`) + separate PII-scrubbed public web research pass.
  3. Truth-Check & Pushback Gate (`cap-davinci`, auditing prior claims against ratified decisions, filled directories, verified specs, and today's calendar reality).
  4. Parallel Specialist Council (`cap-parallel-teamwork`: 3 disjoint read-only seats covering Product/Cutline, Org/SOPs/Seats, and Systems/FinOps/`subsystem-manager` handoff).
  5. Dual-Gate Synthesis (`AWAITING_GATE_1` Concept Brief + non-building `AWAITING_GATE_2` Execution Blueprint).
  6. Fresh Cross-Family `local_owned` Critic Audit (zero parent chat history, 9-point Blueprint QA checklist, explicit preservation of `PASS_WITH_CONDITIONS` / unresolved objections).
  7. Principal Sign-Off -> Provision (`M1` Shell via `provision_workspace.py`, private descriptor strictly in `<USER_WORKSPACE>/workbench/projects/`, `R0` checks, and MOVE Rule 1 workspace cutover).
- **Disposition:** Currently **Rule of Three Run #2 Draft** (`run-2-draft (from Run #1 SPIKE)`). Do **not** create a new standalone onboarding skill (zero skill tax); defer canonical promotion until Run #3 validates the card on another real onboarding, then update existing leads (`cap-subsystem-manager`, `cap-business-org-architect`, `cap-davinci`) update-first.

### Q2. Prompt / Pattern — *High-signal rubric or critique pattern?*
- **Finding:** Three reusable patterns proved high-leverage in the spike:
  - **Dual-Deck Fractal (`Operations` <-> `Mission Control`):** Every business pillar pairs an Upper Deck (`Operations`, `track: ops`, SOP/outcome) with a Lower Deck (`Mission Control`, `track: sprint`, supporting tool). Zero custom code is built before repeated real-world operational friction emits an `UPGRADE_REQUEST`.
  - **Two Decoupled Feedback Loops + Pre-Revenue Cutline:** Loop 1 (`M1` Startup/Prepare) ships only the isolated shell, governance charter, physical/compliance blockers, and a manual-first baseline (spreadsheet + calendar + messaging templates). Loop 2 (`M2` Stabilize -> `M3` Growth & Automation) activates only after 3–5 real customer cycles. True Pre-Revenue Blockers are strictly separated from Pre-Revenue Temptations (custom website, social funnels, full brand suite, paid PMS/automation before customer #1, custom software).
  - **Calendar-Reality Truth-Check + Fresh `local_owned` Critic:** Grounding prior draft claims against today's actual calendar/directory state before design, and isolating Gate-1/Gate-2 QA in a fresh local critic with zero parent-session bias.

### Q3. Template / Boilerplate — *Reusable spec, schema, or starter structure?*
- **Finding:** Step 7 defines the deterministic **`M1` Starter Shell** produced post-Gate-2:
  - `provision_workspace.py` with the private project descriptor placed strictly inside `<USER_WORKSPACE>/workbench/projects/` (never in `tier-0-public`).
  - `SUBSYSTEM_MANAGER.md`, `ROADMAP.md`, core SOPs/templates, `.env.example`, and initial `continuity/items/*.yaml`.
  - Mandatory `R0` verification sequence: `--check-compat`, `compile_mission_control.py`, and `verify_move_contracts.py --strict`.
- **Intake Created:** Staged `continuity/items/OI-project-and-business-onboarding.yaml` (`CONCEIVE`, `governed`, `domain_lead: cap-davinci`, `appetite: l`, `impact_scope: system_wide`) to structure the full **Onboarding Projects** chapter and **Onboarding Businesses** sub-chapter.

### Q4. Decision / Lesson — *Durable strategic choice or failure trap (`continuity/` or `profile/memory/`)?*
- **Finding (Empirical Tooling Guardrails & Architectural Traps):**
  - **Windows Drive File Stream `.gdoc` stubs:** `Get-Content` on `*.gdoc` throws `IOException: Incorrect function`. Use `gdrive readonly ls` + `gdocs readonly read <DOC_ID> --comments=false` (also avoids `drive.googleapis.com` 403 per-minute rate bursts).
  - **Local Ollama on 15.5 GB RAM (`node="local"`):** Use non-thinking `gemma4-compress:latest` for multi-doc compression (`qwen3:4b` with thinking exhausted `num_predict` inside `<think>`); use `qwen3:8b` for local Critic audits (`qwen3:14b` timed out on a single HTTP stream under 15.5 GB RAM) and call `ollama_unload` afterward.
  - **`gsheets mutate write` Windows `.cmd` shim:** Never pass bare `%` signs inside pipe-delimited cell strings (`cmd.exe` expands them).
  - **`gcalendar` CLI boundary:** Manages events on existing calendars only; creating a secondary shared calendar remains a 1-click manual user step.
  - **Operations Deck Platform Gaps:** Recurring time-based operational triggers (`/schedule` / cron) and automated external-event -> `workbench/inbox/` triage cards do not yet ship out-of-the-box.

### Q5. Identity / Context Delta — *Change in active priorities, public profile, or environment inventory?*
- **Finding:** Zero `profile/` or private identity delta in `tier-0-public`. At the MOVE Common engine level, onboarding scope expands cleanly into a two-layer documentation and execution chapter tracked by `OI-project-and-business-onboarding`: **Onboarding Projects** (general workspace isolation, private-descriptor Sync-Tower discovery, tooling guardrails) and **Onboarding Businesses** (Dual-Deck Fractal, 2-Loop Startup-vs-Operations, Pre-Revenue Cutline, `cap-subsystem-manager` handoff).

---

## 2. Friction Critique Loop

1. **Critique the Literal Premise:**
   - Treating `WORKFLOW_business_holon_onboarding.md` as ready for immediate promotion into `capabilities/` or `governance/` after a single SPIKE violates the **Rule of Three** (`run-2-draft` still requires Run #3 validation).
   - Equally, forcing every plain software/tooling project through a 3-seat business-org-architect council and Pre-Revenue Cutline creates unnecessary ceremony, whereas treating a real business like a pure code repository invites premature automation and software buildout.
   - Finally, `S-114.json` lists `WORKFLOW_business_holon_onboarding.md` in `candidate_paths` while `start_sha..end_sha` (`04584a5..f79617a`) covers unrelated commits; claiming a git-diff-verified promotion before the draft is committed or re-sealed would violate `cap-harvest` trace grounding.
2. **Split Root Cause:**
   - **Missing workflow:** MOVE lacked a canonical two-part chapter separating **Project Onboarding** (workspace shell + `LAW-06` sandbox + private-descriptor Sync-Tower discovery) from **Business Onboarding** (Dual-Deck Fractal + 2-Loop + Pre-Revenue Cutline + `cap-subsystem-manager`).
   - **Skipped existing input / runtime traps:** Windows `.gdoc` file-stream failures, `gsheets` `.cmd` `%` expansion, `qwen3:4b` thinking-token exhaustion, and `qwen3:14b` timeout behavior under 15.5 GB RAM were not documented in pre-flight tooling references.
   - **Stacked ritual fatigue risk:** Unifying projects and businesses without a tiered sub-chapter boundary would impose heavy venture-governance overhead on small technical workspaces.
   - **Flawed assumption corrected:** One-pass "automate everything before launch" fails operational reality; `M1` manual-first baseline + `M2`->`M3` friction-driven `UPGRADE_REQUEST`s keep the Lower Deck (`Mission Control`) lean.
3. **Minimal Proportional Fix:**
   - Intake one `governed` work item (`continuity/items/OI-project-and-business-onboarding.yaml`) framing the **Chapter (Onboarding Projects)** + **Sub-Chapter (Onboarding Businesses)**.
   - Keep `WORKFLOW_business_holon_onboarding.md` staged in `workbench/active/` at `run-2-draft` until Run #3 validates it.
   - Stage update-first promotion proposals in the table below for Principal Gate sign-off rather than creating new skills or editing `governance/` / `capabilities/` / `continuity/quarantine/` directly.
4. **Hidden Gaps Surfaced:**
   - **Sync-Tower Private-Descriptor Discovery:** The Project Onboarding chapter must specify how Sync-Tower discovers descriptors stored strictly in `<USER_WORKSPACE>/workbench/projects/` without leaking `tier-1-*` paths into `tier-0-public`.
   - **Operations Deck Recurring Triggers:** `cap-subsystem-manager` needs a canonical recurring-schedule / cron trigger mechanism (`/schedule`) for periodic operational reviews.
   - **External-Event -> `workbench/inbox/` Triage Cards:** Incoming calendar, sheet, email, or messaging events lack an out-of-the-box triage-card adapter into `workbench/inbox/`.
   - **Quarantine Commit Grounding:** Ensure `WORKFLOW_business_holon_onboarding.md` is tracked cleanly before any future `S-114.json` seal transition to `harvested`.

---

## 3. Proposal-Before-Edit (Future Promotions — Principal Approval Required)

*No files in `capabilities/`, `governance/`, `continuity/quarantine/`, or `profile/` were modified in this audit. Apply only after Run #3 validation and explicit Principal approval.*

| Target File (Proposed) | Classification | Rationale | Proposed Minimal Delta |
| :--- | :--- | :--- | :--- |
| `docs/operational/` (or `governance/` onboarding chapter under `OI-project-and-business-onboarding`) | `adopt_as_authoritative` (new or extended doc via `OI-project-and-business-onboarding`) | Formalize **Chapter: Onboarding Projects** (7-step base, `LAW-06` sandbox, `<USER_WORKSPACE>/workbench/projects/` Sync-Tower discovery, `R0` checks) + **Sub-Chapter: Onboarding Businesses** (Dual-Deck Fractal, 2-Loop, Pre-Revenue Cutline). | Promote validated Run #3 protocol; exclude private names/PII; cross-link `docs/operational/ollama-fallback.md` and `cap-subsystem-manager`. |
| `capabilities/skills/subsystem-manager/SKILL.md` | `adopt_as_authoritative` (update-first) | Anchor `M1` -> `M2` -> `M3` Dual-Deck handoff (`Operations` `track: ops` -> `UPGRADE_REQUEST` -> `Mission Control` `track: sprint`) and document Operations Deck recurring-trigger / inbox-intake gaps. | Add concise Dual-Deck handoff & Pre-Revenue Cutline reference pointer (`M1` manual-first baseline before `M2`/`M3`). |
| `capabilities/skills/business-org-architect/SKILL.md` | `adopt_as_authoritative` (update-first) | Seat B of the Parallel Specialist Council surfaced reusable venture seat-binding & absent-approver hold rules. | Add brief `M1` abstract-seat vs. binding & absent-approver hold checklist bullet (update-first, zero new skill). |
| `docs/operational/ollama-fallback.md` | `adopt_as_authoritative` (update-first) | Empirical 15.5 GB local RAM limits observed during Run #1 `SPIKE` (`gemma4-compress:latest` vs. `qwen3:4b` `<think>` exhaustion; `qwen3:8b` vs. `qwen3:14b` timeout + `ollama_unload`). | Document 15.5 GB local RAM profile selection note & post-critic `ollama_unload` hygiene. |
| `continuity/quarantine/S-114.json` | `adopt_as_authoritative` (seal closeout) | Transition `harvest_status` once Principal approves `OI-project-and-business-onboarding` intake and candidate trace is finalized. | Set `harvest_status: "harvested"`, `harvested_at`, and `harvest_receipt_ref` pointing to this audit / approved receipt. |
