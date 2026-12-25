# Federated participant trust and identity

**Federated Participant Trust (`MC-TRUST-01`) · Principal-approved principle · 2026-12-13**

MOVE Common establishes minimum constitutional requirements. Each holon determines whom it trusts within its own domain. Trust across domains requires explicit recognition by the receiving domain.

## Applying the principle

- **Common sets the floor.** [Data classification](data-classification.md), workspace separation, [gate authority and independent review](core-lifecycle.md) apply across harnesses. A holon may impose stricter conditions. Common maintains the rules. Participant records and grants belong to their governing domains.
- **The destination decides.** The authority responsible for a resource decides whether to recognize a participant for that resource. Recognition may be individual or covered by an explicit standing policy with defined issuers, evidence, scope and conditions. Record who recognized whom, on what basis, for which domain and for how long. Recognition is directional and does not propagate through a third domain.
- **Separate trust from action.** A recognized participant still needs a valid assignment from an authorized delegator. Bound it to the accountable owner, participant, domain, purpose, permitted actions, data scope and end condition. A grant cannot exceed the delegator's authority or bypass a gate. Re-delegation requires explicit permission. One owner may coordinate across several separately authorized domains.
- **Check the actual environment.** A familiar login, role name or shared DAVINCI context alone proves neither authority nor isolation. Recheck identity, effective access and grant validity when changing harnesses or sessions and before relying on a return. Distinguish technical limits from behavioral instructions. On missing evidence, revocation, expiry or incompatible rules, withhold the affected action and return the decision to the owner.

## Example

If domain B recognizes a reader from A for one dashboard, that reader still needs permission to view it. Viewing grants no right to approve a task. Domain C makes its own decision even if it recognizes B. A reply to A remains subject to B's disclosure rules and A's intake rules.

The [decision record](../continuity/receipts/RECEIPT_OI-topic-handoff-pilot-federation.md) covers the federated principle. Numeric trust levels, a central registry and any specific harness qualification remain outside this decision.

## Federated identity ownership

**Origin-Owned Participant Identity (`MC-IDENTITY-01`) · Principal-approved principle · 2026-12-13**

Each originating holon owns and maintains the persistent identities it issues to its participants. MOVE Common defines shared rules for representing, verifying and recognizing those identities across domains and harnesses. The origin is authoritative for issuance, changes and retirement. The receiving holon remains authoritative for local recognition and access under Federated Participant Trust (`MC-TRUST-01`).

Identify a participant in the context of its issuer. Two holons can use the same display name without referring to the same participant. A harness supplies evidence about a particular session. A login or role label alone cannot establish that the session represents an origin-issued identity.

Changing harnesses can preserve the participant's identity. Each session must establish its own binding and applicable authority. Identity continuity alone transfers no private context, grant, ownership of a task or gate authority. A destination can withdraw recognition without deleting the origin's identity.

[Decision record](../continuity/receipts/RECEIPT_OI-participant-onboarding-identity.md). Concrete evidence formats and onboarding mechanisms remain subject to design.
