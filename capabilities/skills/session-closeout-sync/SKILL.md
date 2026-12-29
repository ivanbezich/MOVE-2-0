---
name: session-closeout-sync
capability_id: cap-session-closeout-sync
description: >-
  Use when checkpoint fires; run closeout pillars and receipt.
version: "0.4.1"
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
    tags: ['session-closeout-sync', 'move', 'imported', 'autonomous-ai-agents']
    related_skills: ['scriba', 'completion-verifier', 'folio', 'system-evaluator', 'harvest']
---

# Session Closeout & Stage 3.5 Exit-Seal (Independent Verification — Phase 4)

> **Canon Version:** `v1.1.3` (`system: "C.O.R.E."`, `orchestration_engine: "COREstream"`, `subsystem: "COREpurify"`, `max_fractal_depth: 2`)  
> **Canon SoT:** `C:\src\move\governance\core-lifecycle.md`  
> **Boundary Rule:** Fresh-Context Gate Boundary — ingest only the Gate-3 artifact + `corestream_state` (never raw Implementation chat transcripts), and execute QA in a fresh reviewer context separate from the Implementation builder (unless `dec06_waiver` is recorded for `fast-track` or Commander-waived items).  
> **Telemetry Anchor (emit at Gate 4 transition only — `DEC-02`):** `[COREpurify | EVOLVE | Gate 4]`

Keeps cross-participant state consistent across harnesses and ensures every production milestone ends with Independent Implementation Review QA (or `fast-track` waiver), a fast `<2s` deterministic script **Stage 3.5 Quarantine Exit-Seal**, and a 4-pillar checkpoint.

---

## 0. Checkpoint Opportunity Gate (Trigger vs. Skip)

