---
corestream_state:
  item_id: "OI-galileo-holon-gdrive-index"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "AWAITING_GATE_2"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-galileo-holon-gdrive-index.md"
---

# Gate-2 Execution Blueprint — GALILEO Holon v1 & External Google Drive Knowledge Index

- **Source:** Gate-1 Locked Requirements (`OI-galileo-holon-gdrive-index`, Appetite: `1w`) + `governance/galileo-charter.md` (`006`) + `capabilities/skills/galileo/SKILL.md`
- **Target Repo & Mode:** `C:\src\move\` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency)
- **Privacy Tier & Plane:** `tier-0-public` | `personal` (workspace-scoped `tier-1-personal-private` indexes remain strictly in sibling workspace repos)
- **Compute Route:** `R0` (JSON Schema validation, deterministic Python `galileo_index.py` CLI + `unittest`, `verify_move_contracts.py --strict`); active harness (`antigravity` or `hermes` per `009`) owns LLM routing during live GALILEO runs
- **Phase-3 Builder Agent (`COREpump`):** Fresh Antigravity Pro IDE session (distinct from Organizer and Reviewer)
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`)

---

## 1. MVP Cutline (Appetite: `1w`)

### IN Scope
1. **Single Registry Entry (`cap-galileo`) + Modular Holon Sub-Modules:**
   - Keep `cap-galileo` as the sole global entry in `capabilities/registry.yaml` (zero registry bloat).
   - Upgrade `capabilities/skills/galileo/SKILL.md` into the portable Holon v1 contract (Antigravity + Hermes compatible per `009`) covering Curator, Researcher, True Seeker (contradiction hunting), and Citation Authority roles, referencing 3 focused sub-modules in `capabilities/skills/galileo/references/`:
     - `gdrive-knowledge-hosting.md` (Drive tier/folder contract, `gdrive readonly` vs `gdrive mutate` boundaries, immutable `file_id` & web reference indexing)
     - `true-seeker-and-citations.md` (contradiction hunting, `verified | stale | contradicted` status transitions, evidence hierarchy)
     - `writer-handoffs.md` (structured `citation-packet` handoffs to `technical-writer`, `folio`, and `scriba`; zero prose authoring; zero autonomous subagent spawning)
2. **Canonical Schemas (`config/schema/`):**
   - `knowledge-index.schema.json`: validates non-authoritative knowledge index files (`schema_version`, `workspace_id`, `updated_at`, `entries[]` with `gdrive_file` / `web_reference` / `repo_doc`, `privacy_tier`, `status`, immutable `drive_file_id` or canonical `url`, `accessed_date`, `verified_excerpt`, `contradicts[]`, `superseded_by`, `added_by_permission`).
   - `citation-packet.schema.json`: validates structured handoff packets emitted to `technical-writer`, `folio` (enforcing `scriba_cert_required: true`), and `scriba`.
   - Extend `workspace.schema.json` with an optional top-level `knowledge_index` property (`drive_folders` with `${VAR_NAME}` placeholders + `index_path`).
