---
corestream_state:
  item_id: OI-internal-naming
  phase: EVOLVE
  subsystem: COREpurify
  gate_status: CLOSED
  builder_session_id: S-037
  reviewer_session_id: /root/phase22_review
  privacy_tier: tier-0-public
  active_agent: codex
  artifact_pointer: docs/blueprints/BLUEPRINT_OI-internal-naming-phase-2-2.md
baseline: "31231bd"
execution_mode: governed
execution_hints: {strength: standard, locality: local, scheduling: sequential, autonomy: bounded}
---

# Phase 2.2 · Cross-artifact naming validation

S-037, requested by Ivan in the S-036 handoff. Target MOVE Common at `C:\src\move`, public-engine, engine plane. [Master architecture](BLUEPRINT_OI-internal-naming-phase-2.md) · [Accepted foundation](../../continuity/receipts/RECEIPT_OI-internal-naming-phase-2-1.md) · [Standard](../../governance/internal-naming.md).

**Accepted scope.** Ivan accepted the read-only validator, regression tests and advisory reporting integration in S-037. See the [acceptance receipt](../../continuity/receipts/RECEIPT_OI-internal-naming-phase-2-2.md). Exercise blocking mode only in isolated tests or explicit local previews. Keep production naming checks advisory until Ivan separately approves activation after evidence review. Existing contract failures retain their force.

## Why this boundary matters

A reviewer can change a description without changing the identity. A new local name can collide with an unchanged sibling. Two unique qualified IDs can flatten into the same native command. Checking only changed files misses the second case. Rejecting all old violations makes unrelated changes fail.

At 31231bd the verifier already checks registry parity and references. Its warning output is suppressed in strict mode. The contracts workflow runs strict verification on pushes and pull requests without an explicit history depth. Retain both existing paths. Add a visible, separate naming summary and explicit comparison inputs. The design anchor above is not a permanent comparison base.

## Exact file touchlist and sequence

| Order | File | Responsibility |
|---|---|---|
| 1 · Create | `scripts/validate_internal_naming.py` | Snapshot readers, identity extraction, namespace comparison, findings, coverage, CLI and importable library |
| 2 · Create | `scripts/test_internal_naming.py` | Synthetic trees, temporary Git histories outside the repository, validation and integration regressions |
| 3 · Edit | `scripts/verify_move_contracts.py` | Opt-in naming report via `--naming-report`, optional `--naming-base` and `--naming-target`. Preserve the existing default and strict exit semantics. |
| 4 · Edit | `.github/workflows/move-contracts.yml` | Keep existing strict checks. Run fixture tests and a separate advisory naming report against explicit event snapshots. Use checkout history depth 0 and read-only permissions. |

Build and test the standalone interface before adding consumers. Use the current Python 3.11 CI floor, standard library, PyYAML and jsonschema. No new package, generated registry, baseline file, network call by the validator, persistent report, Git hook, profile change or automatic edit. No invocation, alias assignment, native command discovery, workflow authoring integration, provisioning or migration. Do not run a remote workflow or push as part of this authorization.

## Inputs and coverage

Apply the durability test to every artifact family. Distinguish direct identity evidence from a filename hint. Restrict reads to the selected MOVE Common root. Use tracked paths plus nonignored untracked files in worktree mode. Never traverse repository links, submodules, ignored files, external workspaces or private runtime data. Use Git trees and blobs directly for historical snapshots without switching branches. Do not import scripts or execute inspected files. Only parse allowlisted identity sources. Bound parsed inputs to 1 MiB each and report larger inputs as skipped. Reject duplicate YAML/JSON keys before building maps. Suppress content and exception excerpts in diagnostics.

| Family | Evidence and scope | Initial strength |
|---|---|---|
| Registered skills | Active entries in `capabilities/registry.yaml`, paired with `capabilities/skills/*/SKILL.md` by declared path, ID and name. Count the pair once. Surface disagreements via existing parity checks. | Explicit identity within MOVE skills |
| Schema definitions | `config/schema/*.schema.json` with an explicit absolute `$id`. Preserve URI spelling. Titles and file stems are representations. | Exact duplicate URI within the schema collection |
| Files and directories | Relative path components grouped by parent, including derived parent directories. Preserve Git case. Exempt framework conventions and existing record-instance patterns from slug rules. | Exact local sibling checks and named portability warnings |
| Scripts, UI components and services | Python and PowerShell under scripts, Sync-Tower component and service paths. Respect snake_case, PascalCase, suffixes and package markers. | Filename evidence only. No invented export or role identity. |
| Documents, workflows and controls | Known declared IDs in the documentation catalog where available. Otherwise use path evidence. Governance references and generated handoff IDs are not functional slugs. | Report only. Flag unresolved semantics. |
| Future types, labels, events, datasets, jobs, runtime commands | Accept explicit records through the common in-memory interface. Report absent readers or unavailable inventories separately. | Synthetic coverage only until a trusted reader exists |

