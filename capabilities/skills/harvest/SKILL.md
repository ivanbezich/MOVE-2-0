---
name: harvest
capability_id: cap-harvest
description: "Portable MOVE learning harvest (/learn equivalent). Use on milestone or correction triggers: walks 5 Harvest questions, proposes update-first skill/rule/memory deltas under GALILEO research authority and profile_write gates, verifies contracts."
version: "0.2.3"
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

Activate on-demand, during scheduled/cooldown batch runs, or mid-session whenever pending quarantine seals exist (`continuity/quarantine/*.json` with `harvest_status: "pending_audit"`) or any trigger fires:
1. **Quarantine Backlog (`pending_audit`):** One or more Stage 3.5 session seals await **lesson triage** (advisory fires at `>= 3` pending seals).
2. **In-the-Moment Capture (Primary Source):** Whenever a user corrects an agent (`"no"`, `"instead"`, `"never"`), a subtle bug repeats, or a non-obvious trap hits *during* a session, stage a 1-line candidate note in `staging/inbox/` right then (`YYYY-MM-DD-lesson-<slug>.md`: **What happened / Trap / Suggested target**).

*(If a seal has `0` staged candidates and no correction/trap occurred, mark `harvest_status: "none"` — do not manufacture rubber-stamp receipts. Git SoT / `git diff` truth audits belong to **`SCRIBA`**, not Harvest.)*

---

## 2. Five-Step Trace-Grounded Harvest Procedure

