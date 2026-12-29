# Capability Harvest Protocol

> **Core Axiom:** *Projects are temporary. Capabilities are permanent.*  
> **Success Metric:** *Every project improves the capability registry.*

A project is not truly complete until its reusable value has been harvested back into the permanent ecosystem.

---

## 1. Stage 3.5 Quarantine & When to Run a Harvest

- **In-the-Moment Capture (Primary Lesson Source):** When a correction (`"no"`, `"instead"`, `"never"`), recurring failure, or non-obvious trap happens *during* a session, stage a short candidate note in `workbench/inbox/` right then (`YYYY-MM-DD-lesson-<slug>.md`: **What happened / Trap / Suggested target**). `git diff` only shows the winning commit — not the wrong turns that produced the lesson.
- **Synchronous Closeout (`<2s` deterministic script-tier Exit-Seal):** `session-closeout-sync` runs [Mission Control Topic Continuity closing check](mission-control-topics.md#closing-check), attaches any staged `workbench/inbox/` candidates, and emits an immutable quarantine seal (`continuity/quarantine/<session-id>.json` via `mission_control_handoff.py`) capturing `start_sha`, `end_sha`, `touched_paths`, and `harvest_status` (`pending_audit | harvested | none`). Pure Q&A sessions or sessions with `0` staged candidates and no correction/trap mark `harvest_status: "none"`.
- **Asynchronous Lesson Triage (`cap-harvest` vs. `SCRIBA`):** **`SCRIBA`** owns Git SoT / `git diff` truth audits; **`cap-harvest`** owns **reusable lesson triage** over staged `workbench/inbox/` notes and `Method Trace` (advisory fires in `compile_mission_control.py --dashboard/--pickup` when `pending_audit >= 3`). Use `git diff <start_sha>..<end_sha>` only to fact-check a specific claim — do not manufacture rubber-stamp receipts for empty seals.

Run `cap-harvest` whenever `pending_audit` seals carry staged lessons or hit the advisory threshold.

---

## 2. Five Harvest Questions

Ask (or have Hermes / Antigravity ask):

1. **Skill / Workflow:** Did we build a repeatable multi-step procedure worth capturing in `C:\src\move\capabilities\skills\`?
2. **Prompt / Reasoning Pattern:** Did a specific prompt or critique rubric produce unusually high-quality output (`C:\src\move\capabilities\prompts\`)?
3. **Template / Boilerplate:** Did we create a reusable spec, brief, config, or starter structure (`C:\src\move\templates\`)?
4. **Decision / Lesson:** Did we make a durable strategic choice or uncover a trap (`C:\src\users\<user>\profile\memory\` or `C:\src\move\continuity\`)?
5. **Identity / Context Delta:** Did the user's active priorities, public profile, or environment inventory change (`C:\src\users\<user>\profile\memory\`, `C:\src\users\<user>\profile\identity\`)?

---

## 3. Promotion Workflow & GALILEO Research Authority Boundary Learning Path

- **GALILEO Research Authority Boundary 3-Permission Boundary (Memory & Findings):**
  1. `return_report` — Return evidence-backed findings or candidate lessons in-session without mutating durable memory.
  2. `file_approved_finding` — Stage approved candidates in `workbench/inbox/` (`workbench_write: autonomous`) or a feature branch in `C:\src\move\`.
  3. `adopt_as_authoritative` — Promote into `profile/memory/` or `profile/identity/` **only** after explicit Principal approval (`profile_write: approval_required`). Candidate lessons never silently mutate `profile/`.
- **Canonical & Harness Execution Mapping:**
  - **MOVE Common (Vendor-Free Default):** Execute via `cap-harvest` (`C:\src\move\capabilities\skills\harvest\SKILL.md`) across any AI participant (`antigravity`, `hermes`, `chatgpt`, `ollama-local`, etc.).
  - **Antigravity (Optional Adapter):** `/learn` (`learning_proposal.md` -> Commander approval -> edit).
  - **Hermes (Optional Adapter):** `skill_manage` (draft/propose -> Commander approval -> patch/create).
- **Update-First & Size Guard:** Prefer updating an existing skill or rule over creating a new one; if a target file approaches budget limits, split/extract into `references/` instead of bloating `SKILL.md`.
- **Proposal-Before-Edit (Zero Silent Drift):** Present target file, classification (`skill | rule | prompt | template | memory`), and exact proposed diff for Commander approval before mutating `C:\src\move\capabilities\` or `profile/`.

1. **Draft:** Stage candidate capability/memory updates in `workbench/inbox/` (e.g., `C:\src\users\<user>\workbench\inbox\`) or on a feature branch in `C:\src\move\`.
2. **Sanitize:** Verify privacy tier (`C:\src\move\governance\data-classification.md`) — strip project-specific secrets, private names, or client details so `C:\src\move\` capabilities remain **tier-0-public** and **project-agnostic**.
3. **Register:** Add or bump the entry in `C:\src\move\capabilities\registry.yaml` (`seed` → `active` → `hardened`).
4. **Verify:** Run `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict` before committing.
5. **4-Way Inbox Disposition:** Clear every `workbench/inbox/` candidate touched or in scope via one of: **Promote to `OI-*`**, **Park in `seed-vault`**, **Move to `workbench/active/`**, or **Archive to `workbench/outputs/archive/`** (stamping `status: closed | promoted | superseded` lets `mission_control_handoff.py` auto-sweep it at closeout).