At every session closure (including lightweight closures), run the HARVEST missed-topic check in [Mission Control Topic Continuity](../../../governance/mission-control-topics.md#closing-check). Report recovered candidates provisionally pending Principal confirmation.

**Propose and run closeout whenever any trigger fires:**
1. **Production Milestone / `OI-*` Transition / Contract Change:** Any repo, script, skill, schema, `AGENTS.md`, `manifest.yaml`, `capabilities/`, `config/`, or `governance/` changed.
2. **Deterministic Signal (deterministic script):** `py -3 -B scripts/verify_move_contracts.py --root . --strict` and `git status --short`.
3. **Session-Length & Boundary Signals:**
   - **Propose Checkpoint** (stay in session; snapshot/commit first) after a bounded milestone before risky/multi-file edits or subagent fan-outs.
   - **Propose Close + Handoff** when pivoting topics, accumulating **2+ distinct `OI-*` topics** or heavy context, switching workspace/privacy tier, or reaching a builder → fresh-reviewer boundary (Independent Implementation Review: Independent Implementation Review).

**Explicit Skip Rule (Non-Production / Pure Q&A):**
- Skip full production closeout for pure Q&A or `mode: private-vault` (`seed-vault`) ideation drafts (local `seed.py index/lint/commit/backup` only).
- Emit an explicit **Safe-to-Archive verdict** + **3-way User Choice** (Archive/close, Stay, or `/session-handoff`). Note: `mission_control_handoff.py` sets `harvest_status: "none"` automatically when `start_sha == end_sha` and `candidate_paths` is empty.

---

## 1. Pre-Flight & `INSPECT → REFINE` (Independent Verification Stations 1–2)

> **Conductor Delegation Point (`DP-5` — Closeout Distillation):** When `git diff` / test logs exceed ~200 lines or **2+ quarantine seals** are pending, **delegate** `compression` / `triage` digesting to reachable `local_owned` supply (`tier-1-*` local/ZDR only) before summarizing. Stay inline only for clean trees or single tiny commits (emit a 1-line `cost_justification` otherwise).

1. **Pre-Flight:** Run `py -3 -B scripts/verify_move_contracts.py --root . --strict`, `git status --short`, and read `continuity/current-state.yaml`.
2. **Fresh-Context Independent Implementation Review Check:** Confirm `reviewer_session_id != builder_session_id` (or record `dec06_waiver` for `fast-track` / Commander-waived items).
3. **`INSPECT → REFINE`:** Verify acceptance criteria, `0` Tier-2 secrets in `git diff`, `0` Tier-1 content in Tier-0 public targets, and `0` push/Notion exposure of `private-vault` repos. Fix bounded defects or bounce structural failures to Implementation / architectural flaws to Blueprint Planning. Capture new ideas via `seed.py new`.
4. **Post-Rollout `system-evaluator` Trigger:** Routine/single-component edits require deterministic script only. Commission **`system-evaluator`** (Cold-Boot Continuation Test + Role-Handoff Dry Run + drift scan) only when adding a capability, altering a schema/contract, or closing a multi-milestone sprint.
5. **Adoption Check (Gate 4 — "Accepted" is not "Deployed"):** For any item that changes a rule, skill, schema, script or governance behavior, record these three lines in the closure receipt before declaring Gate 4 closed: (a) **Distributed** — pushed, or an explicit push hold is stated (the deployment gate runs `deployment_gate.py` pre-push; add `Ack-Consumer:` trailers for intentionally unchanged consumers); (b) **Live caller exercised** — one real invocation through the actual entrypoint (e.g. a real `lesson_store.py add` + `query`), not only unit tests; (c) **Routing eval re-run** (`scripts/eval_intent_routing.py --mode ollama`) when `AGENTS.md`, skills or routing rules changed. Any line that is not done is listed under `Missing` in the Checkpoint Receipt and the verdict stays `ACCEPT (adoption pending)`.

---

## 2. Four-Pillar Checkpoint & Stage 3.5 Exit-Seal (`CERTIFY → HARVEST`)

Confirm irreversible external actions (`git push`, Notion writes, `profile/` mutations) with Ivan first.

### Pillar A — Git (Commit + Trailers + Policy-Gated Push)
- **`mode: private-vault`:** Never add a remote or push; local commit + encrypted backup only.
- **Pushable repos:** Stage explicit paths (`git add <file>`, never blind `git add -A`) and commit with MOVE trailers (`Agent:`, `Item:`, `Handoff-To:`, optional `Sync-Needed:`). Delegate remote `git push` / PRs / tags to **`scriba`** (`cap-scriba`).
- **Explicit push prompt (default hold ON, Red Line 4):** Whenever `HEAD` is ahead of `origin/main`, surface `Unpushed commits: N — Authorize git push now? [Yes / Hold]` (never push automatically).

### Pillar B — Continuity, Stage 3.5 Quarantine Seal & Candidate Staging
1. Update `continuity/current-state.yaml`, `continuity/items/OI-*.yaml`, and `continuity/receipts/RECEIPT_<ID>.md` (with `harvest_status` and `lessons_learned` frontmatter; stamp `harvest_audit` when `harvest_status: "complete"`). Update `corestream_state` to `phase: "EVOLVE"`, `subsystem: "COREpurify"`, `gate_status: "CLOSED"`.
2. **Stage 3.5 Exit-Seal (`<2s` deterministic script — Replaces Synchronous 5-Question Blockade):**
   - Stage any unconfirmed runtime lessons/candidates autonomously in `workbench/inbox/` (`status: unconfirmed`, `workbench_write: autonomous`) — **never** mutate `capabilities/`, `governance/`, or `profile/` silently during closeout.
   - **Workbench Inbox Sweep:** List `workbench/inbox/` during closeout and move any resolved/closed notes (already implemented, receipt `CLOSED`, or superseded) to `workbench/outputs/archive/` so only genuinely open items remain. Never delete silently without confirmation.
   - Run `py -3 -B scripts/mission_control_handoff.py --root . --harness <harness> ... [--candidate <path>] [--lesson-signal] [--method-trace '{"method":"...","deviations":"...","lesson":"..."}']` to emit `HANDOFF_S-XXX_*.md`, auto-attach staged `workbench/inbox/*lesson*.md` / `CANDIDATE_*.md` notes, write `continuity/quarantine/S-XXX.json` (`0` candidates & no signal → `harvest_status: "none"`), update `continuity/pickup.yaml`, and recompile `continuity/views/`.
   - **`SCRIBA`** owns Git SoT / `git diff` truth audits; **`cap-harvest`** (`Curator`) runs asynchronously **only** over seals with staged lesson notes or `lesson_signal: true` (`governance/harvest-protocol.md` + `scripts/lesson_store.py`).
   - Run **`py -3 -B scripts/lesson_store.py audit --store docs/knowledge/lessons.json`** during closeout to surface any unscored active lessons (`+0/-0`) or harmful-net review candidates (`harmful > helpful`) before sealing (do not fabricate `record-outcome` increments when a lesson wasn't actually exercised).

### Pillar C — Multi-AI Integration, Live Snapshot Sync & deterministic script Verification
- **Recompile saved views before closing:** Run `py -3 -B scripts/compile_mission_control.py --root .` (or `deployment_gate.py --mode pre-push --fix`) **after the final commit or amend** whenever commits land so `continuity/views/mission-control-snapshot.json` matches `HEAD`'s `anchored_sha` (compiling *before* an amend leaves `anchored_sha` stale and blocks pre-push).
- Verify `AGENTS.md` + `manifest.yaml` use `${VAR_NAME}` placeholders only and pass `py -3 -B scripts/verify_move_contracts.py --root . --strict` + `py -3 -B scripts/compile_mission_control.py --root . --verify`.

### Pillar D — Projection & External Mirror (Optional / `scriba`)
- Delegate external projection deltas (e.g., Notion) to **`scriba`**, or emit `Sync-Needed: <target>` when offline. Never mirror `private-vault` or Tier-2 data.

---

## 3. Completion Receipt & 3-Way User Choice

End every production closeout with a **Checkpoint Receipt** (`Task`, `Achieved`, `Missing`, `Critical Issues`, `Git`, `Local Continuity`, `Quarantine Seal`, `VNV Gate`, `Next Session`, `Safe-to-Archive Verdict`) and present the **3-Way User Choice** in plain language (never instruct the user to run raw `.py` commands):
1. **Archive / close the session**
2. **Stay in session**
3. **Resume in a fresh session** (present the plain-language copy-paste resume prompt inside a fenced `` ```markdown `` code block for one-click mouseover copying — never a `>` blockquote)

### Mandatory End-of-Session Closing Banner (Final Block)
Always place one of these banners as the **very last block** of the closing reply (after the summary and copy-paste resume prompt) so the user never has to guess whether the session is closed:

```markdown
---
### ✅ SESSION CLOSED — SAFE TO ARCHIVE (`S-XXX`)
- **Status:** Closed & handed off (`HANDOFF_S-XXX_...md` + `continuity/quarantine/S-XXX.json`)
- **Safe to Archive:** **YES** — you can close and archive this chat now.
```

If any check failed or a closeout step is incomplete, emit instead:

```markdown
---
### ⚠️ SESSION NOT CLOSED — DO NOT ARCHIVE YET
- **Blocker:** <exact missing check, uncommitted change, or unresolved hold>
```
