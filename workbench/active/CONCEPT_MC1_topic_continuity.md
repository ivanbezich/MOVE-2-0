# MC1 · Topic continuity across sessions

MOVE Common · tier-0-public · 14 December 2026 · Conceptual design

**User outcome.** Ivan can ask an authorized coordinator to “continue MC1” without finding the original chat. The coordinator identifies the topic, explains what changed, names the open question and states what it can do next. A new session can recover a decision without repeating the vote.

**Status.** The approved rules below consolidate the [decision record](../../continuity/current-state.yaml) and [capture policy](../../governance/mission-control-topics.md). Working defaults are DAVINCI recommendations for applying them. This document creates no registry, assignment, access grant, automation or implementation mandate.

## 1. Approved model

A topic is a question or outcome worth returning to, even when there is no project or task. MC1 preserves its identity and continuity. MC2 coordinates contributions and accountability. MC3 determines which changes matter to a returning participant. B2 preserves how the discussion evolved. A work-item lease controls execution on a work item. It confers no topic ownership.

| Element | Rule |
|---|---|
| Identity | Each confirmed topic has one immutable, globally unique ID, human aliases and an editable title. Renaming, moving or revising it preserves the ID. |
| Home | One owning Holon maintains the authoritative record. Mission Control assembles a view limited to authorized information. |
| Accountability | One accountable owner coordinates contributions. Confirmation alone creates no assignment. An absent owner retains responsibility. Disputed decisions wait for the owner or an explicitly authorized successor. |
| Structure | A topic may have several parents and nested children at any depth. Containment cannot form a cycle. Children retain independent identities, owners and lifecycles. |
| Views | Related topics can be grouped dynamically around an objective without changing containment, ownership or access. |
| Authority | Routine, reversible decisions within an existing mandate require a recorded rationale and audit trail. Escalate consequential changes, disputes and authority transfers before acting. |

## 2. From conversation to confirmed topic

1. **Capture silently.** Preserve the question, origin, relevant context and next step in the authorized working map. Leave rejected or deferred questions in their recorded disposition.
2. **Reconcile.** Compare existing topics, candidates and work items. Preserve source attribution, corrections and dissent. At close, [HARVEST](../../governance/harvest-protocol.md) checks for missed questions and reports reconciled overlaps, new candidates and coverage gaps, including when none emerged.
3. **Recommend a home.** DAVINCI weighs purpose and accountability first, then origin and authority. Privacy is a hard constraint. Hold ambiguous or consequential placements for confirmation. A missing destination stops placement. Never route private material to Common as a fallback.
4. **Confirm at a natural pause.** Present a short named set that the Principal can confirm together, narrow, merge, defer or discard. A checkpoint, continued discussion or silence leaves a candidate provisional. If the Principal is absent, defer review.
5. **Register within authority.** Only explicitly confirmed topics enter the owning registry. Verify the destination and existing accountability before publishing. Keep missing authority visible as a blocker. Confirmation does not authorize profile writes, change priorities, approve gates or grant access.

**Working defaults.** Use a temporary local reference during capture. At registration assign a UUID and retain earlier aliases for lookup. Scope alias searches to authorized homes. If two accessible matches remain, ask one disambiguating question. Never use a title or content hash as the permanent identity.

**Matching test.** Would one decision resolve both questions? “Which test chat should I reopen?” and “I lost track of the working chat” can share one candidate with two origins. “What changed while I was away?” can remain unanswered after the right discussion is found. Link MC1 and MC3 under a shared view. Preserve separate records when uncertain. For already confirmed duplicates, propose a surviving ID, preserve history and old references, and obtain the required authority before merging.

## 3. What survives

| Approved layer | Working minimum |
|---|---|
| Current state | ID or provisional reference, aliases, title, purpose, home, accountable owner or unresolved assignment, lifecycle, attributes, permitted relationships, latest decision, holds, next question and next authorized action |
| Evolution | Material change, time, contributor, source session, prior revision, rationale, decision authority, superseded guidance, alternatives, dissent and unresolved dependencies |
| Evidence | Authorized references to original conversations, files, findings and deliverables. Keep restricted evidence in its source domain. Suppress even a relationship's existence when disclosure is restricted. |

