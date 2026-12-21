# MC3 · What changed while I was away?

MOVE Common · 15 December 2026 · Conceptual design · tier-0-public

**Outcome.** When Ivan resumes a topic, the coordinator can explain what changed since his last verified review, what that means for his next step, and which sources remain unchecked. While someone is working, interrupt only if waiting until the next checkpoint would materially change the safety or validity of their action.

The operating choices below are DAVINCI working defaults. They confer no authority and create no notification service. [MC1](CONCEPT_MC1_topic_continuity.md) preserves the decision and its history. [MC2](CONCEPT_MC2_concurrent_work.md) coordinates who can act. MC3 determines who needs to know and when. MC4 covers who is on duty, MC5 covers executive attention, and B3 covers delivery and retrieval.

## 1. Three opportunities to catch up

| Moment | Coordinator action | What the participant sees |
|---|---|---|
| While connected | Evaluate an authorized change against active assignments, dependencies, pending decisions and planned writes. | An immediate warning only when waiting could cause harm, an unauthorized action or an incompatible commitment. |
| At a natural checkpoint | Before publication, delegation, decision, handoff or session close, recheck the relevant authoritative records. Combine compatible updates. | One short account of the material differences, their sources and any remaining holds. |
| On return or reconnection | Verify the workspace and authority, compare the last reviewed baseline with current records, and reconcile gaps before resuming affected work. | The current decision, what it replaced, next action, owner and coverage limits. |

The checkpoint check remains necessary even when notifications appear healthy. During extended work, use MC1's periodic checkpoint. No polling interval, background session or delivery guarantee is assumed.

## 2. Which changes deserve attention?

First filter for authorization, including permission to disclose a topic's existence. Then ask whether the change affects this recipient's next action, required decision, deliverable or dependency. Mere membership in a shared parent topic is insufficient.

| Situation | Timing and recipient | Response |
|---|---|---|
| Access revoked, gate halted, or the planned action relies on a superseded decision | Immediately to the affected authorized actor and accountable owner through an available approved channel | Hold the affected action and state the condition for resuming. |
| Two contributors are about to replace the same artifact | Immediately to the writers and authorized integrator | Preserve drafts and pause publication pending reconciliation. |
| A credible conflict exists but no dependent action is imminent | Next relevant checkpoint, before reliance | Present both positions and identify who can resolve them. |
| Several updates refine a finding, complete a dependency or change a future step | Batch by topic for the next review | Summarize the net change and retain meaningful corrections in history. |
| Duplicate, unrelated update or cosmetic edit | No interruption | Retain permitted provenance if useful. Avoid repeat notifications. |

**Who may pause work?** Each participant can withhold its own affected action. Anyone with permission to share the concern can warn the appropriate recipient. Stopping another participant's assignment requires existing authority. An undelivered warning leaves the risk unresolved. The coordinator cannot claim that another session stopped without verification. Continue independent authorized work. Escalate to Ivan when his authority or judgment is actually required, or when a consequential risk needs his intervention before the next review.

## 3. Establish what the reader has seen

Use an authorized checkpoint for the recipient, topic and source. Record the last reviewed revision, evidence reference, outstanding exceptions and check time. A handoff can supply this baseline today. Never infer a person's review from another agent's receipt, or create profile memory from session output.

1. **Verify scope.** Honor the [pickup protocol](../../governance/everyday-continuity.md) and [trust rules](../../governance/federated-participant-trust.md). Recheck assignment, effective access and destination before using a return. Session identity alone supplies no grant.
2. **Find the baseline.** Prefer a stable topic ID and source revision. A provisional handle and cited checkpoint suffice for a design discussion. Without a reliable baseline, give a current-state briefing and mark earlier coverage unknown. Never claim a complete delta from an assumed last visit.
3. **Compare.** Check authoritative revisions and dependencies, including local changes absent from Git history. Use event identity and revision lineage to deduplicate. A later delivery or timestamp cannot supersede an approved decision. A changed sidecar or corrected payload requires fresh review even if the filename is unchanged.
4. **Reconcile.** If a revision is missing, retrieve a permitted snapshot and its decision history. If the gap remains, distinguish verified current state from incomplete history. Preserve competing claims for MC2 reconciliation. Hold only decisions or writes that depend on unresolved information.
5. **Advance carefully.** Keep delivery, review and approval distinct. Advance a reviewed checkpoint only for the sources and revisions actually reviewed. Carry unresolved holds forward. Do not advance across a missing interval or treat silence as approval.

Suggested change summary fields are topic reference, source and revision, prior decision, change and rationale, applicable authority, affected dependency, next action, owner, evidence and outstanding coverage. Generate a permitted summary for each audience. Do not expose protected metadata through counts, links or placeholders.

## 4. Channel health and failure

| Observation | Honest readback |
|---|---|
| Current, complete authorized check with zero results | “No new items in the checked scope.” Include scope and check time. |
| Partial results or disagreement between connector, mount and runtime | Identify what was checked and what remains uncertain. Reconcile against the authority before relying on completeness. |
| Cached or stale result | State the last verified point and which action needs a fresh check. |
| Offline, unconfigured or inaccessible source | Contents unknown. Keep the last verified checkpoint and retry at the next authorized opportunity. |

The [AI Bus charter](../../docs/ai-bus/BUS_AGENTS.md) treats external inbox returns as untrusted candidates pending deterministic vetting and Ivan's explicit approval. An arrival may call for review but cannot change the authoritative decision by itself. Never bypass a missing channel by moving material into another workspace.

## 5. Example of a return briefing

*Illustration using the two G5 reports. The assumed reader last reviewed the original failure.*

> **Changed.** The local repair preserved 120 of 120 events and produced one winner in all 90 paired claim tests. The earlier test lost 28 events.
>
> **Effect.** The repaired commands passed the isolated test. Ordinary file edits still require coordination. Keep independent drafts separate.
>
> **Next.** The authorized integrator should compare both drafts against the current baseline before publication. No new decision is needed from Ivan for that comparison.
>
> **Coverage.** Local [original test](../outputs/G5_isolated_concurrency.md) and [retest](../outputs/G5_repair_retest_20261214.md) only. No remote inbox check or distributed execution proof.

## 6. Evidence and remaining checks

The [closed offline rehearsal](../../continuity/receipts/RECEIPT_OI-cross-session-awareness-G4.md) demonstrated manual recovery. The [G4 round trip](../outputs/G4_MC1_milestone.md) recovered an explicit correction. Neither demonstrates automatic monitoring. The separate [two-session pilot](../../continuity/items/OI-topic-handoff-pilot.yaml) remains halted. These results do not authorize dispatch or restart.

| Proposed rehearsal | Observable pass condition |
|---|---|
| A routine update, duplicate and correction arrive out of order | One briefing reflects the authoritative correction and preserves the original source. |
| An offline participant returns with a missing revision | The gap stays visible until reconciled. No false claim of complete coverage. |
| A decision changes just before publication | Revalidation stops the affected write even if no alert arrived. Unrelated drafts continue. |
| An owner is offline during a dispute | Participants preserve evidence and continue within mandates. No implicit transfer or silent resolution. |
| A grant expires between delivery and pickup | The recipient receives no restricted details or relationship metadata. |
| Two sessions read the same update | One session's acknowledgment cannot suppress another recipient's outstanding review. |

No live monitoring or delivery was tested in this design pass. No new topic registration is needed. The remaining coordination question belongs to MC4: how does a duty change preserve an outstanding warning and its coverage limits without transferring authority?
