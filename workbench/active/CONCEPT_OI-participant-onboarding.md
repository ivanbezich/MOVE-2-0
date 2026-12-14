---
corestream_state:
  item_id: OI-participant-onboarding
  phase: CONCEIVE
  subsystem: COREspark
  gate_status: GATE_1_APPROVED
  privacy_tier: tier-0-public
  active_agent: davinci
  artifact_pointer: workbench/active/CONCEPT_OI-participant-onboarding.md
  revision: "0.1"
  created_at: "2026-12-13"
---

# Participant Onboarding and Runtime Recognition

**[Gate 1 approved](../../continuity/receipts/RECEIPT_OI-participant-onboarding-G1.md).** Demonstrate that one returning participant can resume advisory duty in a fresh session without Ivan repeating enrollment. DAVINCI must be able to explain who the participant is, what this session can reach and what it may do now.

## Why this precedes Increment 2

The [pilot preflight](../outputs/OI-topic-handoff-pilot.md) rejected four candidate and mode combinations. The [evaluator](../../scripts/topic_handoff_pilot.py) checks facts supplied by a coordinator. It cannot establish their provenance. The shared checkout also exposes the answer key. Onboarding addresses the evidence gap. An eligible environment remains a separate condition.

## First demonstration

Limit the work to MOVE Common, public exercise data, one advisory role, two consecutive sessions and one small question unrelated to the blind pilot. Use one available harness for the actual demonstration. Test portability with a second fictional harness and clearly separate those results. Start by checking whether a real route can supply independent evidence before investing in automation.

| Moment | DAVINCI's action | What Ivan sees |
|---|---|---|
| First contact | Verify the originating holon's participant reference and status. Compare the declared harness capabilities with observable evidence. Apply the destination's current recognition policy. | One scoped decision if no standing policy covers the case. |
| Assignment | Bind a verified session, effective access, owner, permitted action, purpose and expiry to a new grant. Check eligibility before sending any content. | A ready status or the precise missing condition. |
| Return | Recheck access and authority, reconcile one answer and end duty. Retain only authorized evidence of the outcome. | One answer with sources and any unresolved objection. |
| Reconnect | Verify the new session against the same issuer and participant. Reuse valid recognition within policy. Reject the previous grant. Issue a fresh grant only within delegated authority. | No repeated enrollment or briefing when policy and evidence still suffice. |
| Change or withdrawal | Block the affected action on identity retirement, withdrawn recognition, changed access or missing evidence. Preserve unrelated assignments. | One actionable exception identifying the responsible authority. |

## What travels and what stays local

Apply [MC-IDENTITY-01 and MC-TRUST-01](../../governance/federated-participant-trust.md). The originating holon keeps the identity record. The destination keeps recognition and grant decisions. The harness supplies current evidence. Common defines the shared meaning of these records. Exchange only the minimum approved references. No credentials, private profiles or raw session histories enter Common.

- **Native route.** Use verified harness capabilities and session evidence where available. Reuse the [harness synchronization work](../../continuity/items/OI-harness-tool-sync.yaml) as a design input. A declared capability is a claim to check.
- **Assisted route.** Show missing evidence and who can supply it. Preserve the [handoff check-in](../../capabilities/skills/hand-off/SKILL.md) whenever that procedure applies. Human confirmation cannot establish technical isolation.
- **Postal route.** A separately authorized public consultation may return a contribution through the AI Bus. The sender gains no operating privileges. Never silently substitute this route for an independent blind reader.

## Acceptance and failure

1. Demonstrate one verified enrollment, one completed bounded assignment and a second session bound to the same participant with a different grant. Record actual human prompts, repeated facts, preparation time and decision reasons. Target zero repeat enrollment prompts and zero repeated facts on an unchanged eligible reconnect. Count required check-ins separately.
2. Deny a matching display name from a different issuer, an unverified login, replay of a previous session's grant, an expired or retired identity, reversed recognition, changed access and a missing evidence source. Explain which condition failed without exposing protected details.
3. Map independently obtained evidence to the existing eligibility checks. Separate origin and domain decisions from harness observations. Reassess recognition and grant scope for the new session even if the underlying standing policy is unchanged. Never mark a fact verified merely to complete the input.
4. If only fixtures work, report the live demonstration as blocked. Record the smallest missing capability. Completing onboarding permits a new [Increment 2 preflight](../../docs/blueprints/BLUEPRINT_OI-topic-handoff-pilot.md), never automatic dispatch or Gate 3.

## Trade-offs and limits

**Architecture.** A central identity directory would duplicate origin records and create a dependency for every holon. Keep the first demonstration small. Avoid a new service, provider routing rules, a mandatory global registry or production adapters.

**Operations.** Re-enrolling on every login would burden Ivan. Reusing a previous session's permissions could authorize a different environment. Reuse the policy decision only while its scope and validity hold. Check session evidence each time.

**Independent review.** A familiar reader can still see the answer key. Keep all pilot materials out of the onboarding example. Identify any need for a separate isolated environment before commissioning infrastructure.

**Next decision.** Review the [commissioned blueprint](../../docs/blueprints/BLUEPRINT_OI-participant-onboarding.md) for Gate 2. Implementation, real enrollment and pilot execution remain outside this brief.
