---
corestream_state:
  item_id: "M12-real-holon-dogfooding-and-layer0"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "unassigned"
  artifact_pointer: "docs/blueprints/BLUEPRINT_M12-real-holon-dogfooding-and-layer0.md"
  builder_session_id: "S-016"
  reviewer_session_id: "b3ec6808-9b5d-4852-b68f-efa2c4281d3d"
---

# Gate-2 Execution Blueprint — Real Holon Dogfooding & Layer-0 Substrate (`M12-real-holon-dogfooding-and-layer0`)

- **Source:** Canonical Roadmap Milestone `M12` (`docs/ROADMAP.md`), `M11` Gate-4 Closure (`RECEIPT_M11-zero-tax-guardrails-ipc-cockpit.md`), and Principal rulings A1–A4 in `S-016`:
  - **A1 (`OI-move-infra-layer0` / `LAW-06`):** Clarifying `LAW-06` amendment (**"Shared Substrate, Per-Plane Isolation"**), keep `"Layer 0"` informal, and provision `C:\src\organizations\move-infra\` (`tier-1-org-private`, zero personal Soul mount) serving `ivan-bezich` and `opusmorph` via per-plane namespaces/secrets (clients excluded); defer `profile/resource-registry.yaml` migration to a separate explicit `profile_write` approval.
  - **A2 (`OI-future-repos`):** Provision **`opusmorph`** (`C:\src\organizations\opusmorph\`, `tier-1-org-private`) and **`move-infra`** (`C:\src\organizations\move-infra\`, `tier-1-org-private`) in `M12`; hold **`mariangeles-bezich`** (`C:\src\users\mariangeles-bezich\`) for a separate explicit personal-user mandate.
  - **A3 (`OI-pr-ai-bus`):** Ship a bounded **`governance/holon-inheritance.md`** contract + optional backwards-compatible lineage fields (`parent_workspace_id`, `inherited_capabilities`) in `config/schema/workspace.schema.json`; defer multi-user web auth and email approvals out of `M12`.
  - **A4 (`OI-devops-capability`):** Add lean **`cap-devops`** (`<150`-line `SKILL.md` + `references/`, registry `37 -> 38`) distinct from `cap-scriba` and `cap-security-audit`.
- **Target Repo & Mode:** `C:\src\move` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency) + provisioned independent sibling organization repositories `C:\src\organizations\opusmorph\` and `C:\src\organizations\move-infra\` (zero nested `.git`).
- **Privacy Tier & Plane:** `tier-0-public` | `engine` (MOVE Common changes); `tier-1-org-private` | `organization` (provisioned sibling org holons, zero personal `profile/` Soul mount).
- **Harness-Agnostic Compute Plan (`009`-Compliant — Quota Conservation):**
  - Zero model/provider names hardcoded. Every slice below carries explicit `execution_hints` so **Slice `M12.0` runs on `light`**, **Slices `M12.1`–`M12.3` run on `standard`** across any `009`-compliant harness, and `M12.4` reserves `deep` for live dogfooding verification + independent `DEC-06` review.
- **Independent Verification (`DEC-06`):** Slice `M12.4` runs in a fresh reviewer context (`reviewer_session_id != builder_session_id`).

---

## 1. MVP Cutline

### In Scope (`M12`)
1. **Slice `M12.0` — M12 Kickoff & Active Sprint (`fast-track` / `light`):**
   - Create `continuity/items/M12-real-holon-dogfooding-and-layer0.yaml` and `continuity/sprints/SPRINT-M12-holon-dogfooding-layer0.yaml`.
   - Record M12 Gate-2 approval and S-016 Principal rulings A1–A4 in `continuity/current-state.yaml` (`approved_decisions`).
   - Update `continuity/pickup.yaml` to scope active work to `M12` execution.
2. **Slice `M12.1` — `LAW-06` Shared-Substrate Amendment, Holon Inheritance Canon & Schema (`governed` / `standard`):**
   - Create `governance/holon-inheritance.md`: bounded inheritance contract separating constitutional obligations (always inherited: 5 Red Lines, `LAW-01`–`LAW-06`, `DEC-06`, `009`), adaptable local methods/playbooks (overridable per holon), and non-inherited assets (personal `profile/` Soul, authority grants, Tier-2 secrets).
   - Edit `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md` and `docs/architecture/MOVE_2_1_HOLONIC_ARCHITECTURE.md`: add `LAW-06` clarifying amendment (**"Shared Substrate, Per-Plane Isolation"** — shared private infra workspace serving `ivan-bezich` and `opusmorph` via per-plane namespaces/secrets, zero personal Soul mount, clients excluded; keep `"Layer 0"` informal).
   - Edit `config/schema/workspace.schema.json`: add optional backwards-compatible `parent_workspace_id` (`string | null`, slug pattern) and `inherited_capabilities` (array of capability IDs).
   - Edit `scripts/provision_workspace.py`: support optional `--parent-workspace` flag and stamp lineage metadata when provided.
   - Create `scripts/test_holon_inheritance.py`: unit tests for `workspace.schema.json` lineage fields, `--parent-workspace` stamping, and `LAW-06` org-workspace zero-Soul isolation checks.
3. **Slice `M12.2` — `cap-devops` Specialist Capability (`governed` / `standard`):**
   - Create `capabilities/skills/devops/SKILL.md` (`<150` lines, valid MOVE frontmatter, `capability_id: cap-devops`, `privacy_tier: tier-0-public`, zero `personal-intelligence` dependency, explicit boundaries vs. `cap-scriba` Git/PR Ops and `cap-security-audit`).
   - Create `capabilities/skills/devops/references/deploy-and-auth-boundaries.md`: reference checklist for local/cloud deploy boundaries, 1-command launchers, tunnel/loopback auth upgrades, and `${VAR_NAME}` secret hygiene.
   - Edit `capabilities/registry.yaml`: register `cap-devops` (active capability count `37 -> 38`).
   - Edit `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md`: add `cap-devops` row to §4 Capability Architecture table.
4. **Slice `M12.3` — Real Sibling Holon Provisioning (`opusmorph` + `move-infra`) & Cockpit Verification (`governed` / `standard`):**
   - Provision `C:\src\organizations\move-infra\` via `py -3 -B scripts/provision_workspace.py --type organization --id move-infra --display-name "MOVE Infrastructure" --workspace C:/src/organizations/move-infra --privacy-tier tier-1-org-private --owner ivan-bezich --register-descriptor`, initialize independent sibling git repo (`git init -b main`), and customize `SUBSYSTEM_MANAGER.md` charter for shared-substrate per-plane isolation (clients excluded, zero Soul mount).
   - Provision `C:\src\organizations\opusmorph\` via `py -3 -B scripts/provision_workspace.py --type organization --id opusmorph --display-name "OpusMorph" --workspace C:/src/organizations/opusmorph --privacy-tier tier-1-org-private --owner ivan-bezich` (omitting `--register-descriptor` because `workspaces/descriptors/opusmorph.yaml` already exists and `provision_workspace.py` refuses to overwrite existing descriptors), initialize independent sibling git repo (`git init -b main`), and customize `SUBSYSTEM_MANAGER.md` charter.
   - Edit `workspaces/descriptors/opusmorph.yaml`: promote `provisioning_status: "schema-only-deferred"` → `"provisioned"`, stamp `engine_version: "2.1.0"`, `lifecycle_milestone: "bootstrap"`, `manager_charter_path: "SUBSYSTEM_MANAGER.md"`, `acl: {owners: ["ivan-bezich"]}`, `roots.operations`, `roots.data_rooms`, and `knowledge_index`.
   - Run `provision_workspace.py --check-compat` and `compile_mission_control.py --root <workspace> --verify` on both provisioned org holons; verify MOVE Sync-Tower (`apps/visualizer/`) Workspace Switcher detects both descriptors without errors.
   - Update `continuity/items/OI-move-infra-layer0.yaml`, `continuity/items/OI-devops-capability.yaml`, `continuity/items/OI-pr-ai-bus.yaml`, and `continuity/items/OI-future-repos.yaml` (keeping `OI-future-repos` open specifically for the held `mariangeles-bezich` mandate; noting `profile/resource-registry.yaml` migration remains deferred to a separate `profile_write` approval).
5. **Slice `M12.4` — Live Cross-Holon Dogfooding Round-Trip + Fresh `DEC-06` Review & Gate-4 Pack (`governed` / `deep`):**
   - Execute one bounded live `subsystem-manager -> davinci` upgrade-request dry-run in `C:\src\organizations\opusmorph\workbench\outputs\UPGRADE_REQUEST_opusmorph-001.json` validated against `config/schema/upgrade-request.schema.json`.
   - Run `cap-system-evaluator` readiness checks + fresh-context `DEC-06` verification (`reviewer_session_id != builder_session_id`).
   - Recompile `continuity/views/` in `C:\src\move\` and emit `continuity/receipts/RECEIPT_M12-real-holon-dogfooding-and-layer0.md`.

### Out of Scope (Deferred Post-`M12` / Separate Mandates)
- `mariangeles-bezich` provisioning (`C:\src\users\mariangeles-bezich\`) — held for a separate explicit personal-user mandate.
- `C:\src\users\ivan-bezich\profile\resource-registry.yaml` migration (`move-cloud-node`, `opusmorph.com`, cloud-account entries) — requires a separate explicit `profile_write` approval.
- Multi-user web authentication and email-based approvals (`OI-pr-ai-bus` future scope).
- Live cloud account spend or external production deployments (Red Line #1 / #4).
- Parked roadmap tail (`OI-overnight-worker-protocol`, `OI-gdrive-concept-intake-audit`, `OI-workspace-legacy-audit`, `OI-legacy-porting`, `OI-seven-layer-ai-os-concern`).

---

## 2. Slice Execution Matrix (Multi-Model / Multi-Harness Ready)

| Slice | Depends On | `execution_mode` | `execution_hints` (`009`-Compliant) | Est. Effort |
| :--- | :--- | :---: | :--- | :---: |
| **`M12.0`** M12 Kickoff & Active Sprint | — | `fast-track` | `strength: light`, `locality: any_approved`, `scheduling: interactive`, `autonomy: gated_interactive` | `xs` |
| **`M12.1`** `LAW-06` Amendment, Holon Inheritance & Schema | `M12.0` | `governed` | `strength: standard`, `locality: any_approved`, `scheduling: interactive`, `autonomy: draft_patch` | `m` |
| **`M12.2`** `cap-devops` Specialist Capability | `M12.1` | `governed` | `strength: standard`, `locality: any_approved`, `scheduling: deferrable`, `autonomy: draft_patch` | `s` |
| **`M12.3`** Provision `opusmorph` + `move-infra` & Cockpit Verify | `M12.1`, `M12.2` | `governed` | `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: draft_patch` | `m` |
| **`M12.4`** Live Dogfooding Round-Trip + Fresh `DEC-06` Review | `M12.3` | `governed` | `strength: deep`, `locality: any_approved`, `scheduling: interactive`, `autonomy: report_only` | `s` |

*(Note: `M12.1` and `M12.2` both edit `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md`, so run `M12.1 -> M12.2` sequentially to avoid merge conflicts.)*

---

## 3. Exact File Touchlist

### Slice `M12.0`
- `[CREATE]` `continuity/items/M12-real-holon-dogfooding-and-layer0.yaml` — Master work item tracking `M12` (`sprint_id: "SPRINT-M12-holon-dogfooding-layer0"`, `blueprint_ref: "docs/blueprints/BLUEPRINT_M12-real-holon-dogfooding-and-layer0.md"`).
- `[CREATE]` `continuity/sprints/SPRINT-M12-holon-dogfooding-layer0.yaml` — Active sprint definition conforming to `config/schema/sprint.schema.json`.
- `[EDIT]` `continuity/current-state.yaml` — Record `M12` Gate-2 approval and S-016 rulings A1–A4 in `approved_decisions`.
- `[EDIT]` `continuity/pickup.yaml` — Scope active pickup to `M12` execution.

### Slice `M12.1`
- `[CREATE]` `governance/holon-inheritance.md` — Bounded inheritance contract (constitutional obligations vs. adaptable local methods vs. non-inherited Soul/authority/secrets).
- `[EDIT]` `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md` — Add `LAW-06` Shared Substrate, Per-Plane Isolation clarifying amendment (keep `"Layer 0"` informal).
- `[EDIT]` `docs/architecture/MOVE_2_1_HOLONIC_ARCHITECTURE.md` — Align `LAW-06` Shared Substrate wording with `MOVE_2_0_SYSTEM_MANUAL.md` while keeping `"Layer 0"` informal.
- `[EDIT]` `config/schema/workspace.schema.json` — Add optional backwards-compatible `parent_workspace_id` and `inherited_capabilities` fields.
- `[EDIT]` `scripts/provision_workspace.py` — Support optional `--parent-workspace` flag and stamp lineage metadata when provided.
- `[CREATE]` `scripts/test_holon_inheritance.py` — Unit tests for lineage schema fields, `--parent-workspace` stamping, and `LAW-06` org-workspace zero-Soul isolation.

### Slice `M12.2`
- `[CREATE]` `capabilities/skills/devops/SKILL.md` — Lean `<150`-line `cap-devops` entry contract (`privacy_tier: tier-0-public`, zero `personal-intelligence` dependency).
- `[CREATE]` `capabilities/skills/devops/references/deploy-and-auth-boundaries.md` — Packaging, 1-command launcher, tunnel/loopback auth, and `${VAR_NAME}` secret hygiene checklist.
- `[EDIT]` `capabilities/registry.yaml` — Register `cap-devops` (`37 -> 38` active capabilities).
- `[EDIT]` `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md` — Add `cap-devops` row to §4 Capability Architecture table.

### Slice `M12.3`
- `[CREATE]` `C:\src\organizations\move-infra\*` — Provisioned sibling `organization` workspace (`tier-1-org-private`, independent `git init -b main`, customized `SUBSYSTEM_MANAGER.md`).
- `[CREATE]` `workspaces/descriptors/move-infra.yaml` — Generated descriptor for `move-infra` via `--register-descriptor`.
- `[CREATE]` `C:\src\organizations\opusmorph\*` — Provisioned sibling `organization` workspace (`tier-1-org-private`, independent `git init -b main`, customized `SUBSYSTEM_MANAGER.md`).
- `[EDIT]` `workspaces/descriptors/opusmorph.yaml` — Promote `provisioning_status` to `"provisioned"`, stamp `engine_version: "2.1.0"`, `lifecycle_milestone: "bootstrap"`, `manager_charter_path`, `acl`, `roots.operations`, `roots.data_rooms`, and `knowledge_index`.
- `[EDIT]` `continuity/items/OI-move-infra-layer0.yaml`, `continuity/items/OI-devops-capability.yaml`, `continuity/items/OI-pr-ai-bus.yaml`, `continuity/items/OI-future-repos.yaml` — Update states/dispositions (`OI-future-repos` remains open for held `mariangeles-bezich` mandate).

### Slice `M12.4`
- `[CREATE]` `C:\src\organizations\opusmorph\workbench\outputs\UPGRADE_REQUEST_opusmorph-001.json` — Bounded live `subsystem-manager -> davinci` upgrade-request dry-run conforming to `config/schema/upgrade-request.schema.json`.
- `[EDIT]` `continuity/views/mission-control-snapshot.json`, `continuity/views/board.md`, `continuity/views/roadmap.mmd` — Recompiled via `compile_mission_control.py --root "C:\src\move"`.
- `[CREATE]` `continuity/receipts/RECEIPT_M12-real-holon-dogfooding-and-layer0.md` — Consolidated Gate-4 review receipt stamped by fresh `DEC-06` reviewer session.

---

## 4. Data Contracts / Interfaces

- **`config/schema/workspace.schema.json` additions (optional, backwards-compatible):**
  - `parent_workspace_id`: `{"type": ["string", "null"], "pattern": "^[a-z0-9][a-z0-9-]*$"}`
  - `inherited_capabilities`: `{"type": "array", "items": {"type": "string", "pattern": "^cap-[a-z0-9-]+$"}}`
- **`config/schema/upgrade-request.schema.json` dry-run payload (`UPGRADE_REQUEST_opusmorph-001.json`):**
  - Required fields: `request_id` (`^UPG-...`), `source_workspace_id` (`"opusmorph"`), `source_engine_version` (`"2.1.0"`), `target_engine_version` (`"2.1.0"`), `category` (`"capability_request"`), `rationale`, `risk_tier` (`"low"`), `status` (`"proposed"`), `created_at`.
- **Tier-2 Secret Placeholders (`LAW-05` / `LAW-06`):**
  - Zero raw secrets in Git or descriptors. Use `${MOVE_OPUSMORPH_ENV_PATH}`, `${MOVE_WORKSPACE_ENV_PATH}`, `${MOVE_GDRIVE_TIER0_FOLDER_ID}`, and `${MOVE_GDRIVE_TIER1_ORG_FOLDER_ID}` placeholders only.

---

## 5. `R0` Verification Commands & Exit Criteria

Every builder slice and the final `M12.4` `DEC-06` reviewer must run and pass:

```powershell
# 1. Recompile derived views & verify snapshot determinism (MOVE Common + both org holons)
py -3 -B scripts/compile_mission_control.py --root "C:\src\move"
py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --verify
py -3 -B scripts/compile_mission_control.py --root "C:\src\organizations\move-infra" --verify
py -3 -B scripts/compile_mission_control.py --root "C:\src\organizations\opusmorph" --verify

