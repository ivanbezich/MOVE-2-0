# MC2 · Concurrent work without fragmentation

MOVE Common · tier-0-public · 14 December 2026 · Conceptual design

**Outcome.** A contributor joining from Codex, Hermes or another authorized harness can answer four questions before acting. Who owes the next result? What may I change? What changed since my starting point? Where do I return my contribution?

## 1. Approved boundaries

The [portfolio](DAVINCI_portfolio_001.md), [MC2 absence decision](../../continuity/current-state.yaml) and [participant trust rules](../../governance/federated-participant-trust.md) establish the following limits.

- One accountable owner coordinates each topic and reconciles contributions. Several domains may participate under separate authority. A change of duty, session, harness or lease holder never transfers ownership.
- During an owner's absence, contributors may continue independently within existing mandates. Hold disputed decisions for the owner or an explicitly authorized successor. Succession requires an explicit transfer.
- Each receiving domain decides whom it recognizes. Recognition, assignment, disclosure, publication, approval and independent review are separate checks. Reassignment or further delegation requires authority. A handoff carries context only.
- Use one active workspace. Keep restricted evidence in its originating domain. Ask an authorized local reviewer for a permitted conclusion when necessary. Withhold even the existence of a relationship if restricted. If the destination is missing, hold that return.

The operating procedure below is a **working design**. It grants no permissions, assigns no participants and changes no runtime or approval gates.

## 2. Keep one answer to each question

| Record | Question it answers | Coordination rule |
|---|---|---|
| Conversation or session | Where did this observation originate? | Preserve provenance across sessions. |
| [Topic](CONCEPT_MC1_topic_continuity.md) | Which question persists and who owes the result? | Reuse one authoritative identity across parents and views. |
| Initiative | What larger outcome connects several topics or tasks? | Group related work without inheriting authority. |
| Assignment | What may this participant do, where and until when? | Check the grant against the intended action and current environment. |
| Task or work item | Which bounded deliverable is being executed? | Reuse an existing item when applicable. A discussion alone needs no execution claim. |
| Artifact | Which exact file, record or deliverable could change? | Identify the permitted writer and any overlapping destinations before editing. |
| Decision | What was settled, by whom and on what basis? | Separate proposals, approved outcomes, dissent and superseded instructions. |

Topic lifecycle, execution lane, assignment validity and lease expiry remain independent. A completed task may leave its topic open.

## 3. Before starting a contribution

1. Verify the active root, checkout, local edits, topic identity, current decision and return point. Check the receiving domain's recognition, assignment, expiry, data scope and permitted actions. If authority is missing, stop the affected action and identify the gap.
2. Record the baseline for the resources involved. Use the work-item version for transitions and a revision or content digest for each shared artifact. A Git commit alone misses uncommitted changes. Include the relevant decision and dependency versions.
3. Compare intended outputs with active work. Include generated files, shared indexes, ledgers and other side effects. Different topics can touch the same destination. If the writer is unknown or two participants need the same file, use separate drafts and designate an authorized publisher before integration.
4. Choose the smallest safe scope below. Recheck after a restart, role change, expired claim or incompatible update.

| Work | Default coordination |
|---|---|
| Independent analysis | Read authorized evidence and return a scoped proposal. |
| Different drafts in one checkout | Give each contributor a distinct destination. Avoid shared edits to the portfolio, handoff or current state during drafting. |
| Same topic or artifact | Draft independently against a named baseline. One authorized writer integrates each shared destination. Use a separate worktree only when code changes need isolation. |
| Mission Control mutation | For concurrent execution, claim the intended item, verify the active holder and current version, then use the supported transition command. Release only one's own claim after verification. |
| Separate machines or checkouts | Local leases provide no shared exclusion. Return proposals to the authorized home and serialize publication there. Hold shared mutations if that home is unavailable. |

## 4. Return and reconcile

