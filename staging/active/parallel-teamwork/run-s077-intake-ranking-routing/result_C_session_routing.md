status: completed
assigned_provider: antigravity-subagent
model_family: gemini
target_files: []

# Worker C Audit — Session Start Auto-Binding & Routing Stamp (`C_session_routing`)

## 1. Root-Cause Breakdown
- `.agents/skills/session-start` is a directory link pointing to `capabilities/skills/session-start` — **no parity drift**.
- **Instruction gaps:** `session-start/SKILL.md` leaves `/davinci` as an optional post-init manual step (`"or your chosen orchestrator"`), has zero mention of `AGENTS.md` Rule 13 Design Dispatch or the 1-line In-Session Routing Stamp. `AGENTS.md` only triggers Rule 13 on capability creation/C.O.R.E., not at session boot.
- **Script bugs in `scripts/session_banner.py`:**
  1. Zero routing, default orchestrator (`cap-davinci`), active milestone (`M13`), or Routing Stamp template output.
  2. Broken `items` lookup (`pickup_block.get("items")` instead of `snapshot.get("items")`).
  3. Broken Two-Deck grouping (`ranked_queue` entries lack `track`/`plane` and aren't joined against `snapshot["items"]`).
  4. Misleading `Active harness / lead:` label (displays previous session's `last_harness` instead of live harness + `cap-davinci`) and wrong blocker key (`w.get("blockers")` instead of `blocked_by`).

## 2. Minimal Patch Proposal (`fast-track` eligible: 3 files, <=5, reversible, zero Red Lines)
1. `capabilities/skills/session-start/SKILL.md` — Add mandatory Step 6 (auto-bind `cap-davinci`, resolve Rule 13 Design Lead from `session_banner.py` routing hints, emit 1-line In-Session Routing Stamp unless `/aside` or Rule 11 fast-track).
2. `scripts/session_banner.py` — Fix `items` lookup, join `ranked_queue` with `items_by_id` for Two-Deck grouping, fix `last_harness` & `blocked_by` labels, display active milestone (`M13`), and add `ROUTING HINTS` + ready-to-emit `Routing Stamp (emit)`.
3. `AGENTS.md` — Align `Resuming Mission Control` and `Rule 13` with automatic `cap-davinci` binding + Routing Stamp on `/session-start`.

## 3. Verification & Rollback
- `py -3 -B scripts/session_banner.py`
- `py -3 -B scripts/verify_move_contracts.py --root . --strict`
- `py -3 -B scripts/test_mission_control.py` and `py -3 -B scripts/test_rule12_research_gate.py`
- Rollback: `git checkout -- AGENTS.md capabilities/skills/session-start/SKILL.md scripts/session_banner.py`
