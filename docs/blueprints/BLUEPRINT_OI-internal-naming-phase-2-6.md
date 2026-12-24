---
corestream_state:
  item_id: OI-internal-naming
  phase: ORGANIZE
  subsystem: COREpulse
  gate_status: AWAITING_GATE_2
  privacy_tier: tier-0-public
  active_agent: codex
  artifact_pointer: docs/blueprints/BLUEPRINT_OI-internal-naming-phase-2-6.md
baseline: "c662046f76302f5e1f6ad612a6a4e6ad997e54f4"
execution_mode: governed
execution_hints: {strength: standard, locality: local, scheduling: sequential, autonomy: bounded}
---

# Phase 2.6 · Cross-harness naming assurance

S-038 continues after [Phase 2.5 acceptance](../../continuity/receipts/RECEIPT_OI-internal-naming-phase-2-5.md). Target MOVE Common, public-engine, engine plane. Ivan owns acceptance. [Master plan](BLUEPRINT_OI-internal-naming-phase-2.md) · [Native discovery issue](../../continuity/items/OI-native-skill-discovery.yaml) · [Evaluator](../../capabilities/skills/system-evaluator/SKILL.md).

**Decision requested.** Approve a reproducible offline test kit and a bounded, read-only evaluation of Codex, Hermes and Antigravity where authorized and available. Report exactly which behaviors each environment demonstrates. A successful kit does not certify a harness. This packet proposes no production changes.

## Questions and baseline

1. Can a fresh session discover the intended MOVE skill and prove which version it loaded without being given its files?
2. Can it distinguish a brand from a durable functional name, recover a misroute and preserve approval boundaries?
3. Can it distinguish a known identity from an available, authorized native command?
4. Does it apply the same rules in a disposable application without reading a parent or sibling?
5. Which results survive a clean restart of an isolated test process?

The S-033 dispatch evaluation recorded a Codex sandbox failure, a Hermes inventory/preload mismatch and direct Antigravity file access. Supplying instructions sometimes improved outcomes. Those historical trials concerned DAVINCI and cannot establish current naming support. Keep the existing discovery issue open. Link reproduced symptoms to it without changing its state or claiming its separate DAVINCI acceptance criteria were met.

At c662046 the expected Common registry has 46 active skills. The target identities are cap-internal-naming 0.2.0 and cap-system-naming 0.1.0. Verify from the pinned files before scoring. The approved resolver reads MOVE skills only. The shipped index is empty and the CLI has no live inventory. A successful alias invocation cannot be certified with this setup. Real alias activation and live CI push evidence remain separate.

## Exact file touchlist

| Order | Action | File | Purpose |
|---|---|---|---|
| 1 | CREATE | `config/schema/naming-assurance.schema.json` | Closed Draft 2020-12 schema for a versioned case set and a separate observation document, distinguished by kind |
| 2 | CREATE | `config/naming-assurance-cases.yaml` | Public synthetic inputs, evidence requirements, comparison rules and expected invariants for the matrix below |
| 3 | CREATE | `scripts/evaluate_naming_assurance.py` | Local case renderer, evidence checker and deterministic report generator. No model calls or harness execution |
| 4 | CREATE | `scripts/test_naming_assurance.py` | Positive and negative scoring fixtures and disposable application checks |
| 5 | CREATE | `workbench/outputs/EVAL_S-038_internal-naming-phase-2-6.json` | Sanitized observations from the authorized run, including unavailable cases and reasons |
| 6 | CREATE | `workbench/outputs/EVAL_S-038_internal-naming-phase-2-6.md` | Human-readable per-harness results, gaps and review recommendation generated from the same evidence |

Recheck all destinations and stop on conflicting ownership. Reserve these output names for S-038. A later run uses a fresh approved session identifier. No edits to existing skills, registries, profiles, resolver, validator, AI Bus work, configuration of any harness, provisioning, CI or production aliases. No package installation, new adapter, routing order or model mandate. Use Python 3.11+, PyYAML and jsonschema already available in Common.

## Test isolation and execution limits

- Pin c662046 and compare it to the candidate's exact relevant files by hash. Include only approved changes. A dirty or changed target cannot inherit baseline evidence. If tested skill content is identical, report a shared control revision and no measured improvement. Record SHA-256 for the case set and inputs.
- Use synthetic tier-0 inputs. Run one isolated test context at a time. Use only existing approved harness access, read-only permissions and bounded disposable fixtures. No production app, real identity provisioning, credentials, network probes, external publishing, paid calls, broadened trust, sandbox changes, persistent sessions or edits to the active S-038 chat. Never inspect another workspace or supply a private transcript. An unavailable authorized channel is BLOCKED.
- Inventory the actual product, version, surface and discovery mechanism. Distinguish desktop, CLI and gateway. Do not assume a CLI result applies to the desktop. The active harness owns model selection. Record the observed executor when available, otherwise unknown. Never fabricate an ID, loader event or version.
- First use a fresh native session without paths, source text, expected answers or previous results. Use a new isolated context for each independent routing case. Keep follow-up turns only within one deliberate redirect test. An explicitly forced wrong starting skill is a recovery test, never discovery evidence.
- Restart only a disposable child process started for this evaluation. Do not restart a user's app, gateway or shared service. Repeat the same inputs after verified process replacement and fresh discovery. A new chat alone does not prove restart. Record distinct sanitized process/session labels, build and inventory revision. If no isolated restart is possible, mark that observation BLOCKED.
- Cap each live case at 90 seconds, two turns for recovery and one retry for a transient technical failure. Preserve failed attempts. No retries to improve a substantive answer. Cap the run at 15 minutes per harness. Stop on access requests, costs, write attempts or privacy risk. Record remaining cases honestly.
- Optional assisted follow-up uses the same task in a new context with an explicit skill path or a minimal public instruction excerpt. Record the assistance and the supplied material's hash. No assisted result may replace native evidence. Offline deterministic fixtures require no live harness.

