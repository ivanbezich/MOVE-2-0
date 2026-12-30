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
| | `py -3 -B scripts/compile_mission_control.py --root . --pickup` | `continuity/views/mission-control-snapshot.json`, current session ID, gate status, open flags (event-driven refresh; weighted `--dashboard` matrix is **not** dumped at boot — run `project-dashboard` on demand when the user asks for `"status"`) |
| | `py -3 -B scripts/session_banner.py --hud --harness <active-harness>` | Compact CLI HUD: live `ACTIVE SESSIONS`, owner/lead, git dirty/ahead state, Sync-Tower `:8787` + `dist/` freshness + clickable link, quarantine seals, `system_revision` drift, **1-line live Q1/Q2/Q3 `SUPPLY` endpoint probe (run once at startup)**, holds, fast-track modes, entry-point roles, and quick-help pointer (read-only, no writes; pass `--help-menu` for the full quick-help reference) |
| 2. Load Handoff & State | Read `continuity/pickup.yaml`, active `HANDOFF_S-XXX_*.md`, `continuity/current-state.yaml` | Scope, decisions due, remaining holds, evidence gaps, return point |
| 3. Ensure Sync-Tower | `py -3 -B scripts/sync_tower.py ensure` | Clickable link (never in backticks): [Open Sync-Tower](http://127.0.0.1:8787) (or [Sync-Tower dev](http://127.0.0.1:5173)) |
| 4. AI Bus Quick Peek | `py -3 -B scripts/ai_bus.py intake-check --workspace-descriptor workspaces/descriptors/<your-workspace>.yaml --write-status continuity/views/ai-bus-intake-status.json --ttl-seconds 300 --allow-unconfigured` *(use an existing descriptor in `workspaces/descriptors/`, e.g. `ivan-bezich.yaml`, `move-infra.yaml`, or `opusmorph.yaml`)* | Single AI Bus status line: pending remote count, local staged count, or `unconfigured` |
| 5. Live Supply Check — Q1/Q2/Q3 *(mandatory — anti-harness-lock)* | Inspect all three active transport layers from `governance/inter-agent-protocol.md` (zero local A2A HTTP ports): **(Q1 LLM offload)** `ollama_status` MCP / `py -3 -B scripts/mission_control_router.py --boot-summary --register <workspace>/resources.json` (`local_owned -> always_free -> free -> paid`); **(Q2 peer harnesses)** check `config/manifests/*.yaml` + `PATH` for external peers (`hermes`, `codex`, `agy` — skip self-recursion unless isolated via `--app-data-dir`) and probe `py -3 -B scripts/acp_host.py probe --harness hermes --timeout 15` when reachable; **(Q3 async postal)** note MOVE Async AI Bus (`scripts/ai_bus.py`, `LocalTransport` / `02_Outbox/` / `03_Inbox/`) readiness for external web-chat participants (`gemini-web`, etc.) — `tier-0-public` only, never blocking. Mark unreachable nodes `offline`. | Concise 3-layer supply snapshot: Q1 reachable/offline LLM nodes, Q2 peer harnesses (`acp_stdio` / `cli_exec`), Q3 AI Bus async postal readiness (abstract tiers only — no hardcoded model prescriptions in MOVE Common) |
| 6. Identity Greeting, CLI HUD & Deferred Routing *(mandatory)* | Greet strictly as the active harness first. In **Antigravity**, generate the interactive inline HTML HUD via `py -3 -B scripts/session_banner.py --hud --harness antigravity --format html`, save it to `<Artifact Directory Path>/move_hud.html` (`UserFacing: true, RequestFeedback: false`), and embed `<agent-embed src="file:///<Artifact Directory Path>/move_hud.html"></agent-embed>` so Roles/Modules/Modes support 1-click word-to-clipboard copy (`✓ Copied` feedback) + `↗` Sync-Tower links directly in chat. In **CLI / Hermes / Codex / fallback**, render the native-Markdown/ANSI HUD from `session_banner.py --hud --harness <active-harness>` directly in chat (**not** inside a ` ```text ` code block, so `[Open Sync-Tower](http://127.0.0.1:8787)` stays clickable and `> [!WARNING]` alerts render). Wait for the user's direction before binding any lead. **Do not dump the weighted Priority Matrix or 2–3 multitask combos on boot** — run `project-dashboard` (`compile_mission_control.py --dashboard --top 5`) **on demand** alongside the Sync-Tower link whenever the user asks for `"status"`. On task arrival, apply `AGENTS.md` Rule 13's **Task-Arrival Routing Gate**: stay as bare `harness` *only* for quick read-only questions, `/aside`, or tiny `<= 2`-file typo/doc edits; on all other tasks (handoff-resume, reviews, Gate-4 closeout, deployment checks, or multi-step work), **load the required lead's `SKILL.md` first** before announcing the role. | Default speaker greeting + interactive HTML HUD (Antigravity) or native-Markdown CLI HUD + 1-line stamp: `[Speaking: <harness> · Lead: none (awaiting task) \| Deck: — \| Milestone: <MXX\|none>]` |

### Identity & Greeting Rule (Always On)
- **Default speaker at session init:** By default, the user is talking to the **active harness** (`Antigravity`, `Hermes`, or `Codex`). Always open with a brief greeting naming yourself clearly as the harness.
- **Role-entry announcement:** Whenever a lead or specialist enters (**DAVINCI**, **AI Systems Engineer**, **Business & Org Architect**, **Solution Architect**, **GALILEO**, etc.), explicitly greet/announce who just stepped in.
- **Auto-rename Antigravity sessions:** In Antigravity (`agy`), once the session has a clear scope (and `S-XXX` ID if claimed), rename the calling conversation (`$env:ANTIGRAVITY_CONVERSATION_ID`) via the `conversations` skill to `<S-XXX> - <Short Clear Scope>` (never on greetings/empty chats; re-rename only on a primary scope pivot).
- **Ongoing reminder:** Repeat the compact 1-line `[Speaking: <harness> · Lead: <Plain-Language Role> | Deck: <deck> | Milestone: <Focus/Milestone>]` line on every iteration and whenever Lead, Deck, or Focus changes so the user always knows who is in charge.

Report local staging separately. For AI Bus errors or missing configuration, report the remote count as unknown. Ignore numeric placeholders when `pending_remote_known` is false or `status` differs from `ok`. Label cached successful counts.

## Reuse rule

Per davinci's contract: if the active harness already ran this sequence, **reuse that output instead of re-reading**. Do not re-run mid-session.

## Execution mode

`execution_mode: "fast-track"` — localized (<= 5 files: this `SKILL.md`), reversible (deletable), touches zero 5 Red Lines (no profile writes, no secrets, no external push, no gate changes).

## Next step

`session-start` greets strictly as the active harness, prints the compact CLI HUD (`session_banner.py --hud`) with clickable Sync-Tower link, critical commit/harvest/gate alerts, 1-line live Q1/Q2/Q3 supply, fast-track modes, and entry-point roles, and leaves lead binding **unassigned until a topic, item, or task is addressed**. Weighted priority ranking is deferred to on-demand `"status"` (`project-dashboard`) and kept fresh event-driven on tracker writes and `harvest`; `py -3 -B scripts/session_banner.py --help-menu` provides the quick command/mode/role reference without adding skill-catalog overhead. Once the user picks a task, apply `AGENTS.md` Rule 13's **Task-Arrival Routing Gate**: stay as bare `harness` *only* for quick read-only questions, `/aside`, or tiny `<= 2`-file typo/doc edits; for everything else, **read the required lead's `SKILL.md`** (`cap-davinci` + domain lead for multi-step/handoff/closeout work) before claiming that role in the stamp, and map each phase's tasks to the lowest-cost capable model/scope (`local_owned -> always_free -> free -> paid`).
