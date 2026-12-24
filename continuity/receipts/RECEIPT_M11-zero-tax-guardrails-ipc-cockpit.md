---
receipt_id: "RECEIPT_M11-zero-tax-guardrails-ipc-cockpit"
task_id: "M11-zero-tax-guardrails-ipc-cockpit"
item_id: "M11-zero-tax-guardrails-ipc-cockpit"
phase: "EVOLVE"
subsystem: "COREpurify"
gate_status: "CLOSED"
status: "CLOSED"
privacy_tier: "tier-0-public"
builder_session_id: "S-014 (82e0355..6365560)"
reviewer_session_id: "2cf5e3f4-08af-44fb-b278-70e080deb818"
anchored_sha: "6365560"
harvest_status: "complete"
harvest_audit:
  skill_workflow: "Added R0 git hook installer (scripts/install_git_hooks.py), hardened verify_move_contracts.py --strict skill/quarantine checks, wired temp-holon smoke test into system-evaluator/SKILL.md (91 lines, <120-line budget), and adjusted security-audit/SKILL.md to match its flat upstream layout (deferred references/ + scripts/ move via legacy_layout)."
  prompt_pattern: "Enforced 5 Red Lines and <150-line entry SKILL.md budgets at pre-commit/pre-push and --strict contract verification; preserved 009-compliant execution_hints metadata across M11 work item and Sync-Tower UI."
  template_boilerplate: "Extended workspace.schema.json with optional engine_version and min_engine_version, created config/schema/upgrade-request.schema.json, added scripts/start_sync_tower.ps1 (+ start_visualizer.ps1 shim), and exposed GET /api/quarantine + Milestone/Quarantine UI in apps/sync-tower/."
  decision_lesson: "py -3 targets Python 3.14 on this Windows host (which lacks uvicorn/pytest), whereas python on PATH runs Python 3.13.9; scripts/start_sync_tower.ps1 currently hardcodes py -3 and has an unescaped $env:MOVE_ROOT inside double quotes (P1 runtime defect)."
  identity_context: "None in MOVE Common (tier-0-public hygiene preserved; profile_write: approval_required enforced by pre-commit hook and untouched)."
