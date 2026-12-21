# Participant onboarding | MOVE Common

**Live demonstration blocked before launch.** The first missing prerequisite is a current origin issuance record. DAVINCI found no independent evidence that an active exercise participant had been issued an identity. The [role roster](../../capabilities/skills/davinci/references/primary-council-roster.md) describes duties. A role, display name or login cannot establish issuance.

## Live preflight

The [Gate 2 receipt](../../continuity/receipts/RECEIPT_OI-participant-onboarding-G2.md) names coordinator `/root/onboarding_builder` and permits a qualifying exercise. The coordinator checked MOVE Common records and available session capabilities before any reader launch. The [prior route inventory](OI-topic-handoff-pilot.md) records the same access limitations. No reader was used to probe a boundary.

| Evidence | Status and responsible authority | Public basis |
| --- | --- | --- |
| Origin and participant | Missing. MOVE Common origin authority must confirm issuance, issuer-local ID and active status. | [Identity rule](../../governance/federated-participant-trust.md) |
| Session binding | Missing. The origin and harness must corroborate the actual fresh session before delivery. No independent binding source was available. | [Preflight requirements](../../docs/blueprints/BLUEPRINT_OI-participant-onboarding.md) |
| Recognition | Missing. The MOVE Common destination must identify a covered subject, revision, conditions and validity for this action. | [Trust rule](../../governance/federated-participant-trust.md) |
| Built-in access | Incompatible in both modes. The harness exposes tools and a shared checkout containing the pilot answer key and future changes. | [Route inventory](OI-topic-handoff-pilot.md) |
| Local CLI access | Missing in both modes. A read-only option leaves tool access, workspace visibility and freshness unverified. Trusted mode also lacks complete inventory, enforcement, activity coverage and destination acceptance. | [Route inventory](OI-topic-handoff-pilot.md) |
| Assignment and use | Conditional exercise approval available. A participant-specific mandate, grant, revocation check and separate permission to retain and reuse the outcome are missing. The delegator and destination own these decisions. | [Gate 2 scope](../../continuity/receipts/RECEIPT_OI-participant-onboarding-G2.md) |

No live enrollment, S1, S2, grant, transmission, acceptance or retained summary occurred. No duty arose to revoke. UTC preparation start, end and duration are unknown. Enrollment prompts, mandatory check-ins, repeated facts and repeated explanations on reconnect are unknown. The exercise stopped before those measurements. No inference about effort, comprehension or cross-harness portability follows.

**Exception owner and next action.** DAVINCI should first obtain current issuance evidence from the MOVE Common origin authority, then confirm that the origin and harness can bind an actual session before delivery. Resolve the remaining rows before attempting the exercise. Keep manual handling and the [handoff check-in](../../capabilities/skills/hand-off/SKILL.md) where applicable. Refer any infrastructure change to ORGANIZE. The [pilot](../../continuity/items/OI-topic-handoff-pilot.yaml) remains halted.

## ORGANIZE proposal for Ivan · 2026-12-14

Keep the existing card halted. DAVINCI remains the sole accountable coordinator. The proposed first participant is a distinct, temporary DAVINCI advisory identity. This chat has repository access and cannot serve as that reader, issuer or independent reviewer.

**Decision requested.** Approve a revised Gate 2 scope covering one Principal-issued exercise identity and qualification of one existing strict session route. No new sandbox, production registry, pilot dispatch or gate advancement. If no route qualifies, keep manual handling and return infrastructure design for a separate decision. This proposal records no approval.

1. Ivan acting for the move-common origin would issue one authenticated, revisioned decision with an issuer identifier, never-reused local subject ID, display name, exercise purpose, UTC start and exclusive end, and active status. Verify the latest decision directly with the origin on each connection and before delivery or reliance. A superseding retirement by Ivan ends all bindings and grants immediately. Reject stale copies, conflicting revisions and unavailable status even after restart. Keep only public references here.
2. Before content, require an origin-authorized association of that exact key with a fresh harness session ID and run, independently matched to harness metadata. Require a harness-enforced empty context apart from approved instructions, no tools, files, credentials, connectors, network or writes, and current independent inventory and activity evidence. Check again at return. Stop on drift. The helper checks supplied attestations and cannot authenticate their sources.
3. Separately record the move-common destination's recognition policy, revision, subject, owner, role, workshop purpose, strict conditions and UTC window. Apply it anew to each binding and access snapshot. Obtain separate permission for retention and reuse of the public summary and a Principal mandate for the coordinator to issue the two bounded grants.
4. Follow the approved demonstration only after all checks pass. Bind each grant to the complete session scope, with no delegation and at most five minutes, ending earlier on underlying expiry, revocation or consumption. Close S1 after one verified return. In fresh S2 recheck all sources, reject G1 locally, then close G2 unused. Retire the exercise identity and verify denial. Preserve independent review for a later gate.

**Checkpoint verification.** HEAD 1528408 and the blueprint digest matched the handoff and receipt. No current issuance or independent binding surfaced. Shared checkout access remains incompatible and CLI isolation remains unverified. No launch or transmission. Python 3.14.6 lacked jsonschema by default. With jsonschema 4.23.0 in a temporary dependency directory, all 74 tests and strict contracts passed. The ignored Mission Control snapshot differed in active leases, timestamp, commit and hash. Regenerated derived views passed verification at 36e13bbab1a622e5. No source card or approval changed.

## Fictional checks only

The [local tests](../../scripts/test_participant_onboarding.py) use injected times and simulated references. They exercise strict and trusted decisions, one accepted return in S1, duplicate rejection, G1 replay denial in S2 and closure of unused G2. A separate fictional harness switch retains the identity and requires new authority. The tests check denial on drift and continued operation of an unrelated assignment. They exercise decision logic only. No reply content or human interaction is measured.

The [helper](../../scripts/participant_onboarding.py) requires current coordinator checks from each source and a fresh run ID after restart. Strict mode permits absent trusted-only exposure and monitoring references. It still requires explicit capability limits, inventory, boundary enforcement and clean activity. DAVINCI remains responsible for authenticating evidence, checking the actual reply and retaining only a permitted public summary.