All in-scope paths receive one primary coverage disposition: explicit, representation-only, unsupported, excluded or unreadable. Report counts by reader and reasons. Count derived directories and logical identities separately. Report unsupported families even if no instances can be counted. Never infer semantic coverage from a clean path scan.

## Validation contract

Expose `scan(snapshot, vocabulary)`, `compare(base, target)` and `render(report, format)` with no mutation. Read the accepted vocabulary and schema once for the run, validate them and apply the same rules to both snapshots. Report policy changes separately. Preserve the original token, namespace and source location. Use only declared ownership or established repository scope. Never manufacture a global ID from a filename.

Each identity record carries source, stable key if present, owner, type, slug, namespace, surface, exposed token and evidence strength. Unknown fields remain absent. Each finding carries rule ID, severity, change classification, affected source and counterpart where applicable, evidence and next action. Emit deterministic text or JSON to stdout with report version, mode, resolved revisions or snapshot labels, baseline confidence, coverage, sorted findings, counts and result. No source bodies. Stable ordering by rule, namespace and paths. Distinguish confirmed, potential and unverified conflicts.

| Rule | Decision |
|---|---|
| N01 | Require full ASCII kebab-case segments for declared functional slugs and qualified owner:type:slug identities. Exempt implementation filenames, brands, registry IDs and URLs from slug grammar. |
| N02 | Compare qualified tuples within owning scope, active skill names within the registry and schema URIs in their collection. Group equivalent declarations of one artifact before comparing distinct records. Preserve duplicate occurrences. |
| N03 | Flag complete decision or law tokens such as dec06, dec-06 or law01 in a functional slug, including mixed case. Match token boundaries, not arbitrary digits or substrings. Exempt policy metadata and historical reference fields. |
| N04 | Compare actual exposed representations within each surface. Use exact spelling for case-sensitive surfaces. Model Unicode NFC plus casefold as a conservative portability warning and test Windows reserved basenames and trailing spaces or dots separately. Keep the raw token. Unknown surface rules never establish a confirmed native conflict or availability. |
| N05 | Compare declared aliases, native tokens and flattened qualified command candidates within the same command surface using fixture inventories. Preserve native ownership. Unknown inventory leaves exposure unverified. A candidate collision alone cannot fail an unrelated artifact. |
| N06 | Report unknown types, redundant qualification and vague names as advisory. Send overlapping jobs, reviewer specialization and first-encounter clarity to human or skill review. Never auto-merge or rename. |

Only confirmed N01–N03 violations on newly declared or deliberately renamed identities are eligible for initial blocking preview. N04–N06 remain advisory. An added identity colliding with a legacy identity is a new conflict. Report both paths and attribute the regression to the added participant. Never infer runtime support from these tests.

## Baseline contract

Standalone options: `--root`, `--base HEAD|<commit>`, `--target worktree|index|<commit>`, `--mode report|preview`, `--format text|json`. Defaults are current root, HEAD, worktree, report, text. Accept only resolved commit objects, with full hex IDs for supplied revisions. No shell interpolation or arbitrary revision expressions. The verifier wrapper passes the same inputs in report mode only.

| Context | Base | Target |
|---|---|---|
| Local development | HEAD tree | Complete working tree, including nonignored untracked files |
| Staged preview | HEAD tree | Index blobs only. Unstaged edits cannot affect results. |
| Pull request | Unique merge base of event base and head | Exact event head rather than synthetic merge checkout |
| Push | Event before SHA | Event after SHA |

Use the same rule set for both complete inventories. Match by stable key where available. For local representations use scoped identity and path. Compare rule, namespace, identity and participant identities with multiplicity. Preserve unchanged findings despite line shifts or description-only edits. Reordering never creates a new identity. A moved source retaining an authoritative ID and name is unchanged unless its effective scope or exposed token changes. A removed reader or disappearing declaration cannot silently clear a finding. Classify uncertain move, replacement or identity provenance as review. Distinguish added, renamed, unchanged, resolved, removed and uncertain. A deletion alone cannot fail naming.

