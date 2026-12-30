---
date: "2026-12-29"
source: "S-149 (Ivan UX critique during OI-artifact-slicer-ccr wrap-up)"
scope_tags: [staging, sync-tower, ux, naming, architecture]
status: queued-for-revision
---

# Staging Framework Review — Naming, Inbox UX Gap & Hardened Ad-Hoc Flow

## Findings (Verified Against Repo State)
1. **Naming friction (`staging/active/` vs. Desktop / Scratchpad):**
   - `staging/inbox/` acts as an entry tray (loose notes/drops), `staging/active/` acts as working scratch files on disk, and `staging/outputs/` holds handoffs/archive.
   - Calling the middle folder `active` makes it sound like *"active tasks"*, clashing with Mission Control's tracked board (`continuity/items/OI-*.yaml`).
2. **Sync-Tower Inbox UX gap (`Move to active` invisibility):**
   - `apps/sync-tower-mvp/backend/app/inbox_service.py` (`move_staging_item()`) wires UI buttons directly to folder moves (`staging/active/` and `staging/outputs/archive/`).
   - There is **no** Sync-Tower view that lists `staging/active/`, and **no** `"Promote to Backlog Card (OI-*)"` button. Clicking **Move to active** on a loose note removes it from Inbox visibility until opened on disk or linked by a card.
3. **Origin:** Evolved organically from MOVE 1.x `./.tmp/` rules into MOVE 2.0 `staging/{inbox,active,outputs}/`, with Sync-Tower bolted on top later (separating scratch files from structured task cards is sound, but the UI bridge between them is unfinished).

## Questions for Immediate Revision
- Should `staging/active/` be renamed or reframed (e.g., Desktop / Scratch / Drafts) for human clarity, or kept for path compatibility with a clearer UI label?
- Should Sync-Tower Inbox replace or supplement **Move to active** with **Promote to Backlog Card (`OI-*`)** and/or an **Active Files** drawer?
- What is the single minimal lifecycle from loose note → tracked card → finished output without duplicate folders?
