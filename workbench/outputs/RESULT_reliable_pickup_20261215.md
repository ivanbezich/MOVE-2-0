# Increment 1 · Reliable pickup verification

MOVE Common · 15 December 2026 · Windows · master 1528408 plus local changes

**Result.** Fresh local CLI processes can recover the [shared handoff](HANDOFF_reliable_pickup.md) and all six design references from the [reading index](../../continuity/pickup.yaml). Use the [pickup command](../../README.md#resume-mission-control) after check-in. Automatic discovery by a new AI session remains untested.

## Recorded checks

- The first pickup detected the pre-existing stale queue and reported 13 current flags. The refreshed JSON snapshot contains 23 items and 32 events. Its projection hash matches the [board](../../continuity/views/board.md). The queue fell from 14 flags to 13. Hermes closure was preserved.
- Seven fresh Python invocations, default plus MC1 through MC6, resolved their expected files, preserved both halted items, displayed supersession and reported the Hermes evidence gap. No remote participants were contacted.
- All 15 [Mission Control tests](../../scripts/test_mission_control.py) passed. New fixtures exercise a decision-only correction, changed and missing handoffs, staged and replaced receipts, forged stale queue rows with an unchanged hash, conflicting ledger state and unknown topic keys.
- All seven offline AI Bus tests passed. Snapshot verification and strict MOVE contract verification passed. Everyday pickup used the installed PyYAML. The verification suite used the existing temporary jsonschema dependencies.

## Remaining evidence limits

Hermes has a staged receipt with escaped line breaks. The separate inbox brief also lists pending checks. M08 has a recorded decision but lacks a linked receipt. Neither warning reopens an item. Even a well-formed receipt matching a task ID and CLOSED status does not prove execution or authority. Check acceptance results before relying on the capability.

The command evaluates the current local sources against the saved JSON view. It cannot discover edits outside those inputs, prove remote freshness or infer an individual reader's last visit. Keep the index current at handoff. The board is a generated view and may age between compilations. No operational grants or gates changed.
