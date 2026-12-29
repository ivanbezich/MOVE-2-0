---
name: completion-verifier
capability_id: cap-completion-verifier
description: C.O.R.E. Phase 3 (RENDER) verification gate. Use before claiming any
  work is complete, fixed, or passing, and before committing or creating PRs—requires
  fresh command output confirming the claim.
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
  imported_from: https://github.com/obra/superpowers/tree/main/skills/verification-before-completion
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
    - verification
    - quality-gate
    - engineering-execution
    related_skills:
    - implementation-guard
    - test-driven-development
    - systematic-debugging
    - session-closeout-sync
saying: Evidence before assertions, always.
---

# Verification Before Completion

## Overview

**Core principle:** Evidence before claims, always. Violating the letter of this rule is violating the spirit of this rule.

## The Iron Law

```
NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE
```

If you haven't run the verification command in this message, you cannot claim it passes.

## The Gate Function

```
BEFORE claiming any status or expressing satisfaction:

1. IDENTIFY: What command proves this claim?
2. RUN: Execute the FULL command (fresh, complete)
3. READ: Full output, check exit code, count failures
4. VERIFY: Does output confirm the claim?
   - If NO: State actual status with evidence
   - If YES: State claim WITH evidence
5. ONLY THEN: Make the claim

Skip any step = lying, not verifying
```

## Common Failures

| Claim | Requires | Not Sufficient |
|-------|----------|----------------|
| Tests pass | Test command output: 0 failures | Previous run, "should pass" |
| Linter clean | Linter output: 0 errors | Partial check, extrapolation |
| Build succeeds | Build command: exit 0 | Linter passing, logs look good |
| Bug fixed | Test original symptom: passes | Code changed, assumed fixed |
| Regression test works | Red-green cycle verified | Test passes once |
| Agent completed | VCS diff shows changes | Agent reports "success" |
| Requirements met | Line-by-line checklist | Tests passing |

## Red Flags - STOP

- Using "should", "probably", "seems to"
- Expressing satisfaction before verification ("Great!", "Perfect!", "Done!", etc.)
- About to commit/push/PR without verification
- Trusting agent success reports
- Relying on partial verification
- Thinking "just this once" or tired and wanting work over
- **ANY wording implying success without having run verification**

See [verification-patterns.md](references/verification-patterns.md) for the **Rationalization Prevention** matrix and concrete **Key Patterns** (tests, TDD red-green regression checks, builds, requirements checklists, and subagent VCS diff verification).

## When To Apply

**ALWAYS before:**
- ANY variation of success/completion claims or expression of satisfaction
- ANY positive statement about work state
- Committing, PR creation, task completion, moving to next task, or delegating to agents

**Rule applies to:** Exact phrases, paraphrases/synonyms, implications of success, and ANY communication suggesting completion or correctness.
