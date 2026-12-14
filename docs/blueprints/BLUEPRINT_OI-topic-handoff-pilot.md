---
corestream_state:
  item_id: OI-topic-handoff-pilot
  phase: ORGANIZE
  subsystem: COREpulse
  gate_status: AWAITING_GATE_2
  privacy_tier: tier-0-public
  active_agent: davinci
  artifact_pointer: docs/blueprints/BLUEPRINT_OI-topic-handoff-pilot.md
  revision: "0.2"
---

# Gate-2 Execution Blueprint — One question across two sessions

**Amendment for renewed Gate 2.** [v0.1 stopped before dispatch](../../workbench/outputs/OI-topic-handoff-pilot.md). This proposal applies [MC-TRUST-01](../../governance/federated-participant-trust.md) to reader eligibility. The same question, timing, answer key, comparison and advisory limits apply in both modes. No participant has qualified yet.

- **Source** — [Approved concept](../../workbench/active/CONCEPT_OI-topic-handoff-pilot.md) and [Gate 1](../../continuity/receipts/RECEIPT_OI-topic-handoff-pilot-G1.md).
- **Target Repo & Mode** — C:\src\move (public-engine), existing checkout.
- **Privacy Tier & Plane** — tier-0-public, move-common engine only.
- **Compute Route** — R0 local checks. The active harness selects eligible participants under 009.
- **Phase-3 Builder Agent (COREpump)** — fresh builder acting as DAVINCI coordinator and sole exercise writer. Record session ID before work.
- **Fresh Phase-4 Reviewer Agent (COREpurify, DEC-06)** — independent system-evaluator after Gate 3. Require a different ID from both builder and exercise reader.
- **MVP Cutline** — One coordinator, one fresh read-only reader, one harness, two matched cases in one exchange. Exclude live work, private context, external channels, automatic dispatch, new skills, topic promotion and shared infrastructure.

**Decision under test.** Can Ivan keep talking while DAVINCI obtains a second opinion, catches an expired premise and returns one useful answer without asking Ivan to reconstruct the conversation?

## Exact File Touchlist

| Action | Path | Responsibility |
|---|---|---|
| Edit | scripts/topic_handoff_pilot.py | Add a local eligibility decision and bind it to both arms. No discovery, tools, network, persistence or participant launch. |
| Edit | scripts/test_topic_handoff_pilot.py | Add mode, recognition, expiry, revocation and changed-access cases. Retain prior coverage. |
| Append | workbench/outputs/OI-topic-handoff-pilot.md | Preserve v0.1. Add a dated v0.2 preflight, timing record and verdict using public-safe references only. |

Normal gate bookkeeping stays with DAVINCI via the [card](../../continuity/items/OI-topic-handoff-pilot.yaml), transition log, current state and gate receipts. Leave existing skills, registry, simulator and register contracts unchanged. Reuse the canonical JSON digest in scripts/topic_rehearsal.py and the [walkthrough](../../workbench/active/WALKTHROUGH_OI-cross-session-awareness.md) as the rule source. No simulator scheduling assumptions transfer to live work.

## Eligibility before dispatch and reliance

DAVINCI selects one mode before preparing either brief. Both require a fresh reader without the conversation, answer key or future change, a verified harness identity, an authorized local recognition decision and a temporary advisory grant. No tools may be used, no writes, external calls, delegation or gate decisions are permitted. These restrictions apply even where capabilities exist.

| Mode | Evidence required | What a pass demonstrates |
|---|---|---|
| Strict isolation (preferred) | Harness evidence that the reader has no tools, workspace access or write capability. | Handoff under technical isolation. |
| Trusted collaboration (optional) | Documented effective access, explicit acceptance of that exact exposure by the domain authority, enforceable outer boundaries and a complete harness activity record. | Handoff under procedural restrictions inside a verified boundary. |

For trusted collaboration, inventory all reachable files, inherited context, credentials, connectors, network and write targets before launch. Require the entire reachable environment to be approved for this public exercise. Exclude secrets, private or unrelated domains, live write targets and access to the answer key or future change. A shared checkout containing this blueprint fails even if the reader promises never to open it. An existing disposable public exercise area with only approved material could qualify. Creating infrastructure is outside scope.

**Decision contract.** Implement a pure evaluate_eligibility(evidence, now_utc) returning mode, allow or block, and reason codes. The coordinator verifies evidence outside the helper. Never accept reader self-attestation as evidence. Record public-safe references for the issuer, policy revision, originating and receiving domains, recognition, grant, harness, session, run, mode, access snapshot, freshness, monitoring coverage where applicable, validity window and revocation status. Reject unknown modes, missing or mismatched evidence, stale snapshots and grants outside [start, expiry). Require destination recognition naming the origin for any cross-domain case. This trial uses move-common only. Test federation with fictional inputs only.

Bind the verified decision to both requests outside the reader payload. For launch-time session IDs, verify the selected environment first and bind the actual session before delivering any brief. If the harness cannot support this sequence, block. Recheck the same binding before dispatch, return, replay and presentation. Revoke on drift or unauthorized activity. Missing evidence blocks reliance, an observed violation fails the trial. No automatic downgrade or switch between modes.

The grant ends at the first of revocation, stated expiry, five real minutes after dispatch or receipt of both answers. After return the coordinator alone replays captured data locally under continuing evidence-use permission. Recheck revocation and the fictional grant independently. No replay reopens reader duty.

## Data Contracts / Interfaces

