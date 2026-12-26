---
name: session-start
capability_id: cap-session-start
description: "Starts a MOVE session: pickup, Sync-Tower, AI Bus intake."
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: session-management
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: hermes
maturity: draft
saying: "Mount once, pick up cleanly, run the loop."
compatible_participants: [hermes, antigravity, codex]
origin_project: move-2.1
provenance:
  created_by: hermes-agent
  source_agent: hermes-agent
  source_tool: author-skill
  context: move-2.1-session-init-formalization
  imported_from: null
metadata:
  hermes:
    tags: [session-start, session-init, mission-control, pickup, sync-tower, ai-bus]
    related_skills: [davinci, galileo, session-closeout-sync, harvest]
---

# session-start — MOVE 2.1 Session Initialization Protocol

Formalizes the **Resuming Mission Control in MOVE Common** sequence from `AGENTS.md` as a reusable, harness-agnostic skill. Runs once per new session/context window before loading orchestration skills (e.g., `/davinci`).

## Purpose

Mount one active workspace per session (MOVE Rule 1), refresh pickup state, load handoff & state, ensure Sync-Tower, and run the AI Bus intake peek — producing a consistent session brief before any work begins.

## When to Use

Trigger this skill at the start of every new session or context window on `C:\src\move` (or any MOVE workspace), before loading `/davinci` or any orchestrator skill, and after a checkpoint or handoff when resuming work.

## The 4-step sequence

| Step | Command | Output |
|------|---------|--------|
| 1. Compile Mission Control | `py -3 -B scripts/compile_mission_control.py --root . --pickup` | `continuity/views/mission-control-snapshot.json`, current session ID, gate status, open flags |
| 2. Load Handoff & State | Read `continuity/pickup.yaml`, active `HANDOFF_S-XXX_*.md`, `continuity/current-state.yaml` | Scope, decisions due, remaining holds, evidence gaps, return point |
| 3. Ensure Sync-Tower | `py -3 -B scripts/sync_tower.py ensure` | Live link `http://127.0.0.1:8787` (or `http://127.0.0.1:5173` dev mode) |
| 4. AI Bus Quick Peek | `py -3 -B scripts/ai_bus.py intake-check --workspace-descriptor workspaces/descriptors/<your-workspace>.yaml --write-status continuity/views/ai-bus-intake-status.json --ttl-seconds 300 --allow-unconfigured` *(use an existing descriptor in `workspaces/descriptors/`, e.g. `ivan-bezich.yaml`, `move-infra.yaml`, or `opusmorph.yaml`)* | Single AI Bus status line: pending remote count, local staged count, or `unconfigured` |
| 5. Active Routing Boot Banner *(optional)* | `py -3 -B scripts/mission_control_router.py --boot-summary --register <workspace>/resources.json` | 5-line 0-token summary of live supply (`local_owned -> always_free -> free -> paid`), coding harnesses, and delegate-first scopes |

Report local staging separately. For AI Bus errors or missing configuration, report the remote count as unknown. Ignore numeric placeholders when `pending_remote_known` is false or `status` differs from `ok`. Label cached successful counts.

## Reuse rule

Per davinci's contract: if the active harness already ran this sequence, **reuse that output instead of re-reading**. Do not re-run mid-session.

## Execution mode

`execution_mode: "fast-track"` — localized (<= 5 files: this `SKILL.md`), reversible (deletable), touches zero 5 Red Lines (no profile writes, no secrets, no external push, no gate changes).

## Next step

After running, load `/davinci` (or your chosen orchestrator) and state your goal. davinci will execute its internal loop autonomously and halt only at the 5 Red Lines.
