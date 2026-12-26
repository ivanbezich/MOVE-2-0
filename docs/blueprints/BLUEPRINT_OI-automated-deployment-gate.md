---
corestream_state:
  item_id: "OI-automated-deployment-gate"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "GATE_2_APPROVED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  research_ref: "workbench/active/RESEARCH_OI-automated-deployment-gate.md"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-automated-deployment-gate.md"
---

# Gate-2 Execution Blueprint — Automated Post-Build Deployment Gate & Impact Sweep

- **Source:** `OI-automated-deployment-gate` (Phase 1 CONCEIVE interview completed in-session on 2026-12-26 with Ivan; `DAVINCI` + `cap-devops-pod` + `cap-ai-systems-engineer` advising)
- **Target Repo & Mode:** `C:\src\move` (`standard`, `tier-0-public`)
- **Privacy Tier & Plane:** `tier-0-public` | `engine`
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + `DEC-06`) | Slice scopes mapped to `config/delegation-scopes.yaml` below
- **Fresh Phase-4 Reviewer (`DEC-06`):** Fresh independent session (`reviewer_session_id != builder_session_id`)
- **MVP Cutline:**
  - **In:** Declarative `config/dependency-map.yaml`, deterministic `scripts/deployment_gate.py` (contract check wrapper + manifest impact sweep + advisory derived scan + view freshness check with `--fix` + conditional live HTTP health probe + `--ack` path acknowledgement), opt-in hook wiring in `scripts/install_git_hooks.py`, `cap-devops-pod` Gate-C doc wiring, and unit/regression tests including a replay test against `41148c3`.
  - **Out:** Remote CI workflow deployment / `git push` (held under Red Line 4), unattended background daemons, cross-repo scanning into `tier-1-*` / `private-vault` repos, and Sync-Tower refactoring (`OI-sync-tower-refactoring` Gate 2 remains parked).
- **Live Callers / Operationalization (No Shelfware):**
  1. `scripts/install_git_hooks.py` — `pre-commit` calls advisory mode (`<2s`, warns only on downstream hits); `pre-push` calls blocking mode (`--mode pre-push`).
  2. `capabilities/skills/devops-pod/references/stage-handoff-contracts.md` — Gate C explicitly invokes `py -3 -B scripts/deployment_gate.py --mode gate3` (with `--require-live` when app/API/view/launcher files change).
  3. Direct CLI for agents & developers: `py -3 -B scripts/deployment_gate.py --mode <pre-commit|pre-push|gate3> [--base <REF>] [--head <REF>] [--fix] [--require-live] [--ack <PATH>...]`.

## Locked Phase 1 Decisions
1. **Enforcement posture:** Hard-fail at Gate-3 / `pre-push` on unreviewed downstream consumer hits; warn-only (`<2s` advisory) at `pre-commit`.
2. **Lineage map:** Hybrid — declarative YAML manifest (`config/dependency-map.yaml`) is authoritative for hard-fails; lightweight derived reference scan runs alongside as an advisory warning to catch unmapped consumers.
3. **Stale `continuity/views/`:** Fail by default in check/hook mode (read-only, side-effect-free); auto-recompile only with explicit `--fix`.
4. **Live HTTP health probe:** Conditional — hard-fail when app/API/view/launcher files change or `--require-live` is passed; skip with explicit notice otherwise.

## Exact File Touchlist
- `[CREATE]` `config/dependency-map.yaml` — Compact declarative producer→consumer lineage manifest (seeded from verified MOVE Common edges, including `41148c3` → `8be2c13` consumers and Sync-Tower API/view paths) plus `live_probe_paths` globs.
- `[CREATE]` `scripts/deployment_gate.py` — Single deterministic post-build gate CLI wrapping `verify_move_contracts.py --strict`, diff-based manifest impact sweep, advisory derived consumer scan, `compile_mission_control.py --verify` (auto-recompile on `--fix` only), and conditional HTTP health probe.
- `[CREATE]` `scripts/test_deployment_gate.py` — Deterministic unit/integration tests covering all 4 modes, `--ack` suppression, `--fix` view recompilation, conditional live probe (mocked HTTP), invalid manifest failure, and the `41148c3` regression replay (verifying the 4 missed consumers are flagged).
- `[EDIT]` `scripts/install_git_hooks.py` — Wire `deployment_gate.py` into `check_pre_commit` (advisory warning only, `<2s` safe) and `check_pre_push` (blocking manifest check, skipping live probe unless app files changed).
- `[EDIT]` `capabilities/skills/devops-pod/references/stage-handoff-contracts.md` — Reference `scripts/deployment_gate.py --mode gate3` as the deterministic Gate-C runner.
- `[EDIT]` `continuity/items/OI-automated-deployment-gate.yaml` — Transition phase/blueprint pointer only on Gate-2 approval (via `mission_control_transition.py`).

## Data Contracts / Interfaces

