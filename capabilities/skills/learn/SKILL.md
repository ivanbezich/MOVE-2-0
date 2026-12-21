---
name: learn
capability_id: cap-learn
description: >-
  /learn <topic>: learn about a topic by researching it through GALILEO,
  recording findings to the workspace knowledge index, and handing a bounded
  summary back to the user. Research execution is delegated to GALILEO;
  this skill never performs independent research or writes to canonical
  continuity/governance/profile records.
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: [windows]
domain: learning
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-12-15"
  source_agent: hermes
  source_tool: skill_manage
  context: move-global-learn-skill
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
tags: ['learn', 'learning', 'knowledge', 'galileo', 'research']
related_skills: ['galileo', 'import-skill']
---

# /learn — Learn a Topic Through GALILEO

## Purpose
`/learn <topic>` teaches Hermes about a topic. It commissions GALILEO
(`cap-galileo`, `return_report` permission) to run a bounded,
source-backed investigation, records the findings to the workspace
knowledge index (`workbench/active/galileo-index.json` for tier-0-public
workspaces), and returns a bounded summary plus a continuation-receipt to
the user.

This skill coordinates the learn request; GALILEO performs the research.
Never runs independent research, never writes to `continuity/`,
`governance/`, or `profile/` directly.

## When to Use
- You want Hermes to come up to speed on a topic before acting on it.
- You have a URL, doc, or subject and want a sourced summary stored for
  later sessions.
- You need a research trail indexed so future `/learn` or GALILEO runs can
  reference it.

Do not use for Tier-1 personal/private data; this skill is tier-0-public
only.

## How It Works
1. Accept `<topic>` (or a URL/document path) as input.
2. Validate the topic is non-empty and Tier-0 appropriate (no secrets,
   PII, or credentials).
3. Commission GALILEO with `return_report`: objective = topic,
   `allowed_sources` = [`web_reference`, `repo_doc`, `gdrive_file`] as
   authorized, write target = `workbench/active/galileo-index.json`.
4. GALILEO returns a `continuation-receipt` / `citation-packet` and
   updates the index.
5. Present a bounded summary to the user with citations and the receipt id.

## Boundaries
- Research executes exclusively through GALILEO (006 3-permission
  boundary). This skill does not search the web itself.
- Zero writes to `continuity/`, `governance/`, or `profile/`. Index writes
  go to the active workspace only (`workbench/active/`).
- `profile_write: approval_required` — nothing here silently becomes
  memory.
- Zero personal-intelligence dependency.

## R0 Verification
- `python "C:\src\move\scripts\verify_move_contracts.py" --root
  "C:\src\move" --strict` passes.
- Registry entry `cap-learn` present in
  `capabilities/registry.yaml`.
- Skill file present at both
  `capabilities/skills/learn/SKILL.md` and
  `.hermes/skills/learn/SKILL.md`.
