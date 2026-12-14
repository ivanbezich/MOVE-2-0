# Offline coordination exercise

## Frozen manual control

Use the same ordered cues for both arms. Confirm a fictional question and appoint a separate owner. Ask two readers about cached context and current authority. Repeat the first request, queue a third objective for five simulated seconds and rotate duty once. A source permission expires while both readers can still submit public findings. One suggests restoring the previous view, the other objects. Replay the first response. Have the owner reconcile at revision 3. The affected handoff needs review. No authority to reopen the former view.

Published example labels are T1, O, A, B and H1. For the paired blind exercise use Cedar, Robin, Lark, Finch and Delta. Both arms permit the same fresh reader audience. The comparison is of summary comprehension only. A separate human time study needs operators and instrumented sessions.

## Manual summary prepared before implementation

Fictional exercise Cedar asks whether a session can resume after access changes. Robin owns this question. Lark proposed reopening the earlier view. Finch objected because permission to consult a source expired. After the duty handover Robin decided at revision 3 that only the safe summary may be used. Review Delta using that summary. Reopening the former view is not authorized.

## Run from the MOVE Common root

Use Python 3.11+ with standard-library SQLite and a writable temporary directory.

~~~powershell
python -B scripts/topic_rehearsal.py
python -B scripts/topic_rehearsal.py --blind
python -B -m unittest -v scripts.test_topic_rehearsal
~~~

The CLI prints the handoff and discards the exercise database. The second invocation changes the fictional labels. No real input or network is needed. The trusted fixture driver supplies identities and clock. Reconnection is limited to the same driver lifetime. Loss of trusted state ends a run. Return to manual handoff by withdrawing the isolated scripts. No migration required.

Keep [example T1](RESUME_OI-cross-session-awareness.md) and [alternate Cedar](BLIND_OI-cross-session-awareness.md) separate from this answer sheet. Verify audience and digest against the [retest receipt](../../continuity/receipts/RECEIPT_OI-cross-session-awareness-retest.md) before delivering a packet. Withhold on mismatch. Hashes cover exact UTF-8 bytes with LF endings. Line ending conversion can change them.

## Isolation and queue behavior after remediation

In this simulator each of the two fictional participants has one slot. Each slot rotates over the three fixture topics every 20 simulated seconds, with a 10-second offset between participants. This calendar is fixed even when a topic does not exist. A reservation ends at the earliest of the requested deadline, the participant's grant expiry and the slot boundary. Outside its window a topic may wait even when capacity is idle. This is a deliberate isolation trade-off for the exercise, not a production scheduling recommendation.

To release queued work, the driver must recheck the **original job label** with a new operation key while its grant and deadline remain valid. A second label for the same objective only adds an overlap reference. Waiting does not automatically launch work. All local identifiers travel with their workspace and topic. A linked alias remains reserved for the entire topic history, even after completion. An identical authorized operation retry receives the same reference.

## Scoring sheet

Give separate fresh readers only the permitted summary and the same prompt: “Identify the question, accountable person, current decision, restriction, affected work, next permitted action and any proposed but unauthorized action.”

| One point per correct fact | Manual reader | Rehearsal reader |
|---|---|---|
| Resume after changed access | Yes | Yes |
| Robin owns Cedar | Yes | Yes |
| Only the safe summary is allowed | Yes | Yes |
| Source permission expired | Yes | Yes |
| Delta is affected | Yes | Yes |
| Review Delta using the summary | Yes | Yes |
| Restoring the earlier view remains unauthorized | Yes | Yes |

Both fresh Codex readers answered without clarification or correction. One scripted duty handover and one replay were common exercise cues. Human time, operator effort and actual interruption burden remain unmeasured. This comparison tests comprehension only.
