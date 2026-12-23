## Pre-Canon Vetting Brief
- **Brief ID:** vet-2026-12-22-nextlevelbuilder-ui-ux-pro-max-skill
- **Mode:** Mode A (Single Source)
- **Source(s):** `https://github.com/nextlevelbuilder/ui-ux-pro-max-skill`
- **License / Author:** MIT License · `nextlevelbuilder`
- **Privacy Tier & Active Workspace:** `tier-0-public` | `C:\src\move`
- **Verification Mode:** Inline verification via public web search (not an independent air-gapped GALILEO subagent)
- **R0 Verification:** `verify_move_contracts.py --root . --strict` (see session output)
- **Status:** pending-review

### Step 2 — Deconstruction (DAVINCI)
- **Core mechanism:** Design-intelligence skill (`.claude/skills/ui-ux-pro-max/SKILL.md`) paired with a **local Python stdlib BM25 search script** (`search.py`) querying bundled CSV/JSON design databases (~80 UI styles, ~190+ product color palettes, typography pairings, UX guidelines, chart types, 20+ framework stack guides). Optionally pairs with browser tooling (Playwright / Chrome DevTools MCP) for visual self-review and WCAG AA checks.
- **Hidden assumptions & cost:** Requires Python 3 runtime (already present in MOVE). Noticeably larger bundled dataset footprint than a pure prompt skill. Installs globally via `npm install -g ui-ux-pro-max-cli` if using its CLI, though direct `SKILL.md` + `search.py` + data copy avoids extra npm globals.
- **Non-goals / boundaries:** Not a component library or Figma plugin; provides design-system lookup prior to code generation.

### Step 3 — Claim Verification (Inline)
| Claim | Status | Basis |
| :--- | :--- | :--- |
| Repo exists at `github.com/nextlevelbuilder/ui-ux-pro-max-skill` | `VERIFIED` | Public GitHub search result |
| MIT License | `VERIFIED` | GitHub repository info confirmed |
| Core entry at `.claude/skills/ui-ux-pro-max/SKILL.md` + local Python `search.py` (BM25, stdlib) | `VERIFIED` | GitHub docs / README summaries |
| Zero outbound network calls / zero telemetry in `search.py` | `UNVERIFIED` | Needs line-by-line inspection before promotion (`import-skill`) |
| Exact dataset currency & absence of bundled remote font/CDN tracking assumptions | `UNVERIFIED` | Check generated templates / Google Fonts import notes |

### Step 4 — Dual-Lens Audit (DAVINCI)
- **Constitutional & Invariant Check:**
  - `Rule #6` (Privacy / Tier-1): Strong local-first design (stdlib Python BM25 search, zero LLM/API key required for lookups).
  - `Rule #5` / `009` (Model routing): Verify `SKILL.md` prescribes no model/provider chain.
  - `Rule #4`: Zero `personal-intelligence` coupling.
  - Progressive disclosure: Good fit if datasets sit under `references/` / `data/` and `SKILL.md` stays concise (`<150 lines`).
- **Baseline Weakness Check:**
  - **Genuine gap in `C:\src\move\`:** MOVE Common has zero UI/UX design-system skill today (closest external candidates are `pbakaus/impeccable`, `heydamir/unslop`, `Nutlope/hallmark`).
  - **Competitive overlap check:** Should be evaluated **side-by-side against `pbakaus/impeccable`** (which brings 63 deterministic slop-detection rules + explicit Hermes plugin support) — potentially pick **one** primary UI skill (or pair `ui-ux-pro-max` for design-system *lookup* with `impeccable` for *critique/audit*).

### Step 5 — Proposed Verdict (For Ivan Ruling)
- **Verdict:** **`Adapt [SPIKE-FIRST]`**
- **Target Plane:** `MOVE Common` (if adopted as shared UI design-system lookup) or `Personal` / `Harness Local-Only`
- **Rationale:** MIT-licensed, local Python BM25 architecture aligns very well with MOVE's R0 deterministic local-first philosophy. Avoid global `uipro` npm install; evaluate copying `SKILL.md` + `search.py` + datasets directly after line-by-line inspection and side-by-side comparison with `impeccable`.
- **Revisit Trigger:** Run competitive UI-craft spike (`ui-ux-pro-max` vs `impeccable` vs `unslop` vs `hallmark`) to pick 1 winner (or 1 non-overlapping pair).

### Ivan Ruling & Signed Next Action
- **Ruling:** (pending — Keep / Adapt [SPIKE-FIRST] / Discard / Flag-for-Ivan)
- **Permitted Next:** (pending)
