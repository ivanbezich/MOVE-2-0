# Task C — Session Start Auto-Binding & Routing Stamp Audit

- run_id: run-s077-intake-ranking-routing
- trace_id: s077-council-001
- task_id: C_session_routing
- privacy_tier: tier-0-public
- depth: 2 (atomic)
- mode: council (read-only)
- max_attempts: 2
- allow_paid_escalation: false

## Boundary
Strictly read-only on repo files. Write ONLY your findings to:
`c:\src\move\staging\active\parallel-teamwork\run-s077-intake-ranking-routing\result_C_session_routing.md`

## Objective
Audit why new sessions fail to automatically bind **DAVINCI** and the right **Design Lead** (`cap-ai-systems-engineer`, `cap-business-org-architect`, `cap-solution-architect`) and fail to emit the 1-line **In-Session Routing Stamp**.
Inspect:
- `c:\src\move\capabilities\skills\session-start\SKILL.md`
- `c:\src\move\.agents\skills\session-start\SKILL.md` (check if symlink/copy/drift!)
- `c:\src\move\scripts\session_banner.py`
- `c:\src\move\AGENTS.md` (Rule 13 & Resuming Mission Control section)
- `c:\src\move\capabilities\skills\davinci\SKILL.md` (Design dispatch & Routing Stamp)
- `c:\src\move\scripts\mc_move.py` (if relevant)

## Deliverables
Write `result_C_session_routing.md` with:
1. Frontmatter/header: `status: completed`, `assigned_provider`, `model_family`, `target_files: []`.
2. Root-cause breakdown: why harnesses skip binding `davinci` and design leads today (distinguish instruction gaps vs. script/banner gaps vs. `.agents/skills` vs. `capabilities/skills` parity).
3. Exact minimal patch proposal (fast-track eligible, `<= 5` files, reversible) covering:
   - `session-start` SKILL.md auto-binding step + mandatory In-Session Routing Stamp,
   - deterministic trigger hints in `session_banner.py` (so any harness sees suggested lead/deck/milestone immediately on boot),
   - `AGENTS.md` wording alignment if needed.
4. Verification command(s) and rollback plan.
5. Residual risks (e.g., harness compliance is prompt-driven unless deterministic output nudges it).
