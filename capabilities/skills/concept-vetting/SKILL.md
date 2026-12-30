---
name: concept-vetting
capability_id: cap-concept-vetting
description: >-
  Pre-canon vetting procedure for MOVE 2.0: Mode A single-source deep concept vetting and Mode B deterministic bulk inventory, hash-dedup, and canon delta-vetting prior to any promotion.
version: "0.2.0"
author: "ivan-bezich"
license: MIT
platforms: [windows, linux, macos]
domain: governance-vetting
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-12-13"
  source_agent: antigravity
  source_tool: import-skill
  context: hermes-freeze-week-adopt-sprint
  imported_from: "hermes:skills/concept-vetting/SKILL.md (v0.1.0)"
compatible_participants:
  - antigravity
  - hermes
  - ivan-bezich
metadata:
  hermes:
    tags: ['concept-vetting', 'vetting', 'ingest', 'governance', 'bulk-audit', 'r0']
    related_skills: ['davinci', 'galileo', 'scriba', 'import-skill', 'grounded-citations']
---

# `concept-vetting` — Pre-Canon Vetting Procedure (MOVE 2.0)

**Triggers:**
- **Mode A (Single Source):** `ingest <source> against MOVE 2.0` or `vet <source>`
- **Mode B (Bulk Inventory & Delta-Vet):** `vet directory <dir>` or `audit legacy <dir> against C:\src\move`

**Layer:** `CONCEIVE / ORGANIZE` governance procedure under DAVINCI framing + GALILEO Research Authority Boundary (`return_report`) verification.  
**Not a holon:** No daemon, background watcher, or auto-promotion. Run on demand and halt for Ivan's HITL ruling.

---

## Hard Boundaries

