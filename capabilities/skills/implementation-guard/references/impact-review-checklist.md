# Impact Review Checklist

> Distilled from `DietrichGebert/ponytail` (`ponytail-review` / `ponytail-audit`, MIT License, v5.x) for MOVE 2.1 `Station 4 — SMOKE-TEST` and pre-Gate-3 self-checks.
> Load on demand before closing a code change or handing off to Independent Implementation Review.

## Principle

Review like the engineer who gets paged when it breaks — **not just the diff**, but the surrounding code your change touches.

## 5-Point Check

1. **Outside-the-diff callers:** Grep every caller of any modified function, renamed field, changed schema key, or altered CLI flag. Confirm untouched files still work.
2. **Real bugs & edge cases:** Check empty/null/malformed inputs, off-by-one/boundary cases, silent skips, and error paths that could crash or corrupt state.
3. **Security & trust boundaries:** Check injection, path traversal, auth/permission checks, secret exposure, and untrusted input handling (`cap-security-audit` when touching sensitive surfaces).
4. **Tests for risky logic:** Confirm non-trivial new or modified logic (branches, loops, parsers, money/security, shared helpers) has at least one targeted test or deterministic self-check.
5. **What can be cut or simplified:** Flag dead code, duplicate helpers, or unnecessary new dependencies added by the change.

## How to Report Each Finding

Rank findings **must-fix → should-fix → nice-to-have** (fix #1 first). For each item include:
- **Location:** file and function/symbol
- **What happens / problem:** concrete failure mode (not vague style advice)
- **Fix:** smallest complete change
- **If skipped:** real consequence of leaving it unfixed

*(Note: Running this checklist during `SMOKE-TEST` improves build quality but does **not** replace fresh-context Independent Implementation Review at Gate 3.)*