# 2. Check cross-holon engine compatibility on both provisioned org workspaces
py -3 -B scripts/provision_workspace.py --check-compat "C:\src\organizations\move-infra\workspace.yaml"
py -3 -B scripts/provision_workspace.py --check-compat "C:\src\organizations\opusmorph\workspace.yaml"

# 3. Run all R0 unit tests (including test_holon_inheritance.py)
py -3 -B -m unittest discover -s scripts -p "test_*.py"

# 4. Verify Visualizer backend tests
py -3 -B -m pytest apps/visualizer/backend/tests

# 5. Run full MOVE contract, strict layout, schema & registry parity verification
py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict
```

---

## 6. Station 4 (`VALIDATE`) QA Checklist & Gate-2 Sign-Off

- [x] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) saved at `docs/blueprints/BLUEPRINT_M12-real-holon-dogfooding-and-layer0.md`.
- [x] **Fresh-Context Isolation (`DEC-06`):** Explicit Phase-3 Builder (`COREpump`) and separate Fresh Phase-4 Reviewer (`COREpurify`) assigned (`reviewer_session_id != builder_session_id`).
- [x] **Zero Scope Creep:** Every file in the touchlist maps directly to locked S-016 rulings A1–A4 (`mariangeles-bezich` and `profile/resource-registry.yaml` migration explicitly excluded).
- [x] **Anti-Recursion & Depth-2 Cap:** Smallest useful artifact; `cap-devops` entry `SKILL.md` capped at `<150` lines with `references/`.
- [x] **Privacy & Secret Safe:** `tier-0-public` blueprint; zero Tier-2 secrets (`${VAR_NAME}` placeholders only); `tier-1-org-private` org workspaces mount zero personal `profile/` Soul.
- [x] **Blind-Execution Ready:** Exact touchlist, provisioning commands, `--register-descriptor` pitfall guard for `opusmorph`, and `R0` verification commands specified.

- **5 Red Lines:** Zero unapproved secrets/credentials, zero `LAW-05` `private-vault` remote pushes, zero silent `profile/` writes, zero cross-workspace/privacy boundary violations (`LAW-01`/`LAW-06`), and zero unapproved external spend or unattended code-edit daemons.
- **Gate-2 Status:** `GATE_2_APPROVED` — Principal approved `BLUEPRINT_M12` on `2026-12-22` (`S-016`); Slices `M12.0`–`M12.4` authorized within the 5 Red Lines.
