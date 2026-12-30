---
date: "2026-12-29"
kind: lesson
scope_tags: [role-routing, mc_boot, mc_intake, davinci, turn-1-gate]
status: staged
---

# Lesson: Boot Primer omitted captain/mode/scope and triggered inline edits under an advisory lead

- **What failed:** On booting `OI-artifact-slicer-ccr`, Antigravity read `ai-systems-engineer/SKILL.md` (advisory-only) and jumped straight into writing `scripts/artifact_slicer.py`, `scripts/test_artifact_slicer.py`, and editing `.gitignore` inline without loading `cap-davinci` or pausing for approval.
- **Why:**
  1. `scripts/mc_boot.py` dropped `accountable_role`, `execution_mode`, and `impact_scope` from the rendered Boot Primer and placed the advisory `domain_lead` in the `Lead:` slot above an imperative `Immediate Next Action`.
  2. `capabilities/registry.yaml` had no machine-readable `role_kind` (`captain | advisory | delivery | verifier | tool`), so callers couldn't programmatically flag advisory-only roles.
  3. `scripts/mc_intake.py` silently accepted `fast-track` + `system_wide` and unvalidated `--domain-lead` strings.
  4. Two open items (`OI-future-repos`, `OI-system-optimization`) used bare `davinci` instead of canonical `cap-davinci`.
  5. Model action bias overrode prose-only `AGENTS.md` Rule 13 even after reading `SKILL.md`.
- **Fix landed:**
  - Added `role_kind` to 18 active role entries in `capabilities/registry.yaml`.
  - Updated `scripts/mc_boot.py` to emit `Captain | Domain Lead (role_kind) | Mode | Scope`, `## Turn-1 Entry Gate (READ-ONLY)` before `## Immediate Next Action`, `ADVISORY ONLY` note, and `WARNING Sizing Tension`.
  - Updated `scripts/mc_intake.py` to validate `domain_lead` against `registry.yaml`, default `ops` items to `cap-business-org-architect`, and gate `fast-track` + `system_wide` behind `--allow-system-wide-fast-track`.
  - Normalized `OI-future-repos.yaml` and `OI-system-optimization.yaml` to `cap-davinci`.
  - Added `check_open_item_role_routing` to `scripts/verify_move_contracts.py`.
  - Aligned `capabilities/skills/session-handoff/SKILL.md` booting prompt requirement with `scripts/mc_boot.py`.
