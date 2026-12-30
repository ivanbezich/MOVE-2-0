---
date: "2026-12-29"
session_id: "S-143"
slug: "davinci-intake-tokenomics-sizing"
scope_tags: [davinci, routing, tokenomics, intake, delegation, rule-12, rule-14]
privacy_tier: "tier-0-public"
---

# Lesson: Measure Blast Radius & Force Sizing Question Before Quick-Fixing Tokenomics / Routing

## What failed
In S-143, the user asked why the harness wasn't using free API/model endpoints more. DAVINCI answered with telemetry and offered quick-fix options (`spike-test` + pause `sambanova-free` + tweak `--boot-summary`), then executed and committed them as a small `L1` fix (`f4b7009`) **without**:
1. Emitting the Unified 5-Line Task-Arrival Card (blast-radius sizing, Method Path, Must-Load Inputs, Lines Plan).
2. Recognizing that free-tier delegation reliability, lazy-vs-eager MCP loading, failover timeout cost, and boot-summary accuracy affect **MOVE tokenomics** (a cross-harness architectural concern), not just a 2-line script tweak.
3. Checking whether external practice / GALILEO research (`Rule 12`) was warranted before proposing changes.
4. Forcing an explicit scoping question when a new systemic topic emerged mid-session.

## Why
- **Skipped existing workflow:** `cap-davinci` already requires the Unified 5-Line Task-Arrival Card and `Rule 12` (due diligence / GALILEO before non-trivial recommendations). The harness treated a diagnostic question as an `Express` patch trigger and skipped sizing entirely.
- **No deterministic gate for topic/blast-radius escalation:** Checking `<= 2` files touched measures *edit size*, not *systemic impact* (tokenomics, routing, privacy, governance).
- **Pre-staged index hygiene gap:** `git commit` swept 3 pre-staged archive renames into `f4b7009` because `git diff --cached` wasn't checked before committing.

## Proposed direction (pending Principal review)
- Treat **routing, delegation, cost waterfall, MCP tool loading, and telemetry** as **tokenomics / `DEFINE-FIRST` or `GALILEO`-gated** scope — never auto-downgrade to `Express` just because the diff is small.
- Before modifying routing/tokenomics scripts or offering fix options, force one deterministic sizing check (or ask: `Quick patch / Bounded spike / Exhaustive GALILEO + Blueprint?`).
- Always run `git diff --cached --name-status` before `SCRIBA L1` commits.
