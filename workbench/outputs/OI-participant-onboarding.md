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

## Fictional checks only

The [local tests](../../scripts/test_participant_onboarding.py) use injected times and simulated references. They exercise strict and trusted decisions, one accepted return in S1, duplicate rejection, G1 replay denial in S2 and closure of unused G2. A separate fictional harness switch retains the identity and requires new authority. The tests check denial on drift and continued operation of an unrelated assignment. They exercise decision logic only. No reply content or human interaction is measured.

The [helper](../../scripts/participant_onboarding.py) requires current coordinator checks from each source and a fresh run ID after restart. Strict mode permits absent trusted-only exposure and monitoring references. It still requires explicit capability limits, inventory, boundary enforcement and clean activity. DAVINCI remains responsible for authenticating evidence, checking the actual reply and retaining only a permitted public summary.
