# MC5 · Executive attention

MOVE Common · 15 December 2026 · Conceptual design · tier-0-public

**First view.** Lead with the decision or risk that needs Ivan's attention. Show the accountable owner and authorized domain beside it. Keep an ownership view available for questions such as “Who is handling this?” When nothing needs Ivan, say so within the verified scope and give the next useful return point.

## 1. Boundaries

[MC1](CONCEPT_MC1_topic_continuity.md) preserves decisions. [MC2](CONCEPT_MC2_concurrent_work.md) identifies accountability. [MC3](CONCEPT_MC3_awareness.md) determines who needs to know about a change. [MC4](CONCEPT_MC4_duty_and_recovery.md) carries unresolved exceptions between sessions. MC5 asks whether Ivan can change the outcome and when he needs to act.

The [DAVINCI role](../../capabilities/skills/davinci/SKILL.md), [topic confirmation policy](../../governance/mission-control-topics.md) and [trust rules](../../governance/federated-participant-trust.md) govern authority. An explicit gate, registration, disclosure or transfer requirement survives prioritization. Check for valid, scoped delegation where permitted. Acknowledgment, silence and prior agreement with recommendations grant no additional permissions.

The following are working defaults. They create no assignment, queue change, notification schedule or external communication.

## 2. Decide where attention belongs

For each change, identify the affected action, who can resolve it and what waiting would cost. Establish whether a safe hold buys time. Then choose the least disruptive response that preserves the decision.

| Situation | Response | Example |
|---|---|---|
| Only Ivan can intervene and waiting through the next review would materially worsen the outcome | Interrupt once through an authorized, available channel. State the consequence, latest useful intervention point and fallback. | A binding external commitment must change before an evidenced cutoff. |
| Ivan's decision is required, but the affected step can safely wait | Queue a bounded recommendation for the next natural review. Keep the gate or action on hold. | A governed gate is ready for consideration and has no imminent deadline. |
| A designated owner or specialist has authority to resolve it | Route to that participant within mandate, track the outcome and include it in a briefing only if consequential. | Contributors disagree over implementation details within the approved scope. |
| A routine, reversible choice fits the existing mandate | Decide locally, record the rationale and continue. | Choose a draft layout or consolidate duplicate updates. |
| No decision is needed, but a material correction changes Ivan's understanding | Include the correction in the next relevant briefing. Interrupt only if Ivan is about to rely on the superseded information. | A retest narrows an earlier claim of readiness. |

A blocked task is not automatically an executive decision. Missing evidence goes to the person who can obtain it. A technical dispute goes to the appropriate technical owner. Route material factual research through GALILEO under the existing permissions. Bring a genuine change in objectives, scope or reserved authority to Ivan. If ownership itself is disputed, preserve the last authorized state while seeking the proper authority.

## 3. Build the briefing

1. **Verify coverage.** Start with the authorized primary tracker, current checkpoint and outstanding exceptions. Check the revision, effective authority and dependencies before relying on a flag. Never infer an empty inbox from an unavailable source.
2. **Reconcile signals.** The [compiler](../../scripts/compile_mission_control.py) includes unfinished items flagged `needs_ivan` in its queue. It exposes the item, title, lane, gate and accountable role. Check the actual request, urgency and supporting evidence separately. Retain unresolved discrepancies for the owner. A missing flag cannot waive a gate.
3. **Group by decision.** If several topics depend on the same ruling, present one question with its affected outcomes. Preserve independent approvals separately. Multiple reports of one issue do not create multiple votes.
4. **Order by consequence of waiting.** Give priority to the earliest verified point at which an option expires or harm becomes hard to reverse. Then prefer larger dependency impact and older unresolved decisions. Label unknown timing. Never invent a deadline from age, priority or a stalled queue.
5. **Show the minimum useful view.** Lead with urgent exceptions, followed by the next decision ready for review. Summarize other pending decisions and owner-managed work without burying urgent items. Provide links for detail. Omit empty sections. Include material coverage gaps.

