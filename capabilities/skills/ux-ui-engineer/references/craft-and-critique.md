# Craft Floor, Critique Rubric & Closed-Loop QA (`cap-ux-ui-engineer`)

> *Attribution:* Surface modes, craft floor, and critique rubric distilled from `pbakaus/impeccable` (`db524262`, Apache-2.0) — adapted for MOVE without binary shims or cloud telemetry.

---

## 1. Anti-Slop Craft Floor (Non-Negotiable Defaults)
1. **No AI-Slop Clichés:** Avoid generic purple-to-blue gradients, cyan-on-black neon, gratuitous glassmorphism, identical 3-card feature grids, sparkline ornaments, or decorative badges that carry no real state.
2. **Token Discipline:** Every color, spacing, radius, and font role must map to `DESIGN.md` / `tokens.json` (`var(--*)` or theme tokens) — never scatter arbitrary hex codes.
3. **Complete Interactive States:** Every interactive control and view must handle `default`, `hover`, `focus-visible`, `disabled`, `loading`, `empty`, and `error` states.
4. **Copy & Clarity:** Labels and errors state exact next actions; no hedging ("maybe", "consider") and no placeholder text shipped as final UI.
5. **Refinement vs. Redesign:** Refinement preserves incumbent identity, copy, and out-of-scope layout; redesign treats the old look as anti-reference and updates `DESIGN.md` first.

---

## 2. WCAG 2.2 AA Accessibility Baseline
- **Contrast:** Minimum `4.5:1` for normal text, `3:1` for large text and UI boundaries.
- **Targets:** Minimum `44x44px` hit area on primary touch/click controls (or `24x24px` minimum with adequate spacing on dense desktop toolbars).
- **Keyboard & Focus:** Full Tab/Shift+Tab/Escape navigation, zero keyboard traps in modals/drawers, visible `:focus-visible` ring on every interactive element.
- **Motion:** Honor `@media (prefers-reduced-motion: reduce)` for all transitions and animations; keep UI micro-transitions crisp (`150-300ms`).
- **Semantics:** Native `<button>`, `<a href>`, `<nav>`, `<main>`, `<label>` first; ARIA only to supplement where native HTML cannot express state.

---

## 3. Critique Rubric (Pre-Handoff Self-Check)
Score each dimension `Pass | Fix Required` before handing off:
1. **Hierarchy & Scanability:** Does the primary action/signal read in `<3` seconds for the chosen surface mode (`Operate` / `Read` / `Persuade` / `Experience`)?
2. **Token & Naming Parity:** Do computed styles resolve to `DESIGN.md` tokens, and are all panels declared in `application-naming.yaml` (when present)?
3. **Responsive & Overflow Check:** Zero horizontal overflow or clipped controls at `375px`, `768px`, and `1280px+`.
4. **Console & Network Cleanliness:** Zero uncaught console errors, failed local asset loads, or unintended external CDN calls (critical for offline/local-first apps).

---

## 4. Closed-Loop Browser QA (MOVE Harness Tools)
When a dev/preview server is running locally (`127.0.0.1`):
1. **Inspect Structure (Token-Efficient):** Use `chrome-devtools` `take_snapshot` (accessibility tree) before taking full screenshots.
2. **Verify Design Tokens:** Use `get_css_styles` to confirm computed colors, fonts, and spacing match `DESIGN.md`.
3. **Check Runtime Health:** Run `list_console_messages` and `list_network_requests` to verify zero runtime errors or blocked requests.
4. **Emulate Viewports & A11y:** Run `emulate` across mobile/desktop breakpoints and pair with `a11y-debugging` for contrast, focus order, and ARIA checks.

### Static UI Anti-Slop Scan (MOVE-Native Optional Check)
When Node is available on `tier-0-public` or local-approved checkouts, run an optional deterministic, no-LLM static scan alongside Closed-Loop Browser QA before Gate 3 handoff:
```powershell
npx impeccable detect src/          # human-readable findings (exit 2 = findings, exit 1 = scan error)
npx impeccable detect --sarif src/  # optional SARIF 2.1.0 report for CI code scanning
```
- **MOVE Naming & Scope:** Treat this as MOVE's **UI Anti-Slop Static Scan** step — do **not** install the upstream plugin bundle, agent hooks, or `live` mode dev-server overlay (avoids runtime asset pollution and optional `impeccable:manual-edit-validate` script execution).
- **Token False-Positive Guard:** If a finding conflicts with explicit `DESIGN.md` / `DTCG tokens.json` overrides, verify in `get_css_styles` and waive inline rather than hardcoding raw hex values to silence the scanner.
