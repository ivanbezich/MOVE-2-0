---
corestream_state:
  item_id: OI-internal-naming
  phase: EVOLVE
  subsystem: COREpurify
  gate_status: CLOSED
  builder_session_id: S-038
  reviewer_session_id: /root/phase24_review
  privacy_tier: tier-0-public
  active_agent: codex
  artifact_pointer: docs/blueprints/BLUEPRINT_OI-internal-naming-phase-2-4.md
baseline: "9845cce7f9c76d1fe476bb2e1a1001a26aae36c7"
execution_mode: governed
execution_hints: {strength: standard, locality: local, scheduling: sequential, autonomy: bounded}
---

# Phase 2.4 · Resolve identities and check command aliases

S-038 continues after [Phase 2.3 acceptance](../../continuity/receipts/RECEIPT_OI-internal-naming-phase-2-3.md). Ivan owns approval. Target MOVE Common at `C:\src\move`, public-engine, engine plane. [Master plan](BLUEPRINT_OI-internal-naming-phase-2.md) · [Naming rules](../../governance/internal-naming.md) · [Native discovery dependency](../../continuity/items/OI-native-skill-discovery.yaml).

**Accepted scope.** Ivan accepted the read-only resolver and empty index in S-038. Only the MOVE skill registry is connected. See the [acceptance receipt](../../continuity/receipts/RECEIPT_OI-internal-naming-phase-2-4.md). Alias assignment, command installation and execution remain outside this approval.

## What users should be able to trust

- A name identifies the same artifact regardless of harness. Availability can differ. Missing evidence never authorizes an invocation.
- Looking up `move:skill:internal-naming` returns the existing capability ID `cap-internal-naming`. A hypothetical alias `/name-internal` would point to that same record. With the initial empty index it is unknown.
- A generic `/review` cannot silently pick one of several reviewers. Return unknown unless an approved explicit router owns the alias. Never select the nearest spelling or the first matching role.
- A collision disables the affected exposure. Keep qualified lookup available when the underlying target is still valid. Never suggest a fallback command without checking that surface independently.

## Verified baseline and design choice

The registry has 46 active capabilities. All 46 IDs currently follow cap plus slug. Read actual IDs rather than constructing them. GALILEO declares permissions that an alias must preserve. Registry parity is evidence of identity, not proof of native loading. The harness manifest describes tool IDs local to a harness, exposure and sandbox requirements. It does not certify the inventory of native slash commands. The existing harness adapter includes a subprocess invocation path. Keep it outside the resolver. Phase 2.2 N05 supplies collision examples and advisory diagnostics, not runtime authorization.

A skill-only alias field would leave tools and workflows outside the model. Copying all artifacts into a central registry would create competing definitions. Use a small alias index containing only references, backed by authoritative readers. No dynamic plugin loading.

## Exact implementation touchlist

| Order | Action and file | Responsibility |
|---|---|---|
| 1 | CREATE `config/schema/trigger-aliases.schema.json` | Closed Draft 2020-12 data contract for alias references |
| 2 | CREATE `config/trigger-aliases.yaml` | Version 1.0.0 with an empty aliases list. No live mappings |
| 3 | CREATE `scripts/resolve_trigger_alias.py` | Pure identity lookup and exposure assessment, MOVE skill reader, validation and diagnostic CLI |
| 4 | CREATE `scripts/test_trigger_aliases.py` | Offline synthetic catalogs, compatibility matrices, regression fixtures and side-effect checks |

Use the existing Python 3.11 floor, standard library, PyYAML and jsonschema. Check each create destination again before building. Stop on ownership conflicts. Do not edit registry entries, manifests, harness adapters, workflow skills, validators, CI, app settings or profiles. The index check is standalone in this increment. No production blocking, middleware, network, model routing, subprocess execution by the resolver, command forwarding, registration, alias migration or external publication.

## Contract A · Alias index

The only shipped content is:

```yaml
version: "1.0.0"
aliases: []
```

Schema ID `https://move.local/config/schema/trigger-aliases.schema.json`. Require exactly version and aliases. Each array element requires exactly two strings, `alias` and `target`. Store the alias without a slash. Use full ASCII matches of `[a-z][a-z0-9]*(-[a-z0-9]+)*` for the alias and each of three colon-separated target segments. Reject terminal newlines, whitespace, underscores, case variants, paths, arguments and executable fields. Require unique items. Reject duplicate map keys, merge keys and YAML anchors or aliases before constructing maps. No external schema references. A target must be a qualified identity, never an alias.

