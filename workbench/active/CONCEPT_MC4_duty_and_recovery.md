# MC4 · Who is on duty when a session disappears?

MOVE Common · 15 December 2026 · Conceptual design · tier-0-public

**Outcome.** A returning participant can tell who is coordinating a defined scope, which sources were actually checked, which warnings remain unresolved and what can safely continue. An interrupted handoff must leave a visible gap in coverage. A participant must never infer that someone else is watching.

## 1. Current constraints and proposed scope

The [DAVINCI role](../../capabilities/skills/davinci/SKILL.md) is session-bound. At startup or a checkpoint, use the authorized Mission Control snapshot, current decisions and read-only intake check. A session that has ended provides no monitoring. The [overnight proposal](../../continuity/items/OI-overnight-worker-protocol.yaml) is pending. No daemon, rotation, timer, external notification or automatic restart is established by this design.

[MC1](CONCEPT_MC1_topic_continuity.md) preserves topic history. [MC2](CONCEPT_MC2_concurrent_work.md) identifies who owes the result. [MC3](CONCEPT_MC3_awareness.md) determines which changes matter. MC4 coordinates follow-through on those changes. The [trust rules](../../governance/federated-participant-trust.md) and [handoff protocol](../../governance/everyday-continuity.md) continue to govern every pickup.

The remaining sections are working defaults for review and rehearsal. They grant no new authority.

## 2. One coordinator per scope

A duty scope identifies one active workspace, the topics or queue covered, the authorized sources and the expected checks. The duty holder tracks coverage, carries unresolved warnings and coordinates the next check. The accountable owner still resolves disputed outcomes. A duty holder needs separate authority to edit, approve, delegate or publish.

| Situation | Working default |
|---|---|
| Codex and Hermes are discussing separate topics | Each can coordinate its own authorized scope. Neither inherits responsibility for a shared inbox. |
| Both sessions can see the same queue | Use the latest verified, accepted duty assignment. Other authorized sessions may report observations. Do not duplicate dispatch or closure. |
| No holder is established | Mark coverage unconfirmed. A participant may check and report within its mandate. Do not claim ongoing coverage. |
| Two sessions claim the same duty | Compare the authority, scope and accepted handoff revision. If conflicting, hold exclusive actions and refer the conflict to the authorized owner. Never choose by recency, harness or display name alone. |
| All sessions end | Preserve the last verified checkpoint and open warnings. Report the unobserved interval at the next pickup. |

For shared publication, use a single authorized writer and a verified revision. A Mission Control work-item lease is insufficient evidence of duty. Where sessions cannot verify a common assignment record, keep their reports separate until reconciliation.

## 3. The duty record and handoff

Use the existing short handoff for manual coordination. Include these fields when relevant. A new persistent registry is unnecessary for the design exercise.

| Evidence | Minimum information |
|---|---|
| Responsibility | Scope, accountable owner, current session, mandate reference, limits and end condition |
| Freshness | Checkpoint revision, source, last verified time and coverage per source, gaps and next check trigger |
| Open warning | Stable reference, affected action, permitted summary, who needs it, delivery and acknowledgment evidence, current hold and release condition |
| Transfer | Outgoing and proposed incoming sessions, offered revision, acceptance evidence, effective point and outstanding exceptions |

**Normal handoff**

1. The outgoing coordinator reconciles changes through a named checkpoint, lists open warnings and identifies any unchecked sources. An offer alone leaves responsibility with the outgoing holder while available and authorized.
2. The incoming participant checks in, verifies its own authority, workspace and actual channel access, then reads back the scope, revision, holds and missing coverage. Accept only the scope it can cover. Leave the balance explicitly uncovered if the outgoing participant cannot continue.
3. The authorized recorder checks for newer changes before recording acceptance. If a new warning arrived, include it and refresh the readback before completing transfer. Both parties use the same accepted revision as the effective boundary.
4. The outgoing session stops coordinating the transferred scope. The incoming session checks changes since the boundary before acting. A returning former holder rechecks the current record before resuming any exclusive action.

**Interrupted handoff.** If the outgoing session disappears before acceptance, retain the pending offer and mark coverage unconfirmed from the last verified point. An independently authorized replacement may accept under an existing designation. Otherwise refer the gap to the authorized owner. No elapsed time creates a successor. If acknowledgment may have been lost, verify the accepted record before making a second offer.

