# Internal naming

**Standard version 1.0.0** · [Vocabulary](internal-naming-vocabulary.yaml) · [Vocabulary schema](../config/schema/internal-naming-vocabulary.schema.json)

A reader should understand what an artifact does without looking anything up. Use `system-naming` for a branded identity and `internal-naming` for a functional one. Keep governance codes, history, versions and execution constraints in metadata. Preserve existing names and references until an approved migration.

## Decide whether a name needs review

Will another person, component, harness or future session need to find, understand, invoke or maintain this independently? If so, apply these principles at every depth. This includes future artifact types, repositories, apps, folders, sidebar tools, scripts, services, roles, controls, schemas, events, workflows, data and persistent outputs.

Match the effort to the risk. Check a folder against its siblings. Check a shared command across its exposed environments. Use native conventions for temporary details and mandated filenames. Name a reusable report template once and let individual records retain their instance identifiers. Preserve third-party identifiers.

## Distinguish responsibilities

Describe the job in plain language. Find siblings in the relevant source, registry, interface, directory or contract. Compare subjects, inputs, outputs and decision authority. Reuse an equivalent definition when only the model, execution mode, version or independence requirement differs.

For example, a reviewer comparing completed work against an approved design could be `implementation-reviewer`. A reviewer assessing the design itself could be `architecture-reviewer`. Use `security-reviewer` for evaluating security risk and `research-reviewer` for reviewing evidence. If the request says only “reviewer” and several jobs fit, ask what needs review. These examples do not establish new roles.

Record Independent Implementation Review (`DEC-06`) and fresh-context requirements in metadata for applicable reviews. Preserve an existing identity such as `role-independent-reviewer`. A separate control that checks reviewer independence has a different responsibility. Call it a guard only if it prevents a violation.

## Construct the shortest distinguishing slug

Use familiar English words accessible to English and Spanish readers. Avoid unexplained abbreviations, acronyms, backronyms, wordplay and technology-specific qualifiers that do not describe the job. Use the [vocabulary](internal-naming-vocabulary.yaml) for type names, functions and controlled abbreviations. Choose the most specific established type. Propose unknown terms for shared review before adopting new permanent prefixes. Apply these principles even if no dedicated type or validator exists.

| Responsibility | Pattern | Example |
|---|---|---|
| Action | subject-function | contract-validator |
| Specific context | context-subject-function | workspace-access-auditor |
| Specialization | subject-specialization-function | application-security-reviewer |
| Declarative subject | subject | session-history |
| Event | subject-state | session-closed |

Keep the type separate unless a flat namespace needs qualification. Avoid repeating the type. A skills directory already identifies skills. Keep existing qualified forms such as `gov-review-independence-verifier` and registered IDs such as `cap-internal-naming` intact. Never infer identity by stripping an apparent prefix.

## Establish ownership

Use `owner:type:slug` as a logical reference for shared identities, for example `move:skill:internal-naming`. Each segment matches `^[a-z][a-z0-9]*(-[a-z0-9]+)*$` in full. Reserve unique owners within the participating ecosystem. Use a stable owning subsystem. A shared definition keeps its owner wherever consumed. Add meaningful context to distinguish otherwise identical slugs within an owner and type.

Ordinary local names need only distinguish siblings within their parent or implementation scope. Two unrelated apps may each have a `session-history` folder. Resolve any ambiguity before exporting a local name.

Use existing authoritative declarations, registries and contracts. Register explicitly when required for invocation, shared discovery, stable external references, permissions, coordination, dependencies or lifecycle management. No universal inventory or per-file metadata is required.

## Preserve native representations

Name folders for their contents. Avoid vague catchalls, repeated ancestry and temporary labels. Preserve established framework paths such as `src` and `tests`. Retain language-native filenames, module names, exports, routes and event identifiers. Check reserved filesystem names, normalization and case sensitivity on the target platform.

Use noun phrases for sidebar destinations, verbs with objects for actions and plain states for status. For example, “Implementation Review” opens a destination and “Start Review” initiates work. A panel may have the logical identity `sync-tower:panel:session-history`, filename `SessionHistoryPanel.tsx` and labels “Session History” and “Historial de sesiones”. Localization preserves identity.

## Protect invocation

An invocable target may have one primary alias, unique across MOVE. A generic alias requires an explicit router. Never silently reassign an alias, chain aliases, guess a command or bypass permissions. Naming does not install or execute anything.

Where supported, consider `owner-type-slug` as a qualified command. Check the actual exposed token after native case folding, normalization and syntax conversion. Compare canonical commands, aliases, installed tools, plugins, skills and native commands sharing that surface. For example, `north-tool:role:reviewer` and `north:tool:role-reviewer` both flatten to `north-tool-role-reviewer`. Block the conflicting exposure even though the logical IDs differ.

Preserve native behavior. Hold activation when compatibility is unknown. Recheck after environment changes. Offer only verified supported canonical access as fallback. Record each harness separately.

## Inherit the convention

Each new app and its descendants inherit a declared compatible standard version. Document the owner, version, authoritative sources, local extensions, native conventions and verification coverage in the application's existing design records. An app may add a local term for a new responsibility. It may not redefine a shared term such as validator. Report drift and preserve the prior compatible version for rollback. Existing apps keep their version until review. Obtain explicit approval for breaking upgrades.

## Acceptance

Check comprehension, responsibility, stability across policy changes, portability, sibling distinction, specificity, namespace integrity and invocation safety. Record pass, fail, unverified or inapplicable with reasons. Never count missing evidence as a pass. Revise failed proposals and retest. Preserve established identities pending migration approval.

The vocabulary defines terms and this standard defines policy. Reject duplicate YAML keys before constructing a map and validate the vocabulary against its schema. These checks cover the vocabulary file. Automated artifact enforcement, alias activation and provisioning integration are separate work.
