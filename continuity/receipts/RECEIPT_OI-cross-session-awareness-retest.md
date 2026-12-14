---
receipt_id: RECEIPT_OI-cross-session-awareness-retest
task_id: OI-cross-session-awareness
capability_id: cap-system-evaluator
active_workspace: move-common
privacy_tier: tier-0-public
harness: codex
builder_session_id: "01a270b8-7525-78c2-a1aa-5ce32307e104"
reviewer_session_id: "/root/remediation_verifier"
status: AWAITING_GATE_4
phase: EVOLVE
harvest_status: deferred
lessons_learned:
  - "Compare the same authorized requests across different hidden histories. Include retry responses and allocation state."
  - "Keep aliases reserved after completion or cancellation. Test real nonempty histories in both merge directions."
findings_vs_decisions:
  findings:
    - "Independent retest passed all 41 tests and six scenarios. The original P0 and P1 findings and P2 coverage gap are resolved for the synthetic exercise."
  approved_decisions:
    - "Ivan authorized both corrections, regression tests and repeat independent verification."
  open_items:
    - "Gate 4 decision remains with Ivan. Live operation is outside this increment."
  permitted_next:
    - "Present the offline evidence and scheduling trade-off to Ivan. Keep production, external and private use disabled."
---

# Increment 1 | Independent remediation retest

[Earlier hold on 08a8a41](../../workbench/active/EVAL_OI-cross-session-awareness.md) · [Revised driver](../../scripts/topic_rehearsal.py) · [Regression tests](../../scripts/test_topic_rehearsal.py) · [Operator walkthrough](../../workbench/active/WALKTHROUGH_OI-cross-session-awareness.md)

The builder reproduced four failures on the prior implementation, then added checks for slot boundaries and nonempty histories. The fresh reviewer received the artifact assignment without the builder conversation. A distinct fresh reader, /root/remediation_reader, received only the verified fictional T1 packet and neutral prompt. The coordinator recorded the independent findings below.

| Scenario | Result | Evidence |
|---|---|---|
| 1 Capture | Pass | Scripted consolidation, owner appointment and rejected or deferred cues remained covered. |
| 2 Parallel work | Pass | P1 resolved. A queued alias remained reserved through cancellation and reconnect. Reuse failed without changing the trusted head. A matching retry returned the original reference. |
| 3 Duty | Pass | Rotation, ownership, limited authority and inbox coverage checks passed. |
| 4 Reconciliation | Pass | Stale returns, conflicting findings, retry, rollback and revocation checks passed. |
| 5 Resume | Pass | P0 resolved for the fixture. The reviewer compared visible results at seconds 9, 10, 29, 30, 49, 50, 69 and 70 with varying hidden work, shared labels, revocation and reconnect. Views, acknowledgements, retries and packets matched. T1 scored 7/7. |
| 6 Lineage | Pass | P2 covered. Separate nonempty histories survived merge in both directions across regression and independent tests. |

## Boundaries and measurement

The journal keys operations and returns by workspace, topic and local label. Jobs and aliases occupy the same topic-local namespace. The two fixture slots follow a fixed calendar independent of other topics' existence. In the builder's initial schedule check, submitting fresh labels for queued work produced overlaps and an idle slot. Rechecking original queued jobs exercised 12 boundaries across two cycles with one reservation per participant. The fixed calendar can leave capacity idle, shorten reservations and delay work. No real-world throughput or human time savings are established.

Python 3.14.6 passed the 23 rehearsal tests. The builder and reviewer separately passed 41 tests on the Anaconda interpreter, including 18 existing regression checks. Independent suite time was 10.393 seconds. No live runtime or external service was exercised. The original 007 navigation and simulated six-role checks remain historical evidence. The targeted retest did not repeat those two exercises.

| Independent evaluation | Prior | Now |
|---|---:|---:|
| Role clarity | 9 | 9 |
| Handoff | 8 | 8 |
| Governance and security | 4 | 9 |
| Onboarding | 9 | 9 |
| External readiness (outside scope) | 4 | 4 |
| Total | 34 | 39 |

## Exact artifact SHA-256 values

Use these digests for the revised fictional exercise reader packets only. The [original build receipt](RECEIPT_OI-cross-session-awareness-render.md) remains historical. Both new packets matched regenerated and restricted variants. Verify before delivery and withhold on mismatch.

| File | SHA-256 |
|---|---|
| Driver | 69b4b4169e7351b95d263299d8468e94a355fdc49ccccb7b62c062561c8fbcb6 |
| Tests | 2defe2878f2dd90e5c735f2fb6adab00aef28f04688f4d330d6357690c221f13 |
| [RESUME](../../workbench/active/RESUME_OI-cross-session-awareness.md) | 2dce63a3641968cb7ed55b066e2fd93dee71a3a32c10659136f0331f1c34a2c4 |
| [BLIND](../../workbench/active/BLIND_OI-cross-session-awareness.md) | c95c62291c0421282931fefdc8ac14906e9f7e11f89106eb9fb7290b0b3566a3 |

HARVEST linked the isolation and scheduling trade-off to S1, MC2 and MC6. No distinct new candidate or promotion. Review covered this session and the authorized artifacts only.
