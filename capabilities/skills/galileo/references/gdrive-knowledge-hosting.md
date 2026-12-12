# GALILEO Reference — Google Drive Knowledge Hosting & External Source Rules

## 1. Workspace-Scoped Drive Folder & Tier Designation

Builds on the `MOVE ECOSYSTEM/MOVE-Assets` convention with strict privacy tier separation:

- **`tier-0-public` Drive Folder (`${..._TIER0_FOLDER_ID}`):**
  - Public/shareable reference PDFs, specs, and sanitized assets safe to cite in `C:\src\move\docs\knowledge\galileo-index.json`.
- **`tier-1-personal-private` Drive Folder (`${..._TIER1_FOLDER_ID}`):**
  - Personal/client/org PDFs and private research assets.
  - **Strictly barred** from `C:\src\move\docs\knowledge\galileo-index.json` and from AutoClaw or free/logging endpoints.

## 2. Zero Private IDs in Git

- `C:\src\move\` stores **only** `${VAR_NAME}` placeholders in `workspaces/_template/workspace.yaml` and `workspaces/descriptors/*.yaml` (validated by pattern `^\$\{[A-Z0-9_]+\}$`).
- Template placeholders: `${MOVE_GDRIVE_TIER0_FOLDER_ID}` and `${MOVE_GDRIVE_TIER1_FOLDER_ID}`.
- Personal workspace descriptor placeholders (`workspaces/descriptors/ivan-bezich.yaml`): `${MOVE_PERSONAL_GDRIVE_TIER0_FOLDER_ID}` and `${MOVE_PERSONAL_GDRIVE_TIER1_FOLDER_ID}`.
- Actual Drive folder IDs resolve at runtime from the active workspace's `${MOVE_PERSONAL_ENV_PATH}` or sibling local `workspace.yaml`.

## 3. `gdrive` CLI Safety Boundaries

- **Default (`gdrive readonly`):** Always default to read-only operations (`ls`, `info`, `search`, `download`).
- **Mutation (`gdrive mutate`):** `upload` and `cp` are permitted **only** under `file_approved_finding` when Ivan has explicitly authorized filing an approved PDF into the designated tier folder.
- **Verification:** After any `file_approved_finding` upload, verify retrieval with `gdrive readonly info <file_id>` before indexing.

## 4. Source-Type Indexing Rules (`knowledge-index.schema.json`)

- **`gdrive_file`:**
  - Requires non-empty immutable `drive_file_id` and `drive_folder_tier` (`tier-0-public` or `tier-1-personal-private`).
  - Never index a Drive file by mutable folder path alone.
- **`web_reference`:**
  - Requires canonical `url` (`https://...`), `accessed_date` (ISO-8601), `verified_excerpt` (non-empty), `privacy_tier`, and `status`.
- **`repo_doc`:**
  - Requires `repo_path` (relative path within the authorized repository).
- **Tier Isolation:**
  - `privacy_tier` of every entry must not exceed the index's `index_privacy_tier`. Any `tier-1-personal-private` entry in a `tier-0-public` index is rejected by schema, `galileo_index.py`, and `verify_move_contracts.py --strict`.
