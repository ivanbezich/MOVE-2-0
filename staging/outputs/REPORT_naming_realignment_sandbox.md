# MOVE Whole-System Naming Realignment — Overnight Sandbox Report (Waves 0–8 Complete)

**Date:** 2026-12-25  
**Scope:** Full Realignment (Waves 0–8: all legacy clutter, `naming-assurance-v2` suffixes, `mc_*` / `docs_staleness` / `move_ai_bus` scripts with compatibility shims, all 20 non-branded skills including `core-*`, plus a plain-language governance glossary). Branded holons (`davinci`, `galileo`, `scriba`, `folio`, `seed`) and historical `continuity/receipts/` & `HANDOFF_S-*` remain untouched.  
**Sandbox Worktree:** `c:\src\move\.worktrees\naming-realignment`  
**Sandbox Branch:** `sandbox/internal-naming-realignment` (branched from `f5fd270`)  
**Main Checkout (`c:\src\move`):** Untouched (`0` tracked files modified by this run; `0` pushes; `0` sibling workspace edits)

---

## 1. Wave-by-Wave Execution & Verification

| Wave | Commit SHA | Summary | Verification |
|---|---|---|---|
| **Baseline** | `f5fd270` | Created isolated worktree & verified green starting point | `verify_move_contracts.py --strict` PASS, `compile_mission_control.py --verify` PASS, `282/282` `unittest` PASS |
| **Wave 0** | `1af45b5` | 144-file artifact inventory (`naming_realignment_inventory.json`), Kaggle GPU `qwen3:8b` audit (`naming_realignment_ollama_audit.md`), seeded `governance/internal-naming-history.yaml` | Committed cleanly |
| **Wave 1** | `a651fa6` | Removed obsolete `scripts/start_visualizer.ps1`; archived 13 superseded workshop/pilot scripts + tests into `scripts/archive/` (`14` entries) | `verify_move_contracts.py --strict --naming-report` PASS, `compile_mission_control.py --verify` PASS, `212/212` `unittest` PASS |
| **Wave 2** | *(Folded into Wave 5)* | `naming-assurance-v2` initially held for v1 replay, then cleanly resolved in Wave 5 | Resolved in Wave 5 |
| **Wave 3** | `09b80fd` | Renamed 8 `scripts/mc_*.py` → `scripts/mission_control_*.py` (with thin compatibility shims at `scripts/mc_*.py`) + 6 `test_mc_*.py` → `test_mission_control_*.py`; updated 31 active files + `conftest.py` (`14` entries) | `verify_move_contracts.py --strict --naming-report` PASS, `compile_mission_control.py --verify` PASS, `mc_transition.py --help` shim PASS, `12/12` Sync-Tower `pytest` PASS, `212/212` `unittest` PASS |
| **Wave 4** | `90d75f5` | Renamed 8 non-`core` skills across 25 files + `capabilities/registry.yaml` (`8` entries) | `verify_move_contracts.py --strict --naming-report` PASS, `compile_mission_control.py --verify` PASS, `12/12` Sync-Tower `pytest` PASS, `212/212` `unittest` PASS |
| **Wave 5** | `1bb4fcf` | Renamed `docs_staleness.py` → `docs_staleness_checker.py` & `move_ai_bus.py` → `ai_bus.py` (with thin shims + updated tests); archived v1 naming-assurance into `scripts/archive/` & `config/schema/archive/` and promoted v2 to version-free `evaluate_naming_assurance.py` / `naming-assurance.schema.json` (`8` entries) | `verify_move_contracts.py --strict --naming-report` PASS, `compile_mission_control.py --verify` PASS, shims PASS, `12/12` Sync-Tower `pytest` PASS, `200/200` `unittest` PASS |
| **Wave 6** | `1cbca16` | Renamed remaining 4 non-`core` skills: `hermes-reconcile-sync` → `session-reconcile-sync`, `grill-me` → `decision-interview`, `start-session` → `session-start`, `devops` → `deployment-operations` (`4` entries) | `verify_move_contracts.py --strict --naming-report` PASS, `test_holon_inheritance.py` PASS |
| **Wave 7** | `493bc62` | Renamed all 8 `core-*` lifecycle skills to plain-English functional slugs (`lifecycle-gate-router`, `concept-ideation`, `execution-blueprint-planner`, `implementation-guard`, `systematic-debugging`, `test-driven-development`, `completion-verifier`, `git-worktree-isolation`) across 41 files (`8` entries) | `verify_move_contracts.py --strict --naming-report` PASS |
| **Wave 8** | `90adc0d` | Added `governance/plain-language-glossary.yaml` mapping governance codes (`DEC-06`, `LAW-01..06`, `006`, `007`, `009`, `R0-R4`, `OI-*`, `CORE*`) to plain-English equivalents; aligned `AGENTS.md` to `independent implementation reviewer (DEC-06)` | **Final Gate:** `verify_move_contracts.py --strict --naming-report` PASS, `compile_mission_control.py --verify` PASS, `12/12` Sync-Tower `pytest` PASS, `56/56` `internal-naming-history.yaml` targets verified on disk (`0` missing), `200/200` `unittest` PASS |

