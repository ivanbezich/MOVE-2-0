---
name: session-closeout-sync
capability_id: cap-session-closeout-sync
description: >-
  Use when checkpoint fires; run closeout pillars and receipt.
version: "0.3.7"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: session-closeout
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: hermes
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-11-30"
  source_agent: ivan-bezich
  source_tool: skill_manage
  context: corepurify-phase-4
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
metadata:
  hermes:
    tags: ['session-closeout-sync', 'move', 'imported', 'autonomous-ai-agents', 'autonomous-ai-agents']
    related_skills: ['scriba', 'core-render-verify', 'folio', 'system-evaluator', 'harvest']
---

# Session Closeout & Checkpoint Sync (`COREpurify` — Phase 4)

> **Canon Version:** `v1.1.3` (`system: "C.O.R.E."`, `orchestration_engine: "COREstream"`, `subsystem: "COREpurify"`, `max_fractal_depth: 2`)  
> **Canon SoT:** `C:\src\move\governance\core-lifecycle.md`  
> **Boundary Rule (`DEC-06`):** Fresh-Context Gate Boundary — ingest only the Gate-3 artifact + `corestream_state` (never raw `COREpump` chat transcripts), and execute QA in a fresh reviewer context separate from the `COREpump` builder.  
> **Telemetry Anchor (emit at Gate 4 transition only — `DEC-02`):** `[COREpurify | EVOLVE | Gate 4]`

Keeps cross-participant state consistent whenever work happens directly in Antigravity or another tool without routing through Hermes — and ensures **no production milestone ends without `DEC-06` QA verification (`INSPECT → REFINE`) and a complete 4-pillar checkpoint (`CERTIFY → HARVEST`)**. Max fractal depth is **2** (`EVOLVE` executes only its 4 micro-stations `INSPECT → REFINE → CERTIFY → HARVEST` and never spawns nested sub-C.O.R.E. cycles).

---

## 0. Checkpoint Opportunity Gate (When to Trigger vs. When to Skip)

