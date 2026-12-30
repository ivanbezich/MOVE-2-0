status: completed
assigned_provider: antigravity-subagent
model_family: gemini
target_files: []

# Task A — Backlog Metadata & Roadmap Drift Audit (`run-s077-intake-ranking-routing`)

- Audited all 10 non-`done` items out of 44 YAML files in `continuity/items/`. All 10 pass JSON schema validation; all drift is semantic/lifecycle/roadmap drift.
- **Closed items still open:**
  - `OI-documentation-system` has `RECEIPT_OI-documentation-system.md` (`CLOSED`, distinct builder/reviewer) and `current-state.yaml` says `GATE-4 CLOSED`, yet YAML is still `backlog`/`PENDING` (ranked #3).
  - `OI-ai-bus-lifecycle-dispose-reconcile` is listed as closed under `open_items` in `current-state.yaml`, missing both item YAML and receipt.
- **Parked item still `P2-medium`:** `OI-future-repos` is `P3-low` / Parked in `docs/ROADMAP.md` Section 6/7, yet YAML & `current-state.yaml` still say `P2-medium` (ranked #1).
- **Universal missing `track` / `milestone_id` / `sprint_id`:** 10/10 non-`done` items lack `track`, dumping everything into `Unassigned`. `SPRINT-M13` is still `active` with `M13.4` missing a work item.
- **Stale framing on `OI-sync-tower-refactoring.yaml`:** 2 of 3 open questions (`application-naming.yaml` 2-of-8 panels and `ScrumbanBoard` `dec06Ready` badge) were already closed in `OI-sync-tower-dual-deck-alignment` (`619733b`).
- **Orphaned / expired / miscounted:** `OI-four-pillar-design-core` in `pickup.yaml` only; `OI-gdrive-concept-intake-audit` lease expired `18:59:42Z`; S-075/S-076 handoffs say "8 open" instead of 10 non-`done`.
