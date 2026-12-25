---
name: seed
capability_id: cap-seed
description: >-
  Deterministic S.E.E.D. (Structured Evaluation & Evolution of Drafts) idea-to-concept incubator wrapper for MOVE 2.0. Routes emergent ideas under LAW-03 Scope Protection via external sibling seed-pipeline CLI while keeping seed-vault strictly local-only (LAW-05).
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: ['windows', 'linux', 'macos']
domain: ideation-incubator
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-12-21"
  source_agent: antigravity
  source_tool: import-skill
  context: OI-seed-migration
  imported_from: "C:/src/seed-pipeline (mode: public-engine)"
compatible_participants:
  - antigravity
  - hermes
  - ivan-bezich
tags: ['seed', 'ideation', 'scope-protection', 'core-spark', 'law-03', 'law-05', 'r0']
related_skills: ['concept-ideation', 'lifecycle-gate-router', 'execution-blueprint-planner', 'concept-vetting']
---

# `seed` — S.E.E.D. Incubator CLI Wrapper (`cap-seed`)

Thin MOVE 2.0 wrapper for the external sibling engine **`seed-pipeline`** (`mode: public-engine`, `tier-0-public`, zero third-party deps, `$0` deterministic `R0` Python CLI).

> **Hard Boundary (`LAW-05`):** The private vault (`<SEED_VAULT>`, `mode: private-vault`, `tier-1-personal-private`) is strictly local-only. **Never** add a Git remote, push to GitHub, mirror to Notion, register in `capabilities/registry.yaml`, or copy raw drafts into `docs/blueprints/`.

## Environment Placeholders

- `<SEED_PIPELINE_DIR>` — Path to the sibling engine repository (e.g., `C:\src\seed-pipeline`).
- `<SEED_VAULT>` — Path to the local-only private vault (e.g., `C:\src\seed-vault`), passed via `--vault` or `$env:SEED_VAULT`.

## Commands (`R0` Deterministic CLI)

```powershell
# Capture an emergent idea (LAW-03 Scope Protection)
python <SEED_PIPELINE_DIR>/scripts/seed.py --vault <SEED_VAULT> new "<Idea Title>" --spark sporadic --priority medium --note "<2-5 line spark>"

# Rebuild priority-sorted INDEX.md and active-only TRIAGE_DIGEST.md
python <SEED_PIPELINE_DIR>/scripts/seed.py --vault <SEED_VAULT> index

# Validate flat-YAML schema, WIP cap, staleness, and Tier-2 privacy rules
python <SEED_PIPELINE_DIR>/scripts/seed.py --vault <SEED_VAULT> lint

# Promote a ready concept (requires 0 lint errors and all 5 RFC sections populated)
python <SEED_PIPELINE_DIR>/scripts/seed.py --vault <SEED_VAULT> promote SEED-NNN --to move:OI-<slug>

# Offline encrypted backup bundle (never push seed-vault to GitHub)
python <SEED_PIPELINE_DIR>/scripts/seed.py --vault <SEED_VAULT> backup --out "<BACKUP_PATH>/seed-vault.bundle"
```

## Alignment & Governance

- **`LAW-03` (Scope Protection):** Unplanned ideas discovered during `ORGANIZE` / `RENDER` / `EVOLVE` are parked via `seed.py new` rather than expanding active scope.
- **`009` (Harness-Owned Routing):** Layer-1 triage on `TRIAGE_DIGEST.md` uses whatever local model the active harness selects — MOVE prescribes no model name.
- **Tier-2 Guardrail (Rule #7):** `seed.py lint` rejects both `tier-2-secrets` and legacy `tier-2-local-only`.
- **Promotion Handoff:** Promoted briefs emit `corestream_state` YAML headers targeting `continuity/items/OI-<slug>.yaml` and `capabilities/registry.yaml`.
