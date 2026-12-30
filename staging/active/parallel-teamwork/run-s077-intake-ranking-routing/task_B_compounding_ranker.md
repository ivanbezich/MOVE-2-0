# Task B — Compounding Leverage & Intake Ranking Design

- run_id: run-s077-intake-ranking-routing
- trace_id: s077-council-001
- task_id: B_compounding_ranker
- privacy_tier: tier-0-public
- depth: 2 (atomic)
- mode: council (read-only)
- max_attempts: 2
- allow_paid_escalation: false

## Boundary
Strictly read-only on repo code/schemas. Write ONLY your design findings to:
`c:\src\move\staging\active\parallel-teamwork\run-s077-intake-ranking-routing\result_B_compounding_ranker.md`

## Objective
Design the smallest, backward-compatible extension to:
- `c:\src\move\config\schema\work-item.schema.json`
- `c:\src\move\scripts\mission_control_ranker.py`
so the ranker factors **compounded productivity**:
1. Items that improve/speed up *many* future items (`impact_scope`: `local` | `cluster` | `system_wide`).
2. Items that softly accelerate specific named items without hard-blocking them (`accelerates: [...]`).
3. Items that replace/absorb/shrink specific named open items (`supersedes: [...]`).

Also inspect `c:\src\move\tests\test_mission_control.py` (or any ranker tests) to preserve full backward compatibility.

## Deliverables
Write `result_B_compounding_ranker.md` with:
1. Frontmatter/header: `status: completed`, `assigned_provider`, `model_family`, `target_files: []`.
2. External practice check (briefly compare WSJF / Cost of Delay / ICE / RICE — note `UNVERIFIED — EXTERNAL RESEARCH SKIPPED` if offline/no web search available).
3. Exact minimal schema delta (`work-item.schema.json` properties, optional with safe defaults).
4. Exact scoring math inside `evaluate_pending_ranker()` — keeping `B0`–`B4` bands strict, anti-inflation guards, cycle/missing-ref safety for `accelerates` and `supersedes`, and tie-breakers.
5. Worked dry-run example showing how the current top items (`OI-future-repos`, `OI-sync-tower-refactoring`, `OI-system-optimization`, etc.) re-rank under the proposed formula.
6. Test cases and rollback trigger.
