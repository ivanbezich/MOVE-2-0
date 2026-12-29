---
name: project-dashboard
capability_id: cap-project-dashboard
description: "Quick read-only dashboard for MOVE projects showing status, holds, WIP warnings, closure caveats, dependency health, and top next topics."
version: "0.1.1"
author: ivan-bezich
license: MIT
platforms: ['windows', 'linux', 'macos']
domain: mission-control-visibility
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: antigravity
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-12-21"
  source_agent: ollama-local+antigravity
  source_tool: implementation-guard
  context: oi-backlog-intake-and-triage
  imported_from: null
compatible_participants:
  - hermes
  - antigravity
  - codex
  - chatgpt
  - ollama-local
  - ivan-bezich
metadata:
  hermes:
    tags: ['project-dashboard', 'mission-control', 'pending-ranker', 'dependencies', 'bootstrap']
    related_skills: ['davinci', 'subsystem-manager', 'workspace-resource-query']
---

# MOVE Project Dashboard (`cap-project-dashboard`)

Quick, **strictly read-only** on-screen dashboard for checking current workspace health and the top dependency-ranked next topic during MOVE Common or project-bootstrapping sessions.

## When to Use
- Peeking at current status, holds, WIP load, and closure caveats mid-session.
- Asking *"What is the best next topic to work on?"* with full upstream eligibility and downstream unblock evaluation.
- Reviewing a bootstrapped `project`, `organization`, or `user` workspace (`--root <WORKSPACE_ROOT>`) without modifying any file.
- Answering `"multitask"` requests when no tasks are named yet: pair ranked items into 2–3 non-overlapping combos and hand off the user's selected combo to **`cap-parallel-teamwork`** for supply check and execution.

## Deterministic Command (Zero File Writes)

Run from `C:\src\move` (Windows) or `python3 -B` on Unix/macOS:

```powershell
# Markdown on-screen dashboard (default, top 5 ranked actionable topics)
py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --dashboard --top 5

# Target a bootstrapped project workspace
py -3 -B scripts/compile_mission_control.py --root "<WORKSPACE_ROOT>" --dashboard --top 5

# Structured JSON payload (for rich inline UI cards or programmatic inspection)
py -3 -B scripts/compile_mission_control.py --root "<WORKSPACE_ROOT>" --dashboard --dashboard-format json --top 5
```

> **Note:** `--dashboard` evaluates live from local Git SoT (`continuity/items/*.yaml`, `continuity/current-state.yaml`, optional `continuity/pickup.yaml`) and **never writes or compiles files**. After selecting a ranked `OI-*` item to pull, run `py -3 -B scripts/mc_boot.py --item <OI-ID>` for its continuation packet.

## How Recommendations Are Ranked (`scripts/mission_control_ranker.py`)

1. **Upstream Eligibility Gate:** Only `ready` / `backlog` items whose `depends_on` prerequisites are all `done` (and not `HALTED` or cycle-affected) enter `ranked_queue`. Blocked dependents appear under **Waiting on Upstream** with their exact blockers and actionable `root_unblockers`.
2. **Downstream → Upstream Inheritance:** A lower-priority prerequisite automatically inherits the highest `effective_priority` and earliest verified `effective_due_at` of any unfinished downstream item depending on it.
3. **5 Strict Priority Bands (Zero Priority Inversion):**
   - `B0-pinned` (`pinned_rank` manual override)
   - `B1-critical` (`P0-critical`, `consequence_of_waiting: irreversible`, or verified `effective_due_at <= 7d`)
   - `B2-high` (`P1-high` or `consequence_of_waiting: high`)
   - `B3-medium` (`P2-medium`)
   - `B4-low` (`P3-low`)
4. **Within-Band Leverage:** Priority-weighted downstream unblock count → quick-win `appetite` (`xs`/`s` > `xl`) → lane readiness (`ready` > `backlog`, `AWAITING_GATE_*`). Every row prints human-readable `reasons[]`.
5. **Anti-Starvation Without Fake Deadlines:** Long-idle items surface in **Stale Alerts** (`age_days >= 30`) as prompts to re-prioritize, shrink, or park in S.E.E.D.—never silently promoted across bands.

## Presentation & Harness Portability
- **Default across all harnesses** (Antigravity, Hermes, Codex, CLI): Display the Markdown table output directly, highlighting any **Holds & Health Alerts** before the **Next Recommended Topics**.
- **Optional rich UI:** Harnesses supporting inline visual widgets may render the `--dashboard-format json` payload as a compact card, while preserving every hold, caveat, and `reasons[]` label verbatim.

## Hard Guardrails
- **Strictly Read-Only:** Never edits `continuity/`, `profile/`, or `capabilities/`; never auto-claims leases or approves gates.
- **One Active Workspace:** Query only the active `--root` workspace; never merge private project names into `tier-0-public` outputs.
- **No Authority Transfer:** A top-ranked item is an advisory recommendation, not an execution grant. Respect all pickup holds and `HALTED` gates.
- **Model Neutral:** Zero model/provider routing; deterministic Python deterministic script only.
