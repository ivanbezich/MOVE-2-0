---
run_id: spike-s065-001
trace_id: tr-s065-pt-spike-001
task_id: w1_ops_cost
privacy_tier: tier-0-public
depth: 2 (atomic)
mode: council
max_attempts: 2
allow_paid_escalation: false
---

# Task Contract: Ops, FinOps & Rate-Limit Resilience Lens

## Objective
Audit MOVE's `cap-parallel-teamwork` orchestration protocol + `mcp-delegation-router` `exclude_resource_ids` provider-spreading mechanism strictly from an **Ops, FinOps, and Rate-Limit Resilience** lens.

## Input Summary (Isolated Context)
- `cap-parallel-teamwork` runs up to `max_workers <= min(3, distinct_eligible_providers)` parallel Depth-2 Workers and 1 fresh read-only Depth-2 Critic.
- `mcp-delegation-router` ranks live supply in `local_owned -> always_free -> free -> paid` order, applies an 85% daily quota guard and 75% TPM guard, and now accepts `exclude_resource_ids` so parallel callers can spread Workers and Critic across distinct providers.
- On HTTP 429, `router_core.py` marks the resource exhausted for the UTC day in `quota_ledger.json` and fails over to the next eligible candidate.

## Acceptance Criteria
Return a concise, structured Markdown review (<= 220 words) containing:
1. **Top 2 Strengths** (concrete)
2. **Top 2 Risks / Edge Cases** (e.g., race conditions, 429 false-exhaustion for whole UTC day vs RPM cooldown, provider alias overlap)
3. **1 Highest-Leverage Hardening Action**
