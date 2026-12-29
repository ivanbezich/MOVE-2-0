---
item_id: OI-workbench-inbox-sortout-and-automation
layer: layer-1
workspace_id: move-common
plane: engine
privacy_tier: tier-0-public
execution_mode: governed
gate_status: CLOSED
builder_session_id: S-127
reviewer_session_id: null
review_waiver: "Principal authorized fast-track closure in S-127 (2026-12-29)"
approved_by: ivan-bezich
approved_at: "2026-12-29T03:50:00Z"
research_ref: "UNVERIFIED — EXTERNAL RESEARCH SKIPPED: localized internal MOVE workbench/inbox sort-out and Sync-Tower endpoint"
---

# Blueprint: Workbench Inbox Sort-Out, Deterministic Closeout Auto-Sweep & Sync-Tower 1-Click Actions

## 1. Objective
Prevent `workbench/inbox/` from accumulating stale or orphaned files by introducing a safe, 3-part sort-out workflow:
1. **Deterministic Closeout Auto-Sweep (`scripts/mission_control_handoff.py`):** Automatically archive files in `workbench/inbox/` explicitly marked `status: closed | promoted | superseded` during session closeout.
2. **Sync-Tower 1-Click Move/Archive (`apps/sync-tower-mvp/`):** Provide `POST /api/inbox/workbench/move` and UI buttons (**Move to Active**, **Archive**) on each Workbench Inbox item.
3. **End-of-Harvest 4-Way Disposition (`capabilities/skills/harvest/SKILL.md` & `governance/harvest-protocol.md`):** Require explicit disposition of every `workbench/inbox/` item touched or left in scope at the end of Harvest.

## 2. Safety Invariants
- **Strict Opt-In Auto-Sweep:** Only `.md`, `.yaml`, `.yml`, `.json` files with an explicit frontmatter (`.md` leading `---` block) or top-level YAML/JSON `status` in `{closed, promoted, superseded}` (case-insensitive) are moved. Prose mentions in markdown bodies, draft/open/status-less files, and `workbench/inbox/ai-bus/` are never swept.
- **Path Containment & Symlink Rejection:** Both auto-sweep and `POST /api/inbox/workbench/move` reject symlinks, `..` traversal, disallowed suffixes, and any path escaping `workbench/inbox/`.
- **Collision Handling:** Auto-sweep and Sync-Tower `Archive` (`on_conflict="rename"`) append `_2`, `_3`, ... before the suffix when a target file already exists; Sync-Tower `Move to Active` (`on_conflict="error"`) returns `409 Conflict` to prevent silent overwrites.
- **Empty Directory Cleanup:** Empty subdirectories inside `workbench/inbox/` are pruned after moves without ever removing `workbench/inbox/` itself.

## 3. Verification Plan
- `py -3 -B -m unittest scripts/test_mission_control_handoff.py scripts/test_mission_control_quarantine.py`
- `py -3 -B -m unittest apps/sync-tower-mvp/backend/tests/test_inbox_service.py apps/sync-tower-mvp/backend/tests/test_server.py`
- `npm --prefix apps/sync-tower-mvp/frontend run build`
- `py -3 -B scripts/sync_tower.py stop; py -3 -B scripts/sync_tower.py ensure`
- `py -3 -B scripts/compile_mission_control.py --root . --pickup`
- `py -3 -B scripts/verify_move_contracts.py --root . --strict`

## 4. Rollback Plan
Revert the edits to `scripts/mission_control_handoff.py`, `apps/sync-tower-mvp/`, `capabilities/skills/harvest/SKILL.md`, and `governance/harvest-protocol.md`, rebuild the frontend, and restart Sync-Tower. Any files moved to `workbench/outputs/archive/` or `workbench/active/` can be moved back to `workbench/inbox/` without data loss.
