# Rule 12 Spike Report: `pbakaus/impeccable` vs. `nextlevelbuilder/ui-ux-pro-max-skill`

- **Work Item:** `OI-move-ui-module`
- **Workspace:** `move-common` (`tier-0-public`)
- **Date:** 2026-12-26
- **Mode:** Bounded, non-destructive local spike in disposable scratch (`scratch/ui-spike/`). Zero global npm installs; zero canonical MOVE files modified.

---

## 1. Snapshot & Provenance

| Attribute | `ui-ux-pro-max-skill` | `impeccable` |
| :--- | :--- | :--- |
| **Repository** | `https://github.com/nextlevelbuilder/ui-ux-pro-max-skill` | `https://github.com/pbakaus/impeccable` |
| **Pinned Commit (`HEAD`)** | `05005b894a4aea3a95158811623df70d3e7ce00d` | `db524262c0fb5816e768eb54929d5ff7bcd0b143` |
| **Version** | — | `4.13.21` (`package.json`) |
| **License** | MIT (`LICENSE`) | Apache-2.0 (`LICENSE`) |
| **Core Footprint** | `src/ui-ux-pro-max/`: 118 files (~3.94 MB); 38 CSVs (~1.87 MB) | 23 Rust crates (`crates/`), 24 command playbooks (`skill/reference/`), Node/Bun CLI shim (`cli/bin/cli.js`), Hermes plugin (`skill/hermes-plugin/`) |

---

## 2. Tier-1 Safety, Network & `009` Neutrality Audit

| Check | `ui-ux-pro-max` | `impeccable` |
| :--- | :--- | :--- |
| **Runtime Dependencies** | Python 3 stdlib only (`csv`, `difflib`, `re`, `pathlib`, `math`, `collections`, `itertools`, `json`, `os`, `sys`, `io`, `argparse`). Zero `pip` dependencies. | Compiled Rust binary (`@impeccable/cli-<os>-<arch>` or downloaded from `github.com/pbakaus/impeccable/releases/download` with SHA-256 verification against `skill/scripts/engine-checksums.txt`). |
| **Outbound Network / Telemetry** | **Zero runtime network calls.** `https://fonts.googleapis.com/css2?...` appears only as text suggestions inside typography CSVs / generated CSS snippets. | **Has account & telemetry surface:** `https://api.impeccable.style`, `telemetry off\|on\|status\|ask`, `USAGE_QUESTION_FIRST`, and frame-upload checks (`critique_frames.rs`). Supports `IMPECCABLE_NO_TELEMETRY=1`, `IMPECCABLE_NO_TASTE`, and `IMPECCABLE_OFFLINE` env flags. |
| **Rule 5 (`009`) Model Neutrality** | **Pass.** `SKILL.md` (245 lines in `.claude/skills/ui-ux-pro-max/SKILL.md`) prescribes zero model/provider routing chains. | **Pass with caution.** `skill/SKILL.src.md` is harness-agnostic in design vocabulary, though `package.json` devDependencies include vendor SDKs for its own test suite. |
| **MOVE `<150`-line `SKILL.md` Fit** | Requires thin MOVE wrapper (`<150` lines) pointing to `scripts/search.py` and `references/`. | `skill/SKILL.src.md` is 73 lines + modular `skill/reference/*.md` playbooks — strong structural match. |

---

## 3. Empirical Smoke Test (`ui-ux-pro-max`)

- **Command 1 (Design System):**
  ```powershell
  py -3 -B <scratch>/ui-ux-pro-max/src/ui-ux-pro-max/scripts/search.py "developer mission control dashboard dark" --design-system -p "SyncTower"
  ```
  - **Result:** Exited `0` in **469 ms** on Windows. Returned structured palette (`#1E293B`, `#0F172A`, `#22C55E`), typography (`JetBrains Mono / IBM Plex Sans`), effects, anti-patterns to avoid, and pre-delivery accessibility checklist.
- **Command 2 (W3C DTCG Token Export):**
  ```powershell
  py -3 -B <scratch>/ui-ux-pro-max/src/ui-ux-pro-max/scripts/search.py "developer mission control dashboard dark" --design-system --tokens dtcg -p "SyncTower"
  ```
  - **Result:** Output valid W3C DTCG JSON (`$schema: https://design-tokens.org/schema.json`, `$value`, `$type` per token).

---

## 4. Assessment of `impeccable`

- **Strengths:**
  1. **24 structured design-command playbooks** (`shape`, `init`, `document`, `extract`, `critique`, `audit`, `polish`, `bolder`, `quieter`, `distill`, `harden`, `onboard`, `animate`, `colorize`, `typeset`, `layout`, `delight`, `overdrive`, `clarify`, `adapt`, `optimize`, `live`, `generate`, `craft`) under Apache-2.0.
  2. **`PRODUCT.md` + `DESIGN.md` memory pattern** (verified in `impeccable/PRODUCT.md` and `impeccable/DESIGN.md` using OKLCH colors, typography scale, spacing, and component tokens) — maps directly to MOVE's per-workspace UI memory requirement.
  3. **Deterministic detector (`crates/detect/`)** with CDP/localhost support and `hermes-plugin` hooks (`transform_tool_result`, `pre_verify`).
- **Friction / Risks:**
  1. **Binary + cloud-account baggage:** Installing the full CLI introduces a prebuilt Rust binary, auto-download shim (`cli/bin/cli.js`), and `api.impeccable.style` account/telemetry surface that must be explicitly locked down (`IMPECCABLE_NO_TELEMETRY=1`, `IMPECCABLE_OFFLINE=1`) for Tier-1 safety.
  2. **Overlap with existing MOVE harness tools:** MOVE already has `chrome-devtools` MCP, `a11y-debugging`, `inspect-in-devtools`, and `browser` subagent for live DOM/CSS/a11y inspection.

---

## 5. Side-by-Side Verdict for `OI-move-ui-module`

**Recommendation: Hybrid Adaptation (No Blind Full-Package Install)**

1. **Adopt `ui-ux-pro-max` (`search.py` + CSV datasets, MIT) as the local `R0` Pre-Code Design Lookup & DTCG Token Generator:**
   - Zero pip dependencies, 469 ms local execution, zero runtime network calls, and native `--tokens dtcg` output.
   - Strip/ignore external Google Fonts CDN assumptions when operating offline or on air-gapped/local-first apps (like Sync-Tower).
2. **Adapt `impeccable`'s Apache-2.0 Markdown Playbooks + `PRODUCT.md`/`DESIGN.md` Schema (Skip the Rust Binary & Cloud Account Layer Initially):**
   - Port the `Operate` / `Read` / `Persuade` / `Experience` mode framing, `critique-rubric.md`, `craft-floor.md`, and `PRODUCT.md` + `DESIGN.md` per-workspace memory pattern into our MOVE-native UX/UI module.
   - Use MOVE's existing `chrome-devtools` MCP + `a11y-debugging` + `tsc` / `vite build` as the deterministic verification loop instead of shipping `impeccable`'s binary shim (revisit `crates/detect` only if a concrete static-lint gap remains after Sync-Tower).
