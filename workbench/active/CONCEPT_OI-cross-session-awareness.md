---
corestream_state:
  item_id: OI-cross-session-awareness
  phase: ORGANIZE
  subsystem: COREpulse
  gate_status: GATE_1_APPROVED
  approved_by: ivan-bezich
  approved_at: "2026-12-13"
  active_agent: davinci
  artifact_pointer: workbench/active/CONCEPT_OI-cross-session-awareness.md
  privacy_tier: tier-0-public
  created_at: "2026-12-13"
  revision: "0.1"
---

# Mission Control | Multi-topic orchestration and continuity

**Gate 1 approved by Ivan · 13 December 2026** · [Approval receipt](../../continuity/receipts/RECEIPT_OI-cross-session-awareness-G1.md)

**Approved concept.** A persistent topic workspace with one accountable owner, bounded parallel contributions and a single reconciled return. Use synthetic, read-only collaboration as the first acceptance scenario. Keep the [existing coordination item](../../continuity/items/OI-cross-session-awareness.yaml) as the anchor. No new initiative or repository is needed.

**What success feels like.** Ivan says “Branch this and keep going.” DAVINCI recognizes the new question, checks whether it already exists and preserves the current discussion. Two eligible participants can investigate different aspects under an existing mandate. Later, Ivan can resume from another eligible session and see what changed, where reviewers disagree and which decision needs him. He does not have to remember where the conversations took place.

**Why now.** The first conversation produced 28 provisional threads plus a capacity question. Three agents subsequently returned independent read-only reviews in one Codex thread. The coordinating session reconciled them manually. The next session still depends on someone reconstructing the current question, authority and changes. The cost of waiting is repeated briefing, duplicated investigations and stale decisions. No measured savings or provider capacity are assumed.

## Recommended scope

| Decision | Required behavior |
|---|---|
| Recognize and consolidate | Follow [MC-TOPIC-01](../../governance/mission-control-topics.md). Capture silently and recover omissions at closure. A distinct purpose is the primary reason to split. A different AI, channel or phrasing alone is insufficient. Keep sensitive evidence within its boundary even when the question is shared. |
| Preserve lineage | After explicit confirmation a topic retains its identity across sessions, merges, pauses and downstream initiatives. Preserve meaningful changes in intent, evidence, rejected alternatives, dissent, outcomes and remaining questions. Reference related work instead of forcing every conversation into C.O.R.E. |
| Establish accountability | One owner owes the next result. Authorized domains can relate to the same question. Ownership, duty, contribution, approval and data access are separate. If the owner is absent, accept permitted contributions and hold disputes for reconciliation. Record explicit transfers. |
| Queue or dispatch | Check purpose, authority, privacy, dependencies, resources, overlapping assignments and the cost of interruption. Dispatch independent work only within an existing mandate and budget. Queue work when prerequisites or capacity are missing. Escalate exceptions together. Preserve the harness's model-routing authority. |
| Support multiple entry points | Resume through a compatible session, a verified handoff or an authorized postal return. Where supported, create or reconnect sessions within mandate. Keep human-mediated channels available. Do not assume direct agent connectivity, a common account or an always-on AI. |
| Coordinate duty | Routine status checks may surface changes. Invoke judgment on demand, on material events or at authorized reviews. Interrupt only when delay threatens a decision, safety or costly rework. Otherwise reconcile at natural pauses. State freshness and distinguish unavailable, partial and verified-empty sources. |
| Reconcile once | Relate each return to its original question and known revision. Preserve competing interpretations. Assess impact on linked topics before treating a prior conclusion as current. Share only permitted implications. Give Ivan a consolidated decision queue. |

**Two different permissions.** A provisional topic can surface work already covered by a mandate. Any such work must cite that mandate independently. Capturing or confirming a topic never grants execution authority. If no mandate exists, keep the proposal queued. Example phrases describe the intended experience, not new standing authority.

## Alternatives and costs

| Approach | Benefit | Trade-off |
|---|---|---|
| Continue manual chat and handoff | Lowest setup effort. Useful baseline. | Ivan must reconstruct dependencies and reconcile stale results. |
| Make each topic a work item | Existing lanes and checks are immediately familiar. | Exploratory ideas accumulate premature owners, gates and review load. |
| **Recommended · Confirmed topics linked to existing work** | Supports parallel inquiry while preserving one outcome, independent of chat provider. | Requires explicit reconciliation, freshness checks and discipline about duplicate records. |
| Introduce permanent autonomous coordination immediately | Potentially faster notification. | Unproven benefit against standing compute, permission renewal and maintenance costs. Defer. |

## First operating case and proposed acceptance tests

Use fictional participants and a single synthetic question about restoring a session after access changes. Compare the current manual handoff with the proposed flow using the same evidence. These are future checks, not completed tests.

