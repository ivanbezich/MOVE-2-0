---
name: routing-maintenance
capability_id: cap-routing-maintenance
description: >-
  Read-only routing maintenance across MOVE's 3-Layer Hub: diff workspace registers vs profile registries (sync), run synthetic tier-0-public endpoint readiness probes (spike-test), and summarize runtime telemetry/proposals for HITL review (telemetry-digest).
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: orchestration
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-12-26"
  source_agent: antigravity
  source_tool: implementation-guard
  context: oi-routing-maintenance-and-resource-audit
  imported_from: null
compatible_participants: [antigravity, hermes, codex, ivan-bezich]
tags: [routing, maintenance, spike-test, telemetry, hitl, rule-009, law-06]
related_skills: [galileo, davinci, parallel-teamwork]
---

# Routing Maintenance (`cap-routing-maintenance`)

Keeps workspace `resources.json`, `profile/resource-registry.yaml`, and `routing_proposals.yaml` aligned without violating Rule 5 (`009`), Rule 6 (`LAW-06`), or `profile_write: approval_required`.

## When to Invoke

- **Scheduled:** Bi-weekly via `/schedule` after a `galileo` `resource-audit` discovery pass.
- **On-Demand:** Whenever runtime telemetry surfaces repeated `404` model-slug errors, sustained `429` throttling, or `>= 3` validated runs in `routing_proposals.yaml`.

## Three Operational Modes (`scripts/routing_maintenance.py`)

### 1. `sync` (`sync-diff`)
Compare a workspace's `resources.json` against its `profile/resource-registry.yaml`:
```powershell
py -3 -B scripts/routing_maintenance.py sync-diff --register <workspace>/resources.json --registry <workspace>/profile/resource-registry.yaml
```
Present any drifted fields (`status`, `cost_tier`, `zdr_status`, `routing_endpoint.model`, `priority_rank`) to the human operator. Never write to `profile/` without explicit `profile_write` approval.

### 2. `spike-test`
Probe a `staged` or suspect endpoint using a synthetic `tier-0-public` payload before recommending `staged -> active`:
```powershell
py -3 -B scripts/routing_maintenance.py spike-test --register <workspace>/resources.json --resource-id <id> --expect-json
```
Pass criteria:
1. HTTP `200` within latency ceiling (`<= 5000 ms` standard, `<= 8000 ms` deep/frontier).
2. `100%` JSON validity when `--expect-json` is set.
3. Clean output with zero leaked reasoning tags or empty/truncated payload.
4. Verified `LAW-06` `tier-1-*` privacy block on non-ZDR free endpoints.

### 3. `telemetry-digest`
Summarize runtime logs, cooldowns, and HITL-ready scope proposals (`validated_runs >= 3`):
```powershell
py -3 -B scripts/routing_maintenance.py telemetry-digest --runtime-dir <runtime_dir> --min-proposal-runs 3
```
Present `proposals_ready_for_hitl` to Ivan for explicit sign-off before editing `config/delegation-scopes.yaml`.

## Guardrails

- **Rule 5 (`009`):** Never embed concrete model or provider names in `C:/src/move/`.
- **Rule 6 (`LAW-06`):** Only synthetic `tier-0-public` prompts in `spike-test`; never route `tier-1-*` data to non-ZDR free endpoints.
- **No Silent Mutations:** `scripts/routing_maintenance.py` is strictly read-only; `allow_paid_escalation: false` during audits.
