# MOVE 2.0 Knowledge & Reference Library Map

> **Privacy Tier:** `tier-0-public` (zero literal Drive folder IDs or secrets; use `${VAR_NAME}` placeholders only per `LAW-06`).

## Official Reference Locations

| Layer | Folder / File | Privacy Tier | Binding / Placeholder | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **MOVE Git (unvetted)** | `docs/reference/` | `tier-0-public` | Git SoT | Markdown reference drops (e.g., `intake-2026-12/`). Not canon until promoted. |
| **MOVE GALILEO Index** | `docs/knowledge/galileo-index.json` | `tier-0-public` | Git SoT | Deterministic citation & asset index managed via `scripts/galileo_index.py`. |
| **Google Drive (`raw staging`)** | `00_MOVE_Engine/00_Raw_Staging/` | Unvetted (pre-`R0`) | *(none — human-only)* | Rough, unstamped drafts (`RAW-YYYY-MM-DD-<slug>`). Not scanned by `move_ai_bus.py` and **never** indexed by `cap-galileo`. Sanitize, convert to `.md`, stamp with `ai_bus_stamp:`, route to `01_AI_Bus/03_Inbox/` or `02_Personal_Private/01_Personal_Intake/`, and archive the raw original in `09_Archive/`. |
| **Google Drive (`tier-0-public`)** | `00_MOVE_Engine/04_Reference_Library/` | `tier-0-public` | `${MOVE_PERSONAL_GDRIVE_TIER0_FOLDER_ID}` | Designated public technical/reference library (GALILEO-only `cap-galileo` for vetted promotions; replaces ad-hoc `10_Personal_Intelligence/11_Reference_Library/`). Indexed by immutable `drive_file_id` in `galileo-index.json`. |
| **Google Drive (`tier-1`)** | `00_MOVE_Engine/02_Personal_Private/02_Reference_Library/` | `tier-1-personal-private` | `${MOVE_PERSONAL_GDRIVE_TIER1_FOLDER_ID}` | Designated personal/private research library (GALILEO-only `cap-galileo` for vetted promotions; strictly separated from `04_Reference_Library/`). Never indexed in `docs/knowledge/galileo-index.json`; belongs only in `<user-workspace>/workbench/active/galileo-index.json`. |

## Hygiene Rules
- Keep rough, unvetted drafts out of both GALILEO-only Reference Libraries (`04_Reference_Library/` and `02_Personal_Private/02_Reference_Library/`) and out of both stamped intake inboxes — stage them in `00_MOVE_Engine/00_Raw_Staging/`.
- Do **not** bind `00_MOVE_Engine/MOVE-Assets/` as a `tier-0-public` reference library while it contains operational/credential files.
- Keep `tier-1-personal-private` intake drops inside `00_MOVE_Engine/02_Personal_Private/01_Personal_Intake/`.
- Manage index updates strictly via `python C:\src\move\scripts\galileo_index.py` and validate with `verify_move_contracts.py --strict`.
