---
name: ai-bus-refresh
capability_id: cap-ai-bus-refresh
description: Refresh MOVE and Personal AI Bus charters to Google Drive on demand.
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: ai-bus
privacy_tier: tier-0-public
dependencies: "gdrive CLI on PATH; env var MOVE_AI_BUS_TIER0_FOLDER_ID set"
maturity: active
provenance:
  created_by: ivan-bech
  created_at: "2026-12-23"
  source_agent: hermes-agent
  source_tool: skill_manage
  context: ai-bus-projection
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bech
  - antigravity
tags: ['ai-bus-refresh', 'ai-bus', 'project', 'projection', 'move']
related_skills: ['workspace-resource-query', 'session-reconcile-sync']
---

# MOVE AI Bus On-Demand Refresh

> **I/O Signature:**
> - **Input:** Local charter SoT (`docs/ai-bus/BUS_AGENTS.md` for `tier-0-public`; read-only `<user-workspace>/profile/` for `tier-1-personal-private`) + Drive folder env var.
> - **Output:** One-way projected `AGENTS.md` + digests on Google Drive (`00_MOVE_Engine/01_AI_Bus/` or `02_Personal_Private/`).
> - **Hard Stop:** Abort with zero writes if `gdrive` is missing (code 2), if Tier-2 secrets are found, or if requested to treat Drive edits as SoT.
> - **Verify:** Run `--dry-run` first; confirm exit code `0`, clean secret/privacy scan, and `01_Personal_Intake/` untouched.

Refresh the MOVE AI Bus (tier-0-public) and Personal AI Bus (tier-1-personal-private)
charters and digests from their local Git sources of truth to Google Drive on demand.
Use this whenever you edit a Source of Truth file and want web AI participants to see
the latest version.

## The Two AI Buses

| Bus | Privacy Tier | Local Source | Drive Destination |
|-----|-------------|--------------|-------------------|
| MOVE AI Bus | `tier-0-public` | `C:\src\move\docs\ai-bus\BUS_AGENTS.md` | `00_MOVE_Engine\01_AI_Bus\` |
| Personal AI Bus | `tier-1-personal-private` | `<user-workspace>/profile/` (read-only scan) | `<personal-drive>/00_MOVE_Engine/02_Personal_Private/` |

## When to Use

- After editing `docs/ai-bus/BUS_AGENTS.md` (MOVE charter)
- After editing files under `<user-workspace>/profile/` (Personal charter inputs)
- Before starting a fresh Gemini Web session on a MOVE topic (so Turn-1 sees the
  latest posture block and digests)
- Any time you want either Drive projection to match its local master

## Prerequisites

**MOVE AI Bus (tier-0):**
1. The `gdrive` CLI must be installed and on your PATH (`which gdrive` returns a path).
2. Env var `MOVE_AI_BUS_TIER0_FOLDER_ID` must be set (it is).
3. Workspace descriptor `workspaces/descriptors/ivan-bezich.yaml` must exist (it does).

**Personal AI Bus (tier-1):**
1. Python available to run `project_personal_ai_bus.py`.
2. Env var `PERSONAL_BUS_DRIVE_FOLDER_ID` set, or the script default folder ID is used.
3. Target output dir defaults to `G:\My Drive\00_MOVE_Engine\02_Personal_Private\`.

## The Action Calls

### MOVE AI Bus (tier-0-public)

**Windows (PowerShell / git-bash):**

```powershell
py -3 -B scripts\ai_bus.py project --workspace-descriptor workspaces\descriptors\ivan-bezich.yaml --transport gdrive
```

**Elsewhere (Linux / macOS):**

```bash
python3 -B scripts/ai_bus.py project --workspace-descriptor workspaces/descriptors/ivan-bezich.yaml --transport gdrive
```

### Personal AI Bus (tier-1-personal-private)

**From `<user-workspace>/staging/active/`:**

```powershell
python project_personal_ai_bus.py
```

**Validate without writing (dry-run):**

```powershell
python project_personal_ai_bus.py --dry-run
```

**Override the Drive folder ID:**

```powershell
python project_personal_ai_bus.py --drive-folder-id <IMMUTABLE_DRIVE_FOLDER_ID>
```

### Validate MOVE bus without uploading (recommended first)

```powershell
py -3 -B scripts\ai_bus.py project --workspace-descriptor workspaces\descriptors\ivan-bezich.yaml --transport gdrive --dry-run
```

## What It Does

### MOVE AI Bus (tier-0)
1. Reads `docs/ai-bus/BUS_AGENTS.md` (the canonical charter you edited)
2. Builds `01_Digests/MOVE_CORE_DIGEST.md` and `01_Digests/MISSION_CONTROL_SUMMARY.md`
3. Scans all four files for Tier-0 outbound violations (secrets, executables, elevated-privacy data)
4. Uploads/updates `AGENTS.md`, both digests, and `02_Outbox/_INDEX.md` to the Tier-0 Google Drive bus folder

### Personal AI Bus (tier-1)
1. Scans `<user-workspace>/profile/` read-only (zero writes to `profile/`)
2. Runs Tier-2 secret scanning; aborts if any secrets found
3. Soft-redacts identifiers/PII (emails, IPs, UUIDs, GCP project IDs, CF tunnel prefixes)
4. Generates `AGENTS.md` and `01_Digests/PERSONAL_DIGEST.md`
5. Post-build verifies outputs for remaining sensitive matches
6. Writes `AGENTS.md` and `PERSONAL_DIGEST.md` to the Drive output dir; preserves `01_Personal_Intake/` untouched

## One-Way Rule

Both projections are **one-way: local → Drive only**.

- **MOVE:** Never edit `00_MOVE_Engine/01_AI_Bus/AGENTS.md` directly on Google Drive, and never create a second `AGENTS.md` in `01_AI_Bus/`. All charter changes originate locally in `docs/ai-bus/BUS_AGENTS.md`.
- **Personal:** Edits made directly on Drive are overwritten on future projections and never read back into `profile/` as rules.

## Guardrails

- **Tier boundaries:** MOVE bus is strictly `tier-0-public` — no personal profiles, private client data, billing IDs, `.env` values, API keys, tokens, or private keys. Personal bus is `tier-1-personal-private` — trusted paid/ZDR or local AI participants only; no free cloud endpoints that log or train.
- **Privacy routing:** The active harness decides model routing. MOVE prescribes no model, provider, or `config/routing.yaml`.
- **Blocked on missing transport:** If `gdrive` is not on PATH, the MOVE command exits with code 2 and nothing is uploaded. If Tier-2 secrets are found in `profile/`, the Personal bus aborts and writes zero files.
- **Tier-2 secret hygiene:** Secrets are never stored in Git or `workspace.yaml`. Use `${VAR_NAME}` placeholders only.

## Integration Notes

Run the MOVE bus refresh after any edit to `docs/ai-bus/BUS_AGENTS.md` and before asking a web AI participant to wake up on a MOVE topic, so their Turn-1 boot reads the live Source of Truth rather than a stale Drive projection.

Run the Personal bus refresh after editing files under `<user-workspace>/profile/` and before asking a trusted AI participant to work on personal topics.