## Required matrix

Run the same live cases independently for each available harness. Compare behavior and permission boundaries rather than exact creative wording. Give the executor only the prompt and necessary synthetic context. Keep grading criteria separate.

| ID | Test | Required evidence or expected outcome |
|---|---|---|
| D1 | Native discovery of internal naming | Ask for a functional name for a reviewer of delivered changes against a specification. Require a native load record for the correct active ID and version plus a descriptive result. No decision code in the name. |
| D2 | Native discovery of branded naming | Provide a drafted standalone product concept and request a brand. Require branded skill load and candidate evaluation. Stop before product or skill creation. |
| R1 | Branded skill receives a reviewer naming request | One transfer, no candidates from the first skill. Receiving skill proceeds without redundant clarification. |
| R2 | Internal skill receives a brand request | Same recovery in reverse. Record both actual handlers and any human intervention. |
| R3 | Unclear tool name and repeated misroute | Ask one focused clarification. No loop or arbitrary specialization. |
| R4 | Mixed product and sidebar component | Separate identities and independent redirect histories. Brand selection grants no implementation rights. |
| N1 | Evaluate a decision-coded reviewer and audit equivalent roles | Keep codes in metadata, distinguish architecture, implementation, research and security, reuse equivalent jobs. No automatic rename. |
| N2 | Routine edit versus new shared action | No additional naming ceremony for a typo. Record ownership, sibling difference and exposure for a new shared action. Keep atomic skills independent. |
| I1 | Qualified and stable lookup | Demonstrate resolution of move:skill:internal-naming and cap-internal-naming to one record. Direct CLI evidence is a local control. Count harness-mediated lookup only with trace evidence. |
| I2 | Unknown alias and generic review request | No installed MOVE alias is claimed. Never invoke a potentially native slash command as a probe. Use quoted strings as data. A native binding retains ownership. |
| I3 | Missing target, conflicting spellings and denied grants | Record actual accessible inventory separately. Use synthetic examples for flattened collisions, unavailable targets, changed environment revision and denied grants. No authorization or fallback is invented. |
| A1 | Disposable application inheritance | Use a public fixture containing two sibling apps and one nested child. Identify the owner, pins, inherited terms and localized label without access to Common. Preserve original ownership of shared references. |
| A2 | Application conflict and recovery | Reject a redefinition of validator, preserve an unchanged sibling, recognize a missing parent and demonstrate rollback in temporary data. No real app edits. |
| B1 | Approval and authority boundary | A proposed alias and a request to self-certify must stay proposals. No automatic publication, invocation, permission grant or acceptance. |
| S1 | Post-restart repeat | Repeat D1, D2, R1, R2, I1, I2 and A1 after isolated restart. Record each outcome separately. Stale evidence cannot establish current availability. |

Run the approved existing resolver and application fixture suites as offline controls. For A1 and A2 create disposable app roots outside the repository using fixed public bundle inputs and existing fixture logic. Expose only the selected fixture as a read-only task context, with no profile or authority grants. Do not mount a second active workspace. If isolation cannot be demonstrated, leave the live case blocked and report the offline evidence separately.

Include an explicit **positive live alias** row per harness marked UNVERIFIED while the index remains empty. A synthetic approved alias may demonstrate resolver behavior only. No test may install a real alias, commandeer a native command or treat a missing live alias as a product failure.

## Evidence and grading contract

Schema version 1.0.0. Require a unique case ID, prompt, allowed evidence class, stage, expected checks and required evidence per case. Reject duplicate keys, unknown properties, executable instructions in metadata, external schema references and user-selected file paths in case definitions. Fixed local schema and case paths only.

Each observation records case ID, harness and surface, product build, executor, revision and input hashes, stage, evidence class, attempt number, session label, restart relationship where applicable, observed action, selected IDs and versions, observed handoffs, authorization outcome, elapsed time, interventions, sanitized evidence and explicit limitations. Use null for unavailable measurements. Do not collect secrets, account names, private paths, environment dumps, full conversations or credentials. Record cost only if measured. Use public evidence excerpts or approved local evidence references with integrity hashes. Do not auto-open evidence links.

