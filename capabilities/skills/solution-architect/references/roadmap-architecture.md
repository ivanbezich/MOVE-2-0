# Roadmap & Milestone Architecture (`solution-architect`)

## 1. Milestone & Sprint Hierarchy
- **Canonical Roadmap (`docs/ROADMAP.md`):** Sequences macro milestones (`M10`, `M11`, `M12`, ...), each anchored to a `milestone_id` on work items (`work-item.schema.json`) and sprints (`sprint.schema.json`).
- **Sprints (`continuity/sprints/SPRINT-<ID>.yaml`):** Group bounded slices (`M10.0`–`M10.4`) with explicit `start_date`, `end_date`, `goal`, and `execution_hints` per slice.

## 2. Dependency DAG Hygiene (`scripts/mission_control_ranker.py`)
- **Explicit `depends_on` Edges:** Model upstream blockers via `depends_on` rather than prose notes. `mission_control_ranker.py` runs Tarjan cycle detection, missing-ref checks, and downstream->upstream priority/due-date inheritance.
- **Disjoint Parallel Slices:** When splitting a milestone into slices (e.g., `M10.2` and `M10.3`), design disjoint file touchlists so slices can run sequentially or in parallel worktrees without merge conflicts.

## 3. Gate & Independent Implementation Review (`DEC-06`) Sequencing
- **Builder vs. Reviewer Separation (`DEC-06`):** Reserve the final slice (e.g., `M10.4`) for a fresh-context `deep` reviewer (`reviewer_session_id != builder_session_id`) that re-runs the full `R0` verification suite and emits `RECEIPT_<ID>.md`.
- **Scope Protection (`LAW-03`):** Out-of-cutline improvements discovered mid-milestone are deferred to `M11`/`M12` or captured in `seed-vault` (`seed.py new`), never smuggled into the active sprint.
