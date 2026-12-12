---
name: move-workflow-diagrams
capability_id: cap-move-workflow-diagrams
description: >-
  Use when mapping workflows. Create editable local diagrams.
version: "0.1.0"
author: Hermes Agent (upstream); MOVE adaptation prepared by Hermes Agent
license: MIT
platforms: ['windows', 'macos', 'linux']
domain: diagrams
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: hermes-agent
  created_at: "2026-11-30"
  source_agent: hermes-agent
  source_tool: skill_manage
  context: excalidraw-move-adaptation
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
tags: ['move', 'workflows', 'frameworks', 'excalidraw']
related_skills: ['excalidraw', 'architecture-diagram']
---

# MOVE Workflow Diagrams

Use for human-editable workflow maps, framework maps, decision paths, and handoffs. Prefer an existing publishing skill for finished visuals that do not need editing. A diagram is a view of a specification, not a new source of truth.

1. Identify the question the diagram answers, its audience, its source of truth, and the privacy tier of the inputs and output. If authorization or tier is unclear, keep work in the authorized local workspace and do not publish. Use synthetic content when testing.
2. Choose a layout: steps for a workflow, roles or lanes for handoffs, and grouped components for a framework. Label the title **Current state** or **Proposed**. Cite the governing spec or handoff by a project-relative reference where appropriate. Do not infer approval from an illustration. For CORE diagrams, copy stage and gate names from the governing source; do not invent gates.
3. Label actors, actions, decisions, handoffs, and outcomes. Mark decision branches by their conditions. Show missing information as unknown rather than filling it in. Keep arrows directional and place labels close to their elements.
4. Write a local `.excalidraw` file. Use a JSON envelope with `type: excalidraw`, `version: 2`, `source`, `elements`, `appState`, and `files`. Use unique element IDs. Label shapes with separate text elements linked by reciprocal `containerId` and `boundElements`; connect arrows to their endpoints and include reciprocal arrow references on the shapes. If the generic `excalidraw` skill is available, consult its format examples; it is optional. No packages, accounts, upload helper, or API key are required to generate the file.
5. Parse the JSON locally, check that bindings refer to existing elements, and check that all decision exits and handoffs agree with the source. If a trusted local editor is available, open the file and check labels and arrow positions. Report structural validation separately from visual validation.
6. Hand off the editable file with its source reference, diagram status, original tool, artifact version, and dependency notes. Keep private artifacts in their authorized workspace; do not upload or sync them. Route a proposed public artifact through existing MOVE publication review and require approval before sharing externally.

## Attribution

Adapted from Nous Research / Hermes Agent's official Excalidraw skill v1.0.1 (MIT), `official/creative/excalidraw`, by Hermes Agent. The MOVE adaptation adds source traceability, diagram status, governance checks, and local-only generation. It does not include the upstream upload helper. Preserve applicable upstream copyright and MIT notices when redistributing upstream material.
