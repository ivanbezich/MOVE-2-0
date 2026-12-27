# Project Onboarding Protocol v0.1

**Provisional · MOVE Common · tier-0-public**

## Purpose

Every new project onboarded to MOVE follows a gated sequence: CONCEIVE → ORGANIZE → RENDER → EVOLVE (C.O.R.E. lifecycle). No workspace is provisioned, no repository created, and no build starts before Gate-1 concept approval. DAVINCI leads as MOVE 2.1 Middleware Captain.

## Steps

### 1. Summon DAVINCI
Before any project work, invoke DAVINCI as the onboarding lead. DAVINCI owns concept framing, gate decisions, and reviewer separation (Independent Implementation Review (DEC-06): `builder_session_id != reviewer_session_id`).

### 2. Declare execution_mode
- **fast-track:** Localized ≤ 5-file, reversible patch touching zero 5 Red Lines. Needs deterministic script-tier (R0) verification + `dec06_waiver`; no Gate-2 blueprint.
- **governed:** All architectural, multi-file, or Red-Line work. Follows the 5 Red Lines and macro-gates.

### 3. CONCEIVE — Gate 1 (concept approval only)
Frame the problem, define scope, and identify the privacy tier. Gate 1 approves the concept only. It does **not** authorize blueprint build or repo creation.

### 4. ORGANIZE — Gate 2 (execution blueprint)
Produce `BLUEPRINT_<id>-<slug>.md` in the project's `docs/blueprints/`. Gate 2 approves the blueprint. Required before creating any sibling workspace repo.

### 5. RENDER — provision workspace
Run `scripts/provision_workspace.py --type project ...` with `--descriptor-dir` outside MOVE Common for tier-1-private projects (Data Classification & Per-Plane Isolation (LAW-06)). Independent sibling repository under `C:\src\` with zero nested `.git`. `profile_write: approval_required`, `workbench_write: autonomous`. Secrets as `${VAR_NAME}` placeholders only.

### 6. EVOLVE — Gate 3/4 (verification & closeout)
Run `verify_move_contracts.py --strict` and `compile_mission_control.py --verify`. Fresh-session continuation check (M2-4a) in a separate reviewer context. Gate 4 approves release/promotion to authoritative status.

## Red Lines (never cross without new authorization)
- No `profile/` writes without explicit Ivan approval.
- No tier-1-personal-private data to AutoClaw or free/logging endpoints.
- No `personal-intelligence` dependency or `config/routing.yaml` in MOVE Common.
- No unapproved external spend, remote git push, or unattended code-edit daemons.

## Anti-example — gmail-organize test (do not repeat)
- Provisioned before Gate-1 concept approval.
- Did not summon DAVINCI.
- Did not declare `execution_mode`.
- Skipped the gated sequence.

Follow this protocol instead.