1. **Capture.** Mention the same issue twice, introduce a separate concern and omit a third from live capture. At closure HARVEST finds the omission. Present one grouped review. Confirm one named candidate. Only that topic persists. No implied assignment.
2. **Parallel contributions.** Give one session the resume question and another the access question under a fictional read-only mandate. A third request duplicates the first. Identify the overlap and preserve a single owner. A missing grant or exhausted capacity queues work. Neither session writes to authoritative records.
3. **Duty rotation.** Change the duty holder while the owner is offline. Keep contributions attributable. No inherited private access, approval rights or owner change. An unavailable inbox must not appear empty.
4. **Stale return.** Change a premise after dispatch. Return two conflicting findings and replay one. Produce one reconciliation with both sources, unresolved dissent and affected topics. No duplicate promotion or silent overwrite. A restricted source stays private even if linked.
5. **Cold resume.** Give a fresh participant only authorized records. It must identify the question, owner, last decision, current constraint, affected work and permitted next action without the original conversation. It must distinguish a proposed action from permission to execute.
6. **Lineage.** Let the confirmed topic produce an initiative, then merge a related discussion. A reviewer must still recover each origin and why the recommendation changed. A topic may also end without an initiative.

**Success measures.** Require zero wrong-domain disclosures, duplicate promotions, unapproved writes or silent ownership transfers. Compare manual restatements, interruptions, time to useful work, queued age and reconciliation effort. A faster return that merely shifts more work to Ivan is a failure. Record the baseline before setting numerical performance targets.

## Supporting assessments

| Reviewer | Evidence and challenge | Consequence |
|---|---|---|
| GALILEO | [Session discovery](../../apps/visualizer/backend/app/services/session_service.py#L163) combines events, leases, heartbeats and conversation data. [Handoff](../../capabilities/skills/hand-off/SKILL.md) requires user check-in. [Bus charter](../../docs/ai-bus/BUS_AGENTS.md) covers postal exchange. | Reuse these where their mandates fit. Seeing a session does not establish duty. Preserve mandatory handoff check-ins. Do not assume that every background contribution must launch a user handoff. |
| Solution Architect | The [work-item contract](../../config/schema/work-item.schema.json) serves governed execution. [Leases](../../scripts/mc_transition.py#L148) are temporary and scoped to work items. | Keep topic, session, assignment and work item distinct. Require one reconciled outcome even if someone resumes through another channel. |
| Security | [Transition checks](../../scripts/mc_transition.py#L148) reject some conflicts and stale versions. A session label cannot establish identity. [Lease files](../../.gitignore) are local. Separate worktrees do not share a reliable global reservation. | Limit the initial case to read-only contributions. Require independent evidence for simultaneous claims, expired leases, stale returns and cross-worktree visibility before authorizing concurrent writers. |
| DAVINCI | The first case exposed repeated decision prompts and a risk of treating the Captain as the sole approval path. | Protect interactive capacity. Allow asynchronous contributions within mandate. Escalate consequential choices in batches. |

**Evidence limits.** Three separate Codex agents delivered static reviews. No cross-provider duty transfer, concurrent writer safety, live private access or persistent topic service was demonstrated. [Earlier synthetic findings](GALILEO_personal_holon.md) concern workspace integrity and remain separate.

## Portfolio reconciliation

The [first map](DAVINCI_topics_001.md) and [portfolio review](DAVINCI_portfolio_001.md) are provisional working notes. Twenty-nine handles were grouped into eleven candidate discussions. This brief does not confirm them, assign proposed leads or change board priorities.

| Disposition | Subjects |
|---|---|
| Include now | MC1–MC6, B1–B3 and S4 where they concern capture, ownership, bounded work, human exchange, reconciliation, attention and inbox visibility. |
| Link as constraints | D1 for harness independence, S1 and O2 for authority, O1 for authorized views, H3 and S3 for interruption and recovery. Their larger designs remain separate. |
| Keep independent | S2 integrity remediation, H1/H2/H4 inheritance, D2–D4 professional learning, P1–P4 personal continuity, O3 onboarding and X1 seven-layer concern. X1 remains parked. |

**HARVEST update.** Preserve lineage under MC1 and bounded dispatch under MC2. Record one additional provisional question, **MC7 · Decision impact analysis**, arising after the portfolio review. When a decision changes, which related conclusions require reconsideration, and who may be informed? Link MC3 and S1. Test the narrow case in step 4. The broader capability remains unconfirmed. Total across both captures is 30 candidate handles. No unseen sessions were reviewed.

## Independent remediation scope

Keep [workspace integrity](../../continuity/items/OI-personal-workspace-integrity.yaml) separate. The future remediation owner must demonstrate three outcomes using disposable fixtures.

- Correct private destination on first provisioning. Stop before private retrieval or writes when the target is absent, mismatched, overridden outside scope or disappears.
- Repeated provisioning preserves instructions, identity bindings, current state and history or refuses the operation before changing existing files.
- Identify which local actions remain verifiable without Common schemas. Hold unverifiable transitions and promotions. Distinguish loss of Common from loss of the private destination.

These findings block affected live onboarding and upgrades. They do not block conceptual work using fictional cases. No remediation is authorized here.

## Approval boundary

**Approved scope** includes the bounded first case and the separation of topic ownership from duty and authorization. Under the [C.O.R.E. lifecycle](../../governance/core-lifecycle.md#L12), Gate 1 covers concept only. Blueprint commissioning, implementation, testing, background execution, new repositories, topic registration, changes to mandates and external synchronization require their own authority.

The existing card still describes a personal-plane backlog item. The proposal has broader Common relevance. Preserve its identifier and resolve scope classification explicitly before any tracker change. The Personal Holon conversation remains in CONCEIVE.
