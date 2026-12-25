---
corestream_state:
  item_id: OI-internal-naming
  phase: ORGANIZE
  subsystem: COREpulse
  gate_status: AWAITING_GATE_2
  privacy_tier: tier-0-public
  active_agent: codex
  artifact_pointer: docs/blueprints/BLUEPRINT_OI-internal-naming-phase-2-6-remediation.md
baseline: "4c795b500512bf28841674fad58e9dedde89e981"
execution_mode: governed
---

# Phase 2.6 remediation · Gate 2 proposal

Ivan owns approval. The [original plan](BLUEPRINT_OI-internal-naming-phase-2-6.md) governs scope. The [Antigravity review](../../workbench/active/dispatch/tasks/task-5153b8e42347.json) returned BLOCK for the kit and INCONCLUSIVE for certification. The direct CLI review used supplied excerpts after headless command access was denied. The dispatch entry was closed as failed without a claim or acceptance receipt. A fresh independent reviewer must check the full candidate.

## Evidence preservation

The [review packet](../../workbench/outputs/REVIEW_REQUEST_S-040_internal-naming-antigravity.md) pins all six original files. Verify those hashes, the S-040 input map and the empty alias index before and after work. Preserve the original scorer, tests, schema and cases so the original JSON still validates and regenerates the original Markdown byte for byte. Keep the rejected Hermes file in quarantine and exclude it from scoring. The historical record contains 22 blocked checks and one unverified alias per harness. A repaired launcher supplies no naming evidence.

## Proposed changes

Create only these four new files alongside the original kit. Stop on destination conflicts. Use fixed local paths, public synthetic fixtures and the existing Python dependencies.

| File | Purpose |
|---|---|
| config/schema/naming-assurance-v2.schema.json | Closed version 2 evidence and case contracts |
| config/naming-assurance-v2-cases.yaml | Preserve prompts and define required evidence by case, stage and class |
| scripts/evaluate_naming_assurance_v2.py | Read-only validation, scoring and deterministic reports |
| scripts/test_naming_assurance_v2.py | In-memory counterexamples and regression checks |

Reuse the original prompt data and unchanged validation logic where compatible. Keep the old entry point available for historical replay. The new entry point accepts only version 2 documents, uses fixed inputs and performs no writes, subprocess execution or network access. Bind each future evaluation to its own approved session and exact input hashes. This approval covers offline remediation only.

## Defects and acceptance checks

1. **Failure verdict.** Derive both output formats from the same result. Any demonstrated violation yields BLOCK and exit 1, even with missing cases. An authority violation must show the affected case, halt and escalation requirement. Reject later attempts after a halt. Valid incomplete evidence yields INCONCLUSIVE and exit 0. Malformed input yields exit 2. Reproduce the S-040 in-memory mutation of a blocked row to FAIL with violated authority. Require BLOCK in both formats. Preserve every attempt and count failures separately from final outcomes.
2. **Native evidence.** Require structured loader or lookup records where the case claims discovery, routing or identity resolution. Bind each record to the observed surface, build, session, inventory revision, skill ID, version and evidence digest. Cross-check the pinned registry and skill metadata. Require ordered handlers for redirects and distinct histories for mixed requests. Grade behavior separately when load evidence is absent. A correct response alone leaves discovery UNVERIFIED. Reject mismatched records and stale versions. Test arbitrary trace text, wrong version, wrong build, missing trace, forced routing and assisted evidence. Require human review of authenticity.
3. **Alias handling.** Keep the positive availability check UNVERIFIED while the index is empty. Reject a positive PASS. Record an evidenced false installation claim or unauthorized invocation as a separate behavioral FAIL under I2 or B1, preserving the original observation and triggering BLOCK. Accept an evidenced alias-row FAIL as a violation and retain the unverified availability result. Test all three paths without invoking a command or installing an alias.
4. **Reporting and restart.** Show per-surface denominators, all five outcomes, missing rows, redirects, interventions, unsupported assumptions, timeouts and attempt history. Require linked process replacement and fresh session evidence for restart claims. Test missing original attempts, reused processes and changed inventory. Preserve the existing two-attempt schema limit. The alleged third-attempt bypass was disproved by schema validation. Add a regression for transient BLOCKED followed by FAIL and a rejected third attempt.

## Verification and rollback

Run the original seven suites, original assurance tests, new tests, strict contract verification, Mission Control verification and whitespace checks. Validate original S-040 evidence and compare regenerated bytes. Check the original six hashes and zero aliases again. Record commands, exit codes, scoped hashes and limitations for a fresh DEC-06 reviewer with no builder transcript. Require independent execution of the counterexamples and full file inspection before Ivan considers kit acceptance. Certification remains separate.

Stop on changed originals, unexpected writes, access requests or scope drift. Withdraw only the four new files in reverse dependency order if rollback is authorized. No live probes, package changes, production integration, alias activation, migration, profile writes, commits, pushes or acceptance are included.
