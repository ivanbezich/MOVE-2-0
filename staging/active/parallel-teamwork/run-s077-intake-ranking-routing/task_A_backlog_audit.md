# Task A — Backlog Metadata & Roadmap Drift Audit

- run_id: run-s077-intake-ranking-routing
- trace_id: s077-council-001
- task_id: A_backlog_audit
- privacy_tier: tier-0-public
- depth: 2 (atomic)
- mode: council (read-only)
- max_attempts: 2
- allow_paid_escalation: false

## Boundary
Strictly read-only. Do NOT edit any files except writing your findings to:
`c:\src\move\staging\active\parallel-teamwork\run-s077-intake-ranking-routing\result_A_backlog_audit.md`

## Objective
Audit every non-`done` work item in `c:\src\move\continuity\items\*.yaml` against:
- `c:\src\move\docs\ROADMAP.md`
- `c:\src\move\continuity\sprints\*.yaml`
- `c:\src\move\continuity\current-state.yaml`
- `c:\src\move\config\schema\work-item.schema.json`
- `c:\src\move\continuity\receipts\` (check whether a receipt exists for items claiming closure)

## Deliverables
Write `result_A_backlog_audit.md` with:
1. Frontmatter/header: `status: completed`, `assigned_provider`, `model_family`, `target_files: []`.
2. A table of EVERY non-`done` item showing:
   - `item_id`, current `lane`, `priority`, `appetite`, `consequence_of_waiting`, `track`, `plane`, `accountable_role`, `milestone_id`, `sprint_id`.
   - Proposed corrected values for each field, grounded in exact source lines.
3. Explicit drift findings (e.g., parked items still marked `P2-medium`, closed items still in `backlog`, missing `track`/`milestone_id`/`sprint_id`).
4. Any ambiguous items that require Ivan's decision rather than guessing.
