# SPARK — Restore MOVE 1.0 Richness in MOVE 2.1 Resource / Tech-Stack Register

- **Date:** 2026-12-23
- **Status:** Parked brainstorm (no schema/code/profile edits made)
- **Privacy Tier:** `tier-0-public` (structural findings only; no Tier-1 workspace data or secrets)
- **Related Capabilities:** `cap-solution-architect`, `cap-move-resource-query`
- **Related Items:** `OI-move-infra-layer0`

## Problem / Observation

`solution-architect` needs to know what resources, capabilities, quotas, privacy gates, and live runtime baselines are available when mapping a solution. MOVE 2.1 kept the isolated skeleton (`resources.json`), but lost several high-value fields and baselines that MOVE 1.0 had.

## What Exists Today (MOVE 2.1)

- Schema: `config/schema/resource-register.schema.json` (`1.0.0`)
- CLI (`R0`): `scripts/resource_register.py` (`query`, `stage`, `promote`, `validate`)
- Template: `workspaces/_template/resources.json`
- Wired into: `capabilities/skills/solution-architect/SKILL.md` (Step 2) and `capabilities/skills/move-resource-query/SKILL.md`
- Audit script still present: `scripts/audit_local_stack.ps1`
- Coverage gap: only one user workspace has a live `resources.json` today; `move-infra` and `opusmorph` registers do not exist yet.

## What MOVE 1.0 Had (Archive Reference, Read-Only)

1. **`resource-registry.yaml`** (30 entries) — structured `capabilities[]`, `quotas{}`, `plan`, `description`, `last_verified`, and explicit privacy/ZDR tags (`not-zdr`, `logs-inputs`, `tier-1-blocked`).
2. **`tech-stack.md`** — live machine hardware ceiling, installed vs. missing CLIs/runtimes, live-verified connectors vs. unverified subscriptions, and cloud-bus edge topology.
3. **`hermes-resource-fit-catalog.json`** — evaluated external framework/plugin candidates (`use_cases`, `adds_over_existing`, `disposition`, `risks`, `next_review`).
4. **`local-stack-audit.md`** — generated output from `audit_local_stack.ps1`.

## Gained vs. Lost

- **Gained in 2.1:** per-workspace isolation (`LAW-01`/`LAW-06`), JSON Schema validation, secret-pattern leak guards, and `staged` → human `promote` lifecycle (`surfaced_by`).
- **Lost from 1.0:** queryable `capabilities[]` & `quotas{}`, explicit ZDR / `tier-1-blocked` convention, live machine/CLI baseline output, and complete per-workspace coverage.

## Candidate Next Steps (When Resumed)

1. Draft a minimal `resource-register.schema.json` upgrade adding optional `capabilities[]`, `quotas{}`, `plan`, and `zdr_status` (or standard privacy-gate tags) so `resource_register.py query` can answer capability/quota questions deterministically.
2. Compare existing workspace `resources.json` against the 30 MOVE 1.0 entries (inside the owning Tier-1 workspace, never inside `tier-0-public`).
3. Decide how `solution-architect` views shared `move-infra` resources cleanly under `LAW-01`/`LAW-06` without duplicating entries.
4. Keep `audit_local_stack.ps1` output as a live generated baseline separate from manually curated cloud/SaaS inventory.
