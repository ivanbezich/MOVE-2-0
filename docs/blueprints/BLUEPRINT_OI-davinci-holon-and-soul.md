---
corestream_state:
  item_id: "OI-davinci-holon-and-soul"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  builder_session_id: "a23675a3-773d-4816-b335-747ab086e3a3"
  reviewer_session_id: "367fef23-102d-4c6c-96cb-4d410ea437b2"
  approved_by: "ivan-bezich"
  approved_at: "2026-12-12"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-davinci-holon-and-soul.md"
---

# Gate-2 Execution Blueprint — DAVINCI Holon, Principal Holon ("Soul"), & 4-Layer Operating Model

- **Source:** Gate-1 Approved Concept Brief (`workbench/active/CONCEPT_OI-davinci-holon-and-soul.md`, approved `2026-12-12` by `ivan-bezich`) + `capabilities/skills/davinci/SKILL.md` (`v0.2.2`) + `capabilities/skills/solution-architect/SKILL.md`
- **Target Repo & Mode:** `C:\src\move\` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency)
- **Privacy Tier & Plane:** `tier-0-public` | `common-engine` (Principal Holon `"Soul"` remains strictly in sibling `C:\src\users\<user>\` at `tier-1-personal-private`; Org workspaces remain in sibling `C:\src\organizations\<org>\` at `tier-1-org-private`)
- **Compute Route:** `R0` (JSON Schema validation, deterministic Python CLIs `mc_transition.py`, `galileo_index.py`, `provision_workspace.py`, `unittest`, and `verify_move_contracts.py --strict`); active harness (`antigravity` or `hermes` per `009`) owns LLM routing
- **Phase-3 Builder Agent (`COREpump`):** Fresh Antigravity Pro IDE session (`builder_session_id != architect_session_id != reviewer_session_id`)
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`)

---

## 1. MVP Cutline (Honoring Locked Decisions `1A`, `2A`, `3A`)

