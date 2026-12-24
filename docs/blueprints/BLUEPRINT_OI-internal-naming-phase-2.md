---
corestream_state:
  item_id: OI-internal-naming
  phase: EVOLVE
  subsystem: COREpurify
  gate_status: CLOSED
  builder_session_id: S-036
  reviewer_session_id: /root/phase21_review
  privacy_tier: tier-0-public
  active_agent: codex
  artifact_pointer: docs/blueprints/BLUEPRINT_OI-internal-naming-phase-2.md
architecture_version: "0.3"
architecture_status: approved
implementation_scope: "2.1"
baseline: "40586ed"
execution_mode: governed
execution_hints: {strength: standard, locality: local, scheduling: sequential, autonomy: bounded}
---

# Internal naming across MOVE

Ivan approved the master architecture and accepted increment 2.1 in S-036. Closure applies only to 2.1. See the [acceptance receipt](../../continuity/receipts/RECEIPT_OI-internal-naming-phase-2-1.md). Later increments require separate approval. Target MOVE Common at `C:\src\move`, public-engine, tier-0-public, engine plane. Baseline evidence is in the [Phase 1 receipt](../../continuity/receipts/RECEIPT_OI-internal-naming-phase-1.md).

## Master architecture v0.3

Every current or future durable artifact should explain its job without a lookup. Ask whether a person, harness, future session or component will independently identify, navigate, invoke or maintain it. Apply the rule at every depth, including repositories, folders, apps, sidebar tools, panels, roles, scripts, services, queues, schemas, events, data, governance controls, workflows, documents and durable generated outputs. New types inherit the principle immediately. Temporary details, individual record instances, external IDs and mandated filenames retain native conventions. Name the reusable template or record type. Keep historical names stable pending an approved migration.

Use system-naming for a brand and internal-naming for a function. Reuse before inventing. Keep ownership, job, technical representation, display label, optional invocation and policy metadata distinct. Use familiar English slugs with localized labels. Governance codes, versions, provenance and execution requirements belong in metadata. Preserve one identity across representations. Prefer the most specific established type. Check comprehension, responsibility, stability, portability, sibling distinction, specificity, namespace integrity and invocation safety. Mark missing evidence unverified and inapplicable checks explicitly.

### Delivery sequence

| Increment | Boundary and exit evidence |
|---|---|
| 2.1 | Define vocabulary, identity grammar, inheritance, collision policy and advisory skill behavior. Use the four-file plan below. |
| 2.2 | Add artifact readers and validation. Report existing drift first. Prove baseline detection for local and CI changes before blocking new or renamed identities. Block malformed, duplicate and recognized decision-coded functional identities. Warn on unknown vocabulary. Send meaning and overlap to contextual review. Report gaps by type. |
| 2.3 | Integrate creation and review workflows for architecture, application design, authoring, importing, implementation, verification and Harvest. Preserve harness orchestration and atomic skill boundaries. Ordinary edits incur no naming ceremony. |
| 2.4 | Resolve approved aliases through an index of trusted target references. Preserve native command ownership and enforce availability and permission checks. No alias chains, arbitrary execution, fuzzy dispatch or silent reassignment. |
| 2.5 | Integrate versioned inheritance into app provisioning. Test local extensions, propagation, upgrade drift and rollback in a disposable application. |
| 2.6 | Exercise native discovery, both redirects, invocation, conflicts, restart, unavailable targets, permissions and application inheritance across Codex, Hermes and Antigravity. Record live results separately from simulations, blocked, unsupported and unverified cases. Coordinate with OI-native-skill-discovery. |

Each later increment requires its own touchlist and approval. Revert integration in reverse dependency order and preserve canonical access. Phase 3 owns any existing artifact migration.

## Gate 2 execution plan for 2.1

COREpump builds sequentially with the execution hints above. COREpurify reviews from a fresh context distinct from the builder under DEC-06. Record actual session IDs and hashes at handoff. Share the gate packet and scoped evidence only. No routing configuration, profiling, secrets, external calls, spending, push, registration, automatic enforcement or migration. No change to the 46 active capability entries, provisioning contracts, branded skill or existing aliases.

### Exact file touchlist and order

1. CREATE `config/schema/internal-naming-vocabulary.schema.json`. Define the closed schema below.
2. CREATE `governance/internal-naming-vocabulary.yaml`. Supply the reviewed terms below and validate before adding consumers.
3. EDIT `governance/internal-naming.md`. Preserve Phase 1 behavior except the explicit refinements below. Link the vocabulary and its schema. This document owns policy. The vocabulary owns term definitions.
4. EDIT `capabilities/skills/internal-naming/SKILL.md`. Apply the skill amendment below. Retain the existing capability ID and reciprocal route.

