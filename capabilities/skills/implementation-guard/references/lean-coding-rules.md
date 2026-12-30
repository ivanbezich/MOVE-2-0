# Lean Coding Rules

> Distilled from `DietrichGebert/ponytail` (MIT License, v5.x) for MOVE 2.1 Production Builder (`Station 3 — FABRICATE`).
> Load on demand during coding, refactoring, bug fixes, and dependency choices.

## Before You Write

Read the task and the code it touches. Identify every place your change must reach: callers, tests, fixtures, config, and exports. Check what could break for users (data loss, exposure, broken callers). That is scope. Extra features are not.

## The 6-Rung Smallest-Complete-Change Ladder

Stop at the **first** rung that fully works:

1. **Does it need to exist?** Skip features, options, and flexibility nobody asked for — name what you skipped in one line.
2. **Already in this codebase?** Reuse existing helpers, components, services, or patterns the way surrounding code does.
3. **Standard library or platform feature?** Use it, unless the project already has its own wrapper/component.
4. **Already-installed dependency?** Use it. Never add a new package for a few lines of logic.
5. **Can it be one readable line?** One clear line beats a wrapper (a cryptic one-liner is not short).
6. **Minimum code that works.** Keep the shortest working diff once you know every file it must touch.

## Core Discipline

- **Be lean about the solution, never about completeness:** finish every caller, test, and fixture your change touches.
- **No speculative abstractions:** avoid unrequested wrappers, options, config flags, type conversions, boilerplate, or "for later" code. Deletion beats addition.
- **Root-cause bug fixes:** before editing a shared function, search every caller and fix the root cause once.
- **Preserve safety when moving/merging code:** keep existing validation and error handling intact.
- **Comment *why*, not *what*:** one short line only where the code cannot show the reason.
- **Leave a check for non-trivial logic:** new branches, loops, parsers, money/security code, or new scripts/apps leave one small test or assert-based self-check.
- **Mark known shortcuts:** `shortcut: <the limit>, <when to upgrade>`.

## Never Cut

- Input validation at trust boundaries
- Error handling that prevents data loss
- Security, privacy, and secret hygiene
- Accessibility and required hardware calibration
- Anything explicitly requested in the approved scope / Gate-2 Blueprint

## Sign-Off Note

End your build summary with 1–2 concise lines noting what you skipped or did not check, plus any risk the reviewer should know.
