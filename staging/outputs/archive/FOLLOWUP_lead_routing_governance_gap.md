# Follow-Up Item — Lead-Routing Governance Gap (`AGENTS.md` + `concept-ideation`)

- **Captured:** 2026-12-26 (parked separately from `OI-aside-skill` per Ivan's Gate-1 decision)
- **Status:** `closed-locally (S-073, eccc2d5)`

## Problem Statement

When a user asks to design or build a new MOVE capability without explicitly invoking `/davinci`, the harness can enter `concept-ideation` or `author-skill` directly without binding DAVINCI or the appropriate Design Lead (`ai-systems-engineer`, `business-org-architect`, `solution-architect`).

## Verified Root Causes

1. **`AGENTS.md` Rule 12 flat peer list:** Lists `davinci`, `ai-systems-engineer`, `author-skill`, `concept-ideation`, and ad-hoc sessions as flat peers, with no rule requiring DAVINCI + a Design Lead before entering C.O.R.E. for shared MOVE capabilities.
2. **`capabilities/skills/concept-ideation/SKILL.md` direct entry:** Can be entered directly without a pre-check to bind DAVINCI or a Design Lead.
3. **`capabilities/skills/davinci/SKILL.md` hidden dispatch table:** The Design Dispatch table (`Shared MOVE state/behavior -> cap-ai-systems-engineer`, etc.) lives only inside `davinci/SKILL.md`, which is not loaded until DAVINCI is explicitly called.

## Proposed Next Step

Run a small `fast-track` or `governed` patch to surface a concise lead-routing pre-check in `AGENTS.md` and `concept-ideation/SKILL.md` pointing to DAVINCI's Design Dispatch table.

## Resolution (S-073)

Applied `fast-track` patch across `AGENTS.md` (Rule 13), `capabilities/skills/concept-ideation/SKILL.md` (`v0.2.3`), and `capabilities/skills/author-skill/SKILL.md` (`v1.1.1`). Verified via `verify_move_contracts.py --strict`.
