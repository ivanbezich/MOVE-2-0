---
name: seed
capability_id: cap-seed
description: "Deterministic S.E.E.D. is a MOVE 2.0 wrapper for idea-to-concept incubation, routing ideas under Scope Protection via CLI while keeping seed-vault strictly local-only."
version: "0.2.0"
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

# `seed` — S.E.E.D. Incubator CLI Wrapper & MOVE 2.1 Intake Adapter (`cap-seed`)

Thin MOVE 2.1 wrapper and adapter for the standalone external sibling engine **`seed-pipeline`** (`mode: public-engine`, `tier-0-public`, zero MOVE dependency, deterministic Python CLI).

> **Hard Private Vault Boundary:** The private vault (`${SEED_VAULT}`, `mode: private-vault`, `tier-1-personal-private`) is strictly local-only. **Never** add a Git remote, push to GitHub, mirror to Notion, register in `capabilities/registry.yaml`, or copy raw drafts into `docs/blueprints/`.

## Default-Safe MOVE Intake Router & Shaping Boundary

1. **Rough, exploratory, cross-project, or off-sprint sparks** → auto-route to **S.E.E.D. (`raw`)** via `seed.py new` and emit a 1-line reversible receipt (`Parked in SEED-XXX · reply "move to backlog" to re-route`).
2. **Concrete, workspace-ready work or urgent bugs** → route through the **5-Line Task-Arrival Card** (`Now | Pair | Park | Reject`) to MOVE Backlog (`continuity/items/OI-*.yaml`), Roadmap, or Operations Glidepath.
3. **Shaping depth:** S.E.E.D. keeps 2-second `raw` capture and owns **full Phase 1 (`CONCEIVE`) + lightweight Phase 2A** (`appetite`, boundaries, optional portable `work_mode: project|continuous`, `horizon`, `roadmap_ref`). Code-level Phase-2B blueprints stay in MOVE when pulled for execution.
4. **Sync-Tower visibility:** Sync-Tower reads `${SEED_VAULT}` frontmatter metadata only (in-memory, read-only) in its dedicated **`S.E.E.D.` submenu**; promotion into MOVE's active tracker happens strictly from a MOVE session.

## Environment Placeholders

- `<SEED_PIPELINE_DIR>` — Path to the standalone sibling engine repository (e.g., `C:\src\seed-pipeline`).
- `${SEED_VAULT}` — Path to the local-only private vault (e.g., `C:\src\seed-vault`), passed via `--vault` or `$env:SEED_VAULT`.

## Commands (Deterministic CLI)

```powershell
# Capture an emergent spark (2-second capture; optional portable v0.2 shaping fields)
py -3 -B <SEED_PIPELINE_DIR>/scripts/seed.py --vault ${SEED_VAULT} new "<Idea Title>" --spark sporadic --priority medium [--work-mode project|continuous] [--horizon now|next|later] [--roadmap-ref <ref>] [--appetite xs|s|m|l|xl] --note "<2-5 line spark>"

# Rebuild priority-sorted INDEX.md and active-only TRIAGE_DIGEST.md
py -3 -B <SEED_PIPELINE_DIR>/scripts/seed.py --vault ${SEED_VAULT} index

# Validate flat-YAML schema, WIP cap, staleness, and Tier-2 privacy rules
py -3 -B <SEED_PIPELINE_DIR>/scripts/seed.py --vault ${SEED_VAULT} lint

# Promote a ready concept (requires 0 lint errors and all 5 RFC sections populated)
py -3 -B <SEED_PIPELINE_DIR>/scripts/seed.py --vault ${SEED_VAULT} promote SEED-NNN --to move:OI-<slug>

# Convert promoted brief into a schema-valid MOVE 2.1 work-item draft YAML (fail-closed on privacy)
py -3 -B scripts/seed_to_move_item.py --brief "${SEED_VAULT}/briefs/PROMOTION_BRIEF_SEED-NNN.md" --item-id OI-<slug> --dry-run

# Offline encrypted backup bundle (never push seed-vault to GitHub)
py -3 -B <SEED_PIPELINE_DIR>/scripts/seed.py --vault ${SEED_VAULT} backup --out "<BACKUP_PATH>/seed-vault.bundle"
```

## Alignment & Governance

- **Scope Protection:** Unplanned ideas discovered during `ORGANIZE` / `RENDER` / `EVOLVE` are parked via `seed.py new` rather than expanding active scope.
- **Harness-Owned Routing:** Triage on `TRIAGE_DIGEST.md` uses whatever local model the active harness selects — MOVE prescribes no model name.
- **Tier-2 Guardrail:** `seed.py lint` rejects both `tier-2-secrets` and legacy `tier-2-local-only`.
- **Promotion Handoff:** `scripts/seed_to_move_item.py` maps `work_mode: project -> track: sprint`, `work_mode: continuous -> track: ops`, `roadmap_ref -> milestone_id / glidepath_ref`, and refuses promoting `tier-1-*` briefs into `tier-0-public` workspaces.
