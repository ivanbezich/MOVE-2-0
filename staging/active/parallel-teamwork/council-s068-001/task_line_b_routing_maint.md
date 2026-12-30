# Task Contract: `line_b_routing_maint` (`OI-routing-maintenance-and-resource-audit`)

- **run_id:** `council-s068-001`
- **trace_id:** `tr-s068-pt-council-001`
- **task_id:** `line_b_routing_maint`
- **privacy_tier:** `tier-0-public`
- **depth:** `2 (atomic)`
- **mode:** `council` (strictly read-only; zero file edits; zero secret injection)
- **allow_paid_escalation:** `false`

## Context & Settled Framing (`OI-routing-maintenance-and-resource-audit`, Rank #2, `CONCEIVE` / `PENDING`, `governed`)
- Follows `OI-mcp-router-model-rules-vetting` (Gate-4 closed in S-058) and S-059 GALILEO live free-API audit (`staging/active/GALILEO_REPORT_free_llm_apis_2026-12-25.md`).
- Follows MOVE update-first rule: evaluate bundling `routing-maintenance` (`sync` + `spike` + `telemetry-digest`) as 1 cohesive skill with modes plus a `resource-audit` mode/reference inside `cap-galileo`.
- Must preserve **Rule 5 (`009`)**: zero concrete model or provider names in `C:/src/move/`.
- Must preserve **Rule 6 (`LAW-06`)**: `tier-1-*` items blocked from non-ZDR free APIs.
- Must preserve **HITL approval** for `routing_proposals.yaml` promotions and `profile/resource-registry.yaml` writes.

## Open Questions to Answer
1. Should `routing-maintenance` be 1 skill with 3 modes (`sync`, `spike-test`, `telemetry-digest`) plus an update to `cap-galileo` for scheduled/on-demand live `/models` resource discovery?
2. What schedule cadence (e.g., weekly or bi-weekly via `/schedule`) should trigger GALILEO live free-API & quota drift audits?
3. What exact pass criteria define the model spike test before promoting `staged -> active` (latency ceiling, JSON validity, `</think>` cleanliness, and tier-1 privacy block)?
4. Should new task categories staged in `routing_proposals.yaml` (`>=3` validated runs) be reviewed during `routing-maintenance` runs?

## Deliverable & Acceptance Criteria
Return a concise Markdown **Gate-1 Concept Brief** (<= 450 words) containing:
1. Recommended answers (with 1-sentence rationale each) for all 4 open questions.
2. Explicit Non-Goals (including zero hardcoded model/provider names in `C:/src/move/`).
3. `009`, `LAW-06`, and HITL promotion guardrails.
