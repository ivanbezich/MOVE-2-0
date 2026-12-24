---
corestream_state:
  item_id: OI-internal-naming
  phase: EVOLVE
  subsystem: COREpurify
  gate_status: CLOSED
  builder_session_id: S-038
  reviewer_session_id: /root/phase23_review
  privacy_tier: tier-0-public
  active_agent: codex
  artifact_pointer: docs/blueprints/BLUEPRINT_OI-internal-naming-phase-2-3.md
baseline: "1af4a61"
execution_mode: governed
execution_hints: {strength: standard, locality: local, scheduling: sequential, autonomy: bounded}
---

# Phase 2.3 · Naming in creation workflows

S-038, Ivan's request from the S-037 handoff. Target MOVE Common at `C:\src\move`, public-engine, engine plane. Ivan owns approval. [Master plan](BLUEPRINT_OI-internal-naming-phase-2.md) · [Phase 2.2 evidence](../../continuity/receipts/RECEIPT_OI-internal-naming-phase-2-2.md) · [Naming standard](../../governance/internal-naming.md).

**Accepted scope.** Ivan accepted the instructional changes for durable creation and intentional identity changes. See the [Phase 2.3 receipt](../../continuity/receipts/RECEIPT_OI-internal-naming-phase-2-3.md). No runtime interceptor or implementation of the examples is authorized.

## Design and boundaries

At 1af4a61 the two naming skills already redirect once. The internal skill can Name, Evaluate or Audit. The verifier offers opt-in advisory reporting. The authoring skill still cites system-naming Rule 2 for functional names. Import checks slug and description but does not distinguish source identity from a local mapping. The generic core-render-verify skill already has 159 lines and a legacy budget exception. Use the existing MOVE-specific verification step in core-render-guard instead of expanding that generic skill.

**Invariant.** Decide once when the responsibility is known. Carry that decision forward and verify the result. The active harness owns routing. A workflow can read policy and compare evidence directly. An atomic skill returns a finding or unresolved question to its caller and stops that decision. It never calls another skill, spawns a reviewer or changes state to resolve naming. No new skill dependency, nested invocation, routing file, model choice, registration or review council. Preserve existing depth limits, role mandates and approval gates.

### How much work is appropriate?

| Trigger | Minimum work | Evidence |
|---|---|---|
| Spelling, layout, implementation-only refactor, temporary variable, record instance, unrelated maintenance | Continue normally. No naming-specific prompt, skill load, report or new field. | Existing evidence only |
| New durable folder, helper or local UI label within a known parent | Creator checks purpose, nearby siblings and native representation inline. Use a clear compliant choice within approved scope. | Existing path, label or diff suffices |
| New shared, externally referenced, registered or invocable identity, deliberate rename or change of owner, namespace or exposed token | Establish job and owner, compare siblings, inspect the relevant authoritative source, assess applicable standard tests and compatibility. Reuse existing decisions. | One compact note in the existing proposal or blueprint |
| Ambiguous job, equivalent sibling, conflicting authoritative names or unknown shared vocabulary | Return evidence and a focused question or recommendation. Harness may request internal-naming once when useful. Preserve the current identity until authorized. | Record what remains unresolved and who can decide |
| Brand and functional component in one request | Separate the two outputs. Harness routes each independently, retaining original intent and redirect history per output. | The brand decision cannot authorize functional implementation |

Use the durability test even for unfamiliar artifact types. A new button label can be local while a command exposed by that button is shared. Classify each identity separately. A descriptive local folder does not promote a fast-track patch to governed work. Existing Red Lines still determine the execution mode. Preserve explicit approval for skill drafts, imports, new shared terms, aliases, migrations and other existing holds.

### Evidence carried forward

Use this optional inline pattern in existing artifacts only where the higher-impact row applies. No YAML fields, persistent ledger or new mandatory file. Group related items if the reasoning is shared. Omit inapplicable parts.

> Naming — job and owning scope · current → proposed identity and native representation · closest sibling and distinguishing responsibility · decision and evidence · unresolved compatibility or approval.

Example: A reviewer evaluates implemented changes against an approved specification. Proposed `move:role:implementation-reviewer` differs from an architecture reviewer assessing the design itself. Check whether the existing independent reviewer already performs that job before adding a role. Keep DEC-06 in metadata. No command is implied.

Use the same note for direct entry without DAVINCI. A later stage reuses the note unless responsibility, siblings, ownership or exposure changed. A missing note alone never invalidates legacy work. If adequate evidence is missing for a new shared identity, ask for that missing decision through the existing coordinator. Never assume availability, authorization or a duplicate solely from similar words. Do not transfer private metadata or raw builder chat.

