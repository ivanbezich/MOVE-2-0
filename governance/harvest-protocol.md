# Capability Harvest Protocol

> **Core Axiom:** *Projects are temporary. Capabilities are permanent.*  
> **Success Metric:** *Every project improves the capability registry.*

A project is not truly complete until its reusable value has been harvested back into the permanent ecosystem.

---

## 1. When to Run a Harvest

At **every session closure**, including exploratory sessions with no milestone, perform the [MC-TOPIC-01 closing check](mission-control-topics.md#closing-check). Recover missed topics provisionally, reconcile overlaps and report coverage gaps. DAVINCI presents candidates for explicit Principal confirmation before persistent registration. This check alone does not require a production closeout or capability promotion.

Run a lightweight **5-minute harvest** whenever:
- A project or major milestone wraps up.
- You solve a recurring problem twice across different tools or sessions.
- An AI participant discovers a sharp prompt pattern, workflow, script, or failure mode worth remembering.
- The Commander corrects an agent ("no", "instead", "never") or resolves a non-trivial failure mid-session.

---

## 2. Five Harvest Questions

Ask (or have Hermes / Antigravity ask):

1. **Skill / Workflow:** Did we build a repeatable multi-step procedure worth capturing in `C:\src\move\capabilities\skills\`?
2. **Prompt / Reasoning Pattern:** Did a specific prompt or critique rubric produce unusually high-quality output (`C:\src\move\capabilities\prompts\`)?
3. **Template / Boilerplate:** Did we create a reusable spec, brief, config, or starter structure (`C:\src\move\templates\`)?
4. **Decision / Lesson:** Did we make a durable strategic choice or uncover a trap (`C:\src\users\<user>\profile\memory\` or `C:\src\move\continuity\`)?
5. **Identity / Context Delta:** Did the user's active priorities, public profile, or environment inventory change (`C:\src\users\<user>\profile\memory\`, `C:\src\users\<user>\profile\identity\`)?

---

## 3. Promotion Workflow & GALILEO `006` Learning Path

- **GALILEO `006` 3-Permission Boundary (Memory & Findings):**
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