At every session closure, including a lightweight closure under the skip rule below, run the HARVEST missed-topic check in [MC-TOPIC-01](../../../governance/mission-control-topics.md#closing-check). Report recovered candidates, overlaps and coverage gaps. Leave candidates provisional pending explicit Principal confirmation.

**Do not wait for the user to ask "are we done?"** Propose and run this closeout immediately whenever **any** of these triggers occur:

1. **Production Milestone Reached:** A repo, tool, script, skill, or verified deliverable was built, linted/tested, or committed — **even if the session started as brainstorming/ideation** (watch for silent *Concept → Production* crossings).
2. **Open-Item Transition:** An `OI-*` item in `continuity/current-state.yaml` was completed, unblocked, or newly created.
3. **Architecture / Contract Change:** `AGENTS.md`, `manifest.yaml`, `capabilities/`, `config/`, or `governance/` changed in `C:\src\move` or a sibling production repo.
4. **Deterministic Signal (`R0`):** Run:
   ```powershell
   python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict
   ```
   And check `git -C "C:\src\move" status --short` for uncommitted edits or unpushed commits.
5. **Session-Length & Boundary Signals (Observable, No Token-Meter Guessing):**
   - **Propose Checkpoint** (stay in session; snapshot/commit first) after a bounded milestone lands and before risky/multi-file edits, migrations, or subagent fan-outs.
   - **Propose Close + Handoff** (`session-closeout-sync` or `governance/everyday-continuity.md`) when: a committed/verified milestone pivots to an unrelated topic; **2+ distinct `OI-*` topics** or visibly heavy context (long thread, truncated tool outputs, compaction risk) accumulate; workspace or privacy tier switches (`LAW-01` / `LAW-06`); or a `DEC-06` builder → fresh-reviewer boundary is reached. On close, **the active agent runs** `py -3 -B scripts/mc_handoff.py` itself (plus `verify_move_contracts.py` and `compile_mission_control.py`) to auto-number `HANDOFF_S-XXX_*.md` and advance `session_count` in `continuity/pickup.yaml`. Never instruct the user to run raw `.py` commands on close — report the outcome in plain language and include a copy-paste resume prompt if handing off, writing `Next action` in plain language for the next session.

### Station Separation
`verify_move_contracts.py --strict` and `git status` are the R0 detection station: they verify contracts and report uncommitted/unpushed state. `session-closeout-sync` is the EVOLVE execution station: it runs the 4 pillars and closes the checkpoint. Never conflate detection with execution.

### Explicit Skip Rule (Non-Production / Ideation Sessions)
- **Do NOT run full production closeout** (no GitHub push, no Notion mirror, no `continuity/current-state.yaml` churn) for:
  - Pure Q&A or exploratory chats with no files/decisions changed.
  - Upstream ideation inside an optional external `mode: private-vault` repo (e.g., `seed-vault` raw/concept drafts). Those stay strictly local-only: run `seed.py index`, `seed.py lint`, local `git commit`, and `seed.py backup` only.
- **Lightweight Closure on Skip:** Even when full production closeout is skipped, end any finished task or closeout request with an explicit **Safe-to-Archive verdict** (observed state only; never invent gaps) and the **3-way User Choice** (Archive/close, Stay in session, or `/hand-off` bundle).

---

## 1. Pre-Flight Open-Items, `COREstream` State & Sync Bus Check (Start of Session / Phase 4 Entry)

- Run `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict` and `git -C "C:\src\move" status --short` to verify repo health and surface pending changes.
- Run read-only AI Bus intake visibility check: `python "C:\src\move\scripts\move_ai_bus.py" intake-check --workspace-descriptor "C:\src\move\workspaces\descriptors\ivan-bezich.yaml" --write-status "C:\src\move\continuity\views\ai-bus-intake-status.json" --allow-unconfigured` to surface any pending external AI drops without mutating Google Drive.
- Read `C:\src\move\continuity\current-state.yaml` (and active `C:\src\users\<user>\workbench\` items if applicable) to check active `OI-*` / `M*` items relevant to the current task.
- **Layer-1 Mission Control Parity:** Whenever an `open_items` entry is added, prioritized, or closed in `continuity/current-state.yaml`, create/update its matching `continuity/items/OI-*.yaml` card (including `priority`) and run `python "C:\src\move\scripts\compile_mission_control.py" --root "C:\src\move"` before `verify_move_contracts.py --strict`.
- **`COREstream` State Consumption (Gate-3 Entry):** If entering Phase 4 (`EVOLVE` / `COREpurify`) from an upstream `COREpump` handoff, read the Gate-3 `corestream_state` YAML header in the active brief, execution blueprint, or handoff packet (`item_id`, `phase`, `subsystem`, `gate_status`, `privacy_tier`, `active_agent`, `artifact_pointer`). Ingest **only** the Gate-3 handoff artifact and `corestream_state` (never raw `COREpump` chat transcripts — `DEC-06`), and advance your working context to `phase: "EVOLVE"`, `subsystem: "COREpurify"`, `gate_status: "AWAITING_GATE_4"`.

---

## 1.5 Pre-Closeout QA Preamble (`INSPECT → REFINE` — `COREpurify` Stations 1–2)

Before committing or pushing, run a fast deterministic quality & privacy gate (bounded to max fractal depth = 2; never spawn sub-C.O.R.E. cycles):
0. **`DEC-06` Fresh-Context Reviewer Check (Step 0 of `INSPECT`):** Verify that the QA reviewer is a fresh session, subagent, or participant distinct from the `COREpump` builder, and stamp your own `reviewer_session_id` (`!= builder_session_id`) into `corestream_state` during `INSPECT`. If running in the same session as the `COREpump` builder, emit `[DEC-06 Warning: Same-Session Self-Review]` and request either a fresh reviewer subagent or explicit Commander waiver (`dec06_waiver: "commander-approved"`) before certifying.
1. **`INSPECT`:** Verify rendered output against Gate-2/task acceptance criteria and the `corestream_state` `artifact_pointer`; confirm `0` Tier-2 secrets in `git diff`, `0` Tier-1 content in Tier-0 public targets, and `0` push/Notion exposure of `mode: private-vault` repos (`seed-vault`).
2. **`REFINE`:** Fix any bounded audit defect now and re-run `R0` verification (structural build failures bounce back to Phase 3 `COREpump`; architectural flaws bounce to Phase 2 `COREpulse`). Route any *new* feature ideas to `seed-vault` via `seed.py new` (`LAW-03` Scope Protection) — never expand scope during closeout.
   - **Observed-Only Gaps & Follow-Up Backlog Capture:** Surface only real, observed gaps or follow-ups—never invent blockers or hypothetical tasks. Record any real actionable MOVE follow-up in `continuity/items/OI-*.yaml` + `continuity/current-state.yaml` (and run `compile_mission_control.py`), or route exploratory/concept ideas to `seed-vault` via `seed.py new`.

### `VNV` Pre-Commit Gate (added to `INSPECT → REFINE`)
Before any commit or push, run deterministic validation:
1. **`verify_move_contracts`** — `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict`. Confirms required files, zero forbidden `routing.yaml`, zero nested `.git`, zero active `personal-intelligence` references, valid workspace schemas, zero literal secrets, and valid `continuity/` contracts.
2. **Capture findings** — Any `critical` discovery (privacy violation, contract failure, secret leak, or loop risk) is logged in `continuity/current-state.yaml` with priority `critical` **before** commit. Critical items block the closeout; they do not ride along silently.
3. **Post-Rollout `system-evaluator` Trigger (Tiered by Blast Radius):** Routine/single-component edits require `R0` (`verify_move_contracts.py --strict` + unit tests) only. Whenever a rollout adds a capability, alters a schema/I/O or role-handoff contract, or closes a multi-milestone sprint, commission **`system-evaluator`** (`007` Cold-Boot + targeted Role-Handoff Dry Run + cross-skill drift scan) before final closeout.
4. **Pre-Commit Gate Check (Hard Stop Before `git commit`):** Do not run `git commit` in Pillar A until you have explicitly verified and reported:
   - Whether the `system-evaluator` trigger above fired (and if so, completed `007` Cold-Boot + `Station D` + cross-skill drift scan).
   - The 5 Harvest questions in `governance/harvest-protocol.md` §2 via `cap-harvest` (`capabilities/skills/harvest/SKILL.md`): proactively surface any Harvest/learning proposal for Commander approval without waiting for a harness-specific `/learn` command, and only mark `harvest_status: "complete"` after explicitly walking all 5 Harvest questions as a concrete Proposal-Before-Edit table (not merely summarizing bullets into the receipt) and confirming whether MOVE Common capabilities, continuity lessons, or a workspace `workbench/inbox/` delta apply.

---

## 2. Four-Pillar Checkpoint Execution (`CERTIFY → HARVEST` — All 4 Required Before Declaring "Done")

Before executing irreversible external actions (`git push`, Notion writes, or mutating `profile/`), present a concise **Checkpoint Plan** and confirm with Ivan if not already authorized in-session (`profile_write: approval_required`).

### Pillar A — Git (Commit + Trailers + Policy-Gated Push)
1. Check `manifest.yaml` in every modified repo:
   - **`mode: private-vault`** (e.g., `seed-vault`): **NEVER add a GitHub remote or push.** Local commit + encrypted bundle backup only.
   - **Pushable repos** (`C:\src\move`, sibling user/project repos): Stage explicit file paths (`git add <file>`, never blind `git add -A` during concurrent work) and commit with MOVE trailers:
     ```text
     <type>(<scope>): <concise summary>

     Agent: <participant>
     Item: OI-NNN (<done|in-progress|new>)
     Handoff-To: <next-participant-or-none>
     Sync-Needed: notion   # include only if Notion MCP was unavailable
     ```
2. Delegate remote `git push` to `origin/main`, PR creation, `DEC-06` review enforcement, and `vX.Y.Z` release tagging to **`scriba`** (`cap-scriba`, `C:\src\move\capabilities\skills\scriba\SKILL.md`), or note explicitly if waiting on remote creation / human approval. Default branch target is `main`.

### Pillar B — Local Continuity (`C:\src\move\continuity\`) & `COREstream` Closure
1. Update `C:\src\move\continuity\current-state.yaml` and write a receipt in `C:\src\move\continuity\receipts\RECEIPT_<ID>.md` (and stage user-specific deltas in `C:\src\users\<user>\workbench\` if applicable):
   - Record `approved_decisions`, `open_items`, and `permitted_next` cleanly.
   - **Mandatory Harvest Fields in Milestone Receipts (`RECEIPT_*.md`):** Every milestone receipt (except legacy `RECEIPT_M01-galileo-007.md`) **must** include `harvest_status` (`complete | deferred | none-needed`) and `lessons_learned` in its YAML frontmatter (enforced by `verify_move_contracts.py --strict`). When `harvest_status: "complete"` on new receipts, it **must** also include the 5-key `harvest_audit` mapping (`skill_workflow`, `prompt_pattern`, `template_boilerplate`, `decision_lesson`, `identity_context`), each with a non-empty string.
   - **Critical issues discovered during closeout:** Add with priority `critical` and status `open` (or `blocked`). Critical items **block** closeout certification — they are recorded in the receipt and must be resolved or explicitly waived before the next session.
   - **Tracker Decoupling (explicit rule):** `continuity/current-state.yaml` is the production state tracker for MOVE items only. Human-only commitments (calls, approvals, errands, personal fields) go to a separate human-owned tracker — not git-synced across AI participants, not churned by `session-closeout-sync`, not mirrored to Notion.
2. **`COREstream` State Closure (Gate 4):** When closing an item governed by an active blueprint, brief, or handoff packet, update its `corestream_state` YAML header to `phase: "EVOLVE"`, `subsystem: "COREpurify"`, and `gate_status: "CLOSED"` (preserving `builder_session_id`, stamping `reviewer_session_id` `!= builder_session_id`, and keeping final `artifact_pointer`) at Gate 4.
3. Archive processed `C:\src\users\<user>\workbench\inbox\` items to `workbench/outputs/` or an archive subfolder when applicable, and register any graduated skills/tools in `C:\src\move\capabilities\registry.yaml`.
4. **Continuous Learning (`HARVEST`):** Run `governance/harvest-protocol.md` so validated lessons, skills, and domain playbooks feed back into org `profile/memory/`, MOVE Common (`capabilities/`), and participating players (`davinci`, `galileo`, `scriba`, `systems-analyst`, `solution-architect`), with `scriba` emitting `config/schema/projection-delta.schema.json` deltas where external adapters apply.

### Pillar C — Multi-AI Integration (AI-Agnostic Adoption)
1. Verify any new/updated repo has an AI-agnostic `AGENTS.md` + `manifest.yaml` and uses **only `${VAR_NAME}` placeholders** (zero hardcoded secrets or IDE-specific lock-in) so Hermes, Antigravity, ChatGPT, Codex, Claude, Cursor, or Ollama can cold-boot into it.
2. Run `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict` to confirm all cross-agent contracts pass.

### Pillar D — Projection & External Mirror (Optional / Delegated to `scriba`)
1. Delegate external projection deltas (e.g., Notion or other presentation adapters) to **`scriba`** (`cap-scriba`), or include `Sync-Needed: <target>` in the Git commit trailer when offline.
2. **Never** mirror `mode: private-vault` drafts or Tier-2 data to external targets.

---

## 3. Privacy Gate & Mandatory Completion Receipt

- Confirm zero secrets exist in diffs and that Tier-1 private content is never included in Tier-0 public targets or free cloud prompts.
- End every production closeout with a **Checkpoint Receipt** (never declare "done" with an unaccounted pillar):
  - **Task:** `<OI-NNN | M-NNN | sprint/phase>` — what this closeout belongs to
  - **Achieved:** `<what was completed, with commit/artifact pointer>`
  - **Missing:** `<what was deferred, blocked, or needs human action>`
  - **Critical Issues:** `<none | OI-NNN (critical) — blocks next session until resolved>`
  - **Git:** `<repo@sha pushed | local-only | pending remote>`
  - **Local Continuity:** `<continuity/current-state.yaml & continuity/receipts/ status>`
  - **Multi-AI Integration:** `<AGENTS.md/registry synced + verify_move_contracts.py --strict passed>`
  - **Notion:** `<pages updated @ sha | queued via Sync-Needed: notion | skipped (no mapped changes)>`
  - **VNV Gate:** `<verify_move_contracts.py --strict passed | N violations found>`
  - **Next Session:** `<resume from basepoint SHA | blocked on critical OI-NNN>`
  - **Safe-to-Archive Verdict:** `<SAFE TO ARCHIVE — nothing else remains on this topic | BLOCKED / OPEN — list exact real observed blockers only; never invent gaps>`
  - **Next Action (Choose One):**
    1. **Archive / close the session**
    2. **Stay in session** (continue on a related or new topic)
    3. **Generate a `/hand-off` bundle** for a fresh session (invokes `hand-off`)
