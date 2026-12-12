---
corestream_state:
  item_id: "M03-remaining-skills"
  phase: "RENDER"
  subsystem: "COREpump"
  gate_status: "AWAITING_GATE_3"
  privacy_tier: "tier-1-personal-private"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_M03-remaining-skills.md"
  builder_session_id: "57d68d00-de35-4a0a-b906-bac690e198e8"
  reviewer_session_id: "pending-gate-2-fresh-reviewer"
---

# Gate-2 Execution Blueprint — `M03-remaining-skills`

**Objective:** Complete the selective migration of the remaining 15 legacy v1 skills from `<LEGACY_V1_SKILLS_ROOT>` (the legacy v1 skills archive; zero `personal-intelligence` dependency in `C:\src\move\`) per Ivan's confirmed disposition:
- **6 Light-Scrub & Migrate:** 5 MOVE Common skills (`grill-me`, `move-workflow-diagrams`, `system-naming`, `hand-off`, `checkpoint`) into `C:\src\move\capabilities\skills\`, plus 1 personal-private skill (`carrollton-permit-pipeline` with `scripts/intake_watcher.py` and `scripts/maps_link.py`) into `C:\src\users\ivan-bezich\skills\`.
- **5 Revise & Adapt to MOVE 2.0:** `folio`, `notion-post-commit-sync`, `hermes-reconcile-sync`, `move-resource-query`, and `import-skill` rewritten onto MOVE 2.0 contracts (`continuity/`, `workspaces/descriptors/`, `capabilities/skills/`, `scripts/verify_move_contracts.py`) inside `C:\src\move\capabilities\skills\`.
- **4 Retire / Exclude:** `move-ecosystem-boot`, `move-skill-builder`, `personal-intelligence-curation`, and `move-operations` remain archived in v1 and are **not** ported.
- **Registry Sync:** Register all 10 new MOVE Common skills in `C:\src\move\capabilities\registry.yaml` (`tier-0-public`, `status: "active"`). (`carrollton-permit-pipeline` is `tier-1-personal-private` in `C:\src\users\ivan-bezich\skills\` and MUST NOT be added to `C:\src\move\capabilities\registry.yaml`.)

**Constitutional Constraints (`AGENTS.md` / `verify_move_contracts.py --strict`):**
- Zero `personal-intelligence` dependency, active path reference, or runtime import inside `C:\src\move\`.
- Zero `C:\Workspace\move\` paths, `move_sync_bus.py`, `folio_gate.py`, `notion-sync-map.yaml`, `build_adapters.py`, `resource-registry.yaml`, or `query_resource.ps1` references inside `C:\src\move\`.
- Zero `config/routing.yaml` and zero `qwen3:4b` / `R0-R4` model-routing prescriptions (`009` & `P-02`: active harness decides model routing).
- Zero nested `.git` directories and zero Tier-2 literal secrets across both `C:\src\move\` and `C:\src\users\ivan-bezich\`.
- `C:\src\users\ivan-bezich\profile\` is untouched (`profile_write: approval_required`).
- Personal Drive/email references for `carrollton-permit-pipeline` remain strictly inside `C:\src\users\ivan-bezich\skills\carrollton-permit-pipeline\` and NEVER enter `C:\src\move\`.

---

## 1. MVP Cutline

### IN Scope
1. **Touchlist A — 5 Light-Scrubbed MOVE Common Skills** (`C:\src\move\capabilities\skills\<name>\SKILL.md`):
   - `grill-me`
   - `move-workflow-diagrams`
   - `system-naming`
   - `hand-off`
   - `checkpoint`
2. **Touchlist B — 1 Personal-Private Skill** (`C:\src\users\ivan-bezich\skills\carrollton-permit-pipeline\`):
   - `SKILL.md`
   - `scripts/intake_watcher.py`
   - `scripts/maps_link.py`
3. **Touchlist C — 5 Revised & Adapted MOVE 2.0 Common Skills** (`C:\src\move\capabilities\skills\<name>\SKILL.md`):
   - `folio` (v0.2.0 adapted to MOVE 2.0)
   - `notion-post-commit-sync` (SCRIBA v0.4.0 adapted to MOVE 2.0)
   - `hermes-reconcile-sync` (rewritten onto `continuity/current-state.yaml` + `C:\src\users\<user>\workbench\`)
   - `move-resource-query` (repointed to `C:\src\move\workspaces\descriptors\`)
   - `import-skill` (repointed to `C:\src\move\capabilities\skills\` + `C:\src\users\<user>\skills\` + `core-*` skills)
4. **Touchlist D — MOVE Common Capability Registry** (`C:\src\move\capabilities\registry.yaml`):
   - Add 10 `cap-<skill-name>` entries (`status: "active"`, `privacy_tier: "tier-0-public"`, `path: "capabilities/skills/<skill-name>/SKILL.md"`).

### OUT of Scope
- **4 Retired / Excluded v1 Skills:** `move-ecosystem-boot`, `move-skill-builder`, `personal-intelligence-curation`, `move-operations` (remain in v1 archive; do NOT port).
- Legacy v1 scripts/configs: `move_sync_bus.py`, `folio_gate.py`, `notion-sync-map.yaml`, `build_adapters.py`, `resource-registry.yaml`, `query_resource.ps1`.
- Modifying `C:\src\users\ivan-bezich\profile\`, `C:\Users\Ivan\.gemini\config\skills.json`, or `<LEGACY_V1_SKILLS_ROOT>` source files.
- Provisioning `C:\src\users\mariangeles-bezich\` or `C:\src\organizations\opusmorph\`.

---

## 2. Touchlist (`[CREATE | EDIT]`)

### Touchlist A — Light-Scrub & Migrate to `C:\src\move\capabilities\skills\`

Source root for all items below: `<LEGACY_V1_SKILLS_ROOT>` (legacy v1 skills archive; zero `personal-intelligence` dependency in `C:\src\move\`).

| Action | Target Path | Scrubbing & Migration Rules |
| :--- | :--- | :--- |
| `[CREATE]` | `C:\src\move\capabilities\skills\grill-me\SKILL.md` | Copy from source. Scrub `origin_project: personal-intelligence-capability-expansion` and v1 `hermes` metadata block; set `privacy_tier: tier-0-public` and `dependencies: "zero personal-intelligence dependency"`. |
| `[CREATE]` | `C:\src\move\capabilities\skills\move-workflow-diagrams\SKILL.md` | Copy from source. Preserve upstream MIT attribution notice. Scrub `origin_project: personal-intelligence-capability-expansion` and v1 `hermes` origin metadata; set `privacy_tier: tier-0-public` and `dependencies: "zero personal-intelligence dependency"`. |
| `[CREATE]` | `C:\src\move\capabilities\skills\system-naming\SKILL.md` | Copy from source. Scrub `origin_project: personal-intelligence-capability-expansion` and v1 `hermes` metadata; set `privacy_tier: tier-0-public` and `dependencies: "zero personal-intelligence dependency"`. |
| `[CREATE]` | `C:\src\move\capabilities\skills\hand-off\SKILL.md` | Copy from source. Scrub `origin_project: personal-intelligence-capability-expansion`, `hermes` metadata, and `move-skill-builder` reference (L103). Generalize `Hermes` → `active harness` (L59, L89, L102). Set `privacy_tier: tier-0-public` and `dependencies: "zero personal-intelligence dependency"`. |
| `[CREATE]` | `C:\src\move\capabilities\skills\checkpoint\SKILL.md` | Copy from source. Scrub `origin_project: personal-intelligence-capability-expansion` and `move-skill-builder` in `related_skills`. Replace `move_sync_bus.py checkpoint-check` (L48, L91) with `python C:\src\move\scripts\verify_move_contracts.py --root "C:\src\move" --strict` and `session-closeout-sync`. Keep mid-run snapshot semantics clear; set `privacy_tier: tier-0-public` and `dependencies: "zero personal-intelligence dependency"`. |

### Touchlist B — Light-Scrub & Migrate to `C:\src\users\ivan-bezich\skills\` (`tier-1-personal-private`)

| Action | Target Path | Scrubbing & Migration Rules |
| :--- | :--- | :--- |
| `[CREATE]` | `C:\src\users\ivan-bezich\skills\carrollton-permit-pipeline\SKILL.md` | Copy from source. Keep personal Drive/email references (`AGY_ACCOUNT=ivanbezich@gmail.com`) strictly inside this `C:\src\users\ivan-bezich\skills\` file (NEVER in `C:\src\move\`). Scrub any v1 `C:\Workspace\move\` or `personal-intelligence` refs if present. |
| `[CREATE]` | `C:\src\users\ivan-bezich\skills\carrollton-permit-pipeline\scripts\intake_watcher.py` | Copy from source. Verify zero literal secrets (`SECRET_PATTERNS`) and zero `C:\Workspace\move\` or `personal-intelligence` refs. |
| `[CREATE]` | `C:\src\users\ivan-bezich\skills\carrollton-permit-pipeline\scripts\maps_link.py` | Copy from source. Verify zero literal secrets (`SECRET_PATTERNS`) and zero `C:\Workspace\move\` or `personal-intelligence` refs. |

### Touchlist C — Revise & Adapt to MOVE 2.0 in `C:\src\move\capabilities\skills\`

| Action | Target Path | MOVE 2.0 Adaptation Rules |
| :--- | :--- | :--- |
| `[CREATE]` | `C:\src\move\capabilities\skills\folio\SKILL.md` | Adapt v0.2.0 from source: (1) Decouple from v1 `folio_gate.py` and `notion-sync-map.yaml` onto MOVE 2.0 `continuity/` (`continuity/current-state.yaml`, `continuity/receipts/`), `workspaces/`, and `python C:\src\move\scripts\verify_move_contracts.py --root "C:\src\move" --strict` (plus clean R0 Tier-0 leak-check contract); (2) Remove `qwen3:4b` and `R2`/`R4` model-routing rules per `009` ("active harness decides model routing"); (3) Scrub `origin_project: personal-intelligence-capability-expansion` and `hermes` metadata; set `privacy_tier: tier-0-public`, `dependencies: "zero personal-intelligence dependency"`. |
| `[CREATE]` | `C:\src\move\capabilities\skills\notion-post-commit-sync\SKILL.md` | Adapt SCRIBA v0.4.0 from source: (1) Decouple from `C:\Workspace\move\`, `move_sync_bus.py` (`checkpoint-check`, `scriba-audit`, `scriba-stamp`), `notion-sync-map.yaml`, `build_adapters.py`, `memory/open-items.md`, and `memory/inbox/` onto MOVE 2.0 `continuity/current-state.yaml`, `continuity/receipts/`, `workspaces/`, `capabilities/registry.yaml`, and `verify_move_contracts.py --strict`; (2) Remove `qwen3:4b` / `R2` / `R4` model-routing rules per `009`; (3) Scrub `origin_project: personal-intelligence-capability-expansion` and `hermes` metadata; set `privacy_tier: tier-0-public`, `dependencies: "zero personal-intelligence dependency"`. |
| `[CREATE]` | `C:\src\move\capabilities\skills\hermes-reconcile-sync\SKILL.md` | Rewrite wake-reconciliation onto MOVE 2.0: (1) Replace `C:/Workspace/move/scripts/move_sync_bus.py`, `<LEGACY_V1_REPO>` memory files (`open-items.md`, `active-context.md`, `inbox/`), `adapters/build_adapters.py`, `notion-sync-map.yaml`, and `move/config/compute-tiers.yaml` with `C:\src\move\continuity\current-state.yaml`, `C:\src\move\continuity\receipts\`, `C:\src\users\<user>\workbench\` (`inbox/`, `active/`, `outputs/`), and `verify_move_contracts.py --strict`; (2) Remove `qwen3:4b` (`num_ctx=8192`) routing per `009`; (3) Replace `move-skill-builder` in `related_skills` with `core-gate-router` / `core-conceive-spark`; set `privacy_tier: tier-0-public`, `dependencies: "zero personal-intelligence dependency"`. |
| `[CREATE]` | `C:\src\move\capabilities\skills\move-resource-query\SKILL.md` | Adapt from source: (1) Repoint from `<LEGACY_V1_REPO>` `resource-registry.yaml` and `C:/Workspace/move/scripts/query_resource.ps1` to `C:\src\move\workspaces\descriptors\*.yaml` (and `C:\src\move\capabilities\registry.yaml` for capability discovery); (2) Drop `R0-R4` compute-route filtering/prescriptions per `009` ("active harness decides model routing"); (3) Replace `related_skills: ['move-operations', 'personal-intelligence-curation']` with `['core-organize-structure', 'solution-architect']`; scrub `origin_project` and legacy repo refs; set `privacy_tier: tier-0-public`, `dependencies: "zero personal-intelligence dependency"`. |
| `[CREATE]` | `C:\src\move\capabilities\skills\import-skill\SKILL.md` | Adapt from source: (1) Repoint `personal-intelligence` registry/push targets, `memory/inbox/`, and `move-skill-builder` handoff to `C:\src\move\capabilities\skills\` + `C:\src\move\capabilities\registry.yaml` (for `tier-0-public`), `C:\src\users\<user>\skills\` (for `tier-1-personal-private`), and `core-conceive-spark` / `core-organize-blueprint` / `core-render-guard`; (2) Scrub `origin_project: personal-intelligence-capability-expansion` and `hermes`-only tool assumptions; set `privacy_tier: tier-0-public`, `dependencies: "zero personal-intelligence dependency"`. |

### Touchlist D — Registry Update (`C:\src\move\capabilities\registry.yaml`)

| Action | Target Path | Edit Specification |
| :--- | :--- | :--- |
| `[EDIT]` | `C:\src\move\capabilities\registry.yaml` | Append 10 entries (`cap-grill-me`, `cap-move-workflow-diagrams`, `cap-system-naming`, `cap-hand-off`, `cap-checkpoint`, `cap-folio`, `cap-notion-post-commit-sync`, `cap-hermes-reconcile-sync`, `cap-move-resource-query`, `cap-import-skill`) with `status: "active"`, `path: "capabilities/skills/<name>/SKILL.md"`, and `privacy_tier: "tier-0-public"`. Do NOT add `carrollton-permit-pipeline`. |

---

## 3. Mandatory v1-Scrubbing Rules

Every file created or edited under `C:\src\move\` **MUST** pass `verify_move_contracts.py --strict` and have **zero** active occurrences of:
1. `personal-intelligence` / `personal_intelligence` active paths, imports, or dependencies (`PI_ACTIVE_PATH_RE`, `PI_IMPORT_RE`, `PI_DEP_RE` — only negated policy statements such as `dependencies: "zero personal-intelligence dependency"` are permitted).
2. `C:\Workspace\move` or `C:/Workspace/move` paths.
3. `move_sync_bus.py`, `folio_gate.py`, `notion-sync-map.yaml`, `build_adapters.py`, `resource-registry.yaml`, `query_resource.ps1`.
4. `qwen3:4b` or `config/routing.yaml` or `R0-R4` model-routing prescriptions (`009` & `P-02`).
5. `move-skill-builder`, `move-ecosystem-boot`, `move-operations`, `personal-intelligence-curation` active dependencies.

---

## 4. Deterministic `R0` Verification Commands

Run in PowerShell after Phase-3 `FABRICATE`:

```powershell
# 1. Strict MOVE 2.0 contract verification (Checks 1-6: required files, no routing.yaml, no nested .git, zero-PI scan, schema + secret scan on C:\src\move and C:\src\users\ivan-bezich, continuity contracts)
python C:\src\move\scripts\verify_move_contracts.py --root "C:\src\move" --strict

# 2. Recursive v1-reference & model-routing sweep scoped strictly to the 10 newly migrated M03 skill directories
$m03Skills = @("grill-me", "move-workflow-diagrams", "system-naming", "hand-off", "checkpoint", "folio", "notion-post-commit-sync", "hermes-reconcile-sync", "move-resource-query", "import-skill")
$m03Files = $m03Skills | ForEach-Object { Get-ChildItem -Path "C:\src\move\capabilities\skills\$_" -Recurse -File }
Select-String -Path $m03Files.FullName -Pattern @("C:[/\\]Workspace[/\\]move", "move_sync_bus\.py", "folio_gate\.py", "notion-sync-map\.yaml", "build_adapters\.py", "resource-registry\.yaml", "query_resource\.ps1", "qwen3:4b", "move-skill-builder", "move-ecosystem-boot", "move-operations", "personal-intelligence-curation")

# 3. Verify carrollton-permit-pipeline exists in C:\src\users\ivan-bezich\skills\ and zero personal Drive/email leaks into C:\src\move\
Test-Path "C:\src\users\ivan-bezich\skills\carrollton-permit-pipeline\SKILL.md"
Test-Path "C:\src\users\ivan-bezich\skills\carrollton-permit-pipeline\scripts\intake_watcher.py"
Test-Path "C:\src\users\ivan-bezich\skills\carrollton-permit-pipeline\scripts\maps_link.py"
Select-String -Path (Get-ChildItem -Path "C:\src\move\capabilities" -Recurse -File).FullName -Pattern "ivanbezich@gmail\.com|carrollton-permit-pipeline"

# 4. Validate registry.yaml parses cleanly and all registered paths exist
python -c "import yaml, pathlib; r=yaml.safe_load(open(r'C:\src\move\capabilities\registry.yaml', encoding='utf-8')); missing=[c['path'] for c in r['capabilities'] if not (pathlib.Path(r'C:\src\move')/c['path']).is_file()]; assert not missing, missing; print('REGISTRY_OK', len(r['capabilities']))"

# 5. Git status on both repos
git -C "C:\src\move" status
git -C "C:\src\users\ivan-bezich" status
```

**Pass Criteria:**
- `verify_move_contracts.py --strict` exits `0` (`MOVE CONTRACT VERIFICATION PASSED (strict=True)`).
- Both `Select-String` sweeps return `0` matches.
- All three `Test-Path` checks return `True`.
- `REGISTRY_OK 26` printed with exit code `0` (`16` existing + `10` new = `26`).
- `git status` on `C:\src\move\` and `C:\src\users\ivan-bezich\` show only the expected Touchlist A–D files.

---

## 5. Rollback Plan & `DEC-06` Separation of Duties

### Rollback Plan
1. **`C:\src\move\`:**
   - Uncommitted: `git -C "C:\src\move" checkout -- capabilities/registry.yaml` and remove untracked `capabilities/skills/{grill-me,move-workflow-diagrams,system-naming,hand-off,checkpoint,folio,notion-post-commit-sync,hermes-reconcile-sync,move-resource-query,import-skill}`.
   - Committed: `git -C "C:\src\move" revert <commit_sha>`.
2. **`C:\src\users\ivan-bezich\`:**
   - Uncommitted: remove untracked `skills/carrollton-permit-pipeline/`.
   - Committed: `git -C "C:\src\users\ivan-bezich" revert <commit_sha>`.

### `DEC-06` Builder != Fresh Reviewer Assignment
- **Gate-2 Author (this blueprint):** Solution Architect subagent (`2a7e8982-900e-4b02-84b9-b6da5a23c85e`).
- **Phase-3 Builder (`COREpump`):** `57d68d00-de35-4a0a-b906-bac690e198e8` (authorized by Ivan's Gate-2 sign-off).
- **Phase-4 Fresh Reviewer (`COREpurify`):** `pending-gate-2-fresh-reviewer` — **MUST** be a separate, fresh session from the Phase-3 Builder (`builder_session_id != reviewer_session_id`), receiving only this blueprint, git diffs, and `R0` verification outputs.