Capture material decisions, corrections, findings, disagreements, scope or ownership changes, lifecycle changes, dependencies, deliverables and changed next steps. Checkpoint long sessions periodically and reconcile at closure. Keep proposals distinguishable from approvals. A later timestamp alone cannot overturn a decision.

## 4. Lifecycle and parent closure

| State | Meaning |
|---|---|
| Provisional | Captured in the working map pending confirmation |
| Open | Confirmed and available for exploration |
| Active | Receiving attention |
| Parked | Intentionally deferred |
| Resolved | Question answered or outcome achieved |
| Archived | Retained for historical reference |

Topics can reopen. Blocked, delegated, disputed and awaiting approval are independent attributes that can coexist. No mandatory sequence applies after confirmation.

When a parent closes, DAVINCI reviews each affected child and recommends retaining, closing, reassigning or detaching it. Even the last parent's closure leaves the child unchanged pending an explicit decision. The normal authority rules apply.

**Working example.** If Continuity closes while Interoperability still needs B2, retain B2's state, owner and historical connection. Show the closed parent as historical in the view. Do not detach the relationship automatically. Record the reason once even if several paths reach B2. Reject a proposed parent link that creates a cycle. Defer the link if authorized evidence cannot establish that it is safe.

## 5. Movement across Holons

**Transfer** when the same question and purpose continue. Obtain explicit cross-Holon authorization, preserve the ID and history, and respect restrictions on each part of that history. **Derive** a separate topic when purpose, accountability, privacy requirements or intended outcome diverge. Give the derivative its own ID upon confirmation. Only authorized links may connect the two.

**Working defaults.** A change of custody alone can support a transfer. A separate mandate with its own outcome favors derivation. Keep the existing home authoritative until an authorized destination accepts custody. If acceptance fails, stop without creating a second authority. A reusable Common method derived from a personal experiment can carry a permitted general conclusion while the private experiment and its evidence stay local.

## 6. Parallel work and recovery

**Working defaults for cooperating harnesses**

1. At pickup, honor check-in requirements and verify the active workspace, identity, authority and source freshness under the [trust rules](../../governance/federated-participant-trust.md). Resolve the ID and read the current state first. Retrieve evolution and evidence only as needed.
2. Give a short cited readback covering the last decision, material changes, exact return point, holds and who owes the next result. If evidence is stale, missing or contradictory, identify the gap and hold only the affected action.
3. Write separate contributions referencing the topic and base revision. One authorized writer compares each contribution with the current revision. Reconcile compatible changes once, preserve disagreements and refer disputed outcomes to the accountable owner. A stale draft cannot silently replace newer state.
4. At close, follow the [everyday protocol](../../governance/everyday-continuity.md). Include goal, decision, superseded guidance, checkpoint, exact return point, owner, next action and evidence. Until automatic discovery is verified, supply the handoff path explicitly.

## 7. Evidence and acceptance

| Scenario | Required result | Evidence today |
|---|---|---|
| Resume in a different harness | Recover the precise question, corrections and restrictions | [G3](../outputs/G3_Common_readback_20261214.md) and [G4](../outputs/G4_MC1_milestone.md) used explicit paths. Unaided discovery remains unverified. |
| Two independent discussions | Preserve separate drafts and reconcile once | [Codex MC1](../outputs/PILOT_MC1_Codex_20261214.md) and [Hermes H4](../outputs/PILOT_H4_Hermes_20261214.md) demonstrated separate contributions. |
| Two writers or an interrupted write | Preserve each authorized change exactly once and withhold incomplete views | [G5](../outputs/G5_repair_retest_20261214.md) tested local work-item handlers. Topic publication and cross-machine coordination remain untested. |
| Two parents, one closure | Preserve child identity, remaining relationships and audit rationale | Design case only |
| Restricted or unavailable home | Withhold unauthorized information, preserve authority and avoid fallback | Design case only |
| Same alias or conflicting revisions | Resolve safely or hold the disputed change without losing either source | Design case only |

**Decision boundary.** No additional design ruling is required. Explicit topic confirmation, live deployment, assignments and cross-Holon transfers remain separate actions. For the current discussion, no new candidate emerged. The recovery questions already map to MC1, MC3 and B2. This review covers the available Common records only.
