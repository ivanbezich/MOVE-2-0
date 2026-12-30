---
date: "2026-12-27"
status: "Decision Note (deferred)"
privacy_tier: "tier-0-public"
---

# Decision: No First-Class Epics in MOVE Scrumban Tracker

## Context
MOVE's Mission Control Scrumban schema (`config/schema/work-item.schema.json`, `config/schema/sprint.schema.json`) keeps work items flat and groups them with:
- `milestone_id` (roadmap-level container, e.g., `M10`, `M13`, `M14`)
- `sprint_id` (active iteration window in `continuity/sprints/*.yaml`)
- `depends_on`, `accelerates`, and `linked_intent_id` (item-to-item relationships)

## Decision
Do **not** add `epic_id` or `parent_id` hierarchies to `continuity/items/`.

Defer epic-level hierarchy support until MOVE adopts a **Software Factory** module to build robust products. At that point, delegate epic management to an external PM tool (**Linear**, **Notion**, or **Jira**) connected via **MCPs** instead of reimplementing epic hierarchies inside MOVE's Git-tracked state engine.
