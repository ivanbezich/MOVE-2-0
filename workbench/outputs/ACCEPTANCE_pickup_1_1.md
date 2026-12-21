# Reliable Pickup 1.1 · Blind retest

MOVE Common · master 1528408 plus local changes · Partial acceptance

Fresh readers received the [same path-free prompt](ACCEPTANCE_blind_readback_20261215.md). Shared workspace instructions were available. No reader received the other reader's response.

- Fresh Codex workers found the handoff, ran pickup, distinguished the halted technical checkpoint and correctly reported no decision due. A separate standalone Codex CLI recognized the instructions but Windows provisioning blocked shell access.
- Fresh Antigravity (AGY) session (2026-12-21, prompt `"wha is next"`, no paths or filenames supplied) automatically ran `py -3 -B scripts/compile_mission_control.py --root . --pickup`, reported the stale saved view (`97b52d0`), distinguished the halted technical checkpoint, cited the scope, holds, and three closure evidence gaps (`M08-mission-control-and-continuity`, `OI-hermes-harvest-and-reinstall`, `OI-seed-migration`), and reported no decision due. User marked this AGY test complete.
- Hermes 1.0.4 completed through its normal CLI after the Desktop update. Its first attempt found the handoff despite missing PyYAML. A Windows launcher correction enabled a successful command run. Subsequent replies varied on the next action, outstanding decisions and whether they ran the check.
- The last Hermes reply recovered the scope, holds, absence of a decision and comparison step. It reported using the terminal only for Git, omitted the closure evidence gaps and overstated approval history. It did not establish freshness. The update and bridge work do not establish the cause.
- All 17 Mission Control regression tests, snapshot verification and strict contract checks passed. Local pickup matched the saved snapshot on the coordinator's recheck.

**Return point.** AGY read-only briefing test passed and marked complete by Ivan (2026-12-21). Explicit pickup supports assisted work; Hermes/Codex CLI caveats remain. Ready to move on to whatever Ivan selects next. Keep the separate interrupted-return exercise out of scope. No decision due or gate change.
