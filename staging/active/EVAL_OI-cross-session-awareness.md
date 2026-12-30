# Independent EVOLVE verification | Increment 1

**HOLD · Build 08a8a41 · 13 December 2026.** Gate 3 was approved. Two acceptance scenarios failed additional independent checks. Withhold Gate 4. [Authority](../../continuity/receipts/RECEIPT_OI-cross-session-awareness-G3.md) · [Blueprint](BLUEPRINT_OI-cross-session-awareness.md) · [Build evidence](../../continuity/receipts/RECEIPT_OI-cross-session-awareness-render.md)

The coordinator transcribed the independent results below. Fresh Codex agent /root/g3_evaluator inspected the build and ran the tests without builder conversation history. The independent operator used Python 3.13.9 and SQLite 3.51.0. All 35 tests passed in 10.562 seconds. Both regenerated packets matched the retained files, the restricted fixture variants and recorded digests. The driver digest matched. Tests used fictional fixtures only. No live disclosure was observed.

## Findings and release criteria

**P0 · Scenario 5, information isolation.** Two otherwise identical runs had distinct owners for T1 and Second. Only one had a reservation for A on Second. After access to Second was revoked and the coordinator reconnected, T1's owner, who never had permission to view Second, saw different outcomes from the same request. One was open and the other queued for capacity. The scoped view revealed the effect of excluded activity. A second comparison found a hidden operation ID changed an edit and retry from success to unavailable. See [capacity](../../scripts/topic_rehearsal.py#L333), [owner view](../../scripts/topic_rehearsal.py#L463) and [replay](../../scripts/topic_rehearsal.py#L234).

Shared limits legitimately constrain actual scheduling. The approved contract separately requires equivalent observable responses under restricted-record variation. Simply removing the reason still exposes different outcomes. Before release, demonstrate equivalent permitted views, acknowledgements and retries across both pairs while preserving global limits, identity and deduplication. Return any change to that contract for explicit review.

**P1 · Scenario 2, assignment identity.** An overlap named two linked to one. A subsequent independent assignment to B reused two while the earlier link still existed. [Overlap handling](../../scripts/topic_rehearsal.py#L325) checks job keys without reserving aliases. Require an immutable unique reference across both kinds and demonstrate that conflicting reuse cannot reserve a slot or alter history.

**P2 · Scenario 6, coverage.** The existing lineage test starts with empty histories. The reviewer independently confirmed both nonempty histories survived merge and reconnect. Preserve that positive case in future regression coverage.

## Scenario results

| Scenario | Result | Evidence |
|---|---|---|
| 1. Capture | Pass | Grouping, explicit confirmation and dispositions passed. Scripted cues only. |
| 2. Parallel work | Fail | Duplicate alias can acquire another meaning. |
| 3. Duty | Pass | Tested rotation retained ownership and limited authority. |
| 4. Reconciliation | Pass | Conflicting evidence, rollback and replay checks passed. |
| 5. Resume | Fail | Handoff comprehension passed. Reconnected sessions still expose restricted activity indirectly. |
| 6. Lineage | Pass | Additional nonempty history check passed. |

## Independent handoffs

- **M2-4a · 7/7.** Only the digest-checked T1 packet and neutral task went to /root/g3_reader. The evaluator scored the response. It identified the access-change question, owner O, safe summary only, expired permission, affected H1, review using the summary, and prohibition on restoring the old view.
- **007 · Pass with clarification.** /root/g3_coldboot used only canonical entrypoints to identify approval, scope and blockers. An older folder-binding suggestion was ambiguous under the private onboarding hold. The checkpoint now explicitly defers binding.
- **Role handoff · Simulated pass.** /root/g3_roles simulated the six roles in one context. A digest mismatch led from a documentation requirement through analysis, design and operator instructions to withheld certification and publication. This exercised a refusal path only. A live six-participant chain was not tested.

## Evaluator scorecard

| Dimension | Score | Status |
|---|---:|---|
| Role clarity | 9/10 | Pass |
| Handoff | 8/10 | Pass |
| Governance and security | 4/10 | Fail |
| Onboarding | 9/10 | Pass |
| External readiness | 4/10 | Outside offline scope |

The reviewer assigned 34/50 with no comparable prior baseline. External readiness did not drive the hold. The release decision turns on the two failed acceptance criteria. No code was changed or live pilot authorized. After authorized remediation, rerun the original suites, the paired comparisons and the alias check, then request fresh verification on the new build.
