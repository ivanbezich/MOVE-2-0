---
title: "Draft Workflow Card — Business Holon Onboarding Protocol"
privacy_tier: "tier-0-public"
status: "draft"
rule_of_three_stage: "run-2-draft (from Run #1 SPIKE)"
origin_session: "S-114"
domain: "onboarding-and-choreography"
---

# Draft Workflow Card — Business Holon Onboarding Protocol (`tier-0-public`)

> **Rule of Three Status:** **Run #1 (`SPIKE`) complete** on a real physical+digital hybrid family venture (anonymized). This is the **Run #2 Draft Workflow Card** in `workbench/active/` — validate on one more real onboarding before promoting to a canonical MOVE template via `cap-harvest`.

---

## 1. Core Architectural Rules Discovered in Run #1

1. **Two Decoupled Feedback Loops (Never One Pass):**
   - **Loop 1 (`M1` — Startup / Prepare):** Gate 2 #1 ships **only** the isolated workspace shell, governance charter, physical/compliance blockers, and a **manual-first baseline** (spreadsheet + calendar + messaging templates).
   - **Loop 2 (`M2` — Stabilize -> `M3` — Growth & Automation):** Operate 3–5 real customer cycles via `cap-subsystem-manager` (`Operations` Upper Deck, `track: ops`). Only repeated real-world friction triggers `UPGRADE_REQUEST` cycles to the Lower Deck (`Mission Control`, `track: sprint`) or peels open `M3` growth branches (website, social media, brand system, paid SaaS/API integrations).
2. **Razor-Sharp Pre-Revenue Cutline:**
   - Separate **True Pre-Revenue Blockers** (governance, legal/tax/insurance, physical safety, minimum brand/listing pack, manual ops & finance shell) from **Pre-Revenue Temptations** (custom website, social media funnels, full brand suite, paid PMS/automation before stay #1, custom software).
3. **Fractal Dual-Deck (`Operations` <-> `Mission Control`):**
   - Every business pillar carries an Upper Deck (`Operations` SOP/outcome) and a Lower Deck (`Mission Control` supporting tool). Zero custom code is built before a real operational bottleneck justifies it.

---

## 2. 7-Step Business Holon Onboarding Protocol

| Step | Owner / Capability | Action & Gate |
| :--- | :--- | :--- |
| **1. Intake & `LAW-06` Sandbox** | `cap-davinci` | Classify plane (`organization` vs. `personal`) and privacy tier (`tier-1-org-private` vs. `tier-1-personal-private`). Lock an isolated `<ArtifactDir>` sandbox **before** reading any private source docs when starting from `tier-0-public` MOVE Common. |
| **2. GALILEO Extraction (`return_report`)** | `cap-galileo` + local Ollama | Extract existing internal docs/Drive files read-only; compress on `local_owned` compute (`node="local"`). Run a separate, **PII-scrubbed** public web research pass for market, channel, regulatory, and remote-ops realities. |
| **3. Truth-Check & Pushback Gate** | `cap-davinci` | Audit prior AI/draft claims against actual ratified decisions, filled directories, verified specs, and **today's calendar reality**. Emit Challenge + Failure Case before designing. |
| **4. Parallel Specialist Council (`council`)** | `cap-parallel-teamwork` | Dispatch 3 disjoint read-only seats: (A) `cap-product-manager` + `cap-concept-ideation` (PRD, Pre-Revenue Cutline, Gate 1), (B) `cap-business-org-architect` (abstract seats vs. bindings, absent-approver hold rule, core SOPs), (C) `cap-systems-analyst` + `cap-solution-architect` (requirements, asset reuse scan, 3-alt FinOps comparison, `subsystem-manager` handoff). |
| **5. Dual-Gate Synthesis** | `cap-davinci` | Emit Gate-1 Concept Brief (`AWAITING_GATE_1`) and Gate-2 Execution Blueprint (`AWAITING_GATE_2`, non-building). |
| **6. Fresh Cross-Family Critic Audit** | Fresh `local_owned` Critic | Audit Gate-1/Gate-2 deliverables with zero parent chat history against the 9-point Blueprint QA checklist, local ops blind spots, and governance gaps. Preserve `PASS_WITH_CONDITIONS` / unresolved objections explicitly. |
| **7. Principal Sign-Off -> Provision (`M1` Shell)** | `cap-davinci` + `cap-implementation-guard` | After Gate-2 approval, run `provision_workspace.py` (descriptor strictly in `<USER_WORKSPACE>/workbench/projects/`), write `SUBSYSTEM_MANAGER.md`, `ROADMAP.md`, SOPs/templates, `.env.example`, and seed initial `continuity/items/*.yaml`. Run `R0` checks (`--check-compat`, `compile_mission_control.py`, `verify_move_contracts.py --strict`), then move future sessions onto the new workspace (MOVE Rule 1). |

---

## 3. Empirical Tooling Guardrails (From Run #1 `SPIKE`)

- **Windows Drive File Stream `.gdoc` files:** Do **not** read `*.gdoc` via `Get-Content` (throws `IOException: Incorrect function`). Use `gdrive readonly ls` + `gdocs readonly read <DOC_ID> --comments=false` (avoids `drive.googleapis.com` 403 per-minute bursts).
- **Local Ollama on 15.5 GB RAM (`node="local"`):**
  - Prefer non-thinking **`gemma4-compress:latest`** for multi-doc compression (`qwen3:4b` with thinking exhausted `num_predict` in `<think>`).
  - Prefer **`qwen3:8b`** for local Critic audits (`qwen3:14b` timed out on a single HTTP stream under 15.5 GB RAM). Unload VRAM afterward (`ollama_unload`).
- **`gsheets mutate write` on Windows `.cmd` shim:** Avoid bare `%` signs inside pipe-delimited cell strings (expanded by `cmd.exe` shim).
- **Google Calendar CLI limitation:** `gcalendar` CLI manages events on existing calendars only; creating a secondary shared calendar remains a 1-click manual user step.
- **Known MOVE Operations Deck Gaps (for future `OI-*` backlog):** Recurring time-based operational triggers (`/schedule` / cron) and automated external-event -> `workbench/inbox/` triage cards do not yet ship out-of-the-box.