Semantic checks enforce one primary alias per canonical identity, one meaning per alias across MOVE, no collisions with reserved ID, slug or qualified-command spellings in the relevant shared command namespace, and no dangling, inactive, private, ambiguous or non-invocable targets. Resolve alternate references before comparing ownership. An existing invalid alias must never shadow a canonical target. Report conflicts independently of sequence order.

For proposed changes, compare against an explicitly supplied prior approved index in memory. Classify additions, removals and retargets, including removal plus replacement. Retargets and reuse of retired names require separate review of index history. A single snapshot cannot prove historical ownership. If history is absent, report it as unverified. Never silently apply any change. Alias approval is a governance decision evidenced in the change review, not a boolean inside the index.

## Contract B · Authoritative identities

Normalize trusted records in memory with owner, type, slug, stable source ID, canonical qualified reference, authority, lifecycle state, invocability, declared restrictions and an explicit router designation when applicable. Keep permissions distinct from grants. Group only records that an authoritative source explicitly identifies as equivalent. Multiple conflicting records yield ambiguity, never last-write-wins.

1. Production reader: read only the Tier-0 Common capability registry and its declared public skill frontmatter. Verify exact name, ID, status, tier and canonical relative skill path. Validate below-root paths, reject traversal, symlinks and reparse points, bound each input to 1 MiB and never import or execute inspected content. Use safe parsing and no raw excerpts in errors. Distinguish missing, inactive and inconsistent records. Keep restricted content undisclosed.
2. Derive `move:skill:<name>` from that verified declaration. Keep the actual capability ID and any declared permission requirements. An active skill is an addressable capability. Native command support and access remain separate evidence.
3. Accept trusted typed records through a pure in-memory interface for other owners, roles, tools, workflows, scripts and UI actions. Exercise them with fixtures. A folder, label, filename or guessed command does not confer invocability. A view can be addressable without exposing an operation. Never turn user input into a file path or command.
4. Mark an unconnected type or owner `unsupported_source`. Reject committed mappings for unsupported sources until a trusted reader is separately approved. Never register non-skill artifacts as skills to make an alias work. No inferred role or generic router from a name alone.

## Contract C · Resolution and exposure

Expose pure functions for catalog construction, index validation, exact lookup, change comparison and surface assessment. Keep the CLI a thin read-only caller. No mutable global cache.

| Input | Behavior |
|---|---|
| Qualified reference | Exact owner, type and slug lookup. No flattening for identity. |
| Existing stable ID | Exact lookup in the authoritative catalog. Detect ambiguous IDs across providers. |
| Bare functional slug | Match canonical names only. Return ambiguity for multiple distinct targets, even across owners. No implicit alias fallback. |
| Slash token | Accept exactly one slash followed by a valid slug. Match approved aliases and eligible canonical spellings in a single candidate set. Never privilege an alias over an existing command. |
| Malformed or unknown input | Return a reason without guessing, executing, querying a remote service or forwarding arguments. |

For slash input, separate a possible MOVE match from the effective decision on a harness. Native ownership always wins. A conflicting alias cannot cause an invocation. Never flatten a qualified ID and then reconstruct ownership by splitting on hyphens.

Assess a **specific** harness, surface and observed environment revision. The trusted caller supplies a complete/current indicator, normalization rules, occupied native, plugin, skill and tool tokens, verified target availability, and permission evidence bound to the same target and surface. Do not accept shell flags asserting authority. Empty and unknown inventories are different. Absent, partial, stale or mismatched evidence leaves exposure unverified. A changed build or inventory invalidates the earlier assessment. Check all relevant representations after native conversion, including Unicode normalization and case folding only where applicable. Distinguish the target's own verified binding from an unrelated native token. Never merge inventories globally or let a conflict on one harness change another harness's target.

Return identity status separately from exposure status. Preserve known denial and native ownership even if other evidence is missing. Apply the following precedence to the primary exposure reason and retain additional reasons in stable order:

1. Native ownership or another conflicting binding → `native_owned` or `collision`.
2. Restricted target or explicit denial → `denied`. Never reveal private target details.
3. Unsupported syntax or confirmed missing target → `unsupported` or `unavailable`.
4. Missing or stale evidence, incomplete permissions or unknown routing history → `unverified`.
5. All required checks satisfied → `eligible` for the caller's consideration only. The harness retains execution and authorization. No result grants execution.

No routing-history requirement applies to a plain identity lookup. For aliases that front a router, previous redirects cannot reset the existing one-redirect limit. The resolver itself performs no redirection.

## CLI and result contract

