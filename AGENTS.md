# MOVE Common — Constitutional Rules (`C:\src\move\`)

**Version:** `2.0.0-alpha.1`  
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

## Resuming Mission Control in MOVE Common

1. After check-in, run `py -3 -B scripts/compile_mission_control.py --root . --pickup` from the checkout root on Windows. Elsewhere use `python3 -B scripts/compile_mission_control.py --root . --pickup`. Report the result or the failure. If unavailable, use the [pickup index](continuity/pickup.yaml) manually and mark freshness unknown.
2. Follow the current handoff in that index. Use its `scope`, `decisions_due` and `return_point` for the conversation. Cross-check [technical state](continuity/current-state.yaml) for constraints. A permitted activity is not the conversation's next step. Hold conflicting actions. No authority transfers.
3. Brief only on this scope. Cite the current check, remaining holds, evidence gaps, decisions due and return point. Omit unrelated backlog and approval counts. Historical comparisons cannot establish present dashboard status. A queue flag alone requires no vote. Check relevant items, events and receipts before recommending action.
