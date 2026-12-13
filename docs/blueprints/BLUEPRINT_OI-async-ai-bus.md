---
corestream_state:
  item_id: "OI-async-ai-bus"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-async-ai-bus.md"
  builder_session_id: "8c4fd409-7d59-45ef-bcc4-0c4ca9de20a2"
  reviewer_session_id: "e5314fa1-057e-4e47-8d1c-8f8dfeaf8a79"
---

# Gate-2 Execution Blueprint — MOVE Async AI Bus & Universal Intake Port

- **Source:** Commander-Approved Gate-1 Concept Brief (`OI-async-ai-bus`, Appetite: `1–2d`, "Full Postal v1")
- **Target Repo & Mode:** `C:\src\move\` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency)
- **Privacy Tier & Plane:** `tier-0-public` (MOVE Common engine + `01_AI_Bus/` lane) + runtime-bound `tier-1-personal-private` personal intake lane (staged strictly to sibling user workspace `workbench/inbox/ai-bus/`) | `personal`
- **Compute Route:** `R0` deterministic Python CLI (`scripts/move_ai_bus.py`), JSON Schema validation, `unittest`, `compile_mission_control.py --verify`, and `verify_move_contracts.py --strict`; active harness (`antigravity` / `hermes` per `009`) owns LLM routing
- **Phase-3 Builder Agent (`COREpump`):** Fresh Antigravity Pro IDE session (`builder_session_id` recorded on execution; distinct from Organizer and Reviewer)
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`)

---

## 1. MVP Cutline (Appetite: `1–2d`)

### IN Scope
1. **Vendor-Neutral Self-Describing Bus Charter & Runbook (`docs/ai-bus/`):**
   - `docs/ai-bus/BUS_AGENTS.md`: Canonical Git SoT projected **one-way Git → Drive** as `01_AI_Bus/AGENTS.md` (never read back as rules per `LAW-02`). Documents `tier-0-public`-only rules, `01_Digests/` / `02_Outbox/` / `03_Inbox/` protocol, one-file-per-event claim & stamp formats, and copy/paste workflow for manual free-tier AIs.
   - `docs/ai-bus/README.md`: Concise operator runbook covering `init`, `project`, `dispatch`, `claim`, `intake-check`, `ingest`, split-lane env binding, and manual free-tier handoff.
2. **Canonical Schemas (`config/schema/`):**
   - `config/schema/ai-bus-envelope.schema.json`: Validates `tier-0-public` outbox envelopes (`ai_bus_envelope`, aligned with `continuity/items/` `item_id` and Visualizer `OutboxMessage` `outbox_message_id`) and one-file-per-event claim sidecars (`ai_bus_claim`).
   - `config/schema/ai-bus-stamp.schema.json`: Validates intake/return stamps (`ai_bus_stamp`, inline YAML frontmatter or `<filename>.stamp.yaml`) and local staging receipts (`INTAKE_RECEIPT.yaml`).
   - Extend `config/schema/workspace.schema.json` with an **optional** top-level `ai_bus` property (`tier0_bus_folder`, optional `tier1_intake_folder`, optional `tier0_local_dir`/`tier1_local_dir`, `staging_inbox_path`) enforcing `^\$\{[A-Z0-9_]+\}$` on all folder references.
3. **Deterministic `R0` Async Bus & Universal Intake CLI + Unit Tests (`scripts/`):**
   - `scripts/move_ai_bus.py`: Pluggable `BusTransport` (`auto | gdrive | local`) supporting `init`, `project`, `dispatch`, `claim`, `intake-check`, and `ingest`. Enforces split privacy lanes, pre-upload secret/Tier-1 leak blocks, zero-trust `R0` intake vetting (`vetted_clean | needs_stamp | quarantined`), native Google Docs Markdown export, idempotent local staging to `<workspace>/workbench/inbox/ai-bus/`, and zero autonomous writes to `profile/`, `continuity/`, or `governance/`.
   - `scripts/test_move_ai_bus.py`: Full `unittest` suite using `LocalTransport` (`tempfile`) and mocked `GDriveTransport` subprocesses (zero live Drive API calls; synthetic secret fixtures generated dynamically via string concatenation to keep Check 5 clean).
   - Extend `scripts/verify_move_contracts.py` with Check 11 (`check_ai_bus_contracts`) validating `ai-bus-envelope.schema.json`, `ai-bus-stamp.schema.json`, and `docs/ai-bus/BUS_AGENTS.md` hygiene.
