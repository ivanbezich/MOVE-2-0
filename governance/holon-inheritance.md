# Holon Inheritance & Lineage Governance (`OI-pr-ai-bus`)

- **Privacy Tier:** `tier-0-public`
- **Status:** Canonical (`MOVE 2.1`)
- **Scope:** Defines what a newly provisioned or derived sibling Holon (`user`, `project`, or `organization`) inherits from MOVE Common or a parent Holon, what it may adapt locally, and what requires an explicit Principal grant.

## 1. Three Inheritance Tiers

| Tier | Contents | Rule |
| :--- | :--- | :--- |
| **1. Constitutional Obligations** *(Always Inherited, Non-Overridable)* | The **5 Red Lines**, `LAW-01`–`LAW-06`, `DEC-06` (`builder_session_id != reviewer_session_id`), `009` harness neutrality, Tier-2 secret hygiene (`${VAR_NAME}` placeholders only), and the single-write-master `continuity/` State Engine. | Enforced across every sibling workspace regardless of `workspace_type` or `isolation_tier`. |
| **2. Adaptable Local Methods** *(Inherited as Baseline, Locally Overridable)* | Local `SUBSYSTEM_MANAGER.md` charter, operational playbooks, sprint/kanban cadence, workspace-local skills under `skills/`, and declared `inherited_capabilities`. | A Holon may tailor local workflows and capabilities within its own repository without mutating MOVE Common or sibling Holons. |
| **3. Non-Inherited Assets** *(Explicit Grant Required — Never Auto-Inherited)* | Personal `profile/` Soul (`tier-1-personal-private`), Principal/CEO authority grants, Tier-2 credentials/env files, and cross-holon data access. | Organization and child Holons **never** auto-mount a Principal's personal `profile/` Soul or inherit parent authority/credentials (`LAW-06`). |

## 2. Schema Lineage Metadata (`config/schema/workspace.schema.json`)

Workspaces may optionally declare:
- `parent_workspace_id`: Slug of the parent Holon (`^[a-z0-9][a-z0-9-]*$`) for lineage traceability only; confers zero automatic read/write access or authority.
- `inherited_capabilities`: Array of MOVE Common capability IDs (`^cap-[a-z0-9-]+$`) declared at provisioning time via `provision_workspace.py --inherit-capability`.
- When provisioning a sibling Holon whose descriptor already exists in `workspaces/descriptors/<slug>.yaml`, omit `--register-descriptor` so `provision_workspace.py` does not fail-closed on overwrite.

## 3. Deferred Scope

Multi-user web authentication, external participant enrollment, and email-based approvals remain out of scope for `M12` and require a separate explicit authorization.
