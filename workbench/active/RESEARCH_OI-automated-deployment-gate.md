---
item_id: "OI-automated-deployment-gate"
phase: "ORGANIZE"
date: "2026-12-26"
privacy_tier: "tier-0-public"
sources_type: "external-web + local-repo-baseline"
---

# Rule 12 Research Note — Automated Post-Build Deployment Gate & Impact Sweep

## 1. Local Baseline Evidence (Verified)
- **Reproducible failure case (`41148c3` → `8be2c13`):**
  - `41148c3` modified `config/schema/work-item.schema.json` and `scripts/verify_move_contracts.py` to enforce `domain_lead` and `execution_mode: collaboration`.
  - Downstream drift was caught only manually in `8be2c13`: `scripts/session_banner.py`, `scripts/mission_control_handoff.py`, `config/schema/quarantine-seal.schema.json`, and `capabilities/skills/harvest/SKILL.md`.
- **Reusable repo assets (`scripts/`):**
  - `scripts/verify_move_contracts.py` — Checks 1–12 + Rule 12 research gate + strict skill/quarantine checks.
  - `scripts/install_git_hooks.py` — Opt-in local `<2s` `pre-commit` / `pre-push` hook installer (`MOVE-MANAGED-HOOK` marker). Currently checks `profile_write`, secrets, and `SKILL.md` line budget in `pre-commit`, and `LAW-05` private-vault ban + remote URL credentials in `pre-push`.
  - `scripts/compile_mission_control.py` — Compiles `continuity/items/*.yaml` into `continuity/views/` (`mission-control-snapshot.json`, `board.md`) and exposes `--verify`.
  - `scripts/sync_tower.py` — Local Sync-Tower launcher/manager (`http://127.0.0.1:8787`).

## 2. External Current-Practice Findings (2025–2026)
1. **Pre-commit vs. Pre-push vs. CI boundary:**
   - Pre-commit hooks operate only on staged files and must stay under `~2–3s`; running cross-package contract/impact checks there breaks WIP commits and drives `--no-verify` bypass fatigue.
   - Pre-push hooks operate on the branch diff against base (`@{u}` or `HEAD~1`) with a `~10–15s` budget — the right local hard-fail point for scoped downstream impact and consumer contract checks.
   - Remote CI remains the unbypassable server-side safety net when remote push is enabled (note: remote `git push` is currently held under Red Line 4).
2. **Declarative YAML Dependency Map:**
   - A root-level declarative YAML manifest mapping glob-based producer paths to downstream consumer paths and targeted validation checks eliminates tribal knowledge and keeps false positives low.
   - Pairing a declarative manifest (hard-fail) with a lightweight derived reference scan (advisory warning) catches newly added unmapped consumers without turning noisy grep hits into broken builds.
3. **12-Month Stress Test:**
   - As MOVE adds more sibling holons, schemas, and Sync-Tower endpoints, keeping the gate pure Python stdlib + PyYAML (already used by `install_git_hooks.py` and `verify_move_contracts.py`) avoids Node/Lefthook/Nx tool-chain drift on Windows/macOS/Linux.
   - Supporting an explicit `--fix` flag for stale compiled views keeps verification hooks strictly side-effect-free while preserving 1-command developer ergonomics.

## 3. Spike Status
- `SPIKE PENDING FOR PHASE 3`: Bounded live test against the `41148c3` diff fixture (verifying that `deployment_gate.py --base 41148c3~1 --head 41148c3 --mode gate3` catches the exact 4 missed downstream consumers from `8be2c13`) is included as a mandatory Phase 3 TDD/smoke-test invariant.

## 4. Sources Consulted
- Web search: `changed-file downstream impact analysis declarative dependency map YAML pre-push gate 2025 2026`
- Web search: `schema drift consumer contract check monorepo pre-commit vs pre-push best practices`
- Local Git history: `41148c3`, `8be2c13`, `scripts/verify_move_contracts.py`, `scripts/install_git_hooks.py`, `scripts/compile_mission_control.py`