- **Read-only on sources.** Inspects candidates and stages decision briefs only. File archiving, renaming, migration, or deletion belong to SCRIBA / explicit post-sign-off mandates.
- **Capture != promotion.** Nothing is written to `C:\src\move\` canon, `continuity/`, or `C:\src\users\<user>\profile\` (`profile_write: approval_required`) without explicit Ivan approval.
- **Zero secret printing (Rule #7).** Never read, print, or commit `.env`, `auth.json`, tokens, keys, or credential payloads.
- **Privacy tier enforcement (Rule #6).** Never route `tier-1-personal-private` or `tier-2-secrets` sources to free/logging cloud endpoints.
- **Harness-neutral model routing (Harness-Owned Model Routing / Rule #5).** Prescribe no model, provider, or fallback chain (`config/routing.yaml` is prohibited).
- **Hard stop.** Halt at `Flag-for-Ivan` or any missing sign-off until Ivan rules.
- **Evidence-Depth Gate (`README-Only != Compatibility-Verified`).** Never emit a final `ADOPT`, `ADAPT`, or `REJECT` *compatibility* verdict from READMEs, marketing copy, or web-search summaries alone. Every verdict row MUST carry an `Evidence` column:
  - `CODE-VERIFIED` — actual source/manifest/hook files, root `LICENSE`, OS/shell compatibility (e.g., Windows PowerShell 5.1 vs. bash/zsh hooks), and local runtime versions (e.g., installed `hermes.exe` version, required plugin dirs/binaries) were inspected directly.
  - `PRE-SCREEN (README-ONLY)` — initial triage only; **must not** be presented as a completed compatibility check or fed directly to `import-skill`.
  If the target cannot be fetched/inspected at source level, stop at `PRE-SCREEN (README-ONLY)` and explicitly list what was not verified.
- **Deterministic deterministic script Verification:** Validate staging/repo state with `python C:\src\move\scripts\verify_move_contracts.py --root C:\src\move --strict`.

---

## Roles

| Role | Responsibility |
| :--- | :--- |
| **DAVINCI (Lead)** | Frames scope, deconstructs mechanisms, executes Dual-Lens Audit, assigns proposed dispositions (`ADOPT / ADAPT / SAVE FOR LATER / REJECT` or Mode A verdicts), and halts for Ivan's ruling. |
| **GALILEO (Research Authority Boundary `return_report`)** | Executes internal canon check + external verification (air-gapped subagent when available; if executed inline, explicitly label as inline rather than independent review). Tags claims `VERIFIED | CONTESTED | UNVERIFIED`. |
| **Ivan (HITL Authority)** | Sole decision-maker on verdicts, target planes (`MOVE Common`, `Personal`, `Harness Local-Only`), `import-skill` promotions, and SCRIBA cleanup actions. |
| **SCRIBA (`cap-scriba`)** | Executes post-sign-off archive/cleanup or Git SoT truth-checks only after Ivan approves. |

---

## Mode A — Single-Source Deep Concept Vet

1. **Step 0 — Context & Authority Check:** Load `C:\src\move\AGENTS.md`, `C:\src\move\continuity\current-state.yaml`, and target baseline contracts (`governance/core-lifecycle.md`, `governance/data-classification.md`) read-only.
2. **Step 1 — Capture Metadata:** Log `Source`, `Author / Date`, `Privacy Tier` (`tier-0-public` | `tier-1-personal-private` | `tier-2-secrets`), `Authorized Workspace`, and `Source Type` (`External` | `Legacy Draft`).
3. **Step 2 — Deconstruct (DAVINCI):** Summarize the core mechanism in 1-2 plain sentences; extract hidden assumptions, non-goals, and lock-in/cost; split multi-concept documents so one concept = one verdict.
4. **Step 3 — Verify (GALILEO `return_report`):** Pass only extracted claims + source pointer (never full framing bias) to GALILEO. Enforce privacy tiers (`tier-0-public` allows external verification; `tier-1`/`tier-2` stays local/approved-private only). Validate output against `references/galileo-verification-schema.md`. Use `grounded-citations` (`scripts/sources.py`) when citing external URLs or architecture diffs.
5. **Step 4 — Dual-Lens Audit (DAVINCI):**
   - *Constitutional & Invariant Check:* Check compatibility with Rules #1-#8 (`AGENTS.md`), Core Governance Laws (Human Gate Approval Authority–Data Classification & Per-Plane Isolation), Research Authority Boundary, Cold-Boot Continuation Test, Harness-Owned Model Routing, and Check 8 `registry.yaml` parity.
   - *Baseline Weakness Check:* Confirm whether the concept fixes a genuine gap in `C:\src\move\` or is already superseded.
6. **Step 5 — Verdict (Proposed -> Ivan Ruling):** Assign `Keep` | `Adapt [SPIKE-FIRST]` | `Discard` | `Flag-for-Ivan`, plus rationale and a concrete **Revisit Trigger**.
7. **Step 6 — Stage & Verify (deterministic script):** Save brief to `<active-workspace>/staging/active/VET_<YYYY-MM-DD>-<slug>.md` (`staging_write: autonomous`). Run `python C:\src\move\scripts\verify_move_contracts.py --root C:\src\move --strict`.
8. **Step 7 — Exit Gate:** Present the brief to Ivan and halt. Only on Ivan's explicit sign-off does promotion (`import-skill` / `concept-ideation` -> `execution-blueprint-planner`) or SCRIBA file cleanup run.

---

## Mode B — Deterministic deterministic script Bulk Inventory & Delta-Vetting

Use when vetting an entire legacy directory, external skill pack, or freeze-week workspace against `C:\src\move\` (as established during the Hermes MOVE harvest audit).

1. **Deterministic deterministic script Scan (Zero LLM Token Burn):**
   ```powershell
   python C:\src\move\capabilities\skills\concept-vetting\scripts\vet_scan.py `
     --target "<CANDIDATE_DIR>" `
     --canon-root "C:\src\move" `
     --personal-skills "C:\src\users\<user>\skills" `
     --format json
   ```
   `vet_scan.py` automatically:
   - Skips Tier-2 secret/DB files unread (`[SECRET-SKIPPED]`),
   - Deduplicates copies by **SHA-256 hash** (`SAME` vs `DIFF(Nv)`),
   - Compares versions and detects **candidate-only companion files** (`references/`, `scripts/`) hidden inside skill folders that match canon names,
   - Pre-screens non-negated lines for `REFS_PI`, `REFS_MODEL_ROUTING`, `REFS_OLD_PATHS`, and `TIER1_FREE_CLOUD_LEAK`.
2. **Line-by-Line Pre-Promotion Inspection:**
   - Never promote from filename, byte size, or frontmatter `version` alone.
   - For every `ADOPT_CANDIDATE` and `ADAPT_NEEDED` item (and any candidate-only companion file), read the full source line-by-line to catch security bugs (e.g., plaintext secret echoing), external/harness script imports, Check-8 `related_skills` mismatches, and privacy-tier leaks.
3. **Emit the 4-Bucket Disposition Matrix:**
   Classify every scanned item into exactly one bucket with **Target Plane** (`MOVE Common` | `Personal` | `Harness Local-Only`), rationale, and **Revisit Trigger**:
   - **`ADOPT`** — Clean fit after standard `import-skill` YAML/path normalization.
   - **`ADAPT`** *(tag `[SPIKE-FIRST]` if unproven)* — High-value concept/design requiring Rule #4/#5/#6/#7 or `C:\src\move` refactoring before promotion.
   - **`SAVE FOR LATER`** — Valid reference or non-urgent tooling parked in backups/archive until a named `OI-*` milestone opens.
   - **`REJECT`** — Superseded by `C:\src\move\`, strictly older duplicate of canon, or direct constitutional violation.
4. **Stage & Gate:** Write the audit brief to `<active-workspace>/staging/active/VET_<YYYY-MM-DD>-<slug>.md`, verify `verify_move_contracts.py --strict`, and halt for Ivan's HITL approval before running `import-skill` or modifying `capabilities/registry.yaml`.

---

## Decision Brief Template

```markdown
## Pre-Canon Vetting Brief
- **Brief ID:** vet-YYYY-MM-DD-<slug>
- **Mode:** Mode A (Single Source) | Mode B (Bulk R0 Delta-Vet)
- **Source(s):** <paths or URLs>
- **Privacy Tier & Active Workspace:** <tier-0-public | tier-1-personal-private> | <workspace>
- **R0 Verification:** `verify_move_contracts.py --strict` (PASS/FAIL)
- **Status:** pending-review | signed

### Findings / Disposition Table
...

### Ivan Ruling & Signed Next Action
- **Ruling:** [Approved Wave / Reject / Park]
- **Permitted Next:** [e.g., import-skill into isolated worktree]
```