If a create target already exists or baseline content drifted, compare it and stop on conflicting ownership. No other production paths. Use existing Python, PyYAML and jsonschema. Run checks in memory. No new runtime dependencies.

### Vocabulary contract

Use JSON Schema Draft 2020-12 with ID `https://move.local/config/schema/internal-naming-vocabulary.schema.json`. Require exactly four top-level keys. Set `version` to the string `1.0.0`. The other keys are nonempty maps named `types`, `functions` and `abbreviations`. Keys match `^[a-z][a-z0-9]*(-[a-z0-9]+)*$`. Values are nonblank English strings. Reject duplicate YAML keys before parsing into a mapping. Definitions describe one responsibility and distinguish neighboring terms. No executable fields, registered owner list, aliases or environment data. The initial contents below are proposed for approval with this increment.

| Map | Initial keys |
|---|---|
| types | role, gov, comp, script, skill, app, repository, folder, file, tool, service, worker, workflow, job, adapter, pipeline, schema, config, registry, event, queue, store, policy, template, report, receipt, guide, view, panel, form, dialog, widget, dataset, endpoint |
| functions | reviewer, auditor, validator, verifier, guard, router, monitor, manager, generator, adapter, registry, coordinator, analyst, controller, dispatcher, scheduler, processor, transformer, connector, synchronizer, tracker, reporter, catalog, index, panel |
| abbreviations | gov = governance control, comp = component, app = application, config = configuration |

Keep the Phase 1 distinctions for reviewer, auditor, verifier, validator and guard. A panel presents a section of an interface. A view is a whole destination. A tool exposes an operation. A functional role and a capability implementing it may be separate only if their responsibilities warrant separate identities. Vocabulary is extensible. Propose unknown terms for shared review without minting permanent prefixes. No initial deprecations.

### Standard amendment

- Preserve the universal durability rule and all eight tests. Replace the single mandatory domain-purpose-function pattern with a functional slug in an owning namespace. Use subject-function, context-subject-function or subject-specialization-function for actions, a subject for declarative artifacts and subject-state for events. Keep type separate unless a flat namespace needs qualification. Do not repeat the type. Keep Phase 1 qualified names and existing registry IDs valid. No automatic parsing or stripping of existing prefixes.
- Use logical `owner:type:slug` with three nonempty kebab-case segments using the key grammar above. Owners must be unique in the participating ecosystem. Use a stable owning subsystem for shared identities. Qualify a slug by meaningful context if otherwise ambiguous. Ordinary local names need only sibling uniqueness within their parent or implementation scope. Never export an ambiguous local name. A shared definition retains its original owner across consumers. Registration is selective for invocation, stable external references, shared discovery, permissions, dependencies or lifecycle coordination. Use existing authoritative declarations and registries. No universal inventory or per-file metadata requirement.
- Before naming, compare relevant siblings by subject, inputs, decision or output and authority. Select the shortest distinguishing phrase. Reuse or configure the same role for differences limited to model, version, execution mode or independence. Distinguish implementation-reviewer, architecture-reviewer, security-reviewer and research-reviewer by the object of review. These are examples, not newly registered roles. Preserve DEC-06 as metadata for the applicable review. An unspecified reviewer with several plausible jobs needs clarification.
- For folders, use descriptive sibling names, avoid redundant ancestry and temporary labels, preserve framework paths. Use language-native modules, exports, routes, filenames and event identifiers. Keep one logical identity across representations. Distinguish sidebar destinations by noun phrases and action buttons by verb and object. Localize display labels independently of slugs. A panel showing session history can be `sync-tower:panel:session-history`, `SessionHistoryPanel.tsx`, Session History and Historial de sesiones.
- One optional primary alias per invocable target, unique across MOVE. A generic alias requires a deliberate router. Qualified command candidates use owner-type-slug where supported. Check the actual exposed token for collisions with canonical names, aliases, native commands, plugins, installed skills and tools in the same surface after case folding, normalization and syntax conversion appropriate to that surface. Check reserved path names separately. Ownership prefixes offer no guarantee. Preserve native behavior, block conflicting exposure, hold unverified activation and recheck after environment changes. Fall back only to a verified supported canonical access path. Never invent access or imply that checking a name installs a command.
- Future apps inherit the standard recursively at a declared compatible version. Document owner, version, authoritative sources, optional local terms, representation conventions and coverage. Local terms may extend but cannot redefine shared terms. Existing apps keep their version until reviewed. Report drift, require explicit approval for breaking upgrades and retain the prior compatible version for rollback. No manifest edits in this increment.

### Skill amendment for approval

Change version 0.1.0 to 0.2.0. Keep the current discovery description, related skill, redirect condition, modes and atomic guardrails. Replace Inputs, Execution Steps and Outputs with the following.