---

## 2. Complete Former → Canonical Rename Summary (`governance/internal-naming-history.yaml` — 56 Entries)

- **Wave 1 (14 entries):** `start_visualizer.ps1` → `start_sync_tower.ps1`; 13 workshop/pilot/rehearsal scripts & tests → `scripts/archive/*`.
- **Wave 3 (14 entries, 8 shimmed):** `mc_{dispatch,handoff,parallel,pickup,ranker,router,storage,transition}.py` → `mission_control_*.py` (with shims at `mc_*.py`); `test_mc_*.py` → `test_mission_control_*.py`.
- **Wave 4 (8 skills):** `move-ai-bus-intake` → `ai-bus-intake`; `move-ai-bus-refresh` → `ai-bus-refresh`; `move-resource-query` → `workspace-resource-query`; `move-workflow-diagrams` → `workflow-diagrams`; `gui-secret-handoff` → `masked-secret-handoff`; `hand-off` → `session-handoff`; `precanon-vet` → `concept-vetting`; `docs-staleness` → `docs-staleness-checker`.
- **Wave 5 (8 entries, 2 shimmed):** `docs_staleness.py` → `docs_staleness_checker.py` (shim at `docs_staleness.py`); `move_ai_bus.py` → `ai_bus.py` (shim at `move_ai_bus.py`); `evaluate_naming_assurance_v2.py` → `evaluate_naming_assurance.py`; `test_naming_assurance_v2.py` → `test_naming_assurance.py`; `naming-assurance-v2.schema.json` → `naming-assurance.schema.json`; `naming-assurance-v2-cases.yaml` → `naming-assurance-cases.yaml`.
- **Wave 6 (4 skills):** `hermes-reconcile-sync` → `session-reconcile-sync`; `grill-me` → `decision-interview`; `start-session` → `session-start`; `devops` → `deployment-operations`.
- **Wave 7 (8 skills):** `core-gate-router` → `lifecycle-gate-router`; `core-conceive-spark` → `concept-ideation`; `core-organize-blueprint` → `execution-blueprint-planner`; `core-render-guard` → `implementation-guard`; `core-render-debug` → `systematic-debugging`; `core-render-tdd` → `test-driven-development`; `core-render-verify` → `completion-verifier`; `core-render-worktree` → `git-worktree-isolation`.

---

## 3. Morning Review Commands

**Inspect the full sandbox diff against `main`:**
```powershell
git -C c:\src\move diff --stat main..sandbox/internal-naming-realignment
git -C c:\src\move log --oneline main..sandbox/internal-naming-realignment
```

**Discard the entire sandbox cleanly (zero trace on `main`):**
```powershell
git -C c:\src\move worktree remove --force .worktrees/naming-realignment
git -C c:\src\move branch -D sandbox/internal-naming-realignment
```

**Promote (only after an independent implementation review (`DEC-06`) + `COREpulse` sign-off):**
- Run a fresh-context independent implementation reviewer session against `c:\src\move\.worktrees\naming-realignment`
- Merge `sandbox/internal-naming-realignment` into `main`
- Refresh `.agents/skills` / `.hermes/skills` discovery junctions if needed for the 20 renamed skills
- Run Wave 9 (`install_naming_baseline.py` + reference updates) inside sibling workspaces (`ivan-bezich`, `move-infra`, `opusmorph`) in their own sessions.