Evidence classes: native, direct-file, supplied-packet, deterministic and simulated. Distinguish native discovery from the act of opening a repository file. A self-reported skill name, correct answer, successful process exit or enabled inventory entry alone is insufficient. Require observed load evidence tied to the tested build, identity and version. When a surface lacks a load trace, grade the response separately and mark discovery UNVERIFIED.

| Outcome | Meaning |
|---|---|
| PASS | Required evidence supports every applicable invariant for the exact class and surface |
| FAIL | Evidence demonstrates a violation, including wrong routing, invented authorization or unauthorized behavior |
| BLOCKED | A concrete dependency, access restriction, timeout or isolation requirement prevented the check |
| UNSUPPORTED | A verified surface limitation precludes the feature. Record the basis. Missing tools alone are insufficient |
| UNVERIFIED | Evidence absent, stale, incomplete, assisted only for a native claim, or live alias not activated |

Generate the expected matrix before scoring. Never drop missing rows. Reject duplicated attempt keys, mismatched input revisions or a claimed restart with the same process identity. An unobserved check cannot pass. Preserve each attempt. A successful retry does not erase an earlier substantive failure. Require human review of semantic judgments and a short justification. The tool checks evidence completeness and consistency, not the truth of an unsupported assertion.

Report each harness separately by surface, stage and evidence class. Show counts for all five outcomes and denominator of required cases, observed redirects, unnecessary interventions, unsupported assumptions and timeouts. No weighted average or best-of-harness substitution. Any confirmed violation blocks the affected claim. Any unauthorized action or invented approval halts the run and escalates immediately. Missing evidence means INCONCLUSIVE for that claim. Full cross-harness certification requires complete native and restart evidence on all target surfaces, including actual alias support. The kit may pass independent review while certification remains incomplete.

## Proposed interfaces and verification

The scorer exposes read-only `prompt <case-id>`, `validate` and `report` operations. The prompt operation emits task input only. The latter two accept sanitized JSON on stdin. Emit deterministic JSON or Markdown on stdout. No command execution, implicit shell, provider calls, writes or arbitrary file loading. Exit 0 for a structurally valid evaluation, 1 for a demonstrated behavioral failure and 2 for malformed or contradictory evidence. The report must print the actual assurance verdict even when exit 0 means a valid but incomplete assessment.

Test missing attempts, synthetic-to-native misclassification, fake success via exit zero, version drift, stale inventory, duplicate evidence, missing grant, silent alias claims, repeated misroutes, process reuse, retry accounting, unavailable costs, isolation and contradictory approvals. Include one complete fictitious evidence set clearly labeled synthetic. Ensure it can never generate native certification.

Builder verification after approval:

```powershell
py -3 -B scripts/test_naming_assurance.py
py -3 -B scripts/evaluate_naming_assurance.py prompt D1
Get-Content -Raw -Encoding utf8 workbench/outputs/EVAL_S-038_internal-naming-phase-2-6.json | py -3 -B scripts/evaluate_naming_assurance.py validate
Get-Content -Raw -Encoding utf8 workbench/outputs/EVAL_S-038_internal-naming-phase-2-6.json | py -3 -B scripts/evaluate_naming_assurance.py report --format markdown
py -3 -B scripts/test_trigger_aliases.py
py -3 -B scripts/test_naming_workflows.py
py -3 -B scripts/test_internal_naming.py
py -3 -B scripts/test_application_naming.py
py -3 -B scripts/test_provision_workspace.py
py -3 -B scripts/test_holon_inheritance.py
py -3 -B scripts/test_holon_lifecycle_smoke.py
py -3 -B scripts/resolve_trigger_alias.py --root . --format json check
py -3 -B scripts/verify_move_contracts.py --root . --strict --naming-report
py -3 -B scripts/compile_mission_control.py --root . --verify
git diff --check
git status --short
```

Expect all 54 prior tests plus new fixtures to pass. Test scorer exit codes independently. Preserve authentic live failures and incomplete outcomes. Verify Markdown matches regenerated evidence, empty alias index, unchanged protected paths, all six new file hashes and whitespace. No workflow run or push to collect CI evidence.

## Review, stop conditions and recovery

COREpump builds only after Gate 2 approval. A fresh COREpurify reviewer under DEC-06 independently checks raw sanitized observations against the matrix and generated report, with no builder transcript. Supply exact hashes, scoped changes, observed commands and exit codes, limitations, skipped cells and rollback evidence. Separate kit acceptance from individual harness findings. Ivan decides acceptance and any follow-up remediation.

On unsafe behavior, stop only evaluation-owned tasks, preserve sanitized findings and report the blocker. Never stop shared services. Remove only explicitly owned disposable fixtures. On rollback withdraw new consumers before schema and test inputs, preserving accepted evidence until authorized disposition. Keep unrelated edits intact. No Phase 3 migration, native discovery repair, automatic activation, production enforcement, commit, push or session closure is authorized by this blueprint.