### 1. `config/dependency-map.yaml` Schema (v1.0)
```yaml
schema_version: "1.0"
live_probe:
  url: "http://127.0.0.1:8787/api/health"
  timeout_seconds: 3
  trigger_paths:
    - "apps/sync-tower/**"
    - "scripts/sync_tower.py"
    - "scripts/start_sync_tower.ps1"
edges:
  - id: "work-item-schema"
    producer_paths:
      - "config/schema/work-item.schema.json"
    keywords:
      - "domain_lead"
      - "execution_mode"
      - "collaboration"
    consumers:
      - path: "scripts/verify_move_contracts.py"
        reason: "Intake and contract validation"
      - path: "scripts/compile_mission_control.py"
        reason: "Snapshot compilation and schema validation"
      - path: "scripts/session_banner.py"
        reason: "Session routing banner reads domain_lead/execution_mode"
      - path: "scripts/mission_control_handoff.py"
        reason: "Handoff & quarantine seal execution_mode handling"
      - path: "config/schema/quarantine-seal.schema.json"
        reason: "Mirrors execution_mode enum values"
      - path: "capabilities/skills/harvest/SKILL.md"
        reason: "Harvest/intake alignment guidance"
      - path: "apps/sync-tower/backend/app/models.py"
        reason: "Sync-Tower API response model"
  - id: "mission-control-snapshot-schema"
    producer_paths:
      - "config/schema/mission-control-snapshot.schema.json"
      - "scripts/compile_mission_control.py"
    consumers:
      - path: "continuity/views/mission-control-snapshot.json"
        reason: "Compiled snapshot view (check with --verify)"
      - path: "scripts/session_banner.py"
        reason: "Reads compiled snapshot for ranked topics"
      - path: "apps/sync-tower/backend/app/models.py"
        reason: "Sync-Tower backend snapshot ingestion"
  - id: "delegation-scopes"
    producer_paths:
      - "config/delegation-scopes.yaml"
      - "config/schema/delegation-scopes.schema.json"
    consumers:
      - path: "scripts/mission_control_router.py"
        reason: "Loads abstract delegation scopes"
      - path: "scripts/verify_move_contracts.py"
        reason: "Validates Rule 5 / 009 key restrictions"
```

### 2. `scripts/deployment_gate.py` CLI Contract
- **Flags:**
  - `--root <PATH>` (default `.`)
  - `--map <PATH>` (default `config/dependency-map.yaml`)
  - `--mode {pre-commit,pre-push,gate3}` (default `gate3`)
  - `--base <REF>` / `--head <REF>` (optional explicit diff range; defaults to staged files for `pre-commit`, `@{u}..HEAD` or `HEAD~1..HEAD` for `pre-push`/`gate3`)
  - `--ack <PATH>` (repeatable; marks a manifest consumer as explicitly reviewed & intentionally unchanged for this run, printed in output for receipt auditability)
  - `--fix` (when stale `continuity/views/` is detected, runs `compile_mission_control.py --root <ROOT>` then re-verifies; without `--fix`, strictly read-only)
  - `--require-live` (force live HTTP health probe even when no `trigger_paths` changed)
  - `--skip-contracts` (used internally by `pre-commit` fast path to stay `<2s`; never allowed in `gate3`)
  - `--json` (optional machine-readable report for CI/receipts/Sync-Tower)
- **Exit codes:** `0` PASS (may include advisory warnings) · `1` FAIL (blocking contract, unreviewed manifest consumer, stale views without `--fix`, or failed required live health probe) · `2` INVALID_CONFIG (malformed YAML map or missing repo root).
- **Acknowledgement rule:** In `gate3` / `pre-push`, a manifest consumer is satisfied if it is **(a)** also modified in the same diff range, OR **(b)** passed via `--ack <path>`. In addition, `deployment_gate.py` supports reading `Ack-Consumer: <path>` trailers from the commit message when running under `pre-push` so acknowledged pushes don't require interactive flags.

## Slice Breakdown & Delegation Plan (`009`-compliant)
| Slice | Description | Delegation Scope (`config/delegation-scopes.yaml`) | Parallelizable |
| :--- | :--- | :--- | :--- |
| **S1** | Author `config/dependency-map.yaml` (seed verified edges + `live_probe`) | `drafting` | Yes (with S2 design review) |
| **S2** | Implement `scripts/deployment_gate.py` + `scripts/test_deployment_gate.py` (incl. `41148c3` replay test) | `coding` | No (depends on S1 schema) |
| **S3** | Wire `scripts/install_git_hooks.py` + `stage-handoff-contracts.md` | `coding` (bounded patch) | Yes (after S2 CLI flags locked) |
| **S4** | Smoke-test & fresh-context `DEC-06` Independent Implementation Review | Fresh reviewer session != builder | Sequential |

## Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)
1. `py -3 -B -m unittest scripts/test_deployment_gate.py scripts/test_git_hooks.py -v`
2. `py -3 -B scripts/deployment_gate.py --root . --mode gate3 --base 41148c3~1 --head 41148c3` *(must exit `1` and report the unupdated downstream consumers fixed in `8be2c13`)*
3. `py -3 -B scripts/deployment_gate.py --root . --mode gate3` *(against current working state)*
4. `py -3 -B scripts/verify_move_contracts.py --root . --strict`

## Rollback Plan
- Revert the single Phase-3 commit (`git revert <sha>`); uninstall hooks if enabled via `py -3 -B scripts/install_git_hooks.py --uninstall`. Zero schema or state migrations required.
- Note: `config/dependency-map.yaml` is additive and `scripts/deployment_gate.py` is read-only unless `--fix` is explicitly passed.
