---
corestream_state:
  item_id: OI-internal-naming
  phase: EVOLVE
  subsystem: COREpurify
  gate_status: CLOSED
  builder_session_id: S-038
  reviewer_session_id: /root/phase25_review
  privacy_tier: tier-0-public
  active_agent: codex
  artifact_pointer: docs/blueprints/BLUEPRINT_OI-internal-naming-phase-2-5.md
baseline: "6e4eaf6fd285950309ba3d8fe5737e3473c1d8ae"
execution_mode: governed
execution_hints: {strength: standard, locality: local, scheduling: sequential, autonomy: bounded}
---

# Phase 2.5 · Application naming inheritance

S-038 continues after [Phase 2.4 acceptance](../../continuity/receipts/RECEIPT_OI-internal-naming-phase-2-4.md). Ivan owns approval. Target MOVE Common, public-engine, engine plane, tier-0-public. [Master plan](BLUEPRINT_OI-internal-naming-phase-2.md) · [Standard](../../governance/internal-naming.md) · [Lineage rules](../../governance/holon-inheritance.md).

**Accepted scope.** Ivan accepted the local templates, versioned inheritance, read-only compatibility checker and disposable lifecycle tests. See the [Phase 2.5 receipt](../../continuity/receipts/RECEIPT_OI-internal-naming-phase-2-5.md). No real workspace provisioning or application retrofit is authorized.

## Existing behavior and choice

At the baseline, `scripts/provision_workspace.py` builds workspace data in memory, copies it to descriptor data and renders a specific list of template files. Editing the template workspace YAML alone would miss the provisioning path. Putting application terms in workspace data could copy them into external descriptors. The [manager charter](../../workspaces/_template/SUBSYSTEM_MANAGER.md) requires local operation without reading siblings or Common. A live pointer to Common would violate that boundary. No general application scaffolder is present in the inspected provisioning path.

Use a **local versioned baseline** for each newly provisioned workspace and **one declaration per independently owned application**. Keep app metadata outside workspace manifests, descriptors and profiles. Make application creation an explicit design step for humans and harnesses. A local checker evaluates only supplied declarations and local policy. This is not automatic interception of future file creation.

## Inheritance and ownership

| Scope | Inherits | Owns locally |
|---|---|---|
| New user, project or organization workspace | A copy of the same reviewed public policy and vocabulary | Application design records and optional local extensions |
| Independently named app, including a standalone app at the workspace root | A compatible pinned release and shared terminology | Explicit owner, purpose, authoritative sources, native conventions and declared coverage |
| Ordinary modules, folders, scripts, panels, roles and generated artifact types | Nearest owning app's effective policy and namespace | Native names, sibling distinctions and localized labels |
| Independently owned nested app within the same workspace | Parent's pinned release and applicable terms by default | Distinct owner, local sources and additional terms |
| Shared artifact consumed by multiple apps | Original definition and qualified identity | A reference in the consumer. Never mint a second owner. |

Workspace IDs are lineage metadata and may not satisfy the owner grammar. Do not silently derive, sanitize or reserve app owners from folder names, workspace IDs or display labels. `parent_workspace_id` and `inherited_capabilities` never authorize reads, grant capabilities or select a naming release. No credentials, aliases, profiles, runtime inventories, approval rights, child data or model settings are inherited.

## Exact Common file touchlist

| Order | File | Change |
|---|---|---|
| 1 | `governance/holon-inheritance.md` | Edit. Define the public baseline, local extensions, version pins, nearest-owner rule, isolation, upgrade and recovery. Link to the accepted naming standard without duplicating its vocabulary. |
| 2 | `config/schema/application-naming.schema.json` | Create. Closed Draft 2020-12 declaration schema, self-contained with no external references. |
| 3 | `workspaces/_template/naming/application.example.yaml` | Create. Valid example with a clearly illustrative owner, local folder and UI representations, a shared reference and one local term. Never registered as an app. |
| 4 | `scripts/check_application_naming.py` | Create. Standard-library, PyYAML and jsonschema only. Pure validation functions plus a read-only CLI that also works as a standalone copied file. |
| 5 | `scripts/provision_workspace.py` | Edit. Preflight and copy the allowlisted public bundle for new workspaces. Include dry-run paths. Keep all existing checks, descriptor shape and engine compatibility behavior. |
| 6 | `workspaces/_template/AGENTS.md` | Edit. Add local instructions for new app creation, ordinary descendants, ownership and missing baseline behavior. |
| 7 | `workspaces/_template/SUBSYSTEM_MANAGER.md` | Edit. Document ongoing local checks, evidence, change proposals and explicit upgrade approval. Preserve isolation. |
| 8 | `scripts/test_application_naming.py` | Create. Offline temporary provisioning, two-app, nested app, extension, drift, isolation, rollback and CLI fixtures. |

Build schema and checker before their consumers. Keep the accepted Common standard, vocabulary, vocabulary schema, identity resolver, empty alias index, workflow skills, workspace schema, descriptors, CI and existing apps unchanged. Stop on unowned changes to any target. Do not modify concurrent AI Bus work. No new dependencies, nested repositories or persistent test workspaces.