**Warning continuity.** Recording, delivery, acknowledgment and resolution are distinct. Acknowledging duty does not acknowledge a warning on someone else's behalf. Carry the warning forward under its original reference until authorized evidence satisfies its release condition. Suppress repeat alerts for unchanged information, but surface a material escalation or a newly imminent affected action. Preserve unresolved holds in each relevant pickup.

## 4. Bounded recovery

Use deterministic checks for source status, revision changes, duplicate references and outstanding holds. Invoke judgment for contradictory evidence, a consequential dependency or an unclear mandate. An active harness controls its own model routing.

| Observation | Permitted response within existing authority | Stop condition |
|---|---|---|
| Transient read failure | Retry the same read once if safe, then defer to the next checkpoint. | Still unavailable or access denied. Mark the gap and avoid a retry loop. |
| Stale snapshot | Compare with authorized authoritative records. Report the last trustworthy revision. | Missing or conflicting evidence. Hold dependent publication. |
| Local staging available, remote unavailable | Report the two observations separately. | Never infer an empty remote inbox from local counts. |
| Duplicate warning or delayed receipt | Match the reference and revision. Preserve corrections and unresolved exceptions. | Conflicting contents require reconciliation. |
| Expired grant, missing workspace or revoked access | Withhold affected work and seek authorized review. | No fallback workspace, credential change, access expansion or self-assignment. |
| Uncertain write, dispatch or interrupted transition | Verify the durable result and return the exception to the authorized writer under MC2. | No blind replay, forced release or automatic resumption of a halted gate. |

The [intake command](../../scripts/move_ai_bus.py) can report zero counts and successful exit when unconfigured. Check status, scope and freshness before interpreting counts. Distinguish verified empty, partial, stale and unavailable coverage. A newly visible [AI Bus](../../docs/ai-bus/BUS_AGENTS.md) package remains a candidate pending the required checks and approval. Restored connectivity alone clears no hold.

## 5. Rehearsal · a missed warning

*Fictional example for design review. No live dispatch.*

1. Codex records warning W7 against publication of a shared draft. A newer decision may invalidate the draft. The remote channel fails before delivery can be verified.
2. Codex offers Hermes the local coordination scope and then disconnects. The offer has no confirmed acceptance. The handoff shows W7 open, delivery unknown and a coverage gap. The separate draft can still be developed within mandate.
3. Hermes checks in and verifies the last decision, its own designation and the current assignment record. If authorized, it accepts local coordination and records the remote gap. Otherwise it reports the gap without taking over. Publication remains held.
4. The channel returns. An older “all clear” arrives before a duplicate W7. Neither closes W7. The authorized coordinator compares the corrected decision with the draft, obtains the required resolution from the owner and records the evidence before lifting the hold within authority.
5. Codex returns and sees the accepted revision and resolution. It does not resume duty or resend the warning simply because its earlier session was responsible.

**Example pickup before resolution:** “Hermes accepted local draft coordination. Remote coverage is unverified since the last successful check. W7 still holds publication. Drafting can continue. The owner needs to confirm which decision applies.”

## 6. Acceptance and limits

| Proposed check | Pass condition |
|---|---|
| A warning arrives during acceptance | The receiver acknowledges the updated checkpoint before transfer completes. |
| Sender disappears or acceptance is lost | A verifiable holder or explicit gap remains. No second holder is inferred. |
| Both sessions claim the queue | Exclusive action waits for reconciliation. Independent authorized work continues. |
| Zero-count unconfigured intake | Remote coverage reads unknown. A verified local result remains scoped to local staging. |
| Grant expires and the former holder returns | No stale duties resume and no restricted details are disclosed. |
| Every session stops, then one reconnects | Pickup reports the coverage gap and checks missed revisions before relying on them. |

The [offline walkthrough](WALKTHROUGH_OI-cross-session-awareness.md) tested comprehension of a scripted handover. The [G5 retest](../outputs/G5_repair_retest_20261214.md) tested cooperating local work-item handlers. Neither validates duty arbitration, unattended monitoring or live failover. These six cases remain proposed. No new topic or assignment is created. No further design ruling is required for this session-bound model.

**Input to MC5.** For each unresolved exception, provide the authorized consequence, affected action, accountable owner, next safe step and point by which intervention matters. Escalate to Ivan only when his authority or judgment is necessary or a consequential risk needs his timely intervention.
