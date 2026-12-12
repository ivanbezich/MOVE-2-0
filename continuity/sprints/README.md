# MOVE 2.0 Sprints (`continuity/sprints/`)

This directory holds Git-tracked Sprint definition YAML files (`*.yaml`) validated against `config/schema/sprint.schema.json` and compiled into `continuity/views/mission-control-snapshot.json` by `scripts/compile_mission_control.py`.

## Sprint YAML Example

```yaml
sprint_id: SPRINT-2026-W50
title: "Visualizer MVP"
goal: "Deliver localhost Scrumban + Live Sessions visualizer"
status: active
start_date: "2026-12-07"
end_date: "2026-12-20"
workspace_id: move-common
```

Work items in `continuity/items/*.yaml` may optionally reference a sprint via `sprint_id`.