findings_vs_decisions:
  findings:
    - "5 Red Lines: PASS (zero secrets, zero LAW-05 private-vault remote push, zero silent profile/ writes, zero cross-workspace/privacy boundary violations, zero unapproved external spend or unattended code-edit daemons; 5 commits remain local-only ahead of origin/main)."
    - "Slice M11.0 (82e0355): PASS — registered M11-zero-tax-guardrails-ipc-cockpit.yaml and SPRINT-M11-guardrails-cockpit.yaml, archived OI-participant-onboarding and OI-topic-handoff-pilot with dec06_waiver and closure events, and updated current-state.yaml and pickup.yaml. (Non-blocking advisory: --pickup notes receipt_ref: null on the two archived items; prior G2 receipts are cited in summary.)"
    - "Slice M11.1 (af1cfb4): PASS with P2 blueprint deviation — install_git_hooks.py, test_git_hooks.py (5 tests), and verify_move_contracts.py --strict hardening (check_strict_skill_and_quarantine) work cleanly. P2 deviation: capabilities/skills/security-audit/ was kept in its flat upstream layout (with SKILL.md updated and 'security-audit' added to legacy_layout in verify_move_contracts.py) instead of moving guides into references/ and .cjs/subdirs into scripts/ per BLUEPRINT_M11 §§1/3/4; as a result, node --test capabilities/skills/security-audit/scripts/*.test.cjs matches 0 files."
    - "Slice M11.2 (c32d706): PASS — workspace.schema.json (engine_version, min_engine_version), provision_workspace.py (stamping + --check-compat), upgrade-request.schema.json, verify_move_contracts.py (Check 5 version compat + Check 12 IPC schema), and test_cross_holon_ipc.py."
    - "Slice M11.3 (d0c37e9): PASS on Sync-Tower backend/frontend (GET /api/quarantine, Milestone M10-M12 header, milestone_id/execution_mode/execution_hints.strength badges, Quarantine pending_audit panel, 12/12 pytest, frontend build), WITH P1 runtime defect in scripts/start_sync_tower.ps1: (1) line 32 hardcodes 'py -3 -B -m uvicorn ...' which fails with ModuleNotFoundError on Python 3.14 (uvicorn/fastapi are in python 3.13.9); (2) line 47 places $env:MOVE_ROOT='$RepoRoot' inside double quotes without escaping '$', causing parent-shell expansion to empty string and invalid child PowerShell syntax."
    - "Slice M11.4 (6365560): PASS — scripts/test_holon_lifecycle_smoke.py (non-destructive temp-dir Bootstrap -> Ongoing -> Upgrade smoke test) and capabilities/skills/system-evaluator/SKILL.md (91 lines, <120-line budget, wired into Station C)."
    - "Independent DEC-06 reviewer verdict: ACCEPT (CLOSED — Gate 4 Approved by Ivan after Option 1 launcher fix and security-audit flat-layout waiver)."
  approved_decisions:
    - "Ivan approved Gate 2 for BLUEPRINT_M11-zero-tax-guardrails-ipc-cockpit.md, authorized pushing 84fbfd5..790b20f, ruled to descope/archive OI-participant-onboarding and OI-topic-handoff-pilot, and named the UI MOVE Sync-Tower on 2026-12-22 (S-014)."
    - "Ivan approved Gate 4 and local closure for M11-zero-tax-guardrails-ipc-cockpit on 2026-12-22 (Option 1: fixed scripts/start_sync_tower.ps1, waived capabilities/skills/security-audit/ flat-layout deviation, remote push held)."
  open_items:
    - "continuity/quarantine/S-014.json remains pending_audit for asynchronous cap-harvest."
    - "Holds remain active on unapproved external spending, unauthorized remote git push (6 commits 82e0355..HEAD ahead of origin/main), and unattended code-edit daemons."
  permitted_next:
    - "Plan and execute M12 (docs/ROADMAP.md) or run asynchronous cap-harvest against continuity/quarantine/S-014.json."
    - "Push local M11 commits via scriba only when Ivan authorizes a remote push."
lessons_learned: "Windows multi-Python environments require interpreter capability probing in launcher scripts rather than hardcoding py -3, and PowerShell child-command strings inside double quotes must escape $env: variables."
reviewed_at: "2026-12-22T22:47:00-06:00"
closed_at: "2026-12-22T22:50:00-06:00"
---

# Gate-4 Receipt — `M11-zero-tax-guardrails-ipc-cockpit`

## DEC-06 Independent Review Verdict: `ACCEPT` (`CLOSED` — Gate 4 Approved by Ivan)

- **Blueprint:** [BLUEPRINT_M11-zero-tax-guardrails-ipc-cockpit.md](../../docs/blueprints/BLUEPRINT_M11-zero-tax-guardrails-ipc-cockpit.md)
- **Builder Session:** `S-014` (`82e0355..6365560`)
- **Fresh Reviewer Session:** `2cf5e3f4-08af-44fb-b278-70e080deb818`

### Verified Scope (`82e0355..6365560`)
1. **Slice `M11.0` (`82e0355`) — Kickoff, Active Sprint & Halted-Item Disposition:** `PASS`
   - Registered `continuity/items/M11-zero-tax-guardrails-ipc-cockpit.yaml` and `continuity/sprints/SPRINT-M11-guardrails-cockpit.yaml`.
   - Archived `OI-participant-onboarding` and `OI-topic-handoff-pilot` (`lane: done`, `gate_status: CLOSED`, `dec06_waiver`, closure events in `continuity/events.jsonl`), and updated `continuity/current-state.yaml` and `continuity/pickup.yaml`.
