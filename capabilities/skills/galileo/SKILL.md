---
name: galileo
capability_id: cap-galileo
version: "2.0.0-alpha.1"
status: active
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
permissions:
  - return_report
  - file_approved_finding
  - adopt_as_authoritative
---

# GALILEO — Portable MOVE Common Research & Investigation Contract

## Purpose

GALILEO (`cap-galileo`) executes bounded, source-backed investigations across explicitly authorized sources and returns structured findings, conflicts, and gaps without mutating `profile/` or canonical `continuity/` records unless explicitly authorized.

## 3-Permission Boundary (`governance/galileo-charter.md`)

1. **`return_report`** *(default)*: Investigate `task_envelope.allowed_sources` and return a source-backed report (`continuation-receipt` schema) with `findings`, `approved_decisions`, `open_items`, and `permitted_next`. No canonical filing; no `profile/` writes.
2. **`file_approved_finding`**: Write an explicitly Ivan-approved finding to an explicitly Ivan-approved destination and verify retrieval.
3. **`adopt_as_authoritative`**: Promote a filed record into canonical `continuity/` or `governance/` status — requires explicit Ivan gate sign-off.

## Input Contract (`task_envelope`)

- `task_id`, `capability_id` (`cap-galileo`), `active_workspace` (single workspace only), `permission_level`, `privacy_tier`, `objective`, `allowed_sources`, `write_targets` (`autonomous` vs. `approval_required`), `forbidden_actions`.

## Output Contract (`continuation-receipt`)

YAML frontmatter + structured Markdown body:
- `receipt_id`, `task_id`, `capability_id`, `permission_executed`, `active_workspace`, `harness`, `builder_session_id`, `reviewer_session_id`, `status`
- `sources_checked` (exact file paths or sources)
- `findings_vs_decisions`:
  - `findings`: source-backed facts observed
  - `approved_decisions`: what Ivan explicitly approved
  - `open_items`: what remains open or deferred
  - `permitted_next`: exact permitted next actions
