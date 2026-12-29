---
name: session-handoff
capability_id: cap-session-handoff
description: >-
  User-driven context transfer skill that inserts a verified handoff briefing into a fresh session or bot, with a mandatory user check-in before any work proceeds and an optional Two-Way return contract.
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: context-transfer
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-11-30"
  source_agent: ivan-bezich
  source_tool: skill_manage
  context: context-transfer
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
tags: ['session-handoff', 'handoff', 'context-transfer', 'session-handoff', 'fresh-context', 'user-driven']
related_skills: []
---

# session-handoff — User-Driven Context Transfer Skill

**Invocable via:** `/session-handoff` or natural-language triggers.

## What this replaces

Manual steps you currently do by hand:
- Ask for a handoff briefing
- Verify artifacts produced so far are saved and available
- Paste context into a fresh session or bot

This skill produces the verified briefing as an artifact so you can insert it into a new session without copy-pasting context fragments. It is **not** `delegate_task` or background delegation — the receiving session is one you interact with directly.

## Core Signature / Slots

| Slot | Required | Description |
|------|----------|-------------|
| `target` | Yes | `new session` or `<bot-name>` — where the handoff is inserted |
| `instructions` | Yes | Handoff briefing synthesized from the active conversation |
| `input` | No | Artifacts, file references, or repo paths to carry forward |
| `bring_back` | No | Return contract — if present, the receiving session must deliver stamped output back to the parent session (or produce handoff payload-back instructions) |

## Execution Flow

### Phase 1 — Briefing & Pre-Flight Gate (this session)

1. The active harness reads the active conversation and auto-fills `{target, instructions, input, bring_back}`.
2. Verifies artifacts produced so far are saved and available (file references, not live in-memory state).
3. Presents a **Contract Verification Card**:
   - **One-Way:** no `bring_back` — fire-and-forget context transfer
   - **Two-Way:** `bring_back` present — receiving session must deliver stamped output back to parent
4. **Hard stop:** waits for your confirmation or edits before anything is written.

### Phase 2 — Insert into Target Session (user-driven fresh context)

1. The handoff package is written as an artifact you place into the target fresh session.
2. **Present Booting Prompt on Screen:** Immediately after creating the handoff artifact, display a ready-to-copy booting prompt directly in chat so you can paste it into the new session without opening or summarizing the file manually. Include the same `Captain | Domain Lead (role_kind) | Mode | Scope` header and `Turn-1 Entry Gate (READ-ONLY)` block used by `scripts/mc_boot.py` so the receiving session never jumps into edits before check-in.
3. **User check-in guardrail:** as soon as the new session starts, it **must pause and check in with you before continuing**. You get a chance to:
   - Modify behavior
   - Adjust tone/soul
   - Tweak the payload
3. Nothing auto-executes. You control what runs in the new session.

### Phase 3 — Return (Two-Way only, when `bring_back` is present)

- The receiving session delivers stamped output back to the parent session, **or** produces the handoff payload-back instructions so you can return it.
- Injection mechanism back into parent session: **TBD** — depends on available cross-session tooling (see Limitations below).

## Guardrails

- **User-driven, not delegation:** This is context insertion into a session you interact with — never `delegate_task` or background agent work.
- **Mandatory user check-in:** every fresh target session must pause and check in with you before any handoff work proceeds.
- **No silent execution:** nothing runs until you confirm the Contract Verification Card and the new-session check-in.
- **No writes, registry edits, or commits** until explicit HITL approval (this gate).

## Limitations (honest)

- I can write the SKILL.md and handoff artifacts to disk, but I **cannot** directly inject text into another active harness session or a different bot's chat from this session. Getting the handoff package into the target session is a step that currently requires your action (paste, attach, or otherwise provide the artifact).
- Cross-session injection back to the parent session (Phase 3) is **TBD** — no confirmed tooling exists yet for automated injection.

## TBD Behaviors (co-defined with you)

- Exact handoff baton serialization format
- How the new session is launched/invoked
- Stamp format for returned output
- Injection mechanism back into parent session
- User check-in UI/format in the receiving session

## Provenance

- Origin: User blueprint via active harness (requirements from Ivan: user-driven fresh context, mandatory check-in, Two-Way return contract, no delegation)
- Author: ivan-bezich