2. **Slice `M11.1` (`af1cfb4`) — Zero-Tax `R0` Hooks, Verifier `--strict` & `security-audit`:** `PASS` *(with P2 Blueprint Deviation)*
   - `scripts/install_git_hooks.py` (`--dry-run`, `--uninstall`, `<2s` secret scan, `LAW-05` `private-vault` push ban, `profile/` guard, `<150`-line entry `SKILL.md` budget) and `scripts/test_git_hooks.py` (5 tests) pass.
   - `scripts/verify_move_contracts.py` `--strict` enforces `check_strict_skill_and_quarantine`.
   - **P2 Deviation:** `capabilities/skills/security-audit/` was kept in its flat upstream layout (with `SKILL.md` updated and `"security-audit"` added to `legacy_layout` in `verify_move_contracts.py`) rather than moving guides into `references/` and `.cjs`/subdirs into `scripts/` per `BLUEPRINT_M11` §§1/3/4.
3. **Slice `M11.2` (`c32d706`) — Cross-Holon Versioning & IPC Schema:** `PASS`
   - `config/schema/workspace.schema.json` extended with optional `engine_version` and `min_engine_version`.
   - `scripts/provision_workspace.py` stamps `engine_version` and implements `--check-compat`.
   - `config/schema/upgrade-request.schema.json`, `scripts/verify_move_contracts.py` (Check 5 version compat + Check 12 IPC schema), and `scripts/test_cross_holon_ipc.py` pass.
4. **Slice `M11.3` (`d0c37e9`) — Sync-Tower Cockpit & 1-Command Launcher:** `PASS` *(with P1 Launcher Runtime Defect)*
   - `apps/sync-tower/` backend (`GET /api/quarantine`, `QuarantineResponse`, `SprintSummary.milestone_id`) and frontend (`MOVE 2.1 Sync-Tower`, Milestone `M10–M12` progress header, `milestone_id`/`execution_mode`/`execution_hints.strength` badges, Quarantine `pending_audit` panel) pass `pytest` (`12/12`) and `npm run build`.
   - **P1 Runtime Defect (`scripts/start_sync_tower.ps1`):** Line 32 hardcodes `py -3 -B -m uvicorn ...` (fails with `ModuleNotFoundError: No module named 'uvicorn'` on Python 3.14; `uvicorn`/`fastapi` are installed in `python` 3.13.9), and line 47 puts `$env:MOVE_ROOT='$RepoRoot'` inside double quotes without escaping `$` (expands to `='C:\src\move'` in the child PowerShell command).
5. **Slice `M11.4` (`6365560`) — Temp-Holon Smoke Test & System Evaluator:** `PASS`
   - `scripts/test_holon_lifecycle_smoke.py` runs non-destructive `Bootstrap -> Ongoing -> Upgrade` lifecycle verification.
   - `capabilities/skills/system-evaluator/SKILL.md` (91 lines, `<120`-line budget) wires the smoke test into Station C.

### Deterministic `R0` Verification Suite
- `py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --pickup` — `PASS` (`6365560`, saved snapshot matches local inputs, 1 `pending_audit` seal `S-014`)
- `py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --verify` — `MISSION CONTROL VERIFY PASSED`
- `py -3 -B -m unittest discover -s scripts -p "test_*.py"` — `155/155 OK`
- `pytest apps/sync-tower/backend/tests` — `12/12 passed` *(Python 3.13.9; `py -3` targets Python 3.14 without `pytest`/`uvicorn`)*
- `npm --prefix apps/sync-tower/frontend run build` — `PASS` (`tsc -b && vite build`)
- `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict` — `MOVE CONTRACT VERIFICATION PASSED (strict=True)`
- `node --test capabilities/skills/security-audit/scripts/*.test.cjs` — `N/A` *(0 files matched due to P2 flat-layout deviation)*