3. **Deterministic `R0` Index CLI & Tests (`scripts/`):**
   - `scripts/galileo_index.py`: `R0` CLI (`validate`, `add-entry`, `set-status`, `query`, `emit-packet`) enforcing `tier-0-public` vs `tier-1-personal-private` isolation, immutable `drive_file_id` on `gdrive_file` entries, canonical `url` + `accessed_date` + `verified_excerpt` on `web_reference` entries, and `006` permission metadata.
   - `scripts/test_galileo_index.py`: `unittest` suite using isolated temp dirs/fixtures (zero live Drive API calls in `R0` tests).
   - Extend `scripts/verify_move_contracts.py` to validate `docs/knowledge/galileo-index.json` (if present) against `knowledge-index.schema.json` and fail if any `tier-1-personal-private` entry appears in `C:\src\move\`.
4. **Seed Index, Workspace Descriptors & System Manual:**
   - Seed `docs/knowledge/galileo-index.json` (`tier-0-public`, `workspace_id: "move-common"`, `entries: []`).
   - Add `knowledge_index` `${VAR_NAME}` placeholders to `workspaces/_template/workspace.yaml` and `workspaces/descriptors/ivan-bezich.yaml` (zero literal private Drive IDs in Git).
   - Document GALILEO Holon v1 and `galileo_index.py` in `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md`.

### OUT of Scope (v1)
- Persistent background daemon or always-on Drive crawler.
- Vector database / embeddings store (deferred to `OI-legacy-porting`).
- Autonomous spawning of `technical-writer`, `folio`, or `scriba` outside orchestrator/Commander dispatch.
- Prose authoring by GALILEO (strictly citation/handoff packets only).
- Live Google Drive API calls inside `R0` verification or unit tests.

---

## 2. Exact File Touchlist

| Action | Target Path | Responsibility |
| :--- | :--- | :--- |
| `[CREATE]` | `C:\src\move\config\schema\knowledge-index.schema.json` | JSON Schema for GALILEO external & repo knowledge index entries. |
| `[CREATE]` | `C:\src\move\config\schema\citation-packet.schema.json` | JSON Schema for structured writer handoff packets (`technical-writer`, `folio`, `scriba`). |
| `[EDIT]` | `C:\src\move\config\schema\workspace.schema.json` | Add optional `knowledge_index` object (`drive_folders`, `index_path`) using `${VAR_NAME}` placeholders. |
| `[EDIT]` | `C:\src\move\capabilities\skills\galileo\SKILL.md` | Upgrade `cap-galileo` to Holon v1 contract (Curator, Researcher, True Seeker, Citation Authority; `006` 3-permission boundary; no prose authoring). |
| `[CREATE]` | `C:\src\move\capabilities\skills\galileo\references\gdrive-knowledge-hosting.md` | Drive folder/tier designation contract, `gdrive` CLI safety rules, immutable `file_id` & web reference rules. |
| `[CREATE]` | `C:\src\move\capabilities\skills\galileo\references\true-seeker-and-citations.md` | Contradiction hunting (`verified \| stale \| contradicted`), source hierarchy, and excerpt verification rules. |
| `[CREATE]` | `C:\src\move\capabilities\skills\galileo\references\writer-handoffs.md` | Handoff contracts to `technical-writer`, `folio` (`scriba`-certified inputs only), and `scriba` (no auto-spawning). |
| `[CREATE]` | `C:\src\move\scripts\galileo_index.py` | Deterministic `R0` CLI (`validate`, `add-entry`, `set-status`, `query`, `emit-packet`) enforcing schemas & tier isolation. |
| `[CREATE]` | `C:\src\move\scripts\test_galileo_index.py` | `unittest` suite for `galileo_index.py` (schema checks, tier leak rejection, `gdrive_file`/`web_reference` rules, contradiction transitions, packet emission). |
| `[EDIT]` | `C:\src\move\scripts\verify_move_contracts.py` | Validate `docs/knowledge/galileo-index.json` against `knowledge-index.schema.json` and block `tier-1-personal-private` entries in `C:\src\move\`. |
| `[CREATE]` | `C:\src\move\docs\knowledge\galileo-index.json` | Seed `tier-0-public` knowledge index (`workspace_id: "move-common"`, `entries: []`). |
| `[EDIT]` | `C:\src\move\workspaces\_template\workspace.yaml` | Add `knowledge_index` block with `${MOVE_GDRIVE_TIER0_FOLDER_ID}` / `${MOVE_GDRIVE_TIER1_FOLDER_ID}` placeholders. |
| `[EDIT]` | `C:\src\move\workspaces\descriptors\ivan-bezich.yaml` | Add `knowledge_index` block with `${MOVE_PERSONAL_GDRIVE_TIER0_FOLDER_ID}` / `${MOVE_PERSONAL_GDRIVE_TIER1_FOLDER_ID}` placeholders. |
| `[EDIT]` | `C:\src\move\docs\architecture\MOVE_2_0_SYSTEM_MANUAL.md` | Document GALILEO Holon v1, `galileo_index.py`, and external Google Drive Knowledge Index contract. |

---

## 3. Data Contracts & Interfaces

### A. Workspace-Scoped Google Drive Folder & Tier Designation Contract
- Builds on the `MOVE ECOSYSTEM/MOVE-Assets` convention with strict tier separation:
  - **`tier-0-public` Drive Folder (`${..._TIER0_FOLDER_ID}`):** Public/shareable reference PDFs, specs, and sanitized assets safe to cite in `C:\src\move\`.
  - **`tier-1-personal-private` Drive Folder (`${..._TIER1_FOLDER_ID}`):** Personal/client/org PDFs and private research assets; **strictly barred** from `C:\src\move\docs\knowledge\galileo-index.json` and from AutoClaw or free/logging endpoints.
- **Zero Private IDs in Git:** `C:\src\move\` stores only `${VAR_NAME}` placeholders in `workspaces/_template/workspace.yaml` and `workspaces/descriptors/*.yaml` (validated by pattern `^\$\{[A-Z0-9_]+\}$` for `tier-0-public` descriptors, or resolved at runtime from the active workspace's `${MOVE_PERSONAL_ENV_PATH}` / local `workspace.yaml`).
- **Drive Operations (`gdrive` CLI):**
  - Default to `gdrive readonly` (`ls`, `info`, `search`, `download`).
  - `gdrive mutate` (`upload`, `cp`) is permitted **only** under `file_approved_finding` when Ivan has authorized filing an approved PDF into the designated tier folder.

### B. Knowledge Index Entry Contract (`knowledge-index.schema.json`)
- **Top-level:** `schema_version` (`"1.0.0"`), `workspace_id`, `index_privacy_tier` (`"tier-0-public" | "tier-1-personal-private"`), `updated_at` (ISO-8601), `entries[]`.
- **Per-entry required fields:**
  - `entry_id` (`^[a-z0-9][a-z0-9-]*$`)
  - `source_type` (`"gdrive_file" | "web_reference" | "repo_doc"`)
  - `privacy_tier` (`"tier-0-public" | "tier-1-personal-private"`) — must not exceed `index_privacy_tier` (`tier-1` entries rejected in a `tier-0-public` index)
  - `status` (`"verified" | "stale" | "contradicted"`)
  - `title`, `accessed_date` (ISO-8601), `verified_excerpt` (non-empty string), `added_by_permission` (`"return_report" | "file_approved_finding" | "adopt_as_authoritative"`)
- **Type-specific rules (enforced by schema + `galileo_index.py`):**
  - `gdrive_file`: requires non-empty immutable `drive_file_id` and `drive_folder_tier` (`"tier-0-public" | "tier-1-personal-private"`); never indexes by mutable folder path alone.
  - `web_reference`: requires canonical `url` (`https://...`), `accessed_date`, `verified_excerpt`, `privacy_tier`, and `status`.
  - `repo_doc`: requires `repo_path` (relative path within authorized repo).
- **True Seeker fields (optional):** `claims[]`, `tags[]`, `contradicts[]` (`entry_id` list), `superseded_by` (`entry_id | null`), `conflict_notes`.

### C. Catalog Autonomy vs. Canonical Authority (`006` 3-Permission Boundary)
1. **`return_report` *(default)*:** GALILEO investigates `allowed_sources`, updates the non-authoritative workspace knowledge index (`workbench/active/galileo-index.json` or `docs/knowledge/galileo-index.json` for `tier-0-public`), and emits a `continuation-receipt` or `citation-packet`. Zero canonical `continuity/`, `governance/`, or `profile/` mutations.
2. **`file_approved_finding`:** Writes an explicitly Ivan-approved PDF to the designated Drive folder (`gdrive mutate upload/cp`) and indexes its returned immutable `drive_file_id`, verifying retrieval (`gdrive readonly info <file_id>`).
3. **`adopt_as_authoritative`:** Promotes a filed finding into canonical `continuity/` or `governance/` status only after explicit Ivan gate sign-off (`LAW-01`).

### D. Writer Handoffs (`citation-packet.schema.json`)
- GALILEO outputs a JSON/Markdown `citation-packet` (`packet_id`, `task_id`, `target_role`, `privacy_tier`, `status`, `scriba_cert_required`, `citations[]`, `conflicts[]`, `gaps[]`):
  - **`technical-writer`:** receives verified repo/external citations for internal docs (`README.md`, `MOVE_2_0_SYSTEM_MANUAL.md`, Diátaxis guides).
  - **`folio`:** receives `tier-0-public` citations with `scriba_cert_required: true` (must pass through `scriba` `scriba-folio-ready` certification before `folio` consumes).
  - **`scriba`:** receives source-of-truth citation diffs and `external_pointers` metadata for Git SoT truth-checking and `projection-delta.schema.json` emission.
- GALILEO **never** writes prose or spawns writer agents autonomously; the orchestrator/Commander dispatches downstream writers.

---

## 4. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. **GALILEO Index Unit Tests (must exit `0`):**
   ```powershell
   python -m unittest C:\src\move\scripts\test_galileo_index.py -v
   ```
2. **Validate Seed Index & CLI Smoke Check (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\galileo_index.py" validate --index "C:\src\move\docs\knowledge\galileo-index.json"
   ```
3. **JSON Schema Validity Check (must exit `0`):**
   ```powershell
   python -c "import json, pathlib; [json.loads(pathlib.Path(p).read_text(encoding='utf-8')) for p in [r'C:\src\move\config\schema\knowledge-index.schema.json', r'C:\src\move\config\schema\citation-packet.schema.json', r'C:\src\move\config\schema\workspace.schema.json']]; print('GALILEO_SCHEMAS_OK')"
   ```
4. **MOVE Common Contract Gate (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict
   ```

---

## 5. `DEC-06` Builder vs. Fresh Reviewer Assignment

- **Phase-3 Builder (`COREpump`):** Fresh Antigravity Pro IDE session (`builder_session_id` recorded on execution). Implements all 14 touchlist items, runs all 4 `R0` verification commands, and pauses at Gate 3.
- **Phase-4 Fresh Reviewer (`COREpurify`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`). Independently verifies schemas, `galileo_index.py`, `test_galileo_index.py`, `cap-galileo` sub-modules, and `verify_move_contracts.py --strict` before Gate 4 closeout.

---

## 6. Station 4 QA Validation (`COREpulse` Self-Audit)

- [x] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) saved at `docs/blueprints/BLUEPRINT_OI-galileo-holon-gdrive-index.md`.
- [x] **Fresh-Context Isolation (`DEC-06`):** Explicit Phase-3 Builder (`COREpump`) and separate Fresh Phase-4 Reviewer (`COREpurify`) assigned.
- [x] **Zero Scope Creep:** All 14 touchlist files map directly to the `1w` MVP cutline; daemon, vector DB, and auto-spawning explicitly excluded.
- [x] **Anti-Recursion & Depth-2 Cap:** Reuses `cap-galileo`, `workspace.schema.json`, `gdrive` plugin CLI, and `verify_move_contracts.py`; zero new `registry.yaml` entries.
- [x] **Privacy & Secret Safe:** `tier-0-public` only in `C:\src\move\`; `${VAR_NAME}` placeholders only for Drive folder IDs; zero Tier-2 secrets or literal private Drive IDs.
- [x] **Blind-Execution Ready:** Touchlist, schemas, CLI commands, and `R0` smoke tests are fully specified for Phase 3.

---

## 7. Gate-2 Commander Decisions Required (Ivan Sign-Off)

1. **Approve Gate-2 Blueprint:** Authorize transition of `OI-galileo-holon-gdrive-index` from `ORGANIZE` (`AWAITING_GATE_2`) to `RENDER` (`COREpump`).
2. **Designate Google Drive Folder IDs (Runtime Env / Local Workspace Config):**
   - Provide or confirm the Drive folder IDs under `MOVE ECOSYSTEM/MOVE-Assets` to bind to `${MOVE_PERSONAL_GDRIVE_TIER0_FOLDER_ID}` (`tier-0-public` assets) and `${MOVE_PERSONAL_GDRIVE_TIER1_FOLDER_ID}` (`tier-1-personal-private` assets) in your local `${MOVE_PERSONAL_ENV_PATH}` / sibling `C:\src\users\ivan-bezich\` workspace (never committed to `C:\src\move\`).
3. **Confirm Seed Index Location:** Confirm `docs/knowledge/galileo-index.json` as the canonical `tier-0-public` index path in `C:\src\move\` and `workbench/active/galileo-index.json` as the default non-authoritative index path for sibling workspaces.