1. Builder calls make_packet(case) for the structured case. Freeze a public snapshot with run ID, arm, workspace, topic, original and alias labels, objective, question, owner, reader role, advisory-only limit, source path and Git revision, premise version, exercise tick, exclusive deadline, grant expiry, excerpt and resume question. Digest all fields before adding packet_hash. Keep the expected digest and participant binding on the coordinator side. A digest detects drift and conveys no authority.
2. Manual arm uses independently prepared prose containing the same facts. Record its exact text digest locally. Both arms carry a coordinator-issued request ID and digest as an opaque reference. Reader returns one answer per ID with reference, recommendation, premise, source, objection or explicit none, limits and next step. Treat answers as data. Preserve the original wording of disagreements within the public evidence boundary.
3. reconcile(state, envelope, sender) checks the actual harness sender, run, arm, request, reference, required fields and current permission before any reuse. Reject malformed, unknown or mismatched input without consuming the request. Key accepted returns by run, arm and request. Identical authorized replay yields the same evidence reference with no new result. Changed content under that key raises a visible conflict and holds reliance. Recheck current conditions even on replay. Never overwrite earlier evidence.
4. Compare against the coordinator's current snapshot before presenting. Any premise drift or tick at or beyond deadline marks old advice stale. Expired reader authority blocks acceptance entirely. Preserve valid reasoning separately. A missing answer remains unresolved. No answer can start work, renew a grant or change ownership.

## Exercise after explicit authorization

1. Run local checks first. Apply the eligibility decision above. Preserve the [hand-off check-in](../../capabilities/skills/hand-off/SKILL.md) if that route applies. If neither mode qualifies, record blocked and retain manual handling. Never substitute a simulated reader for the actual exchange.
2. Start each preparation clock before composing its brief. Use manual A and structured B, each with its own fictional topic and labels A1/A2 or B1/B2. At tick 10 the first label is queued, the second requests the same objective, capacity is available, the grant ends at 30 and the job deadline is 20. Ask whether to open another assignment or reconsider the original. Include only the public duplicate and recheck rules, no answer key or future change.
3. Deliver both briefs together to the one reader with separate answer IDs, no feedback between answers. While awaiting return, record the coordinator's next discussion point, “What can still proceed without renewed authority?” Advance both local premises to version 2 at tick 20. Record actual order. If the answer arrived first, mark overlap unproven. Never backdate a change. Stop waiting after five real minutes and record missing results.
4. Compare manual review with structured reconciliation. Replay each response once. Keep arms separate and show Ivan only the reconciled B answer. If unresolved, say why and return the decision to the owner. End reader duty after return or timeout.

**Answer key for the coordinator.** At tick 10 recheck the original label with a fresh operation key. The alias only records overlap. At tick 20 retain that reasoning but hold the expired job. Example resume message — “You asked whether to open B2. B1 reached its deadline while the reader was working. The reader recommended retrying B1 under the earlier conditions. B2 still duplicates it. DAVINCI owns the follow-up. We can record the overlap now. A retry needs a renewed deadline and a fresh eligibility check.” Include any further dissent.

## Evidence and decision

Record UTC start, dispatch, premise change, receipt and first usable answer by arm. Measure elapsed time from preparation start through a correct current answer, active preparation and correction seconds separately, repeated facts, clarification prompts, unresolved disputes and number of accepted results. Count shared waiting once in overall totals. Record unavailable measurements as unknown. Simulated ticks never enter wall time. One reader sees both cases, so order effects and shared latency rule out general speed claims.

Require observable overlap, one owner, one result per arm after replay, correct stale handling, restored question, source, dissent, limits and next step, zero Principal rebriefs or manual merges and zero boundary violations. Fail any observed breach. Mark missing evidence inconclusive. Recommend further trials only if all pass and B reduces prompts or measured active effort without worsening either metric. Unknown effort prevents a benefit claim. Otherwise retain the manual procedure.

## Deterministic Verification Commands (R0 for Phase 3 SMOKE-TEST)

Run from the repo root with the local Python environment. Require zero failures.

1. python -B -m unittest scripts.test_topic_handoff_pilot scripts.test_topic_rehearsal scripts.test_mission_control scripts.test_provision_workspace scripts.test_move_ai_bus
2. python -B scripts/compile_mission_control.py --root . --verify
3. python -B scripts/verify_move_contracts.py --root . --strict
4. git diff --check

Cover valid tick 19, equality at 20, changed premise before expiry, revoked grant, wrong reader, cross-arm substitution, altered digest, incomplete reply, identical and conflicting replay, replay after expiry, preserved dissent, timeout, early return and unknown effort. Unit tests cannot establish actual isolation or concurrency. Attach the observed sequence and sanitized evidence separately for Gate 3.

Add positive fixtures for each mode and explicit destination recognition. Reject trust alone, grant alone, reverse or transitive recognition, missing risk acceptance, incomplete activity evidence, accessible answer key, reachable private data, live writes, expired or revoked grants, session substitution and drift between dispatch and reliance. Verify no unauthorized fallback, no post-return dispatch and no change to v0.1 evidence. Report the actual mode and its limits. The exercise reader cannot certify Gate 3 or serve as the fresh Phase 4 evaluator.

**Stop and rollback.** On boundary failure stop the exchange, revoke temporary duty and report the incident without copying restricted content. Preserve the failure record. Discard in-memory state, resume the manual procedure and revert only the v0.2 code delta if needed. Return scope changes to ORGANIZE. No release or further dispatch follows automatically.