4. **Workspace Descriptors, Harness Wake-Up Hooks & System Manual (Zero New Skills):**
   - Add `ai_bus` `${VAR_NAME}` blocks to `workspaces/_template/workspace.yaml` and `workspaces/descriptors/ivan-bezich.yaml` (zero literal Drive IDs or local drive paths in Git).
   - Wire deterministic read-only `move_ai_bus.py intake-check --allow-unconfigured` wake-up hook into `capabilities/skills/davinci/SKILL.md`, `capabilities/skills/hermes-reconcile-sync/SKILL.md`, and `capabilities/skills/session-closeout-sync/SKILL.md` (zero new `capabilities/registry.yaml` entries; `compile_mission_control.py` determinism untouched).
   - Document Async AI Bus & Universal Intake Port in `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md`.
5. **Safe Legacy Cutover (Out-of-Repo Runtime Steps Executed Post-Smoke-Test with Commander Sign-Off):**
   - Disable legacy `\Gemini_AI_Bus_Sync` Windows Scheduled Task.
   - Move legacy files (including exposed cloud-setup notes and legacy personal dump) out of `tier-0-public` `01_AI_Bus/` into `${MOVE_GDRIVE_ARCHIVE_FOLDER_ID}` via `gdrive mutate mv` (reversible; zero `empty-trash`), audit folder permissions, run `move_ai_bus.py init`, and smoke-test live `intake-check`.

### OUT of Scope (v1)
- Autonomous write-through to `profile/`, `continuity/`, or `governance/`.
- Vendor-specific browser automation or per-vendor custom skills (no new `capabilities/registry.yaml` entry).
- Always-on background polling daemon or replacement Windows Scheduled Task.
- Competing task board or `apps/visualizer/` UI/BFF modifications (deferred to v2; envelope schema reserves `outbox_message_id` for future `AiBusAdapter`).
- Bulk Drive taxonomy reorganization (remains in `OI-gdrive-organize-and-bind`).
- Live Google Drive API calls inside `R0` `unittest` or `verify_move_contracts.py`.

---

## 2. Exact File Touchlist

