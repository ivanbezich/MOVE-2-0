---
name: session-start
capability_id: cap-session-start
description: "Starts a MOVE session: pickup, Sync-Tower, AI Bus intake."
version: "0.2.0"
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

## The 5-step sequence (+ Auto-Bind & Greeting Rule)

| Step | Command | Output |
|------|---------|--------|
| 1. Compile Mission Control & Claim Session | `py -3 -B scripts/mission_control_handoff.py --root . --init --harness <active-harness> --mode writer --handoff-ref <active-handoff-path>` | Atomically reserves a unique `S-XXX` in `<common_root>/continuity/.mc-local/active-sessions/<S-XXX>.json` (prevents concurrent `S-XXX` collisions across checkouts and linked worktrees); pass `--session-id <S-XXX>` at closeout |
| | `py -3 -B scripts/compile_mission_control.py --root . --pickup` | `continuity/views/mission-control-snapshot.json`, current session ID, gate status, open flags |
| | `py -3 -B scripts/compile_mission_control.py --root . --dashboard --top 5` | Top 5 ranked next topics, active holds, WIP warnings, dependency health (read-only, no writes) |
| | `py -3 -B scripts/session_banner.py --harness <active-harness>` | On-screen session banner: live `ACTIVE SESSIONS`, default speaker, last recorded harness, active/expired leases, two-deck ranked topics, active milestone(s), Rule 13 routing hints, and holds (read-only, no writes) |
| 2. Load Handoff & State | Read `continuity/pickup.yaml`, active `HANDOFF_S-XXX_*.md`, `continuity/current-state.yaml` | Scope, decisions due, remaining holds, evidence gaps, return point |
| 3. Ensure Sync-Tower | `py -3 -B scripts/sync_tower.py ensure` | Clickable link (never in backticks): [Open Sync-Tower](http://127.0.0.1:8787) (or [Sync-Tower dev](http://127.0.0.1:5173)) |
| 4. AI Bus Quick Peek | `py -3 -B scripts/ai_bus.py intake-check --workspace-descriptor workspaces/descriptors/<your-workspace>.yaml --write-status continuity/views/ai-bus-intake-status.json --ttl-seconds 300 --allow-unconfigured` *(use an existing descriptor in `workspaces/descriptors/`, e.g. `ivan-bezich.yaml`, `move-infra.yaml`, or `opusmorph.yaml`)* | Single AI Bus status line: pending remote count, local staged count, or `unconfigured` |
| 5. Live Supply Check — Q1/Q2/Q3 *(mandatory — anti-harness-lock)* | Inspect all three active transport layers from `governance/inter-agent-protocol.md` (zero local A2A HTTP ports): **(Q1 LLM offload)** `ollama_status` MCP / `py -3 -B scripts/mission_control_router.py --boot-summary --register <workspace>/resources.json` (`local_owned -> always_free -> free -> paid`); **(Q2 peer harnesses)** check `config/manifests/*.yaml` + `PATH` for external peers (`hermes`, `codex`, `agy` — skip self-recursion unless isolated via `--app-data-dir`) and probe `py -3 -B scripts/acp_host.py probe --harness hermes --timeout 15` when reachable; **(Q3 async postal)** note MOVE Async AI Bus (`scripts/ai_bus.py`, `LocalTransport` / `02_Outbox/` / `03_Inbox/`) readiness for external web-chat participants (`gemini-web`, etc.) — `tier-0-public` only, never blocking. Mark unreachable nodes `offline`. | Concise 3-layer supply snapshot: Q1 reachable/offline LLM nodes, Q2 peer harnesses (`acp_stdio` / `cli_exec`), Q3 AI Bus async postal readiness (abstract tiers only — no hardcoded model prescriptions in MOVE Common) |
| 6. Identity Greeting, Priority Matrix, Multitask/Multi-Model Combos & Deferred Routing *(mandatory)* | Greet strictly as the active harness first, show live status + clickable Sync-Tower link + Priority Matrix + 3-layer Live Supply snapshot (Q1/Q2/Q3), and **always present 2–3 concrete multitask + multi-model combinations** (strictly disjoint file sets or read-only lenses, spread across reachable Q1 `local_owned`/`always_free`/`free`/`paid` nodes, Q2 peer harnesses like `hermes acp` / `codex exec` for isolated multi-turn slices or cross-family reviews, and an optional Q3 async AI Bus Outbox envelope for `gemini-web` when critique/research benefits) alongside a single-track option — **never default to single-track harness-native options alone when multi-node supply is reachable**. Wait for the user's pick before binding any lead. On task arrival, apply `AGENTS.md` Rule 13's **Task-Arrival Routing Gate**: stay as bare `harness` *only* for quick read-only questions, `/aside`, or tiny `<= 2`-file typo/doc edits; on all other tasks (handoff-resume, reviews, Gate-4 closeout, deployment checks, or multi-step work), **load the required lead's `SKILL.md` first** before announcing the role. | Default speaker greeting + status + 3-layer supply (Q1/Q2/Q3) + 2–3 multitask/multi-model combos + 1-line stamp: `[Speaking: <harness> · Lead: none (awaiting task) \| Deck: <none\|deck> \| Milestone: <MXX\|none>]` |

### Identity & Greeting Rule (Always On)
- **Default speaker at session init:** By default, the user is talking to the **active harness** (`Antigravity`, `Hermes`, or `Codex`). Always open with a brief greeting naming yourself clearly as the harness.
- **Role-entry announcement:** Whenever a lead or specialist enters (**DAVINCI**, **AI Systems Engineer**, **Business & Org Architect**, **Solution Architect**, **GALILEO**, etc.), explicitly greet/announce who just stepped in.
- **Ongoing reminder:** Repeat the compact 1-line `[Speaking: <harness> · Lead: <role> | Deck: <deck> | Milestone: <MXX>]` line whenever a role enters, changes, or pulls a new topic so the user never has to ask who is speaking.

Report local staging separately. For AI Bus errors or missing configuration, report the remote count as unknown. Ignore numeric placeholders when `pending_remote_known` is false or `status` differs from `ok`. Label cached successful counts.

## Reuse rule

Per davinci's contract: if the active harness already ran this sequence, **reuse that output instead of re-reading**. Do not re-run mid-session.

## Execution mode

`execution_mode: "fast-track"` — localized (<= 5 files: this `SKILL.md`), reversible (deletable), touches zero 5 Red Lines (no profile writes, no secrets, no external push, no gate changes).

## Next step

`session-start` greets strictly as the active harness, prints status + clickable Sync-Tower link + Priority Matrix + live model-supply snapshot + **2–3 concrete multitask/multi-model combinations** (plus a single-track option), and leaves lead binding **unassigned until a topic, item, or task is addressed**. Once the user picks a task, apply `AGENTS.md` Rule 13's **Task-Arrival Routing Gate**: stay as bare `harness` *only* for quick read-only questions, `/aside`, or tiny `<= 2`-file typo/doc edits; for everything else, **read the required lead's `SKILL.md`** (`cap-davinci` + domain lead for multi-step/handoff/closeout work) before claiming that role in the stamp, and map each phase's tasks to the lowest-cost capable model/scope (`local_owned -> always_free -> free -> paid`).
