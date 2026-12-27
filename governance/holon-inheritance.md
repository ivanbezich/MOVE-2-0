# Holon Inheritance & Lineage Governance (`OI-pr-ai-bus`)

- **Privacy Tier:** `tier-0-public`
- **Status:** Canonical (`MOVE 2.1`)
- **Scope:** Defines what a newly provisioned or derived sibling Holon (`user`, `project`, or `organization`) inherits from MOVE Common or a parent Holon, what it may adapt locally, and what requires an explicit Principal grant.

## 1. Three Inheritance Tiers

| Tier | Contents | Rule |
| :--- | :--- | :--- |
| **1. Constitutional Obligations** *(Always Inherited, Non-Overridable)* | The **5 Red Lines**, Core Governance Laws (Human Gate Approval Authority (`LAW-01`)–Data Classification & Per-Plane Isolation (`LAW-06`)), Independent Implementation Review (`DEC-06`: `builder_session_id != reviewer_session_id`), Harness-Owned Model Routing (`009`), Tier-2 secret hygiene (`${VAR_NAME}` placeholders only), and the single-write-master `continuity/` State Engine. | Enforced across every sibling workspace regardless of `workspace_type` or `isolation_tier`. |
| **2. Adaptable Local Methods** *(Inherited as Baseline, Locally Overridable)* | Local `SUBSYSTEM_MANAGER.md` charter, operational playbooks, sprint/kanban cadence, workspace-local skills under `skills/`, and declared `inherited_capabilities`. | A Holon may tailor local workflows and capabilities within its own repository without mutating MOVE Common or sibling Holons. |
| **3. Non-Inherited Assets** *(Explicit Grant Required — Never Auto-Inherited)* | Personal `profile/` Soul (`tier-1-personal-private`), Principal/CEO authority grants, Tier-2 credentials/env files, and cross-holon data access. | Organization and child Holons **never** auto-mount a Principal's personal `profile/` Soul or inherit parent authority/credentials (Data Classification & Per-Plane Isolation (`LAW-06`)). |

## 2. Schema Lineage Metadata (`config/schema/workspace.schema.json`)

Workspaces may optionally declare:
- `parent_workspace_id`: Slug of the parent Holon (`^[a-z0-9][a-z0-9-]*$`) for lineage traceability only; confers zero automatic read/write access or authority.
- `inherited_capabilities`: Array of MOVE Common capability IDs (`^cap-[a-z0-9-]+$`) declared at provisioning time via `provision_workspace.py --inherit-capability`.
- When provisioning a sibling Holon whose descriptor already exists in `workspaces/descriptors/<slug>.yaml`, omit `--register-descriptor` so `provision_workspace.py` does not fail-closed on overwrite.

## 3. Application naming

Provisioning includes a local, versioned copy of the [public naming standard](internal-naming.md), vocabulary, schemas, example and checker. The bundle grants no permissions, capabilities or aliases. A parent workspace ID records lineage only. Never follow it to load naming data. Existing workspaces require explicit adoption.

For each independently owned app, choose a distinct approved owner and record its exact standard and vocabulary versions in `application-naming.yaml` at the app root. Ordinary folders, scripts, panels and labels follow their nearest owning app without extra declarations. A nested independent app declares its nearest containing owner and inherits its pins and terms. It may add terms locally without shadowing inherited names. Siblings do not inherit each other's extensions. Keep shared references under the original provider's ownership.

Check the submitted declarations together using the local bundle. A workspace check cannot establish global owner uniqueness or verify the existence of referenced artifacts. Resolve those questions with the owner. Compare an adjacent `application-naming.candidate.yaml` before changing a pin. Review drift, affected descendants, term changes and native conventions. Require approval for breaking changes and coordinate parent and child updates. Keep the previous release and declarations until rollback has been verified. Restore those pins and recheck identities if a change fails. Never automatically update a workspace, transfer data from a sibling or infer naming compatibility from the engine version.

## 4. Deferred Scope

Multi-user web authentication, external participant enrollment, and email-based approvals remain out of scope for `M12` and require a separate explicit authorization.
