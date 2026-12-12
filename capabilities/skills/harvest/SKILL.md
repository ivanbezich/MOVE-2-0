---
name: harvest
capability_id: cap-harvest
description: >-
  Portable, vendor-free MOVE learning and capability harvest skill (harness-agnostic /learn equivalent). Detects milestone or correction triggers, walks the 5 Harvest questions, proposes update-first skill/rule/memory deltas under GALILEO 006 and profile_write approval gates, and verifies MOVE contracts.
version: "0.1.1"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: capability-harvest
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: antigravity
maturity: active
compatible_participants:
  - hermes
  - antigravity
  - ivan-bezich
  - chatgpt
  - ollama-local
metadata:
  hermes:
    tags: ['harvest', 'learn', 'move', 'governance', 'continuous-improvement']
    related_skills: ['galileo', 'session-closeout-sync', 'system-evaluator', 'davinci']
---

# Harvest (`cap-harvest` — Vendor-Free MOVE `/learn`)

> **Axiom:** *Projects are temporary. Capabilities are permanent.*  
> **Contract:** Harness-agnostic execution of `C:\src\move\governance\harvest-protocol.md`. Requires zero harness-specific slash commands (`/learn`) or proprietary runtimes.

---

## 1. When to Activate (Proactive, Not User-Prompt-Only)

Activate automatically during `session-closeout-sync` or mid-session whenever any trigger fires:
1. **Milestone Closeout:** A repo, tool, script, schema, or skill milestone wraps up.
2. **Commander Correction:** The user corrects an agent (`"no"`, `"instead"`, `"never"`, or catches a missed check).
3. **Non-Trivial Failure Resolved:** A subtle bug, drift, or workflow failure is diagnosed and fixed.
4. **Recurring Pattern:** The same fix or pattern has been repeated across sessions or harnesses.

*(Skip if the session was pure Q&A with no reusable lesson or correction.)*

---

## 2. Five-Step Harvest Procedure

1. **Identify Root Cause & Scope:**
   - Isolate what failed vs. what fixed it. Address the root cause (missing gate, ambiguous boundary, stale doc), not surface symptoms.
   - Classify target layer: MOVE Common (`C:\src\move\`, `tier-0-public`), Principal Soul (`C:\src\users\<user>\`, `tier-1-personal-private`), or Org Workspace (`C:\src\organizations\<org>\`, `tier-1-org-private`).
2. **Walk the 5 Harvest Questions (`governance/harvest-protocol.md` §2):**
   - **Skill / Workflow:** Repeatable procedure worth capturing or tightening in `capabilities/skills/`?
   - **Prompt / Pattern:** High-signal rubric or critique pattern?
   - **Template / Boilerplate:** Reusable spec, schema, or starter structure?
   - **Decision / Lesson:** Durable strategic choice or failure trap (`continuity/` or `profile/memory/`)?
   - **Identity / Context Delta:** Change in active priorities, public profile, or environment inventory?
3. **Update-First & Sanitization Check:**
   - Prefer **updating an existing active skill/rule** over creating a new one; split into `references/` if a file approaches size/budget limits.
   - Sanitize `tier-0-public` targets: strip secrets, personal names, or client details (`data-classification.md`).
4. **Proposal-Before-Edit (`006` + `profile_write: approval_required`):**
   - **Do NOT mutate `C:\src\move\capabilities\`, `governance/`, or `profile/` silently.**
   - Present a concise Harvest Proposal (target file, classification `skill | rule | template | memory`, rationale, and exact proposed diff/text) for Commander approval.
   - Candidate deltas for a user's Soul may be staged in `workbench/inbox/` (`workbench_write: autonomous`), never written directly to `profile/memory/` or `profile/identity/`.
5. **Apply, Verify, & Commit:**
   - Only after explicit Commander approval, apply edits and run:
     ```powershell
     python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict
     ```
   - Register any new skill in `C:\src\move\capabilities\registry.yaml` and commit with MOVE trailers.
   - When closing a milestone receipt with `harvest_status: "complete"`, stamp the 5-key `harvest_audit` YAML map in `RECEIPT_<ID>.md` (`skill_workflow`, `prompt_pattern`, `template_boilerplate`, `decision_lesson`, `identity_context` — each a non-empty string, enforced by `verify_move_contracts.py --strict`).