| Action | Target Path | Responsibility |
| :--- | :--- | :--- |
| `[CREATE]` | `C:\src\move\config\schema\ai-bus-envelope.schema.json` | JSON Schema for `tier-0-public` outbox envelopes (`ai_bus_envelope`) and claim sidecars (`ai_bus_claim`). |
| `[CREATE]` | `C:\src\move\config\schema\ai-bus-stamp.schema.json` | JSON Schema for return/unsolicited intake stamps (`ai_bus_stamp`) and local `INTAKE_RECEIPT.yaml` records. |
| `[EDIT]` | `C:\src\move\config\schema\workspace.schema.json` | Add optional `ai_bus` object enforcing `^\$\{[A-Z0-9_]+\}$` placeholders on all Drive/local folder bindings. |
| `[CREATE]` | `C:\src\move\docs\ai-bus\BUS_AGENTS.md` | Canonical Git SoT for the self-describing Bus Charter projected one-way to `01_AI_Bus/AGENTS.md`. |
| `[CREATE]` | `C:\src\move\docs\ai-bus\README.md` | Concise operator runbook (`init`, `project`, `dispatch`, `claim`, `intake-check`, `ingest`, manual paste flow). |
| `[CREATE]` | `C:\src\move\scripts\move_ai_bus.py` | Deterministic `R0` CLI with `BusTransport` (`GDriveTransport` + `LocalTransport`), projection, dispatch, claim, `intake-check`, and zero-trust `ingest` vetting. |
| `[CREATE]` | `C:\src\move\scripts\test_move_ai_bus.py` | Isolated `unittest` suite (`LocalTransport` + mocked `GDriveTransport`, zero live Drive calls, dynamic secret fixtures). |
| `[EDIT]` | `C:\src\move\scripts\verify_move_contracts.py` | Add Check 11 (`check_ai_bus_contracts`): validate AI Bus schemas and `docs/ai-bus/BUS_AGENTS.md` presence & `tier-0-public` hygiene. |
| `[EDIT]` | `C:\src\move\workspaces\_template\workspace.yaml` | Add optional `ai_bus` block using `${MOVE_AI_BUS_TIER0_FOLDER_ID}`, `${MOVE_GDRIVE_TIER1_INTAKE_FOLDER_ID}`, and `staging_inbox_path: "workbench/inbox/ai-bus/"`. |
| `[EDIT]` | `C:\src\move\workspaces\descriptors\ivan-bezich.yaml` | Add `ai_bus` block using `${MOVE_AI_BUS_TIER0_FOLDER_ID}`, `${MOVE_PERSONAL_GDRIVE_TIER1_INTAKE_FOLDER_ID}`, and `staging_inbox_path: "workbench/inbox/ai-bus/"`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\davinci\SKILL.md` | Add `scripts/move_ai_bus.py intake-check` to `Session-Bound Captain (1A)` & `R0 Bindings` (Antigravity / DAVINCI wake-up hook). |
| `[EDIT]` | `C:\src\move\capabilities\skills\hermes-reconcile-sync\SKILL.md` | Add `scripts/move_ai_bus.py intake-check` to Step 2 Ground Truth and pending intake summary to Step 4 Delta Brief. |
| `[EDIT]` | `C:\src\move\capabilities\skills\session-closeout-sync\SKILL.md` | Add read-only `scripts/move_ai_bus.py intake-check --allow-unconfigured` visibility check to §1 Pre-Flight. |
| `[EDIT]` | `C:\src\move\docs\architecture\MOVE_2_0_SYSTEM_MANUAL.md` | Document Async AI Bus & Universal Intake Port in §5 (`R0` CLI, split lanes, one-way charter, vetting, wake-up hook). |

*(Note: `continuity/items/OI-async-ai-bus.yaml`, `continuity/current-state.yaml`, and `compile_mission_control.py` updates follow standard Gate-4 `session-closeout-sync` Pillar B.)*

---

## 3. Data Contracts & Interfaces

### A. Split Privacy Lanes & Workspace Binding (`workspace.schema.json`)
- Add optional `ai_bus` property to `config/schema/workspace.schema.json`:
  ```json
  "ai_bus": {
    "type": "object",
    "required": ["tier0_bus_folder", "staging_inbox_path"],
    "additionalProperties": false,
    "properties": {
      "tier0_bus_folder": { "type": "string", "pattern": "^\\$\\{[A-Z0-9_]+\\}$" },
      "tier1_intake_folder": { "type": "string", "pattern": "^\\$\\{[A-Z0-9_]+\\}$" },
      "tier0_local_dir": { "type": "string", "pattern": "^\\$\\{[A-Z0-9_]+\\}$" },
      "tier1_local_dir": { "type": "string", "pattern": "^\\$\\{[A-Z0-9_]+\\}$" },
      "staging_inbox_path": { "type": "string", "minLength": 1 }
    }
  }
  ```
- **Runtime Environment Variable Contract (Zero Literal IDs in Git):**
  - `MOVE_AI_BUS_TIER0_FOLDER_ID`: Immutable Drive folder ID for `01_AI_Bus/` (`tier-0-public` only).
  - `MOVE_PERSONAL_GDRIVE_TIER1_INTAKE_FOLDER_ID`: Immutable Drive folder ID for personal `tier-1-personal-private` intake (physically outside `01_AI_Bus/`).
  - Optional local mount fallbacks for non-Antigravity shells / Hermes: `MOVE_AI_BUS_TIER0_LOCAL_DIR`, `MOVE_PERSONAL_GDRIVE_TIER1_INTAKE_LOCAL_DIR`.
  - **Resolution Order in `move_ai_bus.py`:** Explicit CLI flag (`--tier0-ref` / `--tier1-ref`) → process environment variable → read-only `KEY=VALUE` lookup from `.env` file at `MOVE_PERSONAL_ENV_PATH` (or descriptor `secret_env_path` env var; values never echoed or written to Git).
- **Tier-0 Bus Folder Layout (inside `${MOVE_AI_BUS_TIER0_FOLDER_ID}`):**
  - `AGENTS.md` — projected one-way from `C:\src\move\docs\ai-bus\BUS_AGENTS.md`
  - `01_Digests/` — one-way projected `tier-0-public` digests (`MOVE_CORE_DIGEST.md`, `MISSION_CONTROL_SUMMARY.md`, each `< 64 KB`)
  - `02_Outbox/` — immutable dispatched envelopes (`ENV-YYYYMMDD-<slug>.md`), one-file-per-event claim sidecars (`<envelope_id>.claim.yaml`), and R0-generated read-only `_INDEX.md`
  - `03_Inbox/` — untrusted `tier-0-public` returns and unsolicited external drops (plus optional `<filename>.stamp.yaml` sidecars)

### B. Envelope & Claim Sidecar Contract (`config/schema/ai-bus-envelope.schema.json`)
Use `oneOf` discriminating on `kind`:
1. **`kind: "ai_bus_envelope"`** (YAML frontmatter of `02_Outbox/<envelope_id>.md`):
   - Required: `schema_version` (`"1.0"`), `kind` (`"ai_bus_envelope"`), `envelope_id` (`^ENV-[0-9]{8}-[a-z0-9][a-z0-9-]*$`), `created_at` (ISO-8601 UTC), `privacy_tier` (`const: "tier-0-public"`), `target_role` (non-empty string), `target_participant` (non-empty string, vendor-neutral), `title`, `objective`, `expected_return_format` (`"markdown" | "yaml" | "json" | "text"`), `max_return_bytes` (integer, `1024..5242880`), `status` (`const: "open"`).
   - Optional: `item_id` (`string | null`, links to `continuity/items/<item_id>.yaml`), `outbox_message_id` (`string | null`, aligns with Visualizer `OutboxMessage.message_id`), `digest_refs` (`array[string]`), `due_by` (`string | null`).
   - Markdown body contains: **Objective**, **Prompt / Task**, **Context Digests**, **Privacy Guardrails (`tier-0-public` only)**, and a ready-to-copy **Return Stamp Block** (`ai_bus_stamp:` YAML snippet).
2. **`kind: "ai_bus_claim"`** (`02_Outbox/<envelope_id>.claim.yaml`):
   - Required: `schema_version` (`"1.0"`), `kind` (`"ai_bus_claim"`), `envelope_id` (`^ENV-[0-9]{8}-[a-z0-9][a-z0-9-]*$`), `claimed_by` (non-empty string), `claimed_at` (ISO-8601 UTC), `ttl_minutes` (integer, `5..1440`).
   - Optional: `note` (`string`).

### C. Intake Stamp & Staging Receipt Contract (`config/schema/ai-bus-stamp.schema.json`)
Use `oneOf` discriminating on `kind`:
1. **`kind: "ai_bus_stamp"`** (inline YAML frontmatter under `ai_bus_stamp:` key OR sibling `<filename>.stamp.yaml`):
   - Required: `schema_version` (`"1.0"`), `kind` (`"ai_bus_stamp"`), `producer` (non-empty string), `created_at` (`^\d{4}-\d{2}-\d{2}(T\d{2}:\d{2}:\d{2}Z)?$`), `privacy_tier` (`"tier-0-public" | "tier-1-personal-private"`), `intake_kind` (`"envelope_return" | "unsolicited_asset"`), `summary` (non-empty string).
   - Conditional: if `intake_kind == "envelope_return"`, `envelope_id` must be a non-empty string matching `^ENV-[0-9]{8}-[a-z0-9][a-z0-9-]*$`.
   - Optional: `envelope_id` (`string | null`), `item_id` (`string | null`), `target_workspace` (`string`), `proposed_destination` (`string`, advisory only — never auto-executed), `tags` (`array[string]`).
2. **`kind: "intake_receipt"`** (`<staging_root>/<lane>/<drop_id>/INTAKE_RECEIPT.yaml`):
   - Required: `schema_version` (`"1.0"`), `kind` (`"intake_receipt"`), `drop_id`, `ingested_at` (ISO-8601 UTC), `lane` (`"tier0" | "tier1"`), `remote_id`, `remote_name`, `remote_modified_time`, `sha256` (`string | null`), `size_bytes` (integer `>= 0`), `vetting_status` (`"vetted_clean" | "needs_stamp" | "quarantined"`), `violations` (`array[string]`), `stamp` (`object | null`), `approval_status` (`const: "pending_human_review"`), `prohibited_auto_targets` (`["profile/", "continuity/", "governance/"]`).

### D. Pluggable Transport (`GDriveTransport` Verified Exact Flags + `LocalTransport`)
- **`GDriveTransport` (uses verified `gdrive` CLI flags only):**
  - `list_folder(folder_id)` → `gdrive readonly ls <folder_id> --json` (note: `size` in Drive JSON is a string for files and absent for folders; parse via `int(item.get("size") or 0)`).
  - `download_file(file_id, mime_type, dest_path)`:
    - If `mime_type == "application/vnd.google-apps.document"` → `gdrive readonly export <file_id> <dest_path> --format md` (appends `.md` to staged filename if missing).
    - Else → `gdrive readonly download <file_id> --out <dest_path>`.
  - `upload_or_update(local_path, parent_id, remote_name)`:
    - If a non-folder item with exact `remote_name` exists in `list_folder(parent_id)` → `gdrive mutate update <existing_id> <local_path> --json`.
    - Else → `gdrive mutate upload <local_path> --parent <parent_id> --json`.
  - `ensure_subfolder(parent_id, name)`:
    - If a folder (`mimeType == "application/vnd.google-apps.folder"`) with exact `name` exists → return its `id`.
    - Else → `gdrive mutate mkdir <name> --parent <parent_id> --json` and return returned `id`.
- **`LocalTransport`:** Standard `pathlib` / `shutil` operations over a local directory root (used by `unittest`, CI, and offline/Hermes local-mount workflows).
- **`--transport auto` resolution:** Uses `GDriveTransport` when `shutil.which("gdrive")` exists and the resolved reference is not an existing local directory; uses `LocalTransport` when the resolved reference (or `*_LOCAL_DIR` env var) is an existing local directory; returns `status: "unconfigured"` otherwise.

### E. `scripts/move_ai_bus.py` Exact CLI Interface
| Subcommand | Exact Flags | Behavior & Safety Guardrails |
| :--- | :--- | :--- |
| `init` | `--root <DIR>` (default repo root), `--workspace-descriptor <YAML>`, `--transport {auto,gdrive,local}` (default `auto`), `--tier0-ref <REF>`, `--dry-run` | Ensures `01_Digests`, `02_Outbox`, `03_Inbox` exist in Tier-0 bus; runs `project`. |
| `project` | Same as `init` | One-way Git → Drive projection of `docs/ai-bus/BUS_AGENTS.md` → `AGENTS.md`, `01_Digests/MOVE_CORE_DIGEST.md`, `01_Digests/MISSION_CONTROL_SUMMARY.md`, and read-only `02_Outbox/_INDEX.md`. **Hard pre-upload gate:** aborts (`exit 1`) on any secret or Tier-1 leak token. |
| `dispatch` | `--root`, `--workspace-descriptor`, `--transport`, `--tier0-ref`, `--title <STR>` (req), `--objective <STR>` (req), `--prompt <STR>` \| `--prompt-file <PATH>` (one req), `--item-id <ID>`, `--outbox-message-id <ID>`, `--target-role <STR>` (default `researcher`), `--target-participant <STR>` (default `any-external-ai`), `--expected-return-format {markdown,yaml,json,text}` (default `markdown`), `--max-return-bytes <INT>` (default `262144`), `--print-paste-bundle`, `--dry-run` | Validates against `ai-bus-envelope.schema.json`; blocks secrets & Tier-1 content; uploads immutable `02_Outbox/ENV-YYYYMMDD-<slug>.md`; optionally prints copy-paste bundle for free-tier web UIs. |
| `claim` | `--workspace-descriptor`, `--transport`, `--tier0-ref`, `--envelope-id <ID>` (req), `--claimed-by <STR>` (req), `--ttl-minutes <INT>` (default `120`), `--note <STR>`, `--force`, `--dry-run` | Writes `<envelope_id>.claim.yaml` sidecar; rejects if active non-expired claim exists unless `--force`. Never edits `<envelope_id>.md`. |
| `intake-check` | `--root`, `--workspace-descriptor`, `--transport`, `--tier0-ref`, `--tier1-ref`, `--staging-root <DIR>`, `--write-status <PATH>`, `--json`, `--allow-unconfigured` | **Strictly read-only on Drive.** Counts uningested remote drops across Tier-0 `03_Inbox/` and Tier-1 intake (excluding `.stamp.yaml` sidecars counted with parent and ignoring already-recorded `lane:remote_id:modifiedTime` in `.intake-state.json`) plus staged local packages (`vetted_clean`, `needs_stamp`, `quarantined`). Optionally writes git-ignored status JSON (`continuity/views/ai-bus-intake-status.json`). Exits `0` with `status: "unconfigured"` if `--allow-unconfigured` and no bus binding is present. |
| `ingest` | `--root`, `--workspace-descriptor`, `--transport`, `--tier0-ref`, `--tier1-ref`, `--lane {all,tier0,tier1}` (default `all`), `--staging-root <DIR>`, `--max-bytes <INT>` (default `5242880`), `--dry-run`, `--json` | **Strictly read-only on Drive.** Downloads new drops to temp, runs `R0` vetting pipeline, stages into `<staging_root>/<lane>/<drop_id>/`, writes `INTAKE_RECEIPT.yaml`, updates `.intake-state.json`. Never touches `profile/`, `continuity/`, or `governance/`. |

### F. Deterministic `R0` Vetting Pipeline (`ingest` — Zero-Trust `LAW-02`)
Evaluated in strict order for every remote drop:
1. **Extension Guard:** Reject `.exe`, `.dll`, `.bat`, `.cmd`, `.ps1`, `.vbs`, `.msi`, `.scr`, `.com`, `.sh` → `quarantined` (`BLOCKED_EXTENSION`, do not download).
2. **Size Cap Guard:** Reject if remote or downloaded byte count `> max_bytes` (default `5,242,880` bytes = `5 MB`) → `quarantined` (`SIZE_CAP_EXCEEDED`).
3. **Secret Scan (`tier-2-secrets` Ban):** Import `SECRET_PATTERNS` from `scripts/verify_move_contracts.py` plus extended cloud-secret patterns (GCP billing account `\b[0-9A-F]{6}-[0-9A-F]{6}-[0-9A-F]{6}\b`, generic `bearer`/`api_key`/`secret_key`/`access_token` assignments `>=16` chars, `cloudflared` tunnel tokens). On match → `quarantined` (`SECRET_DETECTED:<pattern_name>`), **delete temp payload immediately** (never persist raw secret payload into local workbench, never echo matched secret value to stdout/receipt).
4. **Stamp Extraction & Schema Check:** Check sibling `<filename>.stamp.yaml` first, then YAML frontmatter `ai_bus_stamp:` inside `.md`/`.yaml` drops.
   - Present & invalid against `ai-bus-stamp.schema.json` → `quarantined` (`INVALID_STAMP`).
   - Present & valid, but lane is `tier0` and `stamp.privacy_tier != "tier-0-public"` → `quarantined` (`TIER_MISMATCH`).
   - Present & valid & lane matches → `vetted_clean` (move payload to `payload/<filename>`).
   - Absent & passed Steps 1–3 → `needs_stamp` (move payload to `payload/<filename>` AND emit `<filename>.stamp.yaml.todo` stub for Ivan to review/complete).
5. **Test Fixture Pitfall Guard (Check 5 Safety):** `scripts/test_move_ai_bus.py` **must** assemble synthetic secret test strings dynamically via concatenation (e.g., `"sk" + "-test-" + "A" * 24`) so `verify_move_contracts.py --strict` Check 5 (`check_secret_scan`) never false-positives on the test file.

### G. Harness-Agnostic Mission Control Wake-Up Contract
- `compile_mission_control.py` remains **100% unchanged** (`projection_hash` depends strictly on Git SoT).
- All Mission Control wake-up entry points (`davinci/SKILL.md`, `hermes-reconcile-sync/SKILL.md`, `session-closeout-sync/SKILL.md`) bind:
  ```powershell
  python "C:\src\move\scripts\move_ai_bus.py" intake-check --workspace-descriptor "C:\src\move\workspaces\descriptors\ivan-bezich.yaml" --write-status "C:\src\move\continuity\views\ai-bus-intake-status.json" --allow-unconfigured
  ```
- When `pending_count > 0` or `staged_unreviewed_count > 0`, the active harness surfaces a 1-line intake banner to Ivan before proceeding and never promotes staged packages without explicit approval (`LAW-01`).

---

## 4. Legacy Teardown & Live Cutover Runbook (Executed After `R0` Smoke Tests Pass)

*(All Drive mutations below use runtime environment variables `${MOVE_AI_BUS_TIER0_FOLDER_ID}`, `${MOVE_GDRIVE_ARCHIVE_FOLDER_ID}`, and `${MOVE_PERSONAL_GDRIVE_TIER1_INTAKE_FOLDER_ID}` resolved from Ivan's local `${MOVE_PERSONAL_ENV_PATH}` — never literal IDs in Git. Every step is reversible; zero `trash` or `empty-trash` commands are permitted.)*

1. **Disable Legacy Scheduled Task (Reversible):**
   ```powershell
   Disable-ScheduledTask -TaskName "Gemini_AI_Bus_Sync"
   Get-ScheduledTask -TaskName "Gemini_AI_Bus_Sync" | Select-Object TaskName, State
   ```
   *(Confirm `State: Disabled`. Archive `C:\tools\gemini-ai-bus-sync\` only after 7-day bake-in or explicit Commander confirmation.)*
2. **Audit Tier-0 Bus Sharing Permissions:**
   ```powershell
   gdrive readonly permissions $env:MOVE_AI_BUS_TIER0_FOLDER_ID --json
   ```
   *(Verify folder is not shared publicly; if external exposure is found on legacy cloud-setup notes, immediately flag exposed cloud credentials for rotation.)*
3. **Quarantine / Archive All Legacy Files Out of `01_AI_Bus/` (Non-Destructive `mv`):**
   ```powershell
   gdrive mutate mkdir "2026-12-legacy-ai-bus" --parent $env:MOVE_GDRIVE_ARCHIVE_FOLDER_ID --json
   # For each legacy file ID in $env:MOVE_AI_BUS_TIER0_FOLDER_ID (prioritizing cloud-setup notes and legacy personal dump):
   gdrive mutate mv <LEGACY_FILE_ID> <LEGACY_ARCHIVE_SUBFOLDER_ID> --json
   ```
   *(Optionally move cloud-setup notes directly into Ivan's `tier-1-personal-private` folder per Commander Gate-2 selection.)*
4. **Initialize Clean Bus Topology & Project Charter + Digests:**
   ```powershell
   python "C:\src\move\scripts\move_ai_bus.py" init --root "C:\src\move" --workspace-descriptor "C:\src\move\workspaces\descriptors\ivan-bezich.yaml" --transport gdrive
   ```
5. **Verify Live Wake-Up Intake Check (Both Lanes):**
   ```powershell
   python "C:\src\move\scripts\move_ai_bus.py" intake-check --root "C:\src\move" --workspace-descriptor "C:\src\move\workspaces\descriptors\ivan-bezich.yaml" --transport gdrive --write-status "C:\src\move\continuity\views\ai-bus-intake-status.json"
   ```

---

## 5. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. **AI Bus Unit Tests (must exit `0`, zero live Drive calls):**
   ```powershell
   python -m unittest C:\src\move\scripts\test_move_ai_bus.py -v
   ```
2. **Existing Provisioner & Mission Control Regression Tests (must exit `0`):**
   ```powershell
   python -m unittest C:\src\move\scripts\test_provision_workspace.py C:\src\move\scripts\test_mission_control.py -v
   ```
3. **JSON Schema Validity Check (must exit `0`):**
   ```powershell
   python -c "import json, pathlib; [json.loads(pathlib.Path(p).read_text(encoding='utf-8')) for p in [r'C:\src\move\config\schema\ai-bus-envelope.schema.json', r'C:\src\move\config\schema\ai-bus-stamp.schema.json', r'C:\src\move\config\schema\workspace.schema.json']]; print('AI_BUS_SCHEMAS_OK')"
   ```
4. **CLI Smoke Check in Unconfigured / Cold-Boot Mode (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\move_ai_bus.py" intake-check --root "C:\src\move" --allow-unconfigured --json
   ```
