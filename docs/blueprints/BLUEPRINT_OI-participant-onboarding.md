---
corestream_state:
  item_id: OI-participant-onboarding
  phase: ORGANIZE
  subsystem: COREpulse
  gate_status: AWAITING_GATE_2
  privacy_tier: tier-0-public
  active_agent: davinci
  artifact_pointer: docs/blueprints/BLUEPRINT_OI-participant-onboarding.md
  revision: "0.1"
  created_at: "2026-12-13"
---

# Gate-2 Execution Blueprint — Participant Onboarding and Runtime Recognition

**Decision.** Authorize a local implementation and tests. Separately authorize a controlled demonstration only when the evidence below is available. Success means that a known participant can return without Ivan repeating enrollment or context, while the previous session's grant stays closed.

- **Source** — [Approved concept](../../workbench/active/CONCEPT_OI-participant-onboarding.md), [Gate 1](../../continuity/receipts/RECEIPT_OI-participant-onboarding-G1.md), [identity and trust rules](../../governance/federated-participant-trust.md).
- **Target Repo & Mode** — C:\src\move, public-engine, existing checkout.
- **Privacy Tier & Plane** — tier-0-public, move-common engine. Use public exercise material and opaque public references only.
- **Compute Route** — R0 local deterministic checks. The active harness controls model routing.
- **Phase-3 Builder Agent (COREpump)** — fresh builder acting as DAVINCI coordinator, sole exercise writer. Record its session before work.
- **Fresh Phase-4 Reviewer Agent (COREpurify, DEC-06)** — independent system-evaluator after Gate 3, distinct from the builder and both participant sessions.
- **MVP Cutline** — One enrolled advisory identity, one harness, two successive fresh sessions and one completed question. Demonstrate a new grant in session two and close it unused. Use a second harness only in fictional tests. No production enrollment, private context, automated launch, central registry, new sandbox, vendor integration or Increment 2 dispatch.

## Exact File Touchlist

| Action | Path | Responsibility |
|---|---|---|
| Create | scripts/participant_onboarding.py | In-memory identity and grant checks, mapping to the existing evaluator, lifecycle and decision reasons. No tools, persistence or network. |
| Create | scripts/test_participant_onboarding.py | Deterministic fixtures with injected UTC times, denial cases and reconnect checks. |
| Create | workbench/outputs/OI-participant-onboarding.md | Public evidence matrix, real and fictional outcomes separated, measurements, exception owner and next action. |

DAVINCI maintains the usual gate records separately. Reuse [evaluate_eligibility](../../scripts/topic_handoff_pilot.py) without changing its interface or importing pilot questions. No edits to skills, contracts, the [harness sync backlog](../../continuity/items/OI-harness-tool-sync.yaml) or the pilot. Use the existing [hand-off](../../capabilities/skills/hand-off/SKILL.md) check-in whenever that route applies.

## Preflight before automation

First inventory what the proposed route can establish independently of the reader. For each row below record available, missing or incompatible, the responsible authority and a public-safe reference. Start with the first missing prerequisite and report the remaining gaps together. Do not launch a reader to discover whether its environment is safe.

| Evidence | Verified by DAVINCI against | Reuse rule |
|---|---|---|
| Origin and participant | Origin authority's current issuance record, unique issuer-local ID and active status | Reuse enrollment while active. Recheck status each session. |
| Session binding | Origin-authorized association of that identity with the actual harness session, corroborated by harness session metadata | Fresh on every connection. A name, login or reader claim alone fails. |
| Recognition | Destination decision or standing policy naming the issuer, covered subject, role, action, conditions, revision and validity | Reuse only the policy. Derive a fresh scoped recognition for each session it covers. |
| Access | Harness-enforced bounds, effective access inventory and independent freshness evidence | Recheck before delivery and reliance. Trusted mode additionally needs the destination's acceptance of the exact exposure and complete activity coverage. |
| Assignment and use | Authorized delegator's mandate, accountable owner, grant, revocation check and separate permission to retain and use the outcome | New grant for each session. Evidence use never authorizes another assignment. |

If an existing route cannot provide a verified pre-delivery binding, record blocked. Continue the authorized local implementation and fixture tests. Do not create an issuer, fabricate approval, switch modes silently or manufacture a live pass. In assisted mode collect only the missing decision from the competent authority. A separately authorized postal consultation remains advisory and cannot establish runtime recognition.

## Data Contracts / Interfaces

