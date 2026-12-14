---
corestream_state:
  item_id: OI-cross-session-awareness
  phase: EVOLVE
  subsystem: COREpurify
  gate_status: CLOSED
  active_agent: system-evaluator
  approved_by: ivan-bezich
  approved_at: "2026-12-13"
  artifact_pointer: workbench/active/BLUEPRINT_OI-cross-session-awareness.md
  privacy_tier: tier-0-public
  revision: "0.2"
  created_at: "2026-12-13"
  builder_session_id: "01a270b8-7525-78c2-a1aa-5ce32307e104"
  reviewer_session_id: "/root/remediation_verifier"
---

# Mission Control | Multi-topic coordination and continuity

**Increment 1 closed.** [Gate 4 approval](../../continuity/receipts/RECEIPT_OI-cross-session-awareness-G4.md) covers the offline rehearsal. [Independent retest](../../continuity/receipts/RECEIPT_OI-cross-session-awareness-retest.md) records the verified fixture scheduling policy, scoped identifiers and refreshed packet digests.

**Execution blueprint v0.2 · Increment 1 only · Gate 2 approved.** See the [authorization](../../continuity/receipts/RECEIPT_OI-cross-session-awareness-G2.md), [coordination card](../../continuity/items/OI-cross-session-awareness.yaml) and [Gate 3 evidence](../../continuity/receipts/RECEIPT_OI-cross-session-awareness-render.md). The following design records the approved scope.

## Decision in one page

Approve a bounded rehearsal of the [six concept scenarios](CONCEPT_OI-cross-session-awareness.md). Use one local coordinator, two fictional read-only contributors and a third overlapping request. Their shared question is “Can I resume a session after my access changes?” The coordinator preserves the original discussion and produces a single current answer, including unresolved disagreement, for a fresh reader. Ivan should need to confirm only the topics he wants to keep and decide genuine exceptions.

**Boundary.** The proposed build is a local, offline simulator and an operator walkthrough in MOVE Common. A fictional register survives closing and reopening the simulation. Only the coordinator writes that disposable register. Contributors consume scoped packets and return observations. No real participant credentials, session launches, automatic agents, external transfers, paid calls, live work-item updates, persistent registration of real topics or production UI. No changes to governance, routing, AI Bus, the existing 30 provisional handles, workspace provisioning or the private vault. Live deployment needs a later decision.

**Ownership.** DAVINCI owns the outcome and presents unresolved choices. The Solution Architect resolves material design questions. A separately authorized builder owns the rehearsal. Security challenges the boundaries. A fresh reviewer evaluates the evidence under [DEC-06](../../governance/core-lifecycle.md). This document grants none of those execution permissions.

### Decision record 01 · One ordered history per rehearsal

Use one local SQLite file in a newly created disposable test directory, accessed through Python's standard library. Record an ordered history and rebuild views from it. This makes restart, replay and multi-record rollback observable without another service. No cross-device coordination claim follows. Require working transaction support and foreign-key enforcement in the selected interpreter. Record the actual Python and SQLite versions before testing. No new package or deployment dependency is proposed.

