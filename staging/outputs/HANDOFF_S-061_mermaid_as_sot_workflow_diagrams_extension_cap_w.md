---
session_id: "S-061"
session_count: 61
topic: "Mermaid-as-SOT workflow-diagrams extension (cap-workflow-diagrams v0.2.0) + Gate 1 SOT convention lock"
harness: "hermes"
anchored_sha: "a1b55e2"
created_at: "2026-12-26T03:29:25Z"
privacy_tier: "tier-0-public"
previous_handoff: "staging/outputs/HANDOFF_S-060_antigravity_models_synced_move_common_pushed_oi_.md"
---

# S-061 · Mermaid-as-SOT workflow-diagrams extension (cap-workflow-diagrams v0.2.0) + Gate 1 SOT convention lock · 2026-12-26 · move (tier-0-public) · `a1b55e2`

- **Goal** — Verify @sysid/mmdlint R0 validator; confirm Gate 0 registry drift resolved (cap-workflow-diagrams active); lock Gate 1 SOT convention = both; complete closeout
- **Decision** — Gate 1: both standalone .mmd (cross-cutting) + inline fenced blocks (doc-local), no duplication; Gate 1.5: @sysid/mmdlint v0.5.0 selected
- **Superseded instruction** — Supersedes S-051 pending AI Bus intake triage (now complete). AI Bus S-038 remains a separate paused stream. Future push, spending, alias activation, and profile write holds apply.
- **Checkpoint** — Extended workflow-diagrams SKILL.md to Mermaid-as-SOT + R0 validation + local Excalidraw render; added staging/outputs/diagrams/ to .gitignore; verify_move_contracts --strict PASSED; Gate 1.5 validator verified; Gate 2 local-only confirmed; Gate 3 non-duplication confirmed; Gate 1 = both status quo (OI-mermaid-sot-convention.yaml created by ai-systems-engineer subagent)
- **Return point** — C:/src/move main @ 91f6095; workflow-diagrams SKILL.md v0.2.0 + .gitignore entry committed in working tree; next: ORGANIZE Gate 1.5 validator wiring into CI, Gate 2 LAW-06 confirmation, Excalidraw render layer scoping
- **Owner** — Ivan / next session
- **Next action** — ORGANIZE: wire mmdlint into CI pre-commit/pre-render; scope local Excalidraw render layer
- **Evidence**
  - None cited.
