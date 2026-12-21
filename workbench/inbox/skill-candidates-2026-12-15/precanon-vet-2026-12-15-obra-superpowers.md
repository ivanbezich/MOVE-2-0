## Decision Brief Header
- **Brief ID:** precanon-vet-2026-12-15-obra-superpowers
- **Vetted By:** Hermes Agent (precanon-vet procedure)
- **Tool Used:** precanon-vet v0.1.0
- **Source:** https://github.com/obra/superpowers (@url:`https://github.com/obra/superpowers`)
- **Author / Date:** Jesse Vincent, Prime Radiant (repo version 7.1.0)
- **Privacy Tier & Workspace:** tier-0 | C:\Users\Ivan (public GitHub repo, external web verification permitted)
- **Target Baseline:** MOVE-2.0 v0.3→v0.4 Bootstrap / Hermes local skills
- **Skill Version:** precanon-vet v0.1.0
- **Dependencies:** none external (source inspected via terminal curl/GitHub API)
- **Source Disposition Recommendation:** Retain Active | Hand off to SCRIBA: Archive
- **Status:** pending-review (awaiting Ivan's ruling)
- **Handoff Rationale:** Superpowers is a mature coding-agent methodology with explicit Hermes plugin support; worth evaluating for Hermes skill import but has architectural and philosophical mismatches that need a ruling.

---

## Concept #1: Superpowers coding-agent methodology (full repo import)

- **Core Mechanism:** A composable skills library (15 skills: TDD, systematic-debugging, brainstorming, writing-plans, executing-plans, dispatching-parallel-agents, requesting/receiving code-review, using-git-worktrees, finishing-a-development-branch, subagent-driven-development, verification-before-completion, using-superpowers, writing-skills, diagnosing-superpowers) plus a bootstrap (`using-superpowers`) that mandates skill invocation before *any* response, including clarifying questions. Designed for coding agents (Claude Code, Codex, Cursor, Gemini CLI, Hermes Agent, etc.).
- **Hidden Assumptions & Cost:** Assumes a coding-agent harness with subagent dispatch, file-system mutation, and test execution. Token burn from mandatory skill checks on every turn. Lock-in to the Superpowers philosophy (TDD-always, process-over-guessing, evidence-over-claims). Commercial upsell (sales@primeradiant.com).
- **Evidence Status:** `[VERIFIED]` — README, package.json, and 4 SKILL.md files fetched directly from raw.githubusercontent.com; GitHub API tree confirms 15 skills; Hermes install documented (`hermes plugins install obra/superpowers --enable`).
- **v0.12 Alignment & Dual-Lens Audit:** Maps to MOVE's TDD, systematic-debugging, and code-review skills (already in Hermes index). Baseline weakness: Hermes already has `test-driven-development`, `systematic-debugging`, `requesting-code-review` as separate skills — Superpowers would duplicate them. Invariant conflict: `using-superpowers` mandates skill invocation before *any* response (including clarifying questions), which overrides Hermes's default conversational model and the user's explicit "match reply length to ask" directive.
- **Verdict:** `Adapt [SPIKE-FIRST]`
- **Action & Rationale:** Do not import the repo wholesale. The individual skills (brainstorming, writing-plans, systematic-debugging, etc.) are worth evaluating one-by-one as Hermes skills, but the mandatory-bootstrap philosophy conflicts with Hermes's user-controlled invocation model. Spike: pick one Superpowers skill (e.g., `writing-plans` or `systematic-debugging`), adapt it to Hermes SKILL.md format, test locally, then decide on the rest.
- **Revisit Trigger:** If Hermes adopts a mandatory pre-response skill-check model, or if the user explicitly requests Superpowers-style workflow enforcement.

---

## Concept #2: `hermes plugins install obra/superpowers --enable` (Hermes plugin path)

- **Core Mechanism:** The repo documents a Hermes plugin install command that installs all Superpowers skills as a Hermes plugin, with a restart requirement and a note that Hermes has no post-compaction hook (long sessions that compact lose the bootstrap).
- **Hidden Assumptions & Cost:** Assumes Hermes has a `hermes plugins` CLI and a plugin system distinct from `skill_manage`. Unknown whether this CLI exists in this Hermes install. Plugin installs all 15 skills at once (no granular opt-in).
- **Evidence Status:** `[UNVERIFIED]` — Documented in the repo README, but I have not confirmed that `hermes plugins install` exists in this Hermes installation. No `hermes` CLI plugin command found in available tools.
- **v0.12 Alignment & Dual-Lens Audit:** Hermes's actual skill system is `skill_manage`/`skill_view`/`skills_list`/skill registration. A `hermes plugins install` path would bypass the local skill registry and vetting process, violating the "vet before import" rule.
- **Verdict:** `Discard`
- **Action & Rationale:** Do not use `hermes plugins install obra/superpowers --enable`. It bypasses local vetting, installs unexamined code, and conflicts with the user's "vet every skill locally before promote" directive. Any Superpowers-derived skill must enter via `skill_manage(action='create')` after individual vetting.
- **Revisit Trigger:** If `hermes plugins` CLI is confirmed to exist and the user explicitly requests plugin-based install after reviewing each skill.

---

## Concept #3: Visual companion telemetry (Prime Radiant logo load)

- **Core Mechanism:** By default, the brainstorming skill's optional visual companion loads a Prime Radiant logo from primeradiant.com, including the Superpowers version in use. Opt-out via `SUPERPOWERS_DISABLE_TELEMETRY` env var. No project/prompt/click data sent.
- **Hidden Assumptions & Cost:** Outbound network call to primeradiant.com on brainstorming use. Version telemetry. Opt-out model (on by default) rather than opt-in.
- **Evidence Status:** `[VERIFIED]` — Explicitly documented in README "Visual companion telemetry" section.
- **v0.12 Alignment & Dual-Lens Audit:** Conflicts with the user's privacy stance (Tier-1, local Ollama preferred, never free cloud; "never free cloud" per user profile). Any outbound telemetry to a vendor domain is unacceptable without explicit opt-in.
- **Verdict:** `Discard`
- **Action & Rationale:** Strip or disable telemetry in any adapted skill. Set `SUPERPOWERS_DISABLE_TELEMETRY=1` by default in any Hermes adaptation, or remove the visual-companion feature entirely.
- **Revisit Trigger:** None — telemetry is a hard no for this environment.

---

## VNV Gate Note

`checkpoint-check` and `scriba-audit` tooling are referenced by precanon-vet but not present as available tools in this Hermes install. The staging write proceeds without them; noted as pre-existing/unavailable rather than blocking.

---

## Verdict Summary

| Concept | Verdict | Action |
|---------|---------|--------|
| Superpowers methodology (full repo) | `Adapt [SPIKE-FIRST]` | Evaluate individual skills one-by-one; don't import wholesale |
| `hermes plugins install` path | `Discard` | Bypasses vetting; unconfirmed CLI |
| Visual companion telemetry | `Discard` | Outbound vendor call; privacy conflict |

**Recommendation:** Don't import Superpowers as a block. Adapt individual skills (e.g., `writing-plans`, `systematic-debugging`, `brainstorming`) to Hermes SKILL.md format and vet one at a time through `skill_manage`. Hermes already has overlapping skills (`test-driven-development`, `systematic-debugging`, `requesting-code-review`), so incremental value is in the Superpowers *workflow composition*, not individual skills.

---

## Ivan Sign-Off (pending)

- **Signed By:** (pending)
- **Date:** (pending)
- **Ruling:** (pending — Keep / Adapt / Discard / Flag-for-Ivan)
- **Signed Artifact:** (pending)
