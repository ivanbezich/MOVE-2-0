# Research & Baseline Spike — Enforce Rule 12 Pre-Design Research Gate (`OI-enforce-rule12-research-gate`)

- **Date:** 2026-12-26
- **Work Item:** `OI-enforce-rule12-research-gate`
- **Owner:** `ivan-bezich` (Lead: `ai-systems-engineer` / `solution-architect`)
- **Privacy Tier:** `tier-0-public`

---

## 1. External Current-Practice Research (2026-12-26)

1. **Failure Mode — LLM Implicit Policy Bypassing:** Prompt-only or Markdown-only directives (such as reminders in `AGENTS.md` or skill prose) are routinely skipped or rationalized away by LLMs under multi-step context pressure. Industry practice treats prose as advisory and **deterministic CI/script linters as policy**.
2. **Deterministic Frontmatter Enforcement + Frozen Legacy Allowlist (Ratchet):** Enforcing strict YAML frontmatter metadata on `BLUEPRINT_*.md` / RFC / ADR files requires a **frozen grandfathering allowlist** for pre-existing artifacts so existing builds stay green while every new artifact fails closed if required fields are missing. The allowlist is strictly frozen (never grows).
3. **Closed-Loop Agentic Feedback & Template Alignment:** Aligning the authoring template (`execution-blueprint-planner/SKILL.md` Station 3) with the deterministic linter ensures agents emit `research_ref` / `spike_ref` on the first pass, while deterministic linter errors feed directly back to the agent to mechanically fix omissions.

---

## 2. Local Empirical Baseline Spike (2026-12-26)

Audited all `36` existing `docs/blueprints/BLUEPRINT_*.md` files in `C:\src\move`:
- **`35` legacy blueprints** lack `research_ref` / `spike_ref` in YAML frontmatter (these form the frozen `LEGACY_BLUEPRINTS_NO_RESEARCH_GATE` allowlist).
- **`1` blueprint** (`docs/blueprints/BLUEPRINT_OI-builder-devops-pod.md`) already declares `corestream_state.research_ref: "staging/active/RESEARCH_OI-builder-devops-pod_agentic-devops.md"`.

---

## 3. 12-Month Stress Test & Design Ruling (Gate-1 Locked)

- **Harness-Agnostic & Portable:** Implemented in Python stdlib + `PyYAML` inside `scripts/verify_move_contracts.py` (no vendor or model lock-in; extensible to future citation ledgers).
- **Path Existence & CI Safety:** Validate non-empty relative `research_ref` or `spike_ref` format (no placeholders like `TBD`/`N/A`, no `..` traversal, no host-absolute paths like `C:\`, `C:/`, `/Users/`, `/home/`). Check `(root / ref).is_file()` on disk **only** for tracked repository prefixes (`docs/`, `continuity/`, `governance/`, `capabilities/`, `scripts/`, `config/`, `apps/`), allowing local `staging/` pointers (such as `staging/active/RESEARCH_*.md`) without breaking remote CI.
- **Explicit Offline/Skipped Escape Hatch:** Allow `research_status` or `research_waiver` containing `UNVERIFIED — EXTERNAL RESEARCH SKIPPED` (or ASCII `UNVERIFIED - EXTERNAL RESEARCH SKIPPED`) paired with a non-empty reason (inline or in `research_waiver_reason` / `unverified_reason`).