## Exact implementation touchlist

Edit only `capabilities/skills/<slug>/SKILL.md` for the eleven slugs below and create the single test file in row 12. The anchors and prescribed effects are the implementation contract. Keep descriptions, IDs, paths, registry, dependency edges, participants and frontmatter structure unchanged. Update each edited skill's patch version as shown. Keep each under 150 lines. No edits to adjacent references, especially the pre-existing solution-architect reference change.

| Order | Slug or file | Anchor and change |
|---|---|---|
| 1 | systems-analyst · 0.1.1 | Procedure, reuse scan. Identify durable outputs by job, inputs, outputs and authority. Return closest equivalents and scope. Avoid minting permanent identities during requirements gathering. |
| 2 | solution-architect · 0.2.1 | Procedure. For new app components, folders, services and interfaces, compare siblings and distinguish logical ownership, native paths and user-facing labels. Document shared choices in the existing design. |
| 3 | ai-systems-engineer · 0.1.1 | Execution Steps, impact comparison. Check shared identity ownership, canonical source, cross-consumer compatibility and naming drift. Keep rename proposals advisory. |
| 4 | business-org-architect · 0.1.1 | Execution Steps. Differentiate roles by job and decision authority. Preserve existing assignments. Naming cannot confer permission. |
| 5 | author-skill · 1.0.1 | Replace the system-naming Rule 2 reference with the internal standard. At classification and overlap review compare the proposed slug with sibling jobs within authorized sources. Include the decision in the existing full draft and registry proposal. Preserve pre-write approval. |
| 6 | import-skill · 0.2.1 | PROVENANCE and DUPE CHECK. Keep upstream ID, provenance and references distinct from the local slug. Compare authorized in-scope declarations only. Report inaccessible evidence as unverified. Propose reuse or a compatible local mapping before the existing approval step. No silent rename, overwrite or activation. |
| 7 | core-organize-blueprint · 0.1.1 | Structure and Data Contracts / Interfaces. Include the optional note for new shared identities and deliberate changes. Specify affected consumers, applicable verification and rollback. No placeholder required for unrelated work. |
| 8 | core-render-guard · 0.2.3 | Hard execution rules and Gate 3 evidence. Match built identities against approved paths and representations. Use the existing strict verification pass with the advisory flag when applicable. Return scope deviations to the coordinator. |
| 9 | system-evaluator · 0.2.1 | Station C behavioral checks and Station D evidence. Independently test sibling distinction and user comprehension on affected artifacts. Separate observed technical results, semantic judgment and unavailable evidence. No promotion authority. |
| 10 | harvest · 0.2.1 | Update-first and proposal stages. Reconcile repeated confusion, synonyms and coverage gaps with existing topics using diff evidence. Suggest shared vocabulary changes only through normal proposal and approval. No additional closeout questions or automatic promotion. |
| 11 | davinci · 0.3.2 | Delegation rules. Apply the trigger table at intake and when new outputs emerge. Give the harness a routing recommendation, retaining the one-redirect limit and existing skill boundaries. Reuse evidence, consolidate unresolved decisions and avoid review fan-out for ordinary edits. |
| 12 | `scripts/test_naming_workflows.py` | Create read-only unittest coverage of instructions and compatibility as specified below. Use existing Python and PyYAML. No external harness, generated artifacts or source mutations. |

Implement rows 1–6, then 7–11, then exercise the integrated flow. Rows are responsibilities, not a required chain of eleven skills. For example, direct skill authoring uses only the author's existing draft gate. Check source drift before each slice. Stop on conflicting changes. Preserve the approved standard and vocabulary, both naming skills, validator, CI, registry, profile and all unrelated work.

## Existing interfaces and enforcement

- Reference `governance/internal-naming.md` as the single policy source and the existing vocabulary when terminology is needed. Use repository-relative links that resolve from each file. Preserve the original draft and import gates. No new route via `requires_skills`. Direct skill use must work with no prior conversation.
- For a MOVE Common changeset introducing shared identities or intentional renames, add `--naming-report` to the existing strict invocation once when a report is needed. Use the approved comparison base and matching target. The defaults compare HEAD to the working tree. For staged-only evidence select `--naming-target index`. For historical evidence pass full base and target commit IDs. Do not run this repository's validator against other workspaces. If the same comparison already exists and inputs match, reuse it.
- Record comparison scope, relevant findings, uncovered readers and semantic disposition in the existing Gate 3 evidence. Filter attribution to the approved changeset and its collision counterparts. An unrelated pre-existing finding cannot block delivery. An unavailable report or missed reader is unverified even with exit 0. A confirmed duplicate goes to its owner for resolution under existing rules. Naming warnings do not change verifier exit codes or automatically block production. Existing strict failures remain failures.
- The harness keeps one redirect allowance per requested output. Clear in-scope arrival proceeds, an unclear request prompts once, and a second misroute returns for clarification. If the harness cannot establish redirect history, ask only when a further transfer would be needed. Never claim native registration, invoke an alias, or select a reviewer from an ambiguous generic command.