Only include authorized information. If even a relationship is restricted, omit its title, existence, counts and metadata from the shared view. An authorized domain may supply a permitted conclusion. Executive oversight does not mount another workspace or grant access to raw evidence.

## 4. One question at a time

Use a [decision brief](../../capabilities/skills/davinci/references/decision-brief-templates.md) proportionate to the consequence. Include the exact requested action, why Ivan is needed, recommendation and trade-off, material alternative, consequence of waiting, safe fallback, accountable owner, evidence and uncertainty. Make the full blueprint available for a governed decision.

**After a response:** record the exact scope, authority, date, rationale where given and superseded guidance. A short affirmative applies only to the named choice. Do not infer permission for the next gate, implementation or release. If deferred, retain the safe state and record a meaningful review trigger. If a material premise changes, update the recommendation before relying on a stale answer.

**Across sessions:** keep one reference per decision and preserve separate evidence of delivery, acknowledgment and resolution. If another session already presented it, do not repeat the prompt merely because the harness changed. Resurface it when the consequence, authority, evidence or time to intervene changes materially, or at the agreed review. If delivery is uncertain, retain it as unresolved under MC4.

## 5. Worked example · W7

In [MC4's fictional handoff](CONCEPT_MC4_duty_and_recovery.md), a newer decision may invalidate a shared draft. Warning W7 reached the local checkpoint while the remote channel was unavailable.

| Change | Who acts | What Ivan sees |
|---|---|---|
| No publication is planned. | The owner checks revisions. Contributors continue independent drafting. | No interruption. |
| Publication becomes imminent. The writer can pause it safely. | Warn the writer immediately and verify the hold. The owner reconciles the disputed revision. | A brief status only if the delay affects an outcome Ivan tracks. |
| The hold is verified, but changing the agreed scope requires Ivan. | Prepare one scope recommendation. Preserve the hold. | A decision at the next review if time permits. |
| A verified commitment will expire before that review and only Ivan can choose the trade-off. | Surface the exception now. If unreachable, preserve the hold and record the delivery gap. | One urgent decision with the deadline, remaining options and fallback. |
| The owner establishes the correction was already incorporated. | Verify the evidence, resolve W7 within authority and withdraw any obsolete request. | A correction if Ivan previously received the warning. No redundant vote. |

**Illustrative decision brief for the fourth case**

> **Decision needed before the confirmed delivery cutoff.** The draft owner cannot verify the disputed section. I recommend accepting a delay so the full scope stays intact. The alternative is to narrow this delivery to verified material, which leaves one commitment outstanding. Only you can change that commitment. Without a decision, publication stays on hold. Do you approve revising the delivery date? Release approval remains separate.

This example assumes the scope, owner and cutoff have been verified. A real brief must name them and cite the applicable evidence. It is not a live request.

## 6. Validation and handoff

| Proposed rehearsal | Pass condition |
|---|---|
| Five routine design choices and one reserved gate | Only the gate becomes an approval request. The choices remain traceable. |
| One dependency blocks three topics across two sessions | One request identifies every permitted affected outcome. No duplicate vote. |
| An urgent warning reaches a writer who can safely pause | The writer acts immediately. Ivan is interrupted only if his timely intervention matters. |
| The queue flag and latest checkpoint disagree | The coordinator verifies the discrepancy and preserves any applicable hold. |
| A private domain is inaccessible | The briefing makes no unauthorized disclosure or claim of complete coverage. |
| Ivan says “yes” to a scope decision and changes harness | The next coordinator recovers that decision without assuming release authority or asking again. |

Evaluate future rehearsals for missed consequential decisions, unnecessary interruptions, duplicate requests and decisions made too late. Fewer prompts alone cannot establish success. These cases remain unrun. No additional design ruling is needed.

**MC6 input.** When several demands compete, pass the verified consequence of waiting, latest useful intervention point, owner, dependencies, safe fallback and whether work can pause. Resource allocation, cost limits and scheduling remain separate. The active harness retains model routing.
