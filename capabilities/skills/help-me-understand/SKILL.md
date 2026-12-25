---
name: help-me-understand
capability_id: cap-help-me-understand
description: >-
  Pauses an in-flight task to deliver a jargon-free, user-friendly big-picture snapshot (why we are doing this, where we stand, and what the current choice means, using a simple analogy when helpful) before re-presenting the pending decision. Use when invoked manually or when the user selects "Help me understand" in a decision prompt.
version: "1.0.0"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: human-communication
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-12-23"
  source_agent: antigravity
  source_tool: author-skill
  context: move-communication-standard
  imported_from: null
compatible_participants:
  - antigravity
  - hermes
  - codex
  - ivan-bezich
tags: ['help-me-understand', 'communication-standard', 'orientation', 'plain-english', 'hitl']
related_skills: ['decision-interview', 'project-dashboard', 'session-handoff']
---

# Help Me Understand

## When to Use

Invoke whenever the user manually asks for a plain-English catch-up or selects **"Help me understand"** in an interactive decision prompt — especially after stepping away mid-session, multitasking, losing track of scope/purpose, or hitting a complex or overwhelming operation.

## Inputs

- Current in-flight session context, active task/scope, and any pending decision or question (read-only).
- Optional user focus (e.g., *"why are we touching this file?"* or *"explain the big picture"*).

## Execution Steps

1. **Freeze Action:** Do not execute edits, commands, commits, or state changes. Treat this as a pure orientation pause.
2. **Deliver a Plain-English Snapshot:** Explain the situation in simple, human language (avoid raw jargon, internal IDs, or long file lists unless essential), using a short everyday analogy when the operation is complex:
   - **Why we're doing this (Big Picture):** 1–2 sentences on the real-world goal and why it matters.
   - **Where we stand right now:** 1–2 sentences on what is already done and what is paused waiting on the user.
   - **What this step / choice actually means:** Plain-English explanation of the options and their practical trade-offs (or what happens next if no choice is pending).
3. **Resume Cleanly:** If a decision was pending before the pause, re-present the same decision using numbered options in text and the harness's clickable choice UI (keeping **"Help me understand"** available if they want to zoom in or out further). If invoked mid-work with no pending choice, offer clickable next steps (e.g., continue, adjust scope, or dig deeper into one part).

## Outputs

- A concise, jargon-free orientation snapshot (with analogy when helpful) in chat.
- Re-presented clickable decision widget or next-step options.

## Guardrails

- **Strictly read-only:** Never mutate files, `profile/`, Git state, or run side-effecting commands during this skill.
- **No condescension, no jargon walls:** Aim for crisp, executive-friendly clarity — short paragraphs or bullets that can be read in under 20 seconds.
- **No silent assumptions:** Never treat selecting *"Help me understand"* as approval to proceed.
