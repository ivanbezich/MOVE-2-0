# MOVE Common — Constitutional Rules (`C:\src\move\`)

**Version:** `2.1.0`  
**Privacy Tier:** `tier-0-public` (stateless MOVE Common governance, contracts, schemas, capabilities, and continuity records)

## Constitutional Rules

1. **One Active Workspace Per Session:** Strictly one active workspace per session. Zero cross-workspace `profile/` merging or symlinks. Missing destination = stop, never fall back elsewhere.
2. **Write Boundaries:**
   - `profile_write: approval_required` — Human-approved writes only. Session output never silently becomes memory.
   - `workbench_write: autonomous` — Autonomous scratchpad and output writes under `workbench/{inbox,active,outputs}/`.
3. **Zero Nested `.git` Directories:** All MOVE 2.0 repos under `<SRC_ROOT>` (`C:\src\` on Windows; `~/src/` on Unix) are independent sibling repositories with zero nested `.git` directories.
4. **Zero `personal-intelligence` Dependency:** `C:\src\move\` has zero `personal-intelligence` dependency, path reference, or runtime import.
5. **Harness-Owned Model Routing (`009` & `P-02`):** Active harness decides model routing. **NO `config/routing.yaml`** in `C:\src\move\`. MOVE prescribes no model, provider, selection order, or fallback chain.
6. **Tier-1 Endpoint Bans:** `tier-1-personal-private` data is strictly barred from AutoClaw and free/logging endpoints.
7. **Tier-2 Secret Hygiene:** Secrets are never stored in Git or `workspace.yaml`. Use `${VAR_NAME}` placeholders only (e.g., `${MOVE_PERSONAL_ENV_PATH}`).
8. **GALILEO Research Routing (`006`):** All research and deep dives route through GALILEO under the 3-permission boundary (`return_report`, `file_approved_finding`, `adopt_as_authoritative`).
9. **Interactive Next-Step Options:** When recommending next steps or asking for a decision (including `Yes` / `No` / `Other`), always show **numbered options** in text **and** use the harness's clickable choice UI when available (e.g., `ask_question`). Do not duplicate numbering or `Other` inside the tool payload if the UI adds them.
10. **Proactive Session Hygiene (Checkpoint vs. Close):** Do not wait for the user to ask when to checkpoint or close. Surface one short recommendation banner with clickable options (`Checkpoint` / `Close + Handoff` / `Stay`) whenever observable signals fire — never close, commit, or write `profile/` silently:
    - **Checkpoint** (stay in session; snapshot/commit first): a bounded milestone just landed before a risky/multi-file next step, migration, refactor, or subagent fan-out.
    - **Close + Handoff** (`session-closeout-sync` or `governance/everyday-continuity.md`): a milestone is committed/verified and the topic is pivoting; **2+ distinct `OI-*` topics** or heavy context (long thread, truncated tool outputs, compaction risk); switching active workspace or privacy tier (`LAW-01` / `LAW-06`); or crossing a `DEC-06` builder → fresh-reviewer boundary. When closing, **the active agent runs** the `HARVEST` missed-topic check (`MC-TOPIC-01`) and `py -3 -B scripts/verify_move_contracts.py --root . --strict` **before** running `py -3 -B scripts/mc_handoff.py` itself to emit the next auto-numbered `HANDOFF_S-XXX_*.md`, write the Stage 3.5 Quarantine Exit-Seal (`continuity/quarantine/<session-id>.json`), and update `continuity/pickup.yaml` so any harness (`agy`, `codex`, `hermes`) resumes cleanly — deferring full 5-question Harvest to async/on-demand `cap-harvest` runs grounded in the session diff. Never tell the user to run `.py` scripts manually or put raw `.py` commands in `Next action` / resume prompts (present a plain-language summary, Safe-to-Archive verdict, and plain-language copy-paste resume prompt instead).
11. **Fast-Track vs. Governed Proportionality:** Localized `<= 5`-file, reversible patches touching zero 5 Red Lines (no secrets, no cross-workspace/privacy boundary changes, no schema/contract breaks, no external spend/push, no core governance rewrites) may execute under `execution_mode: "fast-track"` without a Gate-2 Blueprint. All other production work follows `execution_mode: "governed"` (5 Red Lines + `DEC-06`).

## Resuming Mission Control in MOVE Common

1. After check-in, **the active agent runs** `py -3 -B scripts/compile_mission_control.py --root . --pickup` from the checkout root on Windows. Elsewhere use `python3 -B scripts/compile_mission_control.py --root . --pickup`. Report the result or the failure. If unavailable, use the [pickup index](continuity/pickup.yaml) manually and mark freshness unknown.
2. Follow the current handoff in that index. Use its `scope`, `decisions_due` and `return_point` for the conversation. Cross-check [technical state](continuity/current-state.yaml) for constraints. A permitted activity is not the conversation's next step. Hold conflicting actions. No authority transfers.
3. Brief only on this scope. Cite the current check, remaining holds, evidence gaps, decisions due and return point. Omit unrelated backlog and approval counts. Historical comparisons cannot establish present dashboard status. A queue flag alone requires no vote. Check relevant items, events and receipts before recommending action.
