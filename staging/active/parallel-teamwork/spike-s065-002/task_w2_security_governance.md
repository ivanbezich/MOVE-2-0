---
run_id: spike-s065-002
trace_id: tr-s065-pt-spike-002
task_id: w2_security_governance
privacy_tier: tier-0-public
depth: 2 (atomic)
mode: council
max_attempts: 2
allow_paid_escalation: false
---

# Task Contract: Security, Privacy & Governance Lens

## Objective
Audit MOVE's `cap-parallel-teamwork` orchestration protocol + `mcp-delegation-router` `exclude_resource_ids` provider-spreading mechanism strictly from a **Security, Privacy (`LAW-01`/`LAW-06`), and Governance (`DEC-06`)** lens.

## Input Summary (Isolated Context)
- `cap-parallel-teamwork` enforces: strictly one active workspace per session (`LAW-01`), hard-blocking `tier-1-*` prompts from non-ZDR free external endpoints (`LAW-06`), max fractal depth = 2 (Workers/Critic cannot spawn child agents), disjoint file ownership in `build` mode, read-only isolation in `council` mode, and fresh read-only Critic auditing (`audit_<id>.json`).
- Intra-milestone Critic `PASS` does NOT replace formal `DEC-06` Independent Implementation Review (distinct reviewer session ID) for `governed` work.
- All task contracts, results, and audits are written as transport-neutral files under `<active_workspace>/staging/active/parallel-teamwork/<run_id>/`.

## Acceptance Criteria
Return a concise, structured Markdown review (<= 220 words) containing:
1. **Top 2 Strengths** (concrete)
2. **Top 2 Risks / Edge Cases** (e.g., prompt-injection via untrusted repo content, accidental secret/Tier-1 bleed into `task_<id>.md`, Critic collusion or missing schema validation)
3. **1 Highest-Leverage Hardening Action**
