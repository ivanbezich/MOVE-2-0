# MOVE Common — Constitutional Rules (`C:\src\move\`)

**Version:** `2.1.0`  
**Privacy Tier:** `tier-0-public` (stateless MOVE Common governance, contracts, schemas, capabilities, and continuity records)

> **Delegation Pre-Flight (Always-On):** For `compression`, `triage`, `drafting`, `bulk_synthesis`, or `deep_reasoning`, call **`mcp-delegation-router:delegate_task`** first (`tier-0-public`: `local_owned -> always_free -> free -> payg_always_free -> paid`; `tier-1-*`: local/ZDR only) — **use free/local models whenever delegating costs less than running inline or spawning a paid worker.** Whenever a `paid` model runs a non-coding scope, record a 1-line `cost_justification` (e.g. `delegation_overhead_higher`, `needs_tool_loop`, `free_supply_offline`).

## Constitutional Rules

1. **One Active Workspace Per Session:** Strictly one active workspace per session. Zero cross-workspace `profile/` merging or symlinks. Missing destination = stop, never fall back elsewhere.
2. **Write Boundaries:** `profile_write: approval_required` (human-approved only; session output never silently becomes memory). `workbench_write: autonomous` (`workbench/{inbox,active,outputs}/`).
3. **Zero Nested `.git` Directories:** All MOVE 2.0 repos under `<SRC_ROOT>` (`C:\src\` / `~/src/`) are independent sibling repos.
4. **Zero `personal-intelligence` Dependency:** `C:\src\move\` has zero `personal-intelligence` dependency, path reference, or runtime import.
5. **Harness-Owned Model Routing & Privacy-First Compute Routing:** Active harness decides model routing. **NO `config/routing.yaml`** in `C:\src\move\`.
6. **Tier-1 Endpoint Bans:** `tier-1-personal-private` data is strictly barred from AutoClaw and free/logging endpoints.
7. **Tier-2 Secret Hygiene:** Secrets are never stored in Git or `workspace.yaml`. Use `${VAR_NAME}` placeholders only.
8. **GALILEO Research Routing (Research Authority Boundary — Non-Negotiable):** **ALL** research, deep dives, source comparisons, and discovery briefs route through **GALILEO (`cap-galileo`)** under the 3-permission boundary (`return_report`, `file_approved_finding`, `adopt_as_authoritative`). Read `capabilities/skills/galileo/SKILL.md` first — **zero ad-hoc non-GALILEO research subagents**.
9. **MOVE Communication Standard:** For multiple-choice prompts, next steps, and `Yes`/`No`/`Other` decisions, show **numbered options** in text and use the harness choice UI (`ask_question`) when available, including **`Help me understand`** (`capabilities/skills/help-me-understand/SKILL.md`). On multi-session resume, lead with one plain-language line separating **Core Deliverable Status** from **Optional Verification**. In chat prose, use plain-language names from `governance/plain-language-glossary.yaml` instead of bare governance codes.
10. **Proactive Session Hygiene (Checkpoint vs. Close):** Surface one short recommendation banner (`Checkpoint` / `Close + Handoff` / `Stay`) when a milestone lands before a risky step, when pivoting, on 2+ distinct `OI-*` topics / heavy context, on workspace/tier switch, or across an Independent Implementation Review boundary. Never close, commit, or write `profile/` silently. On close, run `HARVEST` missed-topic check + `verify_move_contracts.py --root . --strict` + `mission_control_handoff.py`, give a plain-language summary + copy-paste resume prompt, and end with `### ✅ SESSION CLOSED — SAFE TO ARCHIVE (S-XXX)` (or `### ⚠️ SESSION NOT CLOSED — DO NOT ARCHIVE YET`).
11. **Fast-Track vs. Governed Proportionality:** Localized `<= 5`-file, reversible patches touching zero 5 Red Lines (no secrets, no cross-workspace/privacy boundary changes, no schema/contract breaks, no external spend/push, no core governance rewrites) may use `execution_mode: "fast-track"`. All other production work uses `execution_mode: "governed"` (5 Red Lines + Independent Implementation Review).
12. **Due Diligence, Spike & Operationalization Gate:** Before recommending or authoring any non-trivial change/skill/component, check current external practice (or stamp `UNVERIFIED — EXTERNAL RESEARCH SKIPPED`), run a bounded empirical spike test, and enforce **No Shelfware** (declare callers, wire into live entrypoints, pass a smoke check).
13. **Lead-Routing Pre-Check & Task-Arrival Routing Gate:** Stay as bare `harness` only for initial greeting, quick read-only questions / `/aside`, or tiny `<= 2`-file reversible typo/doc edits. On every other task (handoff resume, reviews, Gate-4 closeout, runtime checks, `concept-ideation`, `author-skill`, C.O.R.E. phases), **actually read the required lead's `SKILL.md`** (`cap-davinci` for multi-step/cross-domain/closeout + the relevant domain lead) before putting it in `[Speaking: <harness> · Lead: ... | Deck: ... | Milestone: ...]`.
14. **Bind / Spike / Define-First & Friction Critique Loop:** On every non-trivial task, pick one method path from [docs/operational/workflow-menu.md](docs/operational/workflow-menu.md) (**BIND** existing workflow + Must-Load Inputs, **SPIKE** bounded 6-line Experiment Contract for novel work under Rule of Three, or **DEFINE-FIRST** Blueprint for high-blast-radius changes) and log a 3-line Planned-vs-Actual Method Trace at closeout. Whenever the Principal or an agent flags a **friction, rule miss, or proposed rule**, run the **Friction Critique Loop** before patching: (1) critique the literal premise, (2) split root cause (missing workflow vs. skipped input vs. ritual fatigue vs. flawed assumption), (3) propose the minimal proportional fix, and (4) surface hidden gaps.

## On-Demand Operational Conventions (`docs/operational/`)

Load only when relevant — full text moved verbatim to keep always-on context lean:
- **Oracle Cloud Ollama fallback (`oracle-ollama-arm-01`):** [docs/operational/ollama-fallback.md](docs/operational/ollama-fallback.md)
- **Delegation Scope Policy & Visibility Table (mandatory on every non-trivial task):** [docs/operational/delegation-scope.md](docs/operational/delegation-scope.md)
- **Internal Naming Standard (`1.0.0`):** [docs/operational/internal-naming.md](docs/operational/internal-naming.md)
- **Lightweight Side-Delegation (`cap-aside` / `/aside`):** [docs/operational/aside.md](docs/operational/aside.md)
- **Resuming Mission Control (`/session-start`):** [docs/operational/mission-control.md](docs/operational/mission-control.md)
- **Cross-Harness Clickable Artifact Links (`scripts/artifact_links.py`):** [docs/operational/artifact-links.md](docs/operational/artifact-links.md)
- **1-Screen Workflow Menu (`Bind / Spike / Define-First`, Experiment Contract, Method Trace):** [docs/operational/workflow-menu.md](docs/operational/workflow-menu.md)