5. **Mission Control Determinism Gate (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\compile_mission_control.py" --root "C:\src\move" --verify
   ```
6. **MOVE Common Strict Contract Gate (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict
   ```

---

## 6. `DEC-06` Builder vs. Fresh Reviewer Assignment

- **Phase-3 Builder (`COREpump`):** Fresh Antigravity Pro IDE session (`builder_session_id` recorded on execution). Implements all 14 touchlist files strictly to spec, executes all 6 `R0` verification commands, executes Section 4 legacy teardown/cutover only if bundled in Gate-2 authorization, and pauses at Gate 3 with `git diff --stat` + fresh command output.
- **Phase-4 Fresh Reviewer (`COREpurify`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`). Independently audits schemas, `move_ai_bus.py` security/vetting edge cases (secret deletion on quarantine, tier mismatch rejection, `needs_stamp` handling, Check 4/Check 5/Check 8 safety), `test_move_ai_bus.py`, wake-up hooks, and `verify_move_contracts.py --strict` before Gate 4 closeout. Because this rollout adds schemas and alters wake-up hooks across `davinci`/`hermes-reconcile-sync`/`session-closeout-sync`, commission a bounded post-rollout `system-evaluator` pass (`007` Cold-Boot + targeted Role-Handoff Dry Run) during Phase 4.

---

## 7. Station 4 QA Validation (`COREpulse` Self-Audit)

- [x] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) targeting `docs/blueprints/BLUEPRINT_OI-async-ai-bus.md`.
- [x] **Fresh-Context Isolation (`DEC-06`):** Explicit Phase-3 Builder (`COREpump`) and separate Fresh Phase-4 Reviewer (`COREpurify`) assigned.
- [x] **Zero Scope Creep:** All 14 touchlist files map directly to the `1–2d` Full Postal v1 cutline; daemons, Visualizer UI cards, browser automation, and bulk Drive reorg explicitly excluded.
- [x] **Anti-Recursion & Depth-2 Cap:** Zero new `capabilities/registry.yaml` entries; reuses `verify_move_contracts.py` `SECRET_PATTERNS`, `workspace.schema.json` `${VAR_NAME}` convention, `compile_mission_control.py` snapshot helpers, and existing `davinci`/`hermes-reconcile-sync`/`session-closeout-sync` wake-up hooks.
- [x] **Privacy & Secret Safe:** Blueprint is `tier-0-public`; zero literal Drive IDs, zero private hostnames, zero Tier-2 secrets, zero active Check-4 paths; synthetic secret test fixtures dynamically concatenated; secret-bearing intake payloads deleted immediately on quarantine.
- [x] **Blind-Execution Ready:** Exact touchlist, schemas, verified `gdrive` CLI flags, `move_ai_bus.py` CLI flags, vetting state machine, teardown commands, and 6 `R0` smoke tests are completely specified with zero `"TBD"` steps.

---

## 8. Gate-2 Commander Decisions Required (Ivan Sign-Off)

1. **Approve Gate-2 Blueprint:** Authorize transition of `OI-async-ai-bus` from `ORGANIZE` (`AWAITING_GATE_2`) to `RENDER` (`COREpump`) on the 14-file touchlist above.
2. **Confirm Runtime Tier-1 Intake Folder & Legacy Cloud-Setup Note Destination:**
   - Confirm the Google Drive folder ID to bind to `${MOVE_PERSONAL_GDRIVE_TIER1_INTAKE_FOLDER_ID}` in your local `${MOVE_PERSONAL_ENV_PATH}` (e.g., a new dedicated `01_Personal_Intake` folder outside `01_AI_Bus/`, or a subfolder under your Tier-1 personal folder).
   - Confirm whether legacy `MOVE_CLOUD_NODE_SETUP_2026-12-10.md` moves to `09_Archive/2026-12-legacy-ai-bus` (with the other 5 legacy files) or directly to your `tier-1-personal-private` folder.
3. **Confirm Cutover Bundling:** Confirm whether Phase 3 (`COREpump`) is authorized to execute Section 4 (disabling `\Gemini_AI_Bus_Sync`, moving the 6 legacy files out of `01_AI_Bus/`, and running live `move_ai_bus.py init` + `intake-check`) immediately after all 6 `R0` checks pass, or hold Section 4 as a separate post-Gate-3 step.