## Provisioning contract

Use the existing validated destination and storage guards. Before creating any destination directory, read and validate only these fixed public inputs. Refuse missing files, unresolved versions, symlinks, junctions, path traversal and invalid data. Do not interpret policy text as a template.

| Source | New workspace destination |
|---|---|
| `governance/internal-naming.md` | `naming/releases/1.0.0/governance/internal-naming.md` |
| `governance/internal-naming-vocabulary.yaml` | `naming/releases/1.0.0/governance/internal-naming-vocabulary.yaml` |
| `config/schema/internal-naming-vocabulary.schema.json` | `naming/releases/1.0.0/config/schema/internal-naming-vocabulary.schema.json` |
| `config/schema/application-naming.schema.json` | `naming/releases/1.0.0/config/schema/application-naming.schema.json` |
| `scripts/check_application_naming.py` | `naming/check_application_naming.py` |
| `workspaces/_template/naming/application.example.yaml` | `naming/application.example.yaml` |

Generate `naming/baseline.json` with manifest format 1, default release 1.0.0, explicit vocabulary version, relative paths and SHA-256 of the four public release files, checker and example. Compute from copied bytes and verify against preflight input hashes. Preserve local relative links. The default is for new top-level apps only. Record standard, vocabulary, schema format and engine versions independently. Do not infer one from another. Digests detect drift and do not authenticate publishers.

Dry-run validates and lists planned outputs without writing. Respect existing refusal to overwrite a populated destination or descriptor. Write the bundle before descriptor publication. On copy failure return a nonzero result with affected paths, leave the descriptor unpublished and retain the existing refusal to overwrite a partial destination. Never recursively clear a destination or remove unrelated files. Preserve the existing behavior for legacy workspaces and the independent engine compatibility check.

## Application declaration

Place one `application-naming.yaml` beside each independent application's design entry point. Within a new workspace use the local example as a guide. Within MOVE Common use the canonical policy and schema directly for new Common applications. No new manifest for an ordinary folder, script, module or UI label. No automatic change to Sync-Tower. Existing workspaces without a bundle require explicit adoption before any installation.

Schema ID `https://move.local/config/schema/application-naming.schema.json`. Require the following keys except the two marked optional. Reject unknown properties, duplicate keys, YAML merges, aliases, anchors, executable values and external references. Use nonblank strings and bounded inputs. Paths are relative to the app root. Never execute or automatically open referenced artifacts.

| Field | Contract |
|---|---|
| `format_version` | String 1.0.0 for the declaration format |
| `owner` | Unique kebab-case namespace using the accepted ASCII segment grammar |
| `purpose` | One plain-language responsibility |
| `standard_version`, `vocabulary_version` | Exact three-part release pins. No range, latest or silent fallback |
| `parent_owner` (optional) | Owner of a containing app declared in the same supplied workspace set. No filesystem pointer or authority transfer |
| `sources` | Nonempty list of unique type and relative source path pairs identifying authoritative declarations. No absolute paths, parent segments, drive letters or URLs |
| `representations` | Map of local technical surfaces to native conventions, for example folder kebab-case, Python snake_case and React PascalCase. Preserve existing technical contracts |
| `extensions` | Closed maps for additional types and functions. Empty maps allowed. Keys follow the slug grammar. Values are plain definitions. No abbreviations or alias grants |
| `coverage` | Map from each declared source type to declared, partial, unverified or unsupported. Require matching keys. Never equate a declaration with observed execution |
| `shared_refs` (optional) | Unique qualified references of the form owner:type:slug. Preserve provider ownership. Syntax alone cannot verify existence or permission |

Example effective naming: an app owned by `field-notes` uses `field-notes:panel:session-history`, displays “Session History” and exports `SessionHistoryPanel.tsx`. A sibling app can reuse the local slug under a different owner. Both retain `move:skill:internal-naming` as a shared reference. The example assigns no real namespace or trigger.

## Evaluation and lifecycle

1. Accept one explicit root and repeated app-relative declaration paths. For a root-level app use `application-naming.yaml`. Never crawl siblings, follow external links, discover parent workspaces, search profiles or fall back to another root. Restrict inputs to the local bundle or explicit Common layout and nominated application declarations. Block Git metadata, secrets, profile and private runtime paths. Use at most 1 MiB per file, safe parsing and sanitized diagnostics.
2. Read the exact selected release. Compare file digests, declared versions and schema compatibility. Where the local bundle is absent, report `legacy_unconfigured` without edits. A missing requested release never selects a newer one. For Common mode require explicit `--common`, read only the canonical public sources below that root and report that the currently available release is the only local baseline.
3. Build a graph of the submitted declarations. Reject duplicate owners, cycles, self-parenting and parent declarations outside the containing path. Missing parent evidence is incomplete. Require the nearest declared ancestor for nested applications. Verify pins against the parent. A child needs an approved coordinated change before diverging. Do not inherit sibling extensions. Report global uniqueness outside the submitted scope as unverified.
4. Resolve terminology from shared definitions through ancestors to the child. Reject exact or normalized shadowing of shared or inherited terms, including controlled abbreviations. A child uses inherited terms by reference. Same spelling in separate sibling extensions stays local. Report possible semantic overlap, unresolved shared references or unknown types for contextual review. No automatic promotion to shared vocabulary.
5. Keep app naming separate from the engine's compatibility gate. Report drift for changed baseline content, unsupported pins, missing sources and stale evidence. A real update requires an authorized public release package, side-by-side staging, comparison and explicit approval for breaking changes. This increment implements read-only comparison, not package transport or automatic upgrades.
6. Compare proposed pins with the existing local release and prior app declaration. Report added, removed or redefined terms, owner changes and affected descendants. A patch or minor version alone never proves compatibility. For a breaking proposal, hold the existing version. Demonstrate a temporary fixture upgrading one independent app while the other stays pinned. Restore prior declarations and verify identical effective identities and unchanged baseline hashes. Test rollback using fixture copies only.

