---
date: "2026-12-29"
source: "S-149 (OI-artifact-slicer-ccr session)"
scope_tags: [sync-tower, sse, mission-control, ux]
status: parked
---

# Follow-up: Sync-Tower SSE (`/api/stream`) misses direct `continuity/items/*.yaml` transitions

- **Symptom:** After running `scripts/mission_control_transition.py` (`ready -> in-progress -> review` on `OI-artifact-slicer-ccr`), Sync-Tower UI did not update until manual **Refresh** was clicked.
- **Verified Root Cause:** `apps/sync-tower-mvp/backend/app/server.py` (`_handle_sse()`, lines 379–393) polls only `continuity/views/mission-control-snapshot.json` (`projection_hash`) and `SessionService.live_state_signature()`. Direct CLI transitions update `continuity/items/*.yaml` without recompiling `mission-control-snapshot.json`.
- **Minimal Proposed Fix:** Either watch `continuity/items/` file mtimes/hashes inside `_handle_sse()` (triggering a snapshot recompile + `snapshot_changed` emit), or invoke `compile_mission_control.py` automatically at the end of `mission_control_transition.py transition`.
