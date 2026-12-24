---
name: hermes-reconcile-sync
capability_id: cap-hermes-reconcile-sync
description: >-
  Use at the start of a Hermes session—or during periodic reconciliation—to pull latest Git state, inspect continuity/current-state.yaml, continuity/receipts/, and C:\src\users\<user>\workbench\, reconcile work done directly in Antigravity or other tools while Hermes was skipped, curate pending inbox proposals with Ivan, and mirror updates to Notion.
version: "0.2.0"
author: hermes-agent
license: MIT
platforms: ['windows']
domain: reconciliation
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: hermes-agent
  created_at: "2026-11-30"
  source_agent: hermes-agent
  source_tool: skill_manage
  context: hermes-wake-reconciliation
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
tags: ['hermes-reconcile-sync', 'reconcile', 'wake-sync', 'stateless']
related_skills: ['session-closeout-sync', 'core-gate-router', 'core-conceive-spark', 'scriba']
---

# Hermes Reconcile-on-Wake Sync

Ensures Hermes behaves as a stateless reconciler over shared MOVE 2.0 Git, `continuity/`, and Notion state rather than relying on private session history.

## Steps

1. **Enforce the Stateless-Cache Rule:**
   - Never treat Hermes's internal session history or profile memory as authoritative for open items or approved decisions.
2. **Pull & Inspect Ground Truth (`R0`):**
   - Run `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict`.
   - Run read-only AI Bus intake check: `python "C:\src\move\scripts\move_ai_bus.py" intake-check --workspace-descriptor "C:\src\move\workspaces\descriptors\<your-workspace>.yaml" --write-status "C:\src\move\continuity\views\ai-bus-intake-status.json" --allow-unconfigured`.
   - Check `git -C "C:\src\move" status --short` and `git -C "C:\src\move" log -n 10 --oneline` (plus `git -C "C:\src\users\<user>" status --short` for the active user workspace).
   - Read `C:\src\move\continuity\current-state.yaml` and recent receipts in `C:\src\move\continuity\receipts\`.
   - List and read any pending files in `C:\src\users\<user>\workbench\inbox\` (plus check `active/` and `outputs/`).
3. **Compute & Privacy Routing (`009` & `P-02`):**
   - The active harness decides model routing. Never prescribe models or `config/routing.yaml`; never send `tier-1-personal-private` data to AutoClaw or free/logging endpoints.
4. **Present a Compact Delta Brief to Ivan:**
   - Summarize: (a) `OI-*` / milestone items closed or updated since the last Hermes run, (b) newly added `open_items` or `permitted_next` in `continuity/current-state.yaml`, (c) pending `workbench/inbox/` proposals and pending AI Bus intake packages (`ai-bus-intake-status.json`) awaiting vetting, promotion, or discard, and (d) any Notion Command Center drift.
5. **Curate & Sync (After Ivan Confirms):**
   - Promote approved `workbench/inbox/` items to `workbench/active/` or `workbench/outputs/` (never write `profile/` without explicit approval — `profile_write: approval_required`).
   - Update `C:\src\move\continuity\current-state.yaml` and write/update `C:\src\move\continuity\receipts\` when closing a milestone.
   - Re-run `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict` and invoke `C:\src\move\capabilities\skills\scriba\SKILL.md` to truth-check, emit projection deltas, or process `Sync-Needed` commits.
6. **Isolation & Token Budget Guardrails:**
   - Keep the active user profile baseline compact and never merge cross-workspace profiles (`one active workspace per session`).