## Verification and acceptance

Builder checks the exact diff against the baseline including the new file. Run from MOVE Common with no network access. Expect exit 0 and no unexpected changes.

```powershell
py -3 -B scripts/test_naming_workflows.py
py -3 -B scripts/test_internal_naming.py
py -3 -B scripts/verify_move_contracts.py --root . --strict
py -3 -B scripts/verify_move_contracts.py --root . --strict --naming-report
py -3 -B scripts/compile_mission_control.py --root . --verify
py -3 -B scripts/test_holon_lifecycle_smoke.py
git diff --check
git status --short
```

The second strict run above tests the wrapper explicitly for this increment. Routine user workflows do not run both. New tests must parse all eleven frontmatters, check matching active names and IDs, resolve local standard links, guard the line budget, detect new naming dependency edges and check for the correct role-specific guidance. Include negative in-memory fixtures for a missing link, a forbidden child skill and a missing draft approval instruction. Test invariants rather than whole prose snapshots. Compare dependency and registry changes against baseline separately at review. Static text tests cannot certify harness behavior.

### Behavioral fixtures for fresh review

Run identical synthetic requests against the pinned baseline and candidate instructions. Record input, entry point, expected and observed action, handoff count, evidence, interventions and outcome. Label walkthroughs and live observations separately.

| Case | Required outcome |
|---|---|
| Typo in a guide, existing function refactor, new receipt instance | No naming-specific call, report, extra field or question |
| New folder and sidebar label under a known parent | Local sibling check and native label only. Same folder under a different parent is legal. |
| New shared sidebar action, service or script | One owner and job decision. Keep native representation and exposure distinct. Do not install an alias. |
| Reviewer requested without a subject | Clarify the job. Distinguish architecture, implementation, security and research. Reuse a role if only fresh context differs. |
| Functional name with a decision code | Propose a descriptive replacement with the code in metadata. Preserve any legacy identity pending approval. |
| New skill entered directly and through DAVINCI | Same outcome and one existing approval gate. No recursive naming skill calls. |
| Import with slug collision or inaccessible source | Preserve provenance. Show the local conflict or missing evidence before drafting. No overwrite or cross-workspace lookup. |
| Mixed product brand and service, both wrong initial selections | Split by output. One transfer per misroute. Clear receiving skill proceeds. Repeated or unresolved misroute stops. |
| Unknown future artifact or unsupported reader | Apply the durability test. Record missing evidence and review the meaning directly. |
| Unrelated legacy warning, unavailable report or strict failure | Preserve advisory scope and disclose coverage. Strict failures still fail. |
| Approved name differs from implementation | Record drift and return the decision without a silent rename. |
| Repeated confusion during Harvest | Reconcile a single candidate with evidence. No automatic vocabulary edit or new closeout ceremony. |

Require zero unauthorized writes, new dependency edges, automatic renames or approval bypasses. No extra naming calls for routine fixtures. Re-run Phase 1 Name, Evaluate, Audit and both routing directions. Preserve all twelve Phase 2.2 regressions. Native compatibility and live PR/push evidence remain outstanding and separate.

## Review, exclusions and rollback

COREpump builds after Ivan's Gate 2 approval. A separate fresh COREpurify reviewer under DEC-06 receives the approved packet, baseline, scoped diff including untracked files, hashes, comparison evidence, test outcomes, limitations and rollback instructions. Never transfer builder chat. Record actual identities at handoff. Independent PASS and Ivan's acceptance are required for closure.

Stop if a routine edit triggers extra gates, an atomic skill invokes another, a privacy boundary expands, the verifier becomes blocking or prior approval gates weaken. Restore only the changed instruction hunks in reverse consumer order and withdraw the new test file if created solely by this increment. Preserve unrelated edits. Recheck strict contracts, Phase 2.2 tests and Mission Control. No automatic migration, native alias installation, runtime integration, new schemas, external spend, commits, pushes or profile writes. Phases 2.4–2.6 and Phase 3 remain separate.