## Checker interface

Use `--root`, optional `--common`, repeated `--app`, optional `--candidate` and `--format text|json`. No app argument checks only the bundle or Common baseline. Candidate mode compares one proposed declaration for an existing app at the same location using a separately named adjacent fixture file. Require the current app and every relevant parent in the submitted set. Resolve all releases from the same root. Include a second release only in synthetic upgrade fixtures. The baseline manifest stores release entries by version, permitting multiple local versions without changing existing pins.

Return deterministic output with format version, effective owner and pins, local authority source, submitted scope, inherited and local term counts, coverage gaps, conflicts and rollback readiness. Sort by owner, source and reason. Report no private data or raw file excerpts. Exit 0 for a valid scoped check, 1 for a demonstrated incompatibility or conflict, 2 for missing evidence, unavailable baseline, malformed input or unsafe path. Scope limitations outside the requested check remain explicit even on exit 0. This checker does not block existing workflows or claim cross-harness certification.

## Acceptance evidence

| Fixture | Expected result |
|---|---|
| New user, project and organization in separate disposable roots | Each receives only the public bundle. Omitting inherited capabilities or providing a lineage ID does not change policy or grant access. |
| Dry-run, invalid bundle, existing destination and descriptor | No unwanted writes or overwrite. Preflight failure precedes creation. |
| Local-only operation after provisioning | Copied checker runs with access to Common and other workspaces disabled. Relative links resolve. |
| Two apps, nested child and ordinary component | Distinct owners, inherited compatible pins, scoped sibling names, no extra component declarations. |
| Child extension and conflicting redefinition | Additive term accepted. Shadowing a shared validator or parent term rejected. No leak to sibling app. |
| Missing parent, duplicate owner, cycle, traversal, symlink and private source | Controlled failure, no cross-root reads or edits. Simulate unsupported link creation in memory. |
| Missing trusted version, changed bytes, unknown type and missing reader | No silent upgrade. Distinguish incompatibility, missing evidence and advisory coverage clearly. |
| Independent upgrade and rollback | One fixture app advances, the other stays pinned. Restore previous identity set. No migration or automatic rename. |
| Existing workspace without naming declaration | Engine compatibility is unchanged. Explicit naming check reports incomplete adoption. |
| Existing capability and alias checks | Preserve 46 registered skills, zero real aliases, advisory enforcement and atomic workflow boundaries. |

Run only in temporary test roots outside the repository for provisioning. No real workspace registration or writes to sibling repositories. Verify all new files separately because Git diff omits untracked paths.

### Builder checks after approval

```powershell
py -3 -B scripts/test_application_naming.py
py -3 -B scripts/check_application_naming.py --root . --common --format json
py -3 -B scripts/test_provision_workspace.py
py -3 -B scripts/test_holon_inheritance.py
py -3 -B scripts/test_holon_lifecycle_smoke.py
py -3 -B scripts/test_trigger_aliases.py
py -3 -B scripts/test_naming_workflows.py
py -3 -B scripts/test_internal_naming.py
py -3 -B scripts/verify_move_contracts.py --root . --strict --naming-report
py -3 -B scripts/compile_mission_control.py --root . --verify
git diff --check
git status --short
```

Expect exit 0 for complete checks and assert 1 and 2 in negative fixtures. Record skipped environments, synthetic evidence and uncovered native surfaces separately. Require unchanged workspace and descriptor schemas, no profile reads, no alias assignments and no unexpected target files.

## Review and recovery

COREpump builds after Ivan's Gate 2 approval. A separate fresh COREpurify reviewer under DEC-06 receives the approved packet, scoped diff including new files, hashes, actual session identities, test results, limitations and recovery evidence. No builder chat. Independent PASS and Ivan's acceptance are required for closure.

Stop on any privacy boundary expansion, unintended descriptor change, implicit authority, automatic migration or silent version substitution. Restore template consumers and provisioning edits before withdrawing the new checker, example and schema. Preserve existing local bundles and application pins. Never delete an existing workspace during rollback. Verify the prior provisioning, inheritance and lifecycle suites again. No push, external spend, application retrofit, production blocking, commit or session close is included. Phase 2.6 owns live cross-harness assurance.