Proposed commands use `--root` (default current repository), `--format text|json` and subcommands `check` or `resolve <reference>`. Read only fixed repository sources. No arbitrary catalog, script or manifest paths. Public output includes report version, mode, lookup status, canonical ID and qualified identity when safe, match kind, exposure assessment, reason codes and source coverage. Sort diagnostics deterministically. No executable payloads, environment values, raw input excerpts or credentials.

Exit 0 for a valid index or an unambiguous identity-only lookup. Exit 1 for unknown, ambiguous, unsupported, inactive or conflicting targets and any slash exposure that is not eligible. Exit 2 for invalid syntax, malformed sources, missing required files or an inconsistent index. The local CLI has no live harness evidence. A valid slash match may show its identity while returning 1 and unverified exposure. An empty valid index returns 0 with zero registered aliases. An invalid index disables alias resolution without erasing independent canonical lookup. A broken catalog cannot yield a trusted match.

## Regression and acceptance evidence

Use temporary public fixtures outside the repository. No persistent files in profiles or harness configuration. Run identical inputs in different orders. Check deterministic JSON, exact exit codes, no file changes and no attempts to execute, import inspected targets or contact a service.

| Fixture | Required outcome |
|---|---|
| Empty index and all 46 active skills | Zero aliases. Qualified and stable references agree with registry. No new capability IDs. |
| One synthetic approved alias on two harnesses | Same qualified target. Eligible on a fully evidenced surface, native-owned on a conflicting one. |
| Missing, partial, stale, empty and post-restart inventories | Unverified unless fresh and complete. A verified empty inventory alone cannot prove target availability. |
| Conflicting names, duplicate keys, duplicate primary aliases, chains, arguments and extra fields | Invalid index or input. No silent overwrite, guessed route or forwarding. |
| Alias shadows canonical slug, stable ID or flattened spelling | Refuse alias. Preserve direct canonical identity lookup. |
| `north-tool:role:reviewer` and `north:tool:role-reviewer` | Distinct identities. Both project to the same command. Refuse ambiguous exposure. |
| Case-sensitive, case-folded and Unicode-equivalent native tokens | Follow the declared surface. No assumed compatibility when rules are unknown. |
| Multiple reviewer roles and generic review request | No default role. A generic alias needs an explicitly approved router. |
| Non-invocable panel, invocable sidebar action, workflow and script | Only authoritative invocable records can be targets. No execution by association. |
| Inactive, unsupported, private or inconsistent targets | Correct status, sanitized evidence and no unauthorized fallback. |
| Permission-restricted capability and gated tool | A matching name cannot select or grant a permission. Denial wins. Unknown grants stay unverified. |
| Retarget, removal, historical reuse and absent history | Surface changes for approval. No automatic adoption or false historical guarantee. |
| Unrelated legacy drift and existing naming tests | Preserve advisory behavior, one-redirect recovery and atomic workflow boundaries. |

### Builder verification after approval

```powershell
py -3 -B scripts/test_trigger_aliases.py
py -3 -B scripts/resolve_trigger_alias.py --root . --format json check
py -3 -B scripts/resolve_trigger_alias.py --root . --format json resolve move:skill:internal-naming
py -3 -B scripts/resolve_trigger_alias.py --root . --format json resolve cap-internal-naming
py -3 -B scripts/test_naming_workflows.py
py -3 -B scripts/test_internal_naming.py
py -3 -B scripts/verify_move_contracts.py --root . --strict --naming-report
py -3 -B scripts/compile_mission_control.py --root . --verify
py -3 -B scripts/test_holon_lifecycle_smoke.py
git diff --check
git status --short
```

Expect exit 0 above. Assert 1 and 2 in negative fixtures. Check new untracked files for whitespace separately. Verify the starting registry, branded and internal naming skills, CI and adapters against the baseline. Report skipped and synthetic behavior separately. Native discovery, real command registration, live restart compatibility and real PR/push reports remain unverified. Do not activate aliases or production naming blocks to pass a test.

## Ownership, review and recovery

COREpump builds only after Ivan approves this packet. A separate fresh COREpurify reviewer under DEC-06 receives the approved blueprint, actual IDs, scoped diff including new files, hashes, test outcomes and remaining risks. No builder transcript. Require independent PASS and Ivan's acceptance before closure.

Stop on authority ambiguity, hidden execution, unintended side effects, native shadowing or an unverified surface marked eligible. Preserve pre-existing edits. Withdraw only the four new files in reverse dependency order after confirming ownership. If downstream references have appeared, stop and assess them before removal. Re-run existing tests and strict contracts. No commit, push, profile edits, external spend or session close is included. Application inheritance, live cross-harness certification and existing identity migration remain later increments.