### IN Scope (MVP v1)
1. **`cap-davinci` Contract & `R0` Tool Bindings (`capabilities/skills/davinci/`):**
   - Declare explicit `R0` CLI bindings for `scripts/mc_transition.py`, `scripts/galileo_index.py`, and `scripts/provision_workspace.py` (including `--workspace` target ergonomics).
   - Add `session-closeout-sync` and `system-evaluator` to `metadata.hermes.related_skills` (both verified `status: active` in `capabilities/registry.yaml`).
   - Remove stale Hermes-only `009` routing text (`SKILL.md` lines 53–57) and replace with neutral active-harness `009` ownership (harness owns model routing and spend controls; MOVE prescribes none).
   - Codify the `DAVINCI` vs. `Venture VP/PM` (Federated GM) boundary per Decision `2A`: DAVINCI owns strategic framing, Council convening, oversight Levels 1–3, and Gate discipline; `Venture VP/PM` (and `cap-product-manager` / delivery lead) owns live post-acceptance operations under an approved mandate (v2+ Federated GM cascade hook noted).
   - Document the **Session-Bound Captain (`1A`)** operating loop (reads `mission-control-snapshot.json` and `current-state.yaml` on demand) and the **Principal Holon ("Soul")** mount contract (`workspaces/descriptors/<user>.yaml` -> `C:\src\users\<user>\`).
2. **Harvest & Learning Path Alignment (`governance/harvest-protocol.md`):**
   - Reconcile learning/memory filing with GALILEO's `006` 3-permission boundary (`return_report` -> `file_approved_finding` -> `adopt_as_authoritative`) so candidate lessons stage in `workbench/inbox/` and never mutate `profile/memory/` or `profile/identity/` without Principal approval (`profile_write: approval_required`).
3. **Org Tier, Declarative `acl`, & Provisioner-Template Alignment:**
   - Extend `config/schema/workspace.schema.json` with `tier-1-org-private` in `isolation_tier`, optional declarative `acl` (`owners`, `members`, `roles`) per Decision `3A`, and optional `knowledge_index.drive_folders.tier1_org_private`.
   - Fix `workspaces/_template/` vs. `scripts/provision_workspace.py` drift: add `profile/identity/.gitkeep`, `profile/memory/.gitkeep`, and `continuity/receipts/.gitkeep` to `_template/`; emit `knowledge_index` in `provision_workspace.py`; support `--privacy-tier tier-1-org-private`, `--workspace`, `--owner`/`--acl`, and `--register-descriptor` in `provision_workspace.py`.
4. **Contract Enforcement, Tests, & System Manual:**
   - Update `scripts/verify_move_contracts.py` to check the aligned `_template/` files, validate all `workspaces/descriptors/*.yaml` dynamically, and block `tier-1-org-private` entries from `docs/knowledge/galileo-index.json`.
   - Add `scripts/test_provision_workspace.py` (`unittest` using isolated `tempfile` dirs).
   - Update `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md` with the 4-Layer Operating Model, Soul mount contract, `tier-1-org-private` + `acl`, and `cap-davinci` `R0` bindings.

### OUT of Scope (Deferred / Linked Successors)
- **Linked `OI-harness-tool-sync`:** Declarative cross-harness manifest and thin `R0` adapter for Layer 4 (Antigravity / Hermes / future harnesses).
- **Linked `OI-backlog-intake-and-triage`:** `work-item.schema.json` target/recipient header fields and continuous backlog intake pipeline.
- **Deferred `OI-hermes-harvest-and-reinstall`:** Continuous 24/7 Hermes/WhatsApp intake daemon (Decision `1A` keeps DAVINCI session-bound in v1).
- **Deferred `2A` v2+ Federated GM Cascade:** Live multi-tier GM reporting hierarchy across active client/venture repos (v1 establishes the mandate-only Org DO boundary and documents the GM hook).
- **Explicit Non-Goals:** Custom runtime RBAC in `R0` Python scripts (`3A` uses OS/Git/Drive + declarative `acl` metadata); autonomous `profile/` writes; reading or mutating `C:\src\users\<user>\` during this `tier-0-public` Phase-3 build.

---

## 2. Exact File Touchlist

| Action | Target Path | Responsibility |
| :--- | :--- | :--- |
| `[EDIT]` | `C:\src\move\capabilities\skills\davinci\SKILL.md` | Declare `R0` tool bindings (`mc_transition.py`, `galileo_index.py`, `provision_workspace.py --workspace`), add `session-closeout-sync` & `system-evaluator` to `related_skills`, clean up `009` Hermes-only text, codify `1A` Captain, `2A` Mandate-Only Org DO + `Venture VP/PM` boundary, and Soul mount contract. |
| `[EDIT]` | `C:\src\move\capabilities\skills\davinci\references\evaluation-and-dispatch.md` | Add `R0` CLI invocation examples and `Venture VP/PM` post-acceptance oversight / Federated GM handoff boundary. |
| `[EDIT]` | `C:\src\move\governance\harvest-protocol.md` | Route lesson/memory candidates through `workbench/inbox/` + GALILEO `006` 3-permission boundary (`return_report` -> `file_approved_finding` -> `adopt_as_authoritative`) + `profile_write: approval_required`. |
| `[EDIT]` | `C:\src\move\config\schema\workspace.schema.json` | Add `"tier-1-org-private"` to `isolation_tier`, add optional `acl` (`owners`, `members`, `roles`), and support `tier1_org_private` in `knowledge_index.drive_folders`. |
| `[CREATE]` | `C:\src\move\workspaces\_template\profile\identity\.gitkeep` | Align `_template/` with `provision_workspace.py` directory layout. |
| `[CREATE]` | `C:\src\move\workspaces\_template\profile\memory\.gitkeep` | Align `_template/` with `provision_workspace.py` directory layout. |
| `[CREATE]` | `C:\src\move\workspaces\_template\continuity\receipts\.gitkeep` | Align `_template/` with `provision_workspace.py` directory layout. |
| `[EDIT]` | `C:\src\move\scripts\provision_workspace.py` | Support `tier-1-org-private`, `--workspace` target ergonomics, `--owner` / `--acl-file` declarative `acl`, `knowledge_index` emission matching `_template/workspace.yaml`, and `--register-descriptor` (`workspaces/descriptors/<id>.yaml`). |
| `[EDIT]` | `C:\src\move\scripts\verify_move_contracts.py` | Update `REQUIRED_FILES` for `_template/` alignment, validate all `workspaces/descriptors/*.yaml` dynamically, and block `tier-1-org-private` in `docs/knowledge/galileo-index.json`. |
| `[CREATE]` | `C:\src\move\scripts\test_provision_workspace.py` | `unittest` suite covering user/org provisioning, `tier-1-org-private`, `acl`, `knowledge_index` parity, `--workspace`, `--dry-run`, and descriptor registration. |
| `[EDIT]` | `C:\src\move\docs\architecture\MOVE_2_0_SYSTEM_MANUAL.md` | Document the 4-Layer Operating Model, Principal Holon ("Soul") mount contract, `tier-1-org-private` + `acl` (`3A`), `cap-davinci` `R0` bindings, and `006` learning path. |

---

## 3. Data Contracts & Interfaces

### A. Principal Holon ("Soul") Mount Contract (`workspaces/descriptors/<user>.yaml`)
- **Location & Tier:** Descriptor lives in `C:\src\move\workspaces\descriptors\<user>.yaml` (`tier-0-public`, zero secrets, `${VAR_NAME}` placeholders only). The Soul repo itself lives in sibling `C:\src\users\<user>\` (`tier-1-personal-private`, `mode: private-vault`, zero Git remotes).
- **Mount Semantics (per Session, `1A`):**
  1. Exactly one active workspace descriptor is mounted per session (Constitutional Rule 1).
  2. `external_repo_path` points to the sibling repo (e.g., `C:/src/users/ivan-bezich/`). Missing destination = HALT (never fall back to another user's Soul or create a silent copy in `C:\src\move\`).
  3. `profile_write: "approval_required"` governs `profile/identity/` and `profile/memory/` — DAVINCI and GALILEO stage candidates in `workbench/inbox/` (`workbench_write: "autonomous"`) and promote only on explicit Principal approval.
  4. **Org Isolation (`2A`):** An organization workspace (`workspace_type: "organization"`, `isolation_tier: "tier-1-org-private"`) mounts its own `workspace.yaml` mandate and `acl` sponsors; it **never** mounts or inherits a principal's private `profile/` Soul.

### B. `tier-1-org-private` & Declarative `acl` JSON Schema Contract (`config/schema/workspace.schema.json`)
- **`isolation_tier` enum:** `["tier-0-public", "tier-1-personal-private", "tier-1-org-private"]`.
- **Optional `acl` object (`additionalProperties: false`):**
  ```json
  "acl": {
    "type": "object",
    "required": ["owners"],
    "additionalProperties": false,
    "properties": {
      "owners": {
        "type": "array",
        "minItems": 1,
        "items": { "type": "string", "minLength": 1 }
      },
      "members": {
        "type": "array",
        "items": { "type": "string", "minLength": 1 }
      },
      "roles": {
        "type": "object",
        "additionalProperties": {
          "type": "array",
          "items": { "type": "string", "minLength": 1 }
        }
      }
    }
  }
  ```
- **Enforcement (`3A`):** `acl` is declarative metadata used by DAVINCI / harnesses to route approval requests (e.g., confirming an owner in `acl.owners` before gate sign-off). Actual read/write access control is enforced by OS filesystem permissions, Git repo access, and Google Drive sharing—not by `R0` Python scripts.
- **`knowledge_index.drive_folders` compatibility:** Require `"tier0_public"` and allow `"tier1_personal_private"` and/or `"tier1_org_private"` (each matching `^\$\{[A-Z0-9_]+\}$`), preserving compatibility with existing `workspaces/descriptors/ivan-bezich.yaml` and `workspaces/_template/workspace.yaml`.

### C. `cap-davinci` `R0` Tool Invocation Pattern
`cap-davinci` declares deterministic `R0` CLI bindings (invoked via the active harness shell tool, never via custom runtime daemons):
- **Mission Control (`scripts/mc_transition.py`):**
  - `python scripts/mc_transition.py claim --item <ITEM_ID> --agent <AGENT_ID>`
  - `python scripts/mc_transition.py transition --item <ITEM_ID> --to <GATE_STATUS> --agent <AGENT_ID>`
  - `python scripts/mc_transition.py release --item <ITEM_ID> --agent <AGENT_ID>`
- **Knowledge & Memory Filing (`scripts/galileo_index.py`):**
  - `python scripts/galileo_index.py validate --index <INDEX_PATH>`
  - `python scripts/galileo_index.py query --index <INDEX_PATH> [--tag <TAG>] [--status <STATUS>]`
  - `python scripts/galileo_index.py emit-packet --index <INDEX_PATH> --target <ROLE> --out <PACKET_PATH>`
- **Workspace Provisioning (`scripts/provision_workspace.py`):**
  - `python scripts/provision_workspace.py --type <user|organization> --id <SLUG> --display-name "<NAME>" --workspace <DEST_PATH> --privacy-tier <tier-1-personal-private|tier-1-org-private> [--owner <ID>] [--register-descriptor] [--dry-run]`
  - Backward compatibility: `--dest` remains an accepted alias for `--workspace` (mutually exclusive or normalized to `dest`).

---

## 4. Architecture Alternatives & Design Trade-Offs

| Decision Area | Alternatives Considered | Selected Choice & Rationale |
| :--- | :--- | :--- |
| **Org `acl` Enforcement (`3A`)** | (A) Runtime RBAC middleware in `R0` Python scripts; (B) Declarative `acl` in `workspace.yaml` + OS/Git/Drive enforcement. | **(B) Declarative `acl`:** Zero new runtime surface, zero credential coupling in `C:\src\move\`, directly honors CEO Decision `3A`, easily reversible if a future service needs programmatic enforcement. |
| **Provisioner `--workspace` Flag** | (A) Break existing `--dest` flag and replace with `--workspace`; (B) Accept `--workspace` alongside `--dest` as an alias. | **(B) Alias `--workspace` / `--dest`:** Satisfies `cap-davinci` `R0` binding ergonomics without breaking any existing scripts or docs that pass `--dest`. |
| **Descriptor Validation in `verify_move_contracts.py`** | (A) Keep hardcoded list (`ivan-bezich.yaml`, `opusmorph.yaml`); (B) Dynamically glob `workspaces/descriptors/*.yaml`. | **(B) Dynamic glob:** Ensures any workspace registered via `--register-descriptor` is automatically validated against `workspace.schema.json` on `--strict` runs. |
| **Soul (`C:\src\users\<user>\`) Coupling** | (A) Copy `profile/` snapshots into `C:\src\move\` at session start; (B) Read-mount via `workspaces/descriptors/<user>.yaml` `external_repo_path`. | **(B) Descriptor mount:** Preserves `tier-0-public` purity of `C:\src\move\`, prevents accidental Git commits of private data, and enforces `profile_write: approval_required`. |

---

## 5. Strongest Objection & Risks

- **Strongest Objection:** Adding `tier-1-org-private` and `--register-descriptor` to `provision_workspace.py` could encourage premature multi-org sprawl before `OI-backlog-intake-and-triage` (`work-item.schema.json` recipient headers) and `OI-harness-tool-sync` land.
  - *Mitigation:* `provision_workspace.py` remains an explicit `R0` CLI invoked only on Commander authorization; `--register-descriptor` is opt-in and writes only `tier-0-public` `${VAR_NAME}` placeholders.
- **Key Risks:**
  1. **Schema Breakage on Existing Descriptors:** Relaxing `drive_folders` to allow `tier1_org_private` must not invalidate `ivan-bezich.yaml` or `_template/workspace.yaml`. *Mitigation:* Regression-tested by `verify_move_contracts.py --strict` and `test_provision_workspace.py`.
  2. **Stale `opusmorph.yaml` Tier:** `workspaces/descriptors/opusmorph.yaml` currently has `isolation_tier: "tier-1-personal-private"` with `provisioning_status: "schema-only-deferred"`. Left untouched in v1 to avoid unrequested scope; can be updated to `tier-1-org-private` when OpusMorph is provisioned.
  3. **Harvest Protocol Confusion:** Contributors accustomed to direct `profile/memory/` edits may bypass `workbench/inbox/` + GALILEO `006`. *Mitigation:* Explicit `workbench/inbox/` staging step and `profile_write: approval_required` guard in `governance/harvest-protocol.md`.

---

## 6. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. **Provisioner Unit Tests (must exit `0`):**
   ```powershell
   python -m unittest C:\src\move\scripts\test_provision_workspace.py -v
   ```
2. **Provisioner Dry-Run Smoke Check for `tier-1-org-private` (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\provision_workspace.py" --type organization --id "smoke-org" --display-name "Smoke Org" --workspace "C:\Temp\smoke-org" --privacy-tier tier-1-org-private --owner "ivan-bezich" --dry-run
   ```
3. **JSON Schema Validity Check (must exit `0`):**
   ```powershell
   python -c "import json, pathlib; json.loads(pathlib.Path(r'C:\src\move\config\schema\workspace.schema.json').read_text(encoding='utf-8')); print('WORKSPACE_SCHEMA_OK')"
   ```
4. **MOVE Common Contract Gate (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict
   ```

---

## 7. `DEC-06` Builder vs. Fresh Reviewer Assignment

- **Phase-2 Architect (`COREpulse`):** `cap-solution-architect` (authored this blueprint; zero implementation edits).
- **Phase-3 Builder (`COREpump`):** Fresh Antigravity Pro IDE session (`builder_session_id` recorded on execution). Implements all 11 touchlist items, runs all 4 `R0` verification commands, and pauses at Gate 3.
- **Phase-4 Fresh Reviewer (`COREpurify`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`). Independently verifies `davinci/SKILL.md`, `harvest-protocol.md`, `workspace.schema.json`, `_template/` alignment, `provision_workspace.py`, `test_provision_workspace.py`, and `verify_move_contracts.py --strict` before Gate 4 closeout.

---

## 8. Station 4 QA Self-Audit (`COREpulse`)

- [x] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) saved at `docs/blueprints/BLUEPRINT_OI-davinci-holon-and-soul.md`.
- [x] **Fresh-Context Isolation (`DEC-06`):** Explicit Phase-3 Builder (`COREpump`) and separate Fresh Phase-4 Reviewer (`COREpurify`) assigned.
- [x] **Zero Scope Creep:** All 11 touchlist items map directly to MVP v1 (`1A`, `2A`, `3A`); `OI-harness-tool-sync`, `OI-backlog-intake-and-triage`, and `OI-hermes-harvest-and-reinstall` cleanly excluded as linked/successor items.
- [x] **Privacy & Secret Safe:** `tier-0-public` only; zero reads/writes to `C:\src\users\`; `${VAR_NAME}` placeholders only.
- [x] **Blind-Execution Ready:** Touchlist, schemas, CLI flags, and `R0` smoke tests are fully specified for Phase 3.

---

## 9. Open Decisions for DAVINCI Challenge & CEO Gate-2 Sign-Off

1. **Approve Gate-2 Blueprint:** Authorize transition of `OI-davinci-holon-and-soul` from `ORGANIZE` (`AWAITING_GATE_2`) to `RENDER` (`COREpump`).
2. **Confirm `opusmorph.yaml` Deferral:** Confirm leaving `workspaces/descriptors/opusmorph.yaml` untouched (`tier-1-personal-private`, `schema-only-deferred`) during this build rather than migrating it to `tier-1-org-private` now.
3. **Confirm `--workspace` + `--dest` Alias Strategy:** Confirm keeping `--dest` as a backward-compatible alias alongside `--workspace` in `scripts/provision_workspace.py`.