If the root is an export, HEAD is absent, history is shallow or missing, a push has an all-zero base, histories diverge without a trustworthy comparison, merge bases are ambiguous or the index is unmerged, report incomplete comparison. Never substitute an empty baseline or silently use another revision. Where possible inventory the available target. Keep known findings visible. Missing required reader evidence makes its scope ineligible for a pass. Do not fetch history in validator code.

Standalone exit codes: 0 for completed report including advisory findings, 1 for confirmed eligible regressions in preview, 2 for invalid invocation, internal error or incomplete required comparison. Surface incomplete results explicitly even when other checks succeed. Preview must never report a clean result on insufficient evidence. Keep CI reports nonblocking with visible warnings for incomplete checks. Keep actual regression test failures and existing contract failures visible and failing. Use event values through environment variables validated as object IDs. No write tokens or privileged PR execution.

## Progressive enforcement and release

1. **Inventory.** Report existing drift and unsupported coverage. Do not rewrite artifacts or persist an allowlist.
2. **Compare.** Exercise local worktree, index, push and pull-request comparisons in temporary histories. Preview prospective blocks without enabling them in CI.
3. **Observe.** After a separately authorized push, collect one real PR report and one real push report. Require matching local comparisons at identical revisions and rules, a reviewed false-positive list, no unexplained omissions and fresh-reviewer sign-off.
4. **Activate only by separate decision.** Ivan approves eligible rules and namespaces individually. Missing evidence remains visible and prevents a clean enforcement verdict. Until then the naming report cannot reject production changes. No blanket enforcement for legacy artifacts.

## Acceptance fixtures

Use Python unittest with temporary roots outside MOVE, no network, no nested repositories in the workspace and no changes to the real index. Cover each case with positive and negative assertions.

- Extract one identity for a paired skill. Catch repeated active names, duplicate YAML keys, duplicate schema IDs and malformed input. A missing or conflicting declaration is not silently accepted.
- Reject a new decision-coded skill in preview. Preserve governance metadata, valid historical references and unrelated numeric words. Keep four distinct reviewer specializations. Route a vague reviewer to review.
- Detect a new collision against an unchanged sibling, a repeated existing collision with a third participant and a duplicate introduced in the same change. Do not fail identical local names under different parents.
- Reproduce `north-tool:role:reviewer` and `north:tool:role-reviewer` flattening to the same token. Test distinct owners, case, Unicode equivalence, Windows reserved names, native precedence and missing inventories.
- Preserve a legacy issue across a description edit, reordered registry and stable-ID file move. Exercise explicit rename, deletion, untracked addition, staged and unstaged divergence, prior commit vs current HEAD, PR base divergence, push before/after and missing history.
- Verify schema URLs, framework paths, package markers, localized labels, unknown future types, skipped links and oversized inputs. Check deterministic JSON ordering and coverage accounting. Compare clean and failing strict contract runs with reporting on and off.

### Verification commands for the builder

```powershell
py -3 -B scripts/test_internal_naming.py
py -3 -B scripts/validate_internal_naming.py --root . --base HEAD --target worktree --mode report --format json
py -3 -B scripts/validate_internal_naming.py --root . --base HEAD --target index --mode report
py -3 -B scripts/verify_move_contracts.py --root . --strict
py -3 -B scripts/verify_move_contracts.py --root . --strict --naming-report
py -3 -B scripts/compile_mission_control.py --root . --verify
py -3 -B scripts/test_holon_lifecycle_smoke.py
git diff --check
git status --short
```

Require exit 0 on complete local comparisons and all checks. Assert 1 and 2 in their dedicated fixtures. Verify the original 46 active capabilities against the pinned baseline. Compare fixture reports by content across Windows and Linux when available. Label absent CI evidence unverified. Inspect all four paths including untracked files. No automatic cleanup of unrelated changes.

## Review and rollback

COREpump builds only after Ivan's Gate 2 approval. A distinct fresh COREpurify reviewer under DEC-06 receives the approved packet, baseline and revision IDs, scoped diff and hashes, fixture counts, coverage, commands and exit codes, unresolved risks and rollback evidence. Exclude builder chat. Require independent PASS and Ivan's acceptance for closure. A successful local review cannot authorize live activation.

Stop on unexpected blocking, unstable results, private data exposure or a false clean verdict. Remove the advisory CI invocation and naming wrapper first, restore prior checkout settings and original strict behavior, then withdraw the standalone module and tests if necessary. Preserve unrelated edits and all Phase 2.1 artifacts. Verify strict contracts and Mission Control again. No migration, commit or push without authorization.
