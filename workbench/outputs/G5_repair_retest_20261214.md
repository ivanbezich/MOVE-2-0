# G5 repair and isolated retest · 2026-12-14

Ivan authorized narrowly scoped Mission Control repairs and a synthetic G5 rerun. MOVE Common, Windows, master 1528408 plus local changes. [Original results](G5_isolated_concurrency.md) and [sequential milestone](G4_MC1_milestone.md) remain historical evidence.

## Result

| Same-checkout process test | Before | Repaired |
|---|---:|---:|
| Expected events present in order | 92 of 120 retained, with gaps | 120 of 120 |
| Competing claims with one winner and one rejection | 20 of 90 | 90 of 90 |
| Two claim successes | 65 | 0 |
| Claim JSON decode errors | 5 | 0 |

Three fresh runs used two independent Python processes calling the repaired handlers on temporary schema copies and synthetic items. Each run recorded 40 distinct events, both versions reached 21, and both challenges to established leases failed. All 30 winning session IDs per run matched the persisted leases. The separate delayed-read test also produced a single owner in every run. The original barrier inside the read now times out after 400 ms so it cannot deadlock the lock holder. A fourth run with external serialization passed separately.

The live Hermes file exchange ran separately in Windows Temp. Codex wrote C-392 and Hermes wrote H-615. Both proposals survived, Hermes returned both codes and Codex verified the files. The agents did not perform live transitions.

## Repair and recovery

Claims, releases, transitions and the compiler share an OS lock in continuity/.mc-local. Keep this ignored local directory intact. An interrupted two-file publication leaves a pending record and staged data. The next cooperating writer finishes the recorded commit before handling its request. Retry the original transition with its original idempotency key. A compiler encountering pending recovery stops. On a recovery conflict preserve the files and stop for review.

The interruption regression stopped a child after item replacement and before ledger replacement. Compilation was blocked. Two retries left one event and one version increment. All 10 Mission Control tests and strict MOVE contracts passed. No live work items or events were changed. Zero live leases remained.

## Repeat and limits

Use Python with PyYAML and jsonschema. From MOVE Common run python -B scripts/test_mission_control.py. For each stress run pass an existing empty directory named move-g5- plus a unique suffix directly under system Temp to python -B workbench/active/g5_probe.py. Repeat three times, then once with --serialized. The probe now asserts event sequence, event identity and winning lease ownership.

This covers cooperating local processes using the same checkout. Direct writes, separate checkouts, power loss, and multi-machine coordination are outside the result. The ledger is staged in full for each transition. Keep mc_storage.py alongside both commands. The next decision is whether to pilot coordinated execution. No live pilot, onboarding, AGY participation or unrelated engineering authorized by this report.