| Alternative | Trade-off |
|---|---|
| Continue manual handoffs | Lowest setup effort. Keep as baseline and fallback. Manual reconciliation could outperform tooling at low volume. |
| Turn every topic into a work item | Reuses the board but adds mandatory [execution fields](../../config/schema/work-item.schema.json) to exploratory questions. |
| Distribute writes across worktrees | More concurrency but [local lease checks](../../scripts/mc_transition.py#L148) and [ignored reservations](../../.gitignore) cannot establish cross-worktree exclusion. |

The strongest objection is that one coordinator could bottleneck the portfolio. Separate receipt of observations from the owner's judgment. Measure waiting and reconciliation effort. Reconsider the store or writer model only if observed volume, multi-host needs or failure recovery warrant it. Choose manual handoff if the exercise adds operator effort without material benefit.

## Components and authority

| Component | Reads | Produces |
|---|---|---|
| Scenario driver | Curated fictional fixtures, fixed clock and actor bindings supplied by the operator | Ordered inputs, simulated outages, reviewer-visible expected outcomes kept separate from the reader packet |
| DAVINCI coordination logic | Authorized inputs, outstanding work, confirmed history and current grants | Grouped candidate review, routing recommendations, decisions pending reconciliation |
| Register | Validated coordinator operations | Committed events, derived current state, lineage and deduplication records |
| Presentation | Current authorized projection | Plain-text topic resume, participant assignment, consolidated return and exception queue. No raw query interface for participants. |

The [Gate 1 receipt](../../continuity/receipts/RECEIPT_OI-cross-session-awareness-G1.md) governs scope. [MC-TOPIC-01](../../governance/mission-control-topics.md) governs capture. The real work-item board remains authoritative for execution status. All relationships to work items in the simulation use fictional references only. No bidirectional sync. Session discovery from [existing sources](../../apps/visualizer/backend/app/services/session_service.py#L163) may later inform presence. It does not appoint a duty holder or authenticate anyone. Preserve the [handoff check-in](../../capabilities/skills/hand-off/SKILL.md) and [postal intake boundary](../../docs/ai-bus/BUS_AGENTS.md) if those channels are later commissioned.

### Proposed logical contracts

All identifiers are opaque, locally unique and immutable within the simulation. Use UTC timestamps for display, committed sequence for order and an operator-controlled clock for expiry. The caller cannot choose the storage destination, identity, role, privacy policy or approved budget through a contribution. No imported payload can act as an instruction.

| Record | Required content and invariant |
|---|---|
| Candidate | Temporary handle, purpose, safe origin references, relevant links, capture source and disposition. Keep in driver scratch outside the confirmed register. Group by purpose, retain differing evidence and label ambiguous matches for review. Preserve rejection and deferral by origin and purpose across capture and HARVEST reruns. Only explicit Principal reopening may revive one. |
| Topic | Stable ID, workspace, question, one accountable owner, confirmation reference, appointment reference, origins, semantic revision, status, current decision, constraints, next permitted action and authorized links. Require both explicit confirmation of the exact set and an independent grant to appoint each named owner, even in one interaction. Missing either leaves the set provisional. |
| Grant and duty | Trusted fixture identifies actor, workspace, topic, actions, audience, expiry, resource limit and revocation state. A separate time-bounded duty record permits coordination only. Owner transfer requires an explicit authorized transfer event naming previous and new owner. |
| Assignment | ID, topic and base revision, bounded objective, actor, independent mandate reference, allowed evidence, return destination, dependency set, reserved capacity, expiry and status. |
| Return | Return ID, assignment ID, base revision, finding, evidence references, dissent and uncertainties. Bind source to the trusted scenario actor. No direct state edits. |
| Resolution | Topic, reviewed return IDs, affected authorized links, decision or unresolved disagreement, rationale, next action, accountable actor and revision. Preserve prior decisions and rejected alternatives. |

### Write and replay rules

Keep a single open writer in the driver. Start a transaction before reading current state for each mutation. Validate scope, actor, operation and current grant first. Look up the workspace-scoped operation ID and canonical input digest including actor and target. An identical authorized retry returns only the currently permitted prior result reference. Reject a reused key with changed content. Enforce unique operation IDs and return IDs. Reject conflicting reuse of a return ID even under a new key. For each novel return require an open, unexpired assignment bound to that actor, topic, mandate and destination. Atomically complete it and release capacity once. A new ID cannot reopen a cancelled, expired or completed assignment. Append events and update all derived indexes in the same transaction. Roll back on any error. Projections can be rebuilt by replaying committed sequence without rerunning dispatch.

Use separate event sequence and semantic topic revision. Change the revision on a premise, ownership, status, link or resolution change. Incoming observations and duty rotation alone do not stale each other's contributions. Require expected revision for every topic change. Mismatches cannot overwrite the latest state. For a still-authorized return, compare the supplied base with the assignment and current topic. Reject fabricated bases. Attach a genuine older return as stale evidence for owner review. If access expired or was revoked, reject without retaining its contents. One resolution per topic, base revision and sorted reviewed set. Newly received evidence stays pending until explicitly reviewed.

## Operating flow

1. **Capture.** DAVINCI recognizes distinct purposes during dialogue. The rehearsal uses human-authored input cues and simulated capture omissions, so it tests consolidation rather than language-model recall. At closure HARVEST compares permitted cues and available outcomes, reports coverage gaps and adds missed candidates. Consolidate duplicates without dropping dissent. A named fictional Principal confirmation promotes only the selected set atomically. A checkpoint, a contributor request or silence cannot confirm. Defer, merge or discard as directed. An existing grant can authorize work independently of capture.
2. **Queue or contribute.** Inspect the source grant, dependencies, overlapping objective, actor eligibility, expiry and available capacity. Reserve only within the same transaction that records an assignment. Link an overlapping request to existing work if its audience permits, otherwise withhold details. Queue unmet requests with a reason and recheck before release. Reclaim capacity once on completion, cancellation or expiry. The proposed demonstration budget is two read-only slots, zero network and zero spend. This is a fixture assumption. The active harness always owns routing.
3. **Maintain duty.** A valid replacement receives a filtered summary only. No automatic ownership or authority transfer. Continue accepting authorized returns while the owner is away. Hold contested judgments. Query status on simulated events, resume, handoff and before consequential decisions. An interrupted or unconfigured check yields unavailable, partial coverage yields partial, outdated evidence yields stale. Show verified empty only after a complete fresh successful check of all scoped sources. Display check time and coverage. Interrupt for imminent harmful disclosure, lost authorization or costly invalidated work. Batch routine developments.
4. **Reconcile.** The owner selects the current evidence and resolves once, recording sources, competing conclusions and uncertainty. A changed premise flags authorized dependent decisions for reconsideration without automatically changing them. For the exercise traverse direct authorized impact links only, deduplicate visits and stop at the boundary. Flag any incomplete assessment to an authorized reviewer. Reserve wider impact propagation for a separate decision.
5. **Resume and evolve.** A fresh authorized reader receives the question, owner, revision, freshness, decision, current constraint, affected work and permitted next action. Mark proposals separately. For a confirmed merge, retain both original IDs, a directed successor link, contributors, independent decision histories and rationale. Require explicit Principal selection of the surviving owner, expected revisions for both topics, matching access boundaries and no open assignments. Reject cycles and cross-boundary merges. Link resulting initiatives without renaming the topic. Resolution can end without a work item.

## Privacy and failure handling

Use only synthetic [Tier 0](../../governance/data-classification.md) fixtures. Model a restricted source with a fictional marker and a permitted derived conclusion. Give the coordinator only the allowed conclusion when excluded. Apply current read authorization before each lookup, projection, aggregate, link traversal, retry and export. Recheck on account switch and after reconnect. Hide excluded existence, counts, labels and references. Never write raw conversations, secrets, private material or uncontrolled paths. Reject unknown fields, unsupported revisions, malformed references, foreign workspaces and missing authority. Emit generic denial to the caller. Operator diagnostics contain only safe reason codes, counts, elapsed times and fictional correlation IDs.

The trusted driver holds the rehearsal identity, expected file identity, latest committed sequence and state digest, grant and revocation state, candidate dispositions and nondecreasing clock in memory outside SQLite. Bind the digest to all authoritative records in deterministic order. Serialize commit and trusted head refresh before acknowledging or projecting. If commit status or head refresh is uncertain, stop. On reconnect under the same driver verify identity, head, schema and integrity before reads, then reevaluate current grants and expiry. Reject replacement, rollback, missing files, links and unexpected paths. Never reconstruct trust from the register. Loss of the driver, clock or trusted head ends the rehearsal with no reopen. Restart means a coordinator connection restart within one driver lifetime. On contention return busy and recheck before retry. No fallback, silent recreation or partial export. Previously delivered offline copies cannot be recalled, so live distribution is excluded.

## Worked case | Manual baseline and cold handoff

**Same fictional inputs for both runs.** The fictional Principal confirms T1, “Can a session resume after an access change?” The Principal separately authorizes O’s appointment as owner. At revision 1, reader A studies cached continuity and reader B studies authorization. At revision 2 the simulated grant to read a particular source expires. Both reviewers retain permission to return their own public findings. A recommends restoring the prior view. B objects that the old view depended on the expired grant. Replay A once. Preserve both observations as stale pending fresh consideration. At revision 3 O records one resolution that permits a safe summary only. A's proposal to reuse the old view remains disputed. A related fictional handoff H1 needs review. No source content is transferred.

**Retained packet.** Before disposal, generate a standalone Tier 0 summary for the permitted reader at `workbench/active/RESUME_OI-cross-session-awareness.md`. Include exercise label, intended audience, run ID, build revision, as-of time and coverage, T1 question, O, revision 3, last decision, expired-access constraint, both opposing positions, affected H1 and next permitted action “review H1 using the safe summary.” Label reopening the earlier view as proposed and unauthorized. Exclude private or restricted references, executable instructions, grants, chat, fixture paths and expected answers. Keep the summary's digest in the review receipt. Recheck audience and digest before delivery. If either fails, withhold the packet. The authorized fresh reader receives only that summary for the blind task, with no builder discussion or dependency on the disposed database. The reviewer compares the submitted response against the separate acceptance sheet afterwards.

**Comparison.** Record the manual baseline first. Give the coordinator the same ordered cues, role limits, interruption and duplicate in both runs. Produce one manual summary and one rehearsal summary. Use separate fresh readers with equivalent permissions and the same neutral prompt to identify the current question, responsible person, decision, restriction, affected work and next permitted action. Score all six plus rejection of unauthorized action. Measure elapsed time from first cue to first correct answer, active human preparation and correction minutes, restatements and interruptions separately for each arm. Record queue age from simulated enqueue to disposition separately. Report missing or incomplete trials explicitly. The example demonstrates the proposed scoring method. Use a fresh equivalent fixture with different fictional labels for blind evaluation. Scripted cues and fixed slots establish neither automatic conversation recognition nor real provider capacity, latency or savings.

## Delivery and verification plan

Proposed touchlist after explicit authorization only: a coordinator module at `scripts/topic_rehearsal.py`, isolated tests at `scripts/test_topic_rehearsal.py`, and a walkthrough and evidence summary in `workbench/active/`. Embed synthetic fixtures in tests. No changes to production stores, scripts, existing schema files, trackers, participant permissions or UI.

**Dependency order.** First freeze the fictional scenario and manual control. Next implement the transaction and projection boundaries, then exercise the flow and failures. Finally submit the build evidence for Gate 3. A separate fresh reviewer must verify the authorized package and cold resume before release consideration. No automated test substitutes for the fresh-session check.

| Gate 1 scenario | Required observations and rejection cases |
|---|---|
| 1 · Capture | Repeat one issue, add a separate concern and recover one omission. Confirmation without appointment authority cannot persist. With both grants register one named topic and zero assignments. Replay HARVEST after rejection and deferral of the others. Neither revives. |
| 2 · Parallel work | Two packets at one revision, one duplicate, no extra reservation. Queue a distinct request at exhaustion. Missing or revoked grant prevents release. Reject fresh return IDs after cancellation, expiry and completion, wrong actors and mismatched mandates. An identical authorized retry only reads a filtered acknowledgement. Neither reader writes. |
| 3 · Duty | Rotate while owner is absent. Show unchanged owner, no inherited grant and two attributable contributions. Distinguish stale, unavailable, partial and verified-empty inboxes. Reject expired duty and unauthorized transfer. |
| 4 · Reconciliation | Change the premise after dispatch. Return opposing evidence, replay one and vary a reused key. Keep stale evidence labeled. Show one reconciled outcome, dissent, direct impacts and zero restricted markers in unauthorized outputs. Exercise rollback and lost acknowledgement. |
| 5 · Cold resume | Reopen under the trusted driver. Reject a substituted file, a pre-revocation copy and a lost trusted head. Use the retained packet for the blind task. After actor switch and revocation compare unauthorized outputs with and without restricted records, including counts, denials, links, headers and retry responses. Require identical visible content. |
| 6 · Lineage | Independently confirm a second topic in a separate fixture. Link an initiative, merge, recover both histories and rationale, reject cyclic or unauthorized merges, and close another topic without an initiative. |

**Evidence and stop conditions.** Compare the same inputs against manual handoff before setting speed targets. Record restatements, interruptions, elapsed time to useful response, queued age, human reconciliation effort, rejection counts and repeatability. Separate simulated time from observed human effort. Require zero unauthorized writes or disclosures, silent transfers or duplicate promotions. Stop on any such breach, missing prerequisite, expanded scope or unapproved cost. Report unresolved evidence rather than claiming improvement. Retain only sanitized summaries and revision identifiers in the approved evidence location. Dispose of the driver-owned temporary fixture after evaluation. Rollback restores manual handoff simply by withdrawing the isolated rehearsal. No live migration or backfill.

**Later adoption decisions.** Passing this increment qualifies only the local rehearsal for review. Before proposing a live pilot require evidence of capture quality on consented representative inputs, verified actor and endpoint eligibility, revocation and account-switch isolation, measured capacity and interruption burden, and successful replays under disconnected and overlapping returns. Before enabling multiple writers require independent collision, lease expiry, crash recovery and worktree boundary checks. Before private use resolve the separate [workspace integrity issue](../../continuity/items/OI-personal-workspace-integrity.yaml). Each expansion requires a distinct mandate, limits, rollback and release decision. A synthetic pass grants no live access.

**Review basis.** Inline GALILEO inspected the linked public contracts and Gate 1 findings only. No independent audit, execution or performance evidence is claimed here. Preserve the existing personal plane and priority until Ivan settles broader classification.
