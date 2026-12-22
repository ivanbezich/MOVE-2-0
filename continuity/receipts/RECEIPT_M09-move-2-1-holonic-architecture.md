---
receipt_id: RECEIPT_M09-move-2-1-holonic-architecture
task_id: M09-move-2-1-holonic-architecture
status: CLOSED
phase: EVOLVE
subsystem: COREpurify
gate_status: CLOSED
privacy_tier: tier-0-public
builder_session_id: 592b772d-0290-4615-9e5b-80a7ea63d8be
reviewer_session_id: de039d40-6198-4e17-9fed-83d26e6763b0
harvest_status: complete
lessons_learned:
  - Replace turn-by-turn micro-approvals with On-the-Loop Risk-Based Autonomy (stop only at the 5 Red Lines) to prevent OWASP ASI09 approval fatigue while preserving LAW-01 final Gate-4 authority.
  - Separate engine_root (C:/src/move) from active workspace_root in Mission Control scripts and Visualizer services so sibling project and org repos never duplicate scripts/ or config/schema/.
  - Enforce LAW-06 descriptor_dir path checks (blocking paths inside MOVE_ROOT) so non-public project descriptors remain inside private user workspaces and never leak into tier-0-public MOVE Common.
  - Recompile git-ignored continuity/views/ after git commit so anchored_sha in mission-control-snapshot.json matches HEAD on --verify.
harvest_audit:
  skill_workflow: Upgraded cap-davinci (v0.3.0, 68 lines) to autonomous Middleware Captain (5 Red Lines, 3 Core Leads, Skill-Mount-First 90%, Depth-1 subagents 10%, A2A holon handoffs) and added cap-subsystem-manager (v0.1.0, 46 lines).
  prompt_pattern: Enforced <150 lines progressive-disclosure entry cap on Core Lead skills and untrusted-input data-only boundary (OWASP ASI01).
  template_boilerplate: Added workspaces/_template/SUBSYSTEM_MANAGER.md and extended workspace.schema.json + provision_workspace.py with --type project and --descriptor-dir.
  decision_lesson: Keep single-write-master continuity/items/*.yaml + events.jsonl and derive Dual-Lens Ops/Command Center and Gates views in apps/visualizer/ without parallel STATE.yaml or GATES.json files.
  identity_context: None in MOVE Common (tier-0-public hygiene verified; private project descriptors stay inside user workspaces).
findings_vs_decisions:
  findings:
    - Live audit caught 4 usability cracks: opusmorph.yaml tier drift, escaped receipt frontmatter, stale snapshot anchored_sha, and visualizer coupling move_root == engine_root (2/10 backend tests failing).
    - Fresh DEC-06 reviewer caught 5 edge cases on pass 1 (test fixture name scrub, dynamic SSE workspace tracking, DraftReviewPanel key remount, descriptor_dir inside MOVE_ROOT bypass, modal reset); all 5 were fixed and re-verified.
  approved_decisions:
    - Ivan approved MOVE 2.1 (M09-move-2-1-holonic-architecture) at Gate 4 for local commit on 2026-12-21, deferring OPUSMORPH provisioning while onboarding personal projects first.
  open_items:
    - OPUSMORPH provisioning (OI-future-repos) and OI-participant-onboarding remain parked pending separate mandates.
  permitted_next:
    - Provision isolated personal project workspaces via scripts/provision_workspace.py --type project --descriptor-dir C:/src/users/ivan-bezich/workbench/projects and operate via MOVE 2.1 Dual-Lens Visualizer and Subsystem Managers.
created_at: "2026-12-21T23:49:00Z"
---

# Gate 4 Closure Receipt — `M09-move-2-1-holonic-architecture` (`MOVE 2.1`)

`[COREpurify | EVOLVE | Gate 4]`

## Summary of Delivered Artifacts
1. **Canonical Architecture:** `docs/architecture/MOVE_2_1_HOLONIC_ARCHITECTURE.md` (`v2.1.0`, `tier-0-public`).
2. **Capabilities (`37` active in `capabilities/registry.yaml`):**
   - `capabilities/skills/davinci/SKILL.md` (`v0.3.0`, 68 lines) — Autonomous Middleware Captain, 5 Red Lines, 3 Core Leads, Skill-Mount-First + Depth-1 ephemeral workers.
   - `capabilities/skills/subsystem-manager/SKILL.md` (`v0.1.0`, 46 lines) + `workspaces/_template/SUBSYSTEM_MANAGER.md` — Milestone-2 Ongoing Holon Captain.
3. **Engine & Schema Upgrades:**
   - `config/schema/workspace.schema.json` + `scripts/provision_workspace.py` (`--type project`, `--descriptor-dir`, `LAW-06` `MOVE_ROOT` leak guard, automatic initial Mission Control compile).
   - `scripts/compile_mission_control.py` & `scripts/mc_transition.py` (`_resolve_schema_dir` engine fallback for sibling repos).
   - `workspaces/descriptors/opusmorph.yaml` fixed to `tier-1-org-private` (provisioning deferred).
4. **Dual-Lens Visualizer (`apps/visualizer/`):**
   - Decoupled `engine_root` from `move_root`, added `WorkspaceService` (`GET /api/workspaces`, `POST /api/workspaces/select`), dynamic `SseService` workspace tracking, **Ops Lens** vs. **Command Center** toggle, *Live Runtime vs. Backlog* / *Sprint* swimlanes, 1-click `Ready` dispatch, and derived **Gates** tab (`GatesPanel.tsx`).

## Verification & `DEC-06` Audit
- `verify_move_contracts.py --strict`: `PASSED`
- `compile_mission_control.py --verify`: `PASSED`
- `pytest scripts`: `110 / 110 passed`
- `pytest apps/visualizer/backend`: `11 / 11 passed`
- `apps/visualizer/frontend` (`tsc -b && vite build`): `PASSED`
- **DEC-06 Separation:** Builder `592b772d-0290-4615-9e5b-80a7ea63d8be` != Independent Reviewer `de039d40-6198-4e17-9fed-83d26e6763b0` (`ACCEPT`).
