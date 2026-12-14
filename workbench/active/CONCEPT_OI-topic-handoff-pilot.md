---
corestream_state:
  item_id: OI-topic-handoff-pilot
  phase: CONCEIVE
  subsystem: COREspark
  gate_status: AWAITING_GATE_1
  active_agent: davinci
  artifact_pointer: workbench/active/CONCEPT_OI-topic-handoff-pilot.md
  privacy_tier: tier-0-public
  revision: "0.1"
  created_at: "2026-12-13"
---

# Increment 2 | Branch a question and bring the answer back

**Decision for Ivan.** Approve a small two-session handoff as the next concept. DAVINCI coordinates one public-safe question in MOVE Common. A second real session receives a bounded task, returns its findings and ends. The first session resumes the original discussion with one reconciled result.

**Why this increment.** [Increment 1](../../continuity/receipts/RECEIPT_OI-cross-session-awareness-G4.md) demonstrated safe fictional state changes and tested summary comprehension. The workflow still relies on a person or agent to prepare the actual assignment, spot an outdated premise and bring the answer back. The next question is whether that round trip saves the Principal from repeating context without shifting excessive work to the coordinator.

## Proposed first use

Use an existing public operating question from the [walkthrough](WALKTHROUGH_OI-cross-session-awareness.md). A second request for the same objective has arrived. Should it receive a new assignment, or should the existing queued job be reconsidered?

1. **Branch.** The coordinator records the interrupted question, one owner, scope, allowed public excerpts, source revision and return condition. The reviewer receives those excerpts without the full conversation. It has no write access to the register.
2. **Continue.** While the reviewer works, the coordinator continues the original discussion. Introduce a controlled change in the exercise, such as a deadline passing. Keep it separate from the real tracker.
3. **Return.** The reviewer explains the original recommendation and cites its premise. Replay the identical return. Check whether the coordinator recognizes the changed condition, labels the outdated advice, preserves useful reasoning and avoids duplicate work.
4. **Resume.** Present one short answer stating what changed, what remains disputed, who owns the decision and what may happen next. Restore the original question. A failed, unavailable or late handoff stays visibly unresolved.

The existing [user-driven handoff](../../capabilities/skills/hand-off/SKILL.md) requires a check-in. Preserve it wherever that route applies. Use only a participant with verified eligibility under a separately authorized exercise mandate. Do not ask the Principal to authenticate a routine event twice. No automatic launch rights are implied.

## How to decide whether to keep it

Compare a manual handoff and the proposed workflow with equivalent public questions and the same access limits. For each arm record the actual start, first usable answer, repeated context, clarification prompts, operator preparation and correction effort, and unresolved disputes. Separate any simulated deadlines from elapsed time. Mark unavailable human measurements as unknown.

| Required outcome | Failure condition |
|---|---|
| One accountable owner and one reconciled result | A duplicate is accepted or duty silently changes authority |
| A premise change is visible before reliance | An obsolete answer becomes current without review |
| Context travels in both directions | The Principal must reconstruct the original conversation or manually merge findings |
| The receiver can explain the decision and limits | Relevant evidence, dissent, restrictions or the next action are lost |
| Only approved public context crosses sessions | A participant gains unintended access, changes live state or uses an unapproved channel |

Stop on any boundary violation. If the receiver is unavailable, return control to the coordinator and retain the manual procedure. If the trial adds effort without a measurable benefit, retain manual handoffs and investigate the cause before expanding.

## Alternatives and scope

**Recommended:** one coordinator and one independent reader within a single eligible harness. This isolates the coordination problem at low operational cost. Continuing manual handoffs is the baseline. Adding multiple providers immediately introduces account mapping, channel reliability and cost variables that obscure whether the basic exchange works.

No production dashboard, new repository, persistent topic registration, autonomous dispatch, external AI Bus transmission, private data, concurrent authoritative writers or permanent scheduling policy. The [capture rule](../../governance/mission-control-topics.md) still applies. The private-workspace hold is unchanged. Unknowns include availability of the required participant, real human effort and scale. No cost or time saving has been assumed.

Gate 1 would approve this concept only. Blueprint preparation, execution, testing and release remain separate decisions. The [successor card](../../continuity/items/OI-topic-handoff-pilot.yaml) tracks this proposal without reopening the completed rehearsal.
