---
name: test-driven-development
capability_id: cap-test-driven-development
description: C.O.R.E. Phase 3 (RENDER) execution skill for Test-Driven Development
  (RED-GREEN-REFACTOR). Use when implementing any feature, bugfix, or refactor before
  writing production code.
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
  imported_from: https://github.com/obra/superpowers/tree/main/skills/test-driven-development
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
    - tdd
    - testing
    - red-green-refactor
    - engineering-execution
    related_skills:
    - implementation-guard
    - systematic-debugging
    - completion-verifier
saying: No production code without a failing test first.
---

# Test-Driven Development (TDD)

Write the test first. Watch it fail. Write minimal code to pass.  
**Core principle:** If you didn't watch the test fail, you don't know if it tests the right thing. Violating the letter of the rules is violating the spirit of the rules.

## When to Use

- **Always:** New features, bug fixes, refactoring, and behavior changes.
- **Exceptions (ask your human partner first):** Throwaway prototypes, generated code, configuration files.

## The Iron Law

```
NO PRODUCTION CODE WITHOUT A FAILING TEST FIRST
```

Wrote production code before the test? **Delete it and start over** — do not keep it as "reference", do not "adapt" it while writing tests, and do not look at it. Delete means delete.

## Red-Green-Refactor Cycle

See [tdd-examples-and-rationalizations.md](references/tdd-examples-and-rationalizations.md) for the cycle diagram, `<Good>`/`<Bad>` code examples, bug-fix walkthrough, Red Flags, Common Rationalizations, and When Stuck guide.

1. **RED — Write Failing Test:** Write **one** minimal test with a clear behavior name exercising real code (no mocks unless unavoidable).
2. **Verify RED — Watch It Fail (MANDATORY, never skip):** Run the test command. Confirm it **fails** (not syntax/setup error) with the expected failure message because the feature/fix is missing. If it passes immediately, fix the test; if it errors, fix the error until it fails cleanly.
3. **GREEN — Minimal Code:** Write the simplest code that makes the test pass. Do not add extra options (YAGNI), refactor unrelated code, or optimize beyond the test.
4. **Verify GREEN — Watch It Pass (MANDATORY):** Run the test AND the project's full test suite (`pytest`, `unittest`, `npm test`, `cargo test`, etc.) even when your task named a single file — task scope bounds your deliverable, not your verification. Confirm zero errors/warnings. Report **every** failure shown by the suite by name, including pre-existing ones (omitting a red test is a falsified report). If your test fails, fix code (not the test).
5. **REFACTOR — Clean Up:** Only after green: remove duplication, improve names, extract helpers while keeping all tests green without adding behavior. Repeat from RED for the next behavior.

## Good Tests & Honest Assertions

| Quality | Good | Bad |
|---------|------|-----|
| **Minimal** | One behavior ("and" in name? Split it) | `test('validates email and domain and whitespace')` |
| **Clear** | Name states expected behavior | `test('test1')` |
| **Shows intent** | Demonstrates desired API on real code | Asserts on mock call wiring |

Read [writing-good-tests.md](writing-good-tests.md) when authoring or changing tests:
- Name the production change that would make the test fail before writing it.
- Assert on real behavior, never on mock behavior.
- Keep test-only helpers in test utilities, out of production classes.
- Understand a dependency's side effects before mocking it.

## Debugging Integration & Verification Checklist

Never fix a bug without a failing reproduction test first. Before marking work complete, confirm all boxes:
- [ ] Every new function/method/fix has a test written **before** implementation
- [ ] Watched each test fail first for the expected reason (missing behavior, not typo)
- [ ] Wrote minimal code to pass each test
- [ ] Full project test suite passes with pristine output (or pre-existing failures explicitly named)
- [ ] Tests exercise real code (mocks only where unavoidable) and cover edge/error cases

Can't check every box? Delete unverified code and restart with TDD. No exceptions without your human partner's permission.
