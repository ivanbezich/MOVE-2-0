---
name: checkpoint
capability_id: cap-checkpoint
description: >-
  Manages mid-run checkpoints (shadow Git snapshots) and rollback; distinct from MOVE contract verification (verify_move_contracts.py --strict) and session closeout.
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: checkpointing
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: hermes-agent
  created_at: "2026-11-30"
  source_agent: hermes-agent
  source_tool: skill_manage
  context: reconcile-antigravity-hermes-checkpoint-concepts
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
tags: ['checkpoint', 'hermes', 'antigravity', 'shadow-git', 'rollback', 'mid-run-snapshot']
related_skills: ['session-closeout-sync']
---

# Checkpoint (`/checkpoint`)

Mid-run undo / shadow snapshot skill for Hermes Agent, shareable with Antigravity via identical skill name (`/checkpoint`).

## Purpose

A **checkpoint** is a tactical snapshot taken *while work is actively moving forward*, usually right before an agent performs a risky or complex operation (editing multiple files, running a migration, patching several skills at once). It captures the exact filesystem state at that moment without ending the session. If the agent breaks something two steps later, you roll back to the checkpoint and try a different prompt.

## How it differs from related concepts

| Concept | Purpose | Scope | Reversibility | In your stack |
|---------|---------|-------|---------------|---------------|
| **Session Close** | End the working thread, finalize logs/memory | Conversation buffer, continuity state, receipts | Terminal | `session-closeout-sync` |
| **Checkpoint** | Mid-run recovery snapshot before risky ops | Filesystem state, Hermes shadow Git store | Reversible (`/rollback`) | This skill |
| **Baseline** | Verified known-good reference for drift comparison | Clean Git commit, pinned skill state | Reference standard | Human-set milestone |
| **MOVE Contract Gate** | Deterministic pre-commit contract check | `C:\src\move` and sibling repos before commit/push | Detection only | `python C:\src\move\scripts\verify_move_contracts.py --root "C:\src\move" --strict` |

Key distinction: a checkpoint is **iterative and reversible** — you keep working forward knowing you can rewind. A baseline is a **reference standard** you measure against. Session close is **terminal** — it ends the thread.

## Hermes mechanics

Hermes checkpoints are an opt-in safety net (`checkpoints: enabled: true` in `config.yaml`). Before Hermes modifies, patches, or deletes a file, it saves a snapshot to a hidden shadow Git repository inside `~/.hermes/`, leaving your project's actual `.git` folder untouched. You can inspect or restore them with `/rollback`.

Native Antigravity rewind points (`/rewind`, `/undo`) do **not** transfer into Hermes's shadow Git store during an import — they are separate systems.

## Shared skill name across Hermes + Antigravity

This SKILL.md is designed as a **single source of truth** linked into both tools:

- **Canonical location** (workspace, version-controlled, visible to agy): `<workspace-root>/capabilities/skills/checkpoint/SKILL.md`
- **Hermes link** (directory junction on Windows): `New-Item -ItemType Junction -Path "$env:USERPROFILE\.hermes\skills\checkpoint" -Target "<workspace-root>\capabilities\skills\checkpoint"`

Because Hermes registers slash commands from the `name:` field in YAML frontmatter, `name: checkpoint` makes `/checkpoint` work in both Hermes and Antigravity. Do not maintain two separate copies — Hermes logs `Ambiguous skill name` and silently skips duplicates during automated/cron runs.

Pin the skill in Hermes so the Curator doesn't alter or archive it:

```bash
hermes curator pin checkpoint
```

## Usage

```
/checkpoint list          # List available shadow-Git checkpoints
/checkpoint create [note] # Create a manual checkpoint before a risky operation
/checkpoint rollback <id> # Restore filesystem to checkpoint <id>
/checkpoint diff <id>     # Show what changed since checkpoint <id>
```

Bare `/checkpoint` loads the SKILL.md instructions into context first, then describe what you need on the next turn.

## When to invoke

Use `/checkpoint create` before:
- Multi-file edits or patches in a single session
- Running migrations or destructive operations
- Handing a build task to agy swarms or sub-agents

Do **not** use it as a substitute for `session-closeout-sync` (production milestone closeout) or `python C:\src\move\scripts\verify_move_contracts.py --root "C:\src\move" --strict` (deterministic contract gate). Checkpoints are mid-run safety nets; closeout is end-of-session certification.

## Pin & verify

After linking, verify in Hermes CLI: `hermes skills list` — confirm `checkpoint` appears once with no ambiguity warnings. In Antigravity: `/skills reload` (or fresh chat), then `/checkpoint`.

## Related: `session-closeout-sync`

`checkpoint` is **not** a substitute for `session-closeout-sync`. Use `checkpoint` mid-run to take shadow-Git snapshots before risky edits; use `session-closeout-sync` at session end to run the deterministic contract gate (`verify_move_contracts.py --strict`), commit/push with MOVE trailers, update `continuity/current-state.yaml`, and write the Checkpoint Receipt. They complement each other — snapshot during the build, certify at the close.
