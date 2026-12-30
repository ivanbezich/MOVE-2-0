---
item_id: "OI-routing-maintenance-and-resource-audit"
phase: "ORGANIZE"
gate_status: "GATE_1_APPROVED"
execution_mode: "governed"
privacy_tier: "tier-0-public"
accountable_role: "davinci"
depends_on:
  - "OI-a2a-acp-inter-agent-protocol"
grounded_in:
  - "staging/active/parallel-teamwork/council-s068-001/SUMMARY.md"
  - "staging/active/GALILEO_REPORT_free_llm_apis_2026-12-25.md"
  - "continuity/receipts/RECEIPT_OI-mcp-router-model-rules-vetting.md"
  - "staging/outputs/HANDOFF_S-065_parallel_teamwork_live_spikes_mcp_delegation_rou.md"
---

# Gate-1 Concept Draft: Routing Maintenance & Resource Audit (`OI-routing-maintenance-and-resource-audit`)

## 1. Problem Statement

Free-tier and community AI endpoints frequently rotate model slugs (`404`), adjust RPM/TPM limits (`429`), or leak unstripped reasoning tags. Without a repeatable maintenance loop, workspace `resources.json`, `profile/resource-registry.yaml`, and `routing_proposals.yaml` drift silently—causing avoidable failover latency or stale routing metadata.

## 2. Proposed Architecture (Update-First & Rule 12 Operationalization)

Following MOVE's update-first rule and Rule 12 (No Shelfware), this capability splits cleanly into **1 cohesive new skill** plus **1 surgical extension to `cap-galileo`**:

1. **New Skill: `routing-maintenance` (`cap-routing-maintenance`, `< 150` lines)** with three operational modes:
   - **`sync`:** Compares workspace `resources.json` against `profile/resource-registry.yaml`, surfaces drift as a read-only diff preview, and requires explicit `profile_write` HITL approval before touching `profile/`.
   - **`spike-test`:** Executes bounded, synthetic `tier-0-public` live probes against `staged` or suspect endpoints before any `staged -> active` promotion.
   - **`telemetry-digest`:** Summarizes `routing_telemetry.jsonl`, `model_stats.json`, `quota_ledger.json`, and `routing_proposals.yaml` (`>= 3` validated runs) into a concise HITL review brief.
2. **Update to `cap-galileo` (`capabilities/skills/galileo/`):**
   - Add a `resource-audit` reference module (`capabilities/skills/galileo/references/resource-audit.md` + cross-reference in `SKILL.md`) operating strictly under `006` (`return_report`) for scheduled or on-demand live `/models` and quota-tier discovery.
3. **Operationalization (Who / What / When):**
   - Registered in `capabilities/registry.yaml` (`tier-0-public`).
   - Invoked **bi-weekly via `/schedule`** or **on-demand** by Ivan / `davinci` when `404` or sustained `429` telemetry alerts appear.

## 3. Recommended Decisions for Open Questions

| # | Open Question | Recommended Answer | Rationale |
| :--- | :--- | :--- | :--- |
| **Q1** | Skill bundling | **1 cohesive `routing-maintenance` skill** (3 modes: `sync`, `spike-test`, `telemetry-digest`) + `cap-galileo` `resource-audit` reference. | Minimizes skill sprawl and keeps live `/models` discovery inside `006` GALILEO while isolating sync/spike/digest into one entrypoint. |
| **Q2** | Audit cadence | **Bi-weekly via `/schedule`**, plus on-demand trigger on `404` / sustained `429` alerts. | Balances timely drift detection against unnecessary API polling and quota burn. |
| **Q3** | Spike-test pass criteria (`staged -> active`) | **(a)** HTTP `200` within latency ceiling (`<= 5000 ms` standard / `<= 8000 ms` deep); **(b)** `100%` JSON validity on `expect_json=True`; **(c)** clean output with zero leaked reasoning tags or truncation; **(d)** verified `LAW-06` `tier-1-*` privacy block on non-ZDR endpoints. | *Tradeoff note:* `council-s068-001` suggested `2000 ms`, which is too tight for legitimate free `deep` endpoints (e.g., ~`6.4s` cold start observed in S-065); `5000 ms` / `8000 ms` prevents false-rejecting healthy free capacity while still catching stalled endpoints. |
| **Q4** | `routing_proposals.yaml` review | **Yes** — review categories with `>= 3` validated runs during `telemetry-digest`, requiring explicit HITL sign-off before updating `config/delegation-scopes.yaml`. | Embeds empirical scope promotion into the regular maintenance cadence without silent policy mutation. |

## 4. Constitutional Guardrails & Explicit Non-Goals

- **Rule 5 (`009`):** Zero concrete model or provider names anywhere in `C:/src/move/` — abstract scopes and `${VAR_NAME}` placeholders only.
- **Rule 6 (`LAW-06`):** Synthetic `tier-0-public` probes only; `tier-1-*` items remain hard-blocked from non-ZDR free APIs.
- **Rule 2 & 5 Red Lines:** Zero silent `profile/` or `config/delegation-scopes.yaml` writes; `allow_paid_escalation: false` during audits; `${VAR_NAME}` secret hygiene only.
- **Explicit Non-Goals:**
  - No autonomous background daemon that mutates `profile/`, `resources.json`, or `delegation-scopes.yaml` without HITL approval.
  - No continuous real-time latency polling outside scheduled or on-demand `spike-test` runs.
  - No paid API spend during maintenance audits.

## 5. Gate-1 -> Gate-2 Handoff

Upon Gate-1 approval, advance `OI-routing-maintenance-and-resource-audit` to `ORGANIZE` (`GATE_1_APPROVED`) and author `docs/blueprints/BLUEPRINT_OI-routing-maintenance-and-resource-audit.md` for Gate-2 sign-off.