```markdown
## Inputs
Identify the mode, durable job, intended users, owner, artifact type, native location and authorized evidence. Collect siblings, current names, proposed triggers and governing references when available.

## Execution Steps
1. Read governance/internal-naming.md and governance/internal-naming-vocabulary.yaml. Stop and report a missing source. Apply ordinary native conventions to transient details. For durable artifacts, establish the responsibility before proposing a name.
2. Check authoritative declarations and nearby siblings for equivalent jobs. Compare subject, inputs, output and authority. Reuse equivalent identities. Ask for clarification when several responsibilities remain plausible.
3. In Name mode propose the shortest distinguishing slug. In Evaluate mode assess the current name first. In Audit mode compare all supplied artifacts and flag duplicates. Preserve existing identities pending approved migration.
4. Check comprehension, responsibility, stability, portability, sibling distinction, specificity, namespace integrity and invocation safety. Record pass, fail, unverified or inapplicable with evidence. Revise failed proposals and retest. Keep governance codes in metadata.
5. Assess native representations and ownership. For invocable targets check available command inventories after native normalization. Hold conflicting or unverified exposure. Never claim installation. For a new application identify inherited version, owner, sources, extensions and verification gaps.

## Outputs
Return an inline recommendation per artifact with its job, current and proposed slug, sibling comparison, applicable qualified identity, native representation, display label, optional alias, governance metadata, test findings and unresolved evidence. Flag vocabulary additions for review.
```

### Verification before independent review

From the repo root, run the following after implementation. Require exit 0. The in-memory check rejects duplicate keys, validates the vocabulary and exercises invalid inputs. The contract verifier alone does not prove vocabulary validity.

```powershell
@'
from pathlib import Path
import copy, json, yaml
from jsonschema import Draft202012Validator as Validator
def read(path):
    return Path(path).read_text(encoding="utf-8")
def unique(node):
    if isinstance(node, yaml.MappingNode):
        keys = [key.value for key, _ in node.value]
        assert len(keys) == len(set(keys))
        for _, child in node.value:
            unique(child)
schema = json.loads(read("config/schema/internal-naming-vocabulary.schema.json"))
Validator.check_schema(schema)
check = Validator(schema)
raw = read("governance/internal-naming-vocabulary.yaml")
unique(yaml.compose(raw, Loader=yaml.SafeLoader))
v = yaml.safe_load(raw)
check.validate(v)
for key in v:
    bad = copy.deepcopy(v)
    del bad[key]
    assert not check.is_valid(bad)
for case in [dict(v, extra=True), dict(v, version=1), dict(v, types={}),
             dict(v, functions={"Bad_Name":"x"}), dict(v, abbreviations={"gov":" "})]:
    assert not check.is_valid(case)
caps = yaml.safe_load(read("capabilities/registry.yaml"))["capabilities"]
assert sum(c["status"] == "active" for c in caps) == 46
'@ | py -3 -B -
git diff --check
git status --short
py -3 -B scripts/verify_move_contracts.py --root . --strict
py -3 -B scripts/compile_mission_control.py --root . --verify
py -3 -B scripts/test_holon_lifecycle_smoke.py
```

Compare initial key sets exactly with the three table rows. Check whitespace in new files too. Compare all four targets and unchanged registry with 40586ed. Exclude unrelated user edits. If Mission Control reports generated-view drift, identify affected sources before any authorized refresh.

### Acceptance cases

Repeat Phase 1 Name, Evaluate, Audit, both successful misroute recoveries, unclear intent and unresolved repeat. With four reviewer siblings, identify the correct specialization or ask for the missing subject. Reject a governance-coded proposal. Reuse one reviewer across execution modes. Treat a duplicate local folder under another parent as legal. Preserve a framework folder. Give a sidebar tool distinct action and destination labels. Retain identity across English and Spanish. Flag an unknown future artifact type without exempting it. In an app example, accept a local extension, reject a shared redefinition and preserve the inherited version.

Verify that `north-tool:role:reviewer` and `north:tool:role-reviewer` remain distinct logically but collide when flattened. A native collision must preserve native behavior. An unknown inventory must leave activation pending. These are instruction walkthroughs only. No live registration, automatic blocking or cross-harness certification is claimed.

### Review and recovery

Stop on schema incompatibility, broken redirects, unintended renames or scope drift. Restore only builder changes in reverse order, leaving user edits intact. If a consumer cannot safely be restored, retain its dependencies and report the conflict. Hand the fresh reviewer the approved packet, baseline, exact diff including new files, hashes, test results, limitations and rollback evidence. Require independent PASS and Ivan's acceptance before closing 2.1. No commit or push without authorization.
