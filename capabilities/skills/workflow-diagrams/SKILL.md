---
name: workflow-diagrams
capability_id: cap-workflow-diagrams
description: >-
  Mermaid-as-source-of-truth diagramming with deterministic local R0 syntax
  validation and an optional local-only Excalidraw render layer. `.mmd` is the
  sole source of truth; generated `.excalidraw` / `.svg` / `.png` outputs are
  disposable build artifacts.
version: "0.2.0"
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
tags: ['move', 'workflows', 'frameworks', 'mermaid', 'excalidraw', 'r0-validation', 'diagrams']
related_skills: ['folio']
---

# MOVE Workflow Diagrams (`workflow-diagrams`)

Use for human-editable workflow maps, framework maps, decision paths, and handoffs. Prefer an existing publishing skill for finished visuals that do not need editing. A diagram is a view of a specification, not a new source of truth.

## Source of Truth

Plain-text Mermaid (`.mmd` files or inline ```` ```mermaid ```` blocks) is the **sole source of truth** for all architectural and workflow diagrams in MOVE. Agents author and update Mermaid only — never raw `.excalidraw` JSON.

Generated `.excalidraw` / `.svg` / `.png` outputs are **regenerable build artifacts**, stored under a gitignored path (see Artifact Placement). Automated regeneration may overwrite them, so never hand-edit a render.

Exception (`cap-folio` / presentations): if a human hand-polishes an `.excalidraw` scene, it must be explicitly marked as a frozen visual snapshot so regeneration never overwrites manual layout work.

## When to invoke

Use this skill to create or update a workflow map, framework map, decision path, or handoff diagram where the source of truth should stay in Git as Mermaid and rendering happens locally.

## Procedure

1. **Frame the diagram.** Identify the question it answers, its audience, its governing source of truth, and the privacy tier of inputs and outputs. Keep tier-0-public only unless the diagram is cleared for its tier; if authorization or tier is unclear, keep work in the authorized local workspace and do not publish. Decide standalone `.mmd` vs inline ```` ```mermaid ```` block per the SOT convention (Gate 1). Cite the governing spec or handoff by a project-relative reference where appropriate. Do not infer approval from an illustration. For CORE diagrams, copy stage and gate names from the governing source; do not invent gates.

2. **Author Mermaid only.** Choose a layout: steps for a workflow, roles or lanes for handoffs, grouped components for a framework. Label the title **Current state** or **Proposed**. Label actors, actions, decisions, handoffs, and outcomes. Mark decision branches by their conditions. Show missing information as unknown rather than filling it in. Keep arrows directional and place labels close to their elements. Never author or edit raw `.excalidraw` JSON.

3. **Run R0 validation.** Before committing or rendering, run the local deterministic Mermaid parser check (Gate 1.5). It must exit non-zero on any parse error with line-level output. Do not commit an unparseable `.mmd` file or fenced Mermaid block. Validation is read-only and non-mutating.

4. **Render downstream (optional).** Convert Mermaid to `.excalidraw` / `.svg` / `.png` using the local-only Excalidraw render layer. Outputs are disposable build artifacts under the gitignored render directory. No packages, accounts, upload helper, or API key are required to generate the file.

5. **Freeze only when required (`cap-folio` exception).** If a human hand-polishes a render for a presentation, mark it explicitly as a frozen visual snapshot and exclude it from automated regeneration. Otherwise treat renders as disposable.

6. **Hand off.** Deliver the Mermaid source with its source reference, diagram status, original tool, artifact version, and dependency notes. Keep private artifacts in their authorized workspace; do not upload or sync them. Route a proposed public artifact through existing MOVE publication review and require approval before sharing externally.

## R0 Validation (Gate 1.5)

Use a zero-cost, local, read-only Mermaid validator with a deterministic non-zero exit code on parse errors. Candidates to verify in ORGANIZE: headless zero-browser linters (e.g., `mermaid-lint` or `@sysid/mmdlint`) versus Chromium-based rendering validation (`@mermaid-js/mermaid-cli` / `mmdc`). Prefer the zero-browser linter for deterministic CI-friendly gating so Hermes and `agy` cannot commit unparseable `.mmd` files or fenced blocks.

## Artifact Placement & `.gitignore`

- Mermaid sources (`.mmd` or inline fenced blocks in Markdown): committed in Git.
- Rendered outputs (`.excalidraw`, `.svg`, `.png`): disposable build artifacts under `workbench/outputs/diagrams/` (gitignored). `workbench/outputs/diagrams/` is added to the repository `.gitignore`.

## Non-Goals

- **No live multiplayer whiteboard:** Persistent multi-user team whiteboarding is out of scope for MOVE Core (`LAW-06` plane isolation).
- **No hosted Excalidraw+ / cloud MCP:** Avoids external data residency, paid tiers, and credential overhead.
- **No local Excalidraw MCP server (for now):** Deferred unless a verified interactive co-drawing bottleneck emerges; avoids unnecessary runtime and 2D spatial layout token overhead.

## Attribution

Adapted from Nous Research / Hermes Agent's official Excalidraw skill v1.0.1 (MIT), `official/creative/excalidraw`, by Hermes Agent. The MOVE adaptation adds Mermaid-as-SOT, source traceability, diagram status, R0 validation, governance checks, and local-only generation. It does not include the upstream upload helper. Preserve applicable upstream copyright and MIT notices when redistributing upstream material.
