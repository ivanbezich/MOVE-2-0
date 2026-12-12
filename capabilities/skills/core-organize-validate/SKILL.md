---
name: core-organize-validate
capability_id: cap-core-organize-validate
description: C.O.R.E. Phase 2 (COREpulse) Station 4 worker — Devil's Advocate / QA Lead (VALIDATE). Callable by davinci or core-organize-blueprint to audit Gate-2 blueprints against all 6 mandatory QA gates using R0 checks.
version: 0.1.1
author: ivan-bezich
license: MIT
platforms:
- windows
domain: core-lifecycle
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: antigravity
maturity: seed
provenance:
  created_by: antigravity
  created_at: '2026-12-11'
  source_agent: antigravity
  source_tool: import-skill
  context: corepulse-davinci-worker-roster
  imported_from: null
compatible_participants:
- hermes
- ivan-bezich
- antigravity
- chatgpt
- ollama-local
metadata:
  hermes:
    tags:
    - core-organize
    - corepulse
    - validate
    - qa-lead
    - davinci-worker
    related_skills:
    - davinci
    - core-organize-blueprint
    - core-organize-plan
    - core-render-verify
saying: Six gates, zero drift; pass to Gate 2 or halt.
---

# C.O.R.E. ORGANIZE — Devil's Advocate / QA Lead (`VALIDATE`)

> **Station:** 4 of 4 (`COREpulse` Micro-Lifecycle) · **Role:** Devil's Advocate / QA Lead (Micro-Evolve)  
> **Depth Cap:** Max Fractal Depth = 2 (never spawn sub-C.O.R.E. cycles)

## DAVINCI Worker Contract

- **Invoked by:** `davinci` (Strategic Director) or `core-organize-blueprint`
- **Execution Mode:** `R0` deterministic audit (read-only)
- **Inputs:** Saved `BLUEPRINT_<ID>-<slug>.md` from Station 3 (`core-organize-plan`)
- **Output Handoff:** `PASS (Gate 2 Ready)` -> Commander Gate-2 Sign-Off, OR `HALT` -> loop back to `ANALYZE` / Phase 1 (`COREspark`)

## 6 Mandatory QA Gates (`R0` Checks)

1. **Canonical `corestream_state` & Blueprint Path:**
   - Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`)
   - Saved at `C:\src\move\docs\blueprints\BLUEPRINT_<ID>-<slug>.md` (or `<target-repo>/docs/blueprints/BLUEPRINT_<ID>-<slug>.md`)
2. **Fresh-Context Isolation (`DEC-06`):**
   - Explicit Phase-3 Builder (`COREpump`) and separate Fresh Phase-4 Reviewer (`COREpurify`) assigned (builder ≠ reviewer)
3. **Zero Scope Creep:**
   - Every `[CREATE|EDIT]` file in the touchlist maps strictly to the MVP Cutline (In)
4. **Anti-Recursion & Max Fractal Depth = 2:**
   - Smallest useful artifact; reuses existing MOVE assets; micro-stations never spawn sub-C.O.R.E. cycles
5. **Privacy & Secret Hygiene:**
   - `tier-0-public` or `tier-1-personal-private` only; `${VAR_NAME}` placeholders only (zero Tier-2 secrets); no raw `seed-vault` drafts; Tier-1 excluded from free cloud
6. **Blind-Execution Readiness:**
   - Phase 3 (`COREpump`) can execute the touchlist, data contracts, and `R0` verification commands (including `verify_move_contracts.py --strict`) without inventing design decisions
   - Self-review check: spec coverage, no `"TBD"` steps, consistent type/field names, Review Focus edge cases covered
   - Cross-check exact CLI flags, exit codes, and stderr error prefixes against source scripts before passing Gate 6

## Output Format

```markdown
## Station 4 — QA Gate Audit (<ID>)
- [x| ] Gate 1: Canonical `corestream_state` & path
- [x| ] Gate 2: Fresh-context isolation (`DEC-06`)
- [x| ] Gate 3: Zero scope creep
- [x| ] Gate 4: Anti-recursion & Depth-2 cap
- [x| ] Gate 5: Privacy & secret hygiene
- [x| ] Gate 6: Blind-execution readiness
**Verdict:** `PASS — [COREpulse | ORGANIZE | Gate 2 Ready]` | `HALT — <exact failing gate & remediation>`
```
