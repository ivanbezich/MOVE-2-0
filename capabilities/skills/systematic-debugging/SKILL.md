---
name: systematic-debugging
capability_id: cap-systematic-debugging
description: C.O.R.E. Phase 3 (RENDER) 4-phase systematic debugging workflow (root-cause
  tracing, defense-in-depth, condition-based waiting). Use when encountering any bug,
  test failure, or unexpected behavior before proposing fixes.
version: 0.1.0
author: obra/superpowers (imported by ivan-bezich)
license: MIT
platforms:
- windows
domain: engineering-execution
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: antigravity
maturity: seed
provenance:
  created_by: antigravity
  created_at: '2026-12-11'
  source_agent: antigravity
  source_tool: import-skill
  context: corestream-builder-pack-import
  imported_from: https://github.com/obra/superpowers/tree/main/skills/systematic-debugging
compatible_participants:
- hermes
- ivan-bezich
- antigravity
- chatgpt
- ollama-local
metadata:
  hermes:
    tags:
    - core-render
    - debugging
    - root-cause
    - engineering-execution
    related_skills:
    - implementation-guard
    - test-driven-development
    - completion-verifier
saying: No fixes without root cause investigation first.
---

# Systematic Debugging

**Core principle:** ALWAYS find root cause before attempting fixes. Symptom fixes are failure. Violating the letter of this process is violating the spirit of debugging.

## The Iron Law

```
NO FIXES WITHOUT ROOT CAUSE INVESTIGATION FIRST
```

If you haven't completed Phase 1, you cannot propose fixes.

## When to Use

Use for **any** technical issue (test failures, production bugs, unexpected behavior, performance regressions, build/integration failures) — **especially** under time pressure, when a "quick fix" seems obvious, or after any failed fix attempt. Never skip because an issue looks simple or urgent.

## The Four Phases (Complete Sequentially)

### Phase 1: Root Cause Investigation (BEFORE Any Fix)
1. **Read Error Messages Carefully:** Read full stack traces, warnings, line numbers, file paths, and error codes.
2. **Reproduce Consistently:** Establish exact reliable steps. If non-reproducible, gather more data — never guess.
3. **Check Recent Changes:** Inspect `git diff`, recent commits, dependency/config changes, and environment deltas.
4. **Instrument Multi-Component Boundaries:** Across multi-layer flows (CI → build → signing, API → service → DB), log data entering/exiting and env/state at each boundary in one diagnostic run to pinpoint the failing layer before proposing fixes (see [debugging-red-flags-and-examples.md](references/debugging-red-flags-and-examples.md)).
5. **Trace Data Flow Backward:** When an error surfaces deep in the call stack, trace upward to where the bad value originated and fix at the source (see [root-cause-tracing.md](root-cause-tracing.md)).

### Phase 2: Pattern Analysis
1. **Find Working Examples:** Locate similar working code in the same codebase.
2. **Compare Against References:** Read reference implementations completely — do not skim.
3. **Identify Every Difference:** List all differences between working and broken paths, however small.
4. **Understand Dependencies:** Verify required components, settings, environment, and implicit assumptions.

### Phase 3: Hypothesis and Testing
1. **Form Single Hypothesis:** Write down explicitly: *"I think X is the root cause because Y."*
2. **Test Minimally:** Change **one** variable at a time to test the hypothesis; never bundle multiple speculative edits.
3. **Verify Before Continuing:** Confirmed → Phase 4. Refuted → revert/discard and form a new hypothesis (never stack fixes on top of failed fixes).
4. **Admit Uncertainty:** If you don't understand X, state so explicitly and gather evidence or ask rather than guessing.

### Phase 4: Implementation
1. **Create Failing Test First:** Reproduce the bug with an automated test (or minimal reproduction script if no framework exists) following `test-driven-development`.
2. **Implement Single Root-Cause Fix:** One focused change addressing the verified root cause — zero bundled refactoring or "while I'm here" edits.
3. **Verify Fix:** Confirm the new test passes, the full test suite stays green, and the original symptom is resolved (`completion-verifier`).
4. **Escalation Rule on Failed Fixes:**
   - If `< 3` fixes attempted: STOP and return to **Phase 1** with the new evidence.
   - **If `>= 3` fixes failed: STOP immediately and question the architecture (Step 5). Do NOT attempt Fix #4 without discussing with your human partner.**
5. **Question Architecture (`3+` Failed Fixes):** When each fix exposes new coupling/symptoms elsewhere or demands massive refactoring, the pattern itself is unsound — halt symptom-patching and escalate architectural options to your human partner.

## Quick Reference & Supporting References

| Phase | Key Activities | Success Criteria |
|-------|---------------|------------------|
| **1. Root Cause** | Read errors, reproduce, check changes, instrument boundaries, trace data flow | Understand WHAT and WHY |
| **2. Pattern** | Compare complete working references vs. broken path | Pinpoint exact differences |
| **3. Hypothesis** | Single explicit theory, minimal 1-variable test | Confirmed or cleanly refuted |
| **4. Implementation** | Failing test first, single fix, full verification (`>=3` fails → architecture halt) | Bug resolved, suite green |

- [references/debugging-red-flags-and-examples.md](references/debugging-red-flags-and-examples.md) — Multi-layer instrumentation bash example, Red Flags, Human Partner redirection signals, Common Rationalizations, and handling true external/environmental issues.
- [root-cause-tracing.md](root-cause-tracing.md) — Backward call-stack tracing to original trigger.
- [defense-in-depth.md](defense-in-depth.md) — Multi-layer validation after root cause is fixed.
- [condition-based-waiting.md](condition-based-waiting.md) — Condition polling instead of arbitrary sleep timeouts.