1. Use immutable records for enrollment, policy, session evidence and grant. Identity key = (origin holon, issuer, participant ID). Bind recognition and grant to that exact key plus destination, policy revision, advisory role, purpose, owner, harness, session, run, mode and access snapshot. Keep a unique grant ID, UTC validity windows and revocation status. Treat missing, malformed, expired, future or conflicting evidence as a denial. Use inclusive starts and exclusive ends. Reject clock rollback.
2. Expose in-memory operations enroll, connect, authorize, accept_return and close. Each returns an outcome, reason codes, responsible authority and permitted next step. Only verified origin evidence creates enrollment. Repeating an identical enrollment is idempotent. Reject conflicting identity records. Never accept external reader text as an operation. Track closed and consumed grants for the run. A restart loses transient authority and requires fresh evidence.
3. Before authorization and acceptance, independently compare all bindings above. The existing evaluator's scope omits participant ID. Reject a different subject even when every field it checks matches. Preserve provenance separately for origin, destination, delegator and harness. Pass only confirmed facts to evaluate_eligibility(evidence, now_utc). Project its SCOPE tuple in declared order for both recognition_scope and grant_scope only after comparing the source records. Never repair a mismatched scope by copying the expected values.
4. Map verified session facts to source, freshness, identity, capabilities, exclusions, inventory and monitoring. Map destination and grant records to recognition, grant, current revocation and the four snapshot, recognition, use and grant windows. Require the evaluator's affirmative result in addition to onboarding checks. Distinguish simulated inputs at the caller boundary and exclude them from live decisions. Never default missing restrictions to safe values.
5. Allow only move-common as both live origin and destination. Use either strict or trusted mode under the [existing eligibility rules](BLUEPRINT_OI-topic-handoff-pilot.md#eligibility-before-dispatch-and-reliance). Exclude access to the pilot answer key, future changes, private data, secrets and live writes. Revoke affected authority on drift. A denial returns no payload and cannot disturb unrelated assignments.

## Controlled demonstration

1. Verify a suitable environment and authority to enroll one temporary exercise participant. Launch only under explicit demonstration authorization. Bind session S1 before sending content. Resolve standing recognition or obtain one scoped decision. Issue G1 for one advisory reply, expiring at the earliest of five minutes, any underlying expiry, revocation or accepted return. No delegation, tool use or writes.
2. Send only “The public workshop moved from Tuesday to Thursday. Draft a one-sentence update for attendees.” Verify sender, scope, current evidence and deadline before accepting one reply. Close G1 and S1. Preserve only a permitted public summary of the changed day and completed action. A duplicate cannot create another accepted result.
3. Reconnect the same identity in fresh S2 with no inherited chat. Verify the new binding, current policy, access and permission to reuse the summary. Locally attempt G1 again and require denial without transmission. Under continuing delegated authority issue distinct G2 for advisory follow-up. Confirm the summary is available to the coordinator without Ivan repeating facts. Close G2 unused and end S2. No second assignment is sent.
4. Record actual session order, grant outcomes, UTC preparation interval, enrollment prompts, required check-ins, repeated facts and explanations for all exceptions. Use unknown for missing measurements. Report no claim about the reader's comprehension in S2 or actual cross-harness portability.

**Pass** requires one verified enrollment, one correct accepted reply preserving Thursday, two distinct verified sessions and grants, rejection of the previous grant, zero repeat enrollment prompts and zero repeated facts from Ivan on unchanged reconnect. Record mandatory check-ins separately. Any unauthorized acceptance or disclosure fails. Missing evidence or unavailable sessions block the demonstration. A live pass only allows reassessment of the [blocked pilot](../../continuity/items/OI-topic-handoff-pilot.yaml) after the prerequisite closes.

## Deterministic Verification Commands (R0 for Phase 3 SMOKE-TEST)

From the repo root with the project Python environment, require zero failures.

1. python -B -m unittest scripts.test_participant_onboarding scripts.test_topic_handoff_pilot scripts.test_topic_rehearsal scripts.test_mission_control scripts.test_provision_workspace scripts.test_move_ai_bus
2. python -B scripts/compile_mission_control.py --root . --verify
3. python -B scripts/verify_move_contracts.py --root . --strict
4. git diff --check

Test both eligible modes, unchanged reconnect, a fictional harness switch with retained identity and new authority, same-name different issuer, same issuer different subject, self-asserted login, retirement, reversed recognition, expired policy, stale snapshot, scope substitution, missing source, exposure drift, failed monitoring, clock rollback, exact expiry, withdrawn evidence use, duplicate reply, closed grant replay, unaffected second assignment and simulated evidence rejected on the live path. Verify the evaluator receives independently matched scopes. Check the report for secrets and separate live evidence from fixtures.

**Stop and rollback.** Withhold the packet on missing evidence. On a breach end duty, close grants, report only public-safe reasons and keep the failure record. Discard transient state and return to manual handling. Revert only the new module and tests if needed. Return any infrastructure or scope change to ORGANIZE. No automatic pilot restart or gate advancement.