1. **Triage Staged Candidates First (`SCRIBA` owns Git SoT diffs):**
   - **`DP-5` Delegation Point (Seal Triage):** When **2+ `pending_audit` seals** or multiple staged notes exist, **delegate** initial compression/triage to reachable `local_owned` supply (`tier-1-*` local/ZDR only); the lead verifies every kept claim. Stay inline only for 1 tiny seal (emit a 1-line `cost_justification` first).
   - Read `continuity/quarantine/*.json` where `harvest_status == "pending_audit"` in chronological order.
   - Start from **`candidate_paths` (`staging/inbox/`)** and the handoff's 3-line `Method Trace`. If both are empty and no correction/trap is recorded, seal as `harvest_status: "none"` instead of inventing a diff-only audit.
   - Use `git diff <start_sha>..<end_sha>` **only to fact-check specific claims** — never to repeat `SCRIBA`'s Git SoT truth-check (`verify_move_contracts.py --strict` checks contracts). Reject ungrounded/hallucinated claims.
   - Classify target layer: MOVE Common (`C:\src\move\`, `tier-0-public`), Principal Soul (`C:\src\users\<user>\`, `tier-1-personal-private`), or Org Workspace (`C:\src\organizations\<org>\`, `tier-1-org-private`).
2. **Walk the 5 Harvest Questions (`governance/harvest-protocol.md` §2):**
   - **Skill / Workflow:** Repeatable procedure worth capturing or tightening in `capabilities/skills/`?
   - **Prompt / Pattern:** High-signal rubric or critique pattern?
   - **Template / Boilerplate:** Reusable spec, schema, or starter structure?
   - **Decision / Lesson:** Durable strategic choice or failure trap (`continuity/` or `profile/memory/`)?
   - **Identity / Context Delta:** Change in active priorities, public profile, or environment inventory?
3. **Friction Critique Loop & Update-First Check:**
   - For every friction, correction, or proposed rule delta, run the **Friction Critique Loop** before proposing edits: (1) critique the literal premise (don't patch verbatim), (2) split root cause (missing workflow vs. skipped existing input vs. stacked ritual fatigue vs. flawed assumption), (3) propose the minimal proportional fix, and (4) surface hidden gaps.
   - Check the seal/handoff's 3-line **Method Trace** (`Method / Deviations / Lesson`) so Harvest learns from the *actual* execution path, not just the plan; apply **Rule of Three** before proposing new canonical workflow templates (`SPIKE` -> draft card -> promote on run #3).
   - Prefer **updating an existing active skill/rule** over creating a new one; split into `references/` if a file approaches size/budget limits.
   - When the diff or authorized corrections show repeated naming confusion, synonyms or coverage gaps, apply the [internal naming standard](../../../governance/internal-naming.md). Reconcile evidence with existing topics before proposing one candidate per distinct gap. Route shared terminology through the existing approval step. Never promote vocabulary automatically or add closeout questions.
   - Sanitize `tier-0-public` targets: strip secrets, personal names, or client details (`data-classification.md`).
4. **Two-Tier Promotion & Proposal-Before-Edit (Research Authority Boundary + `profile_write: approval_required`):**
   - **Auto-Allow (`return_report` / `file_approved_finding`):** Grounded updates to `docs/knowledge/galileo-index.json` (source/citation index) and staging unconfirmed candidate deltas in `staging/inbox/`.
   - **Mandatory Principal Approval (`adopt_as_authoritative`):** Batch all proposed mutations to `C:\src\move\capabilities\`, `governance/`, or `profile/` into a concise Proposal-Before-Edit table (target file, classification, rationale, exact diff) for explicit Commander approval.
   - **Work-Item Intake Parity (`[Check 6/Intake]`):** Whenever promoting a harvested candidate into `continuity/items/OI-*.yaml`, populate all 5 required active-item attributes (`domain_lead`, `execution_mode`: `fast-track | governed | collaboration | hotfix`, `impact_scope`: `local | cluster | system_wide`, `appetite`, `consequence_of_waiting`) plus any 1-hop `accelerates` targets so the Task-Arrival Routing Gate and compounding ranker work automatically.
5. **Apply, Seal, Verify, & Commit (`Curator` CLI):**
   - For itemized reusable lessons/gotchas (`tier-0-public` playbook `docs/knowledge/lessons.json`, or `<user-workspace>/staging/active/lessons.json` for `tier-1-personal-private`), run **`py -3 -B scripts/lesson_store.py audit --store docs/knowledge/lessons.json`** first to surface unscored active (`+0/-0`) and harmful-net review candidates, then use **`scripts/lesson_store.py`** (`add`, `supersede`, `record-outcome`, `retire`, `validate`) — always preserving `why`, `scope_tags[]`, and `supersedes[]` instead of bloating `AGENTS.md`.
   - Run **`py -3 -B scripts/galileo_index.py validate --index docs/knowledge/galileo-index.json --stats`** during Harvest audits to surface `malformed_tags`, `duplicate_refs`, `long_excerpts`, and `authority_tier_pct` drift.
   - After approval, apply edits, update the consumed `continuity/quarantine/<session-id>.json` seals to `harvest_status: "harvested"` with `harvested_at` and `harvest_receipt_ref`, register any new skill in `capabilities/registry.yaml`, and run:
     ```powershell
     py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --pickup
     py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict
     ```
   - *(Event-driven matrix freshness: whenever new or updated tracker entries are written to `continuity/items/OI-*.yaml`, recompile `compile_mission_control.py --root "C:\src\move" --pickup` immediately so Sync-Tower and on-demand `project-dashboard` stay current without depending on `/session-start`.)*
   - When closing a milestone receipt with `harvest_status: "complete"`, stamp the 5-key `harvest_audit` YAML map in `RECEIPT_<ID>.md`.
   - **End-of-Harvest 4-Way Inbox Disposition:** Never leave orphan files in `staging/inbox/` after Harvest. For every `staging/inbox/` candidate touched or left in scope, apply an explicit 4-way disposition: **(1) Promote to `continuity/items/OI-*.yaml`**, **(2) Park in `seed-vault` (`SEED-XXX`)**, **(3) Move to `staging/active/`**, or **(4) Archive to `staging/outputs/archive/`** (or stamp `status: closed | promoted | superseded` in frontmatter/top-level YAML/JSON so closeout auto-sweep archives it deterministically).