**Minimum return.** Include topic ID or provisional handle, contributor and source session, mandate reference, baseline, destinations touched, proposed change, evidence and checks, outstanding disagreement, restrictions and the next question. Use the [everyday handoff](../../governance/everyday-continuity.md) for session closure. Keep private evidence out of Common.

The owner coordinates one reconciled result. A publisher may apply it only within existing authority. If the owner is unavailable, an already authorized contributor can still publish routine changes within scope. Do not substitute a new decision-maker.

| Condition at return | Action |
|---|---|
| Same finding from two sessions | Preserve both origins, record the finding once and retain any dissent. |
| Compatible findings with a current baseline | Combine them, attribute contributions and identify the single next action. |
| Baseline changed | Compare the original, current and proposed versions. Revalidate dependencies. Carry forward only unaffected findings and hold conflicting edits. |
| Disputed conclusion or competing decisions | Record both positions and the consequence. Preserve the last authorized decision while the affected question waits for the owner or authorized successor. |
| Expired mandate, revoked access or missing evidence | Stop affected use and publication. Verify authority again before relying on the return. Continue unrelated authorized work. |
| Interrupted or uncertain transition | Check the item and ledger. Retry the identical operation with the original key only after confirming its intended scope. On recovery conflict preserve pending files for review. |

Before publishing, verify the current baseline again under the applicable coordination mechanism. After publication, check the artifact, resulting version and event where applicable. Record the actor, rationale, evidence and remaining holds. Send MC3 the permitted change summary for catch-up. Leave a precise return point for the next session.

## 5. Worked example

Two contributors address whether a coordinator may resume from a cached checkpoint. One recommends immediate pickup. The other reports an access change in a restricted domain. The shared result can say that freshness and authority must be reverified, provided that conclusion is permitted. The restricted source remains local.

While the owner is away, the contributors can prepare a fresh permitted summary and document uncertainty. They cannot decide the disputed access question. When the owner returns, compare both contributions with current evidence and record the resolution once. An owner who lacks disclosure authority cannot grant it by reconciling the topic.

## 6. Evidence and limits

| Evidence | Demonstrated | Still unverified |
|---|---|---|
| [G4](../outputs/G4_MC1_milestone.md) | Codex recovered a corrected Hermes conclusion from an explicit handoff. | Automatic discovery and transfer across all harnesses |
| [MC1](../outputs/PILOT_MC1_Codex_20261214.md) and [H4](../outputs/PILOT_H4_Hermes_20261214.md) | Two live contributors produced separate portfolio drafts in one checkout. | Automatic detection of overlapping files |
| [G5 before](../outputs/G5_isolated_concurrency.md) and [after repair](../outputs/G5_repair_retest_20261214.md) | Two local Python workers preserved 120 of 120 events and resolved 90 of 90 paired claims with one winner after repair. | Live agent transitions, arbitrary file edits, power loss and distributed exclusion |

The [transition command](../../scripts/mc_transition.py) checks an active competing lease but permits an otherwise valid transition without a lease. The claim-first procedure above is therefore a coordination rule. The [storage lock](../../scripts/mc_storage.py) covers cooperating commands in one local checkout. It does not lock arbitrary drafts. The command recognizes replay by idempotency key. Use a unique key per logical operation and verify the matching event before treating a replay as proof of completion.

## 7. Remaining validation

- Two drafts target one file. Detect overlap before publication and preserve both drafts.
- Change a decision after a contributor starts. Reject a stale replacement and retain any compatible evidence.
- Remove the owner during a disagreement. Continue unaffected work without transferring authority.
- Revoke access before pickup. Withhold the restricted return, including sensitive relationship metadata.
- Repeat a return after interruption. Show one reconciled outcome, applicable event and explicit next step.

These are proposed acceptance cases. No new portfolio candidate, permanent registration, implementation or live exercise follows from this document. No additional design decision is required from Ivan. MC3 can use the change summary, baseline, affected scope and unresolved holds to determine what warrants an interruption.
