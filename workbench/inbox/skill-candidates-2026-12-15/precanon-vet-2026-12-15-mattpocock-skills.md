## Decision Brief Header
- **Brief ID:** precanon-vet-2026-12-15-mattpocock-skills
- **Vetted By:** Hermes Agent (precanon-vet procedure)
- **Tool Used:** precanon-vet v0.1.0
- **Source:** https://github.com/mattpocock/skills (@url:`https://github.com/mattpocock/skills`)
- **Author / Date:** Matt Pocock (Total TypeScript / aihero.dev), repo version 1.3.2
- **Privacy Tier & Workspace:** tier-0 | C:\Users\Ivan (public GitHub repo, external web verification permitted)
- **Target Baseline:** MOVE-2.0 v0.3→v0.4 Bootstrap / Hermes local skills
- **Skill Version:** precanon-vet v0.1.0
- **Dependencies:** none external (README + 35 SKILL.md files + package.json fetched via GitHub API/raw)
- **Source Disposition Recommendation:** Retain Active | Hand off to SCRIBA: Archive
- **Status:** pending-review (awaiting Ivan's ruling)
- **Handoff Rationale:** Matt Pocock's skills are small, composable, prompt-based SKILL.md files — highly compatible with Hermes's skill system. Several overlap with existing Hermes skills, but `grill-me`/`grilling` (referenced in MOVE context as portable fallback) and `writing-for-agents` are distinct additions worth evaluating.

---

## Concept #1: Full repo import (35 skills)

- **Core Mechanism:** 35 prompt-based skills across engineering (21), productivity (9), misc (3), in-progress (8). Split into user-invoked (typed by user, e.g. `/grill-me`) and model-invoked (agent reaches for automatically). Each skill is a SKILL.md with frontmatter (`name`, `description`, optional `disable-model-invocation`). MIT license. Described as "small, easy to adapt, and composable. They work with any model."
- **Hidden Assumptions & Cost:** Assumes a coding project context (Git repo, `GLOSSARY.md`, ADRs, issue tracker via `gh`/`glab`/local markdown). `setup-matt-pocock-skills` runs once per repo to configure tracker, triage labels, domain doc layout. Some skills dispatch parallel sub-agents (code-review). Token cost from mandatory skill checks if adopted as bootstrap.
- **Evidence Status:** `[VERIFIED]` — README, package.json, and representative SKILL.md files (grill-me, setup-matt-pocock-skills, tdd, code-review) fetched directly from raw.githubusercontent.com; GitHub API tree confirms 35 skills.
- **v0.12 Alignment & Dual-Lens Audit:** Strong alignment with MOVE/Hermes philosophy (evidence-over-claims, process-over-guessing, TDD). Overlap with existing Hermes skills: `tdd` ≈ `test-driven-development`, `code-review` ≈ `requesting-code-review`, `diagnosing-bugs` ≈ `systematic-debugging`, `research` ≈ existing research skills. Distinct additions: `grill-me`/`grilling` (relentless design interview — MOVE context references a "portable Grill Me fallback"), `writing-for-agents`, `to-questionnaire`, `wait-what`, `handoff`, `teach`, `wizard`. Invariant concern: `setup-matt-pocock-skills` assumes GitHub/GitLab issue tracker + `GLOSSARY.md` + ADR conventions — not all MOVE repos have these. `disable-model-invocation: true` frontmatter has no Hermes equivalent.
- **Verdict:** `Adapt [SPIKE-FIRST]`
- **Action & Rationale:** Do not import all 35 wholesale — many duplicate existing Hermes skills. Spike on the distinct, high-value skills one at a time: `grill-me`/`grilling` (MOVE-referenced fallback), `writing-for-agents`, `to-questionnaire`, `handoff`, `wait-what`. Adapt each to Hermes SKILL.md format, test locally, then decide on the rest.
- **Revisit Trigger:** If the user wants a specific mattpocock skill, or if MOVE identifies a gap that one of these skills fills (e.g., design-interview capability).

---

## Concept #2: `grill-me` / `grilling` (relentless design interview)

- **Core Mechanism:** `grill-me` (user-invoked) delegates to `grilling` (model-invoked interview primitive). "Get relentlessly interviewed about a plan or design until every branch of the design tree is resolved." `grill-with-docs` variant also builds `GLOSSARY.md` and ADRs inline. The MOVE context references a "portable Grill Me fallback at capabilities/skills/grill-me/SKILL.md" — this is the upstream source.
- **Hidden Assumptions & Cost:** Assumes the agent can ask clarifying questions and hold a multi-turn interview. No external dependencies. `grill-with-docs` writes to `GLOSSARY.md` and ADR files (filesystem mutation).
- **Evidence Status:** `[VERIFIED]` — `grill-me/SKILL.md` and `grill-with-docs/SKILL.md` fetched; README describes them as "my most popular skills."
- **v0.12 Alignment & Dual-Lens Audit:** Aligns with MOVE's emphasis on thoroughness before action. `grilling` is the reusable primitive behind `grill-me`, `grill-with-docs`, `triage`, `wayfinder`, `improve-codebase-architecture` — a composable interview pattern. No conflict with Hermes skills (none exist for design interviews). Filesystem writes (`GLOSSARY.md`, ADRs) need scoping to MOVE's staging rules.
- **Verdict:** `Keep` (candidate for immediate adaptation)
- **Action & Rationale:** Highest-priority candidate. Adapt `grilling` as a Hermes model-invoked skill and `grill-me` as user-invoked. Strip `GLOSSARY.md`/ADR writes or make them optional/staging-only. Test locally before any MOVE promotion.
- **Revisit Trigger:** None — proceed to spike.

---

## Concept #3: `writing-for-agents` (documentation for agent consumption)

- **Core Mechanism:** "Writing documents for agents: skills, AGENTS.md/CLAUDE.md, and any doc an agent reaches by a pointer." Model-invoked. Helps create agent-readable documentation.
- **Hidden Assumptions & Cost:** Assumes AGENTS.md/CLAUDE.md convention exists or will be created. No external deps.
- **Evidence Status:** `[VERIFIED]` — Listed in README under Productivity model-invoked skills; SKILL.md file exists in repo tree.
- **v0.12 Alignment & Dual-Lens Audit:** Aligns with MOVE's documentation and context-management concerns. No direct Hermes overlap. Low risk.
- **Verdict:** `Keep` (candidate for adaptation)
- **Action & Rationale:** Worth adapting as a Hermes skill. Low complexity, no conflicts.
- **Revisit Trigger:** None.

---

## Concept #4: `to-questionnaire`, `wait-what`, `handoff`, `teach` (productivity skills)

- **Core Mechanism:** `to-questionnaire` turns unanswerable decisions into a Markdown questionnaire. `wait-what` re-pitches unclear messages in plain English using `GLOSSARY.md` vocabulary. `handoff` compacts a conversation into a handoff doc. `teach` teaches a skill/concept over multiple sessions using the current directory as stateful workspace.
- **Hidden Assumptions & Cost:** `wait-what` assumes `GLOSSARY.md` exists. `teach` assumes directory-state across sessions. `handoff` assumes conversation compaction is meaningful.
- **Evidence Status:** `[VERIFIED]` — All listed in README; SKILL.md files confirmed in repo tree.
- **v0.12 Alignment & Dual-Lens Audit:** `wait-what` depends on `GLOSSARY.md` (not universal in MOVE). `handoff` and `teach` touch session-state management — could overlap with Hermes's own memory/skill system. `to-questionnaire` is standalone and low-risk.
- **Verdict:** `Adapt [SPIKE-FIRST]` for `to-questionnaire`; `Flag-for-Ivan` for `wait-what`/`handoff`/`teach` (session-state/GLOSSARY dependencies need a ruling).
- **Action & Rationale:** `to-questionnaire` is safe to spike. The others need your input on whether MOVE/Hermes should own session-state docs or if that's out of scope.
- **Revisit Trigger:** Your ruling on session-state/GLOSSARY ownership.

---

## Concept #5: `setup-matt-pocock-skills` (per-repo configuration)

- **Core Mechanism:** Configures a repo for the engineering skills: issue tracker (GitHub/GitLab/local markdown), triage labels, domain doc layout (`GLOSSARY.md`, ADRs). Runs once per repo.
- **Hidden Assumptions & Cost:** Assumes a Git repo with `gh`/`glab` CLI available, or local markdown tracker. Writes `docs/agents/issue-tracker.md`, `GLOSSARY.md`, ADR directories. References `triage` skill availability.
- **Evidence Status:** `[VERIFIED]` — SKILL.md fetched; README documents the 30-second setup.
- **v0.12 Alignment & Dual-Lens Audit:** MOVE already has its own repo conventions (MOVE_BOOT_CONTEXT, workbench, staging). This skill would impose a different doc/layout convention (`GLOSSARY.md`, `docs/agents/`, ADRs) that may conflict. Not needed unless adopting the full engineering skills suite.
- **Verdict:** `Discard` (for now)
- **Action & Rationale:** Doesn't fit MOVE's existing staging/workbench conventions without adaptation. Revisit only if adopting the engineering skills block.
- **Revisit Trigger:** If the user wants the full mattpocock engineering workflow in MOVE.

---

## Cross-cutting findings

| Concern | Finding |
|---------|---------|
| **License** | MIT — permissive, no restriction on adaptation |
| **Telemetry** | None mentioned in README — no outbound vendor calls |
| **Network** | Skills are prompt-only; no required network access (tier-1 compatible) |
| **Hermes compatibility** | SKILL.md format is structurally compatible with Hermes's `skill_manage`/`skill_view`. Frontmatter `disable-model-invocation` has no Hermes equivalent but is ignorable. |
| **MOVE portability** | Skills assume coding-project context (Git, issue tracker, GLOSSARY.md). Individual skills can be stripped of repo assumptions. |
| **Overlap with Hermes** | `tdd`≈`test-driven-development`, `code-review`≈`requesting-code-review`, `diagnosing-bugs`≈`systematic-debugging`, `research`≈existing research skills |

---

## Verdict Summary

| Concept | Verdict | Action |
|---------|---------|--------|
| Full repo import (35 skills) | `Adapt [SPIKE-FIRST]` | Don't import wholesale; spike individual skills |
| `grill-me` / `grilling` | `Keep` | Highest priority — MOVE-referenced fallback; adapt first |
| `writing-for-agents` | `Keep` | Low risk, no overlap; adapt |
| `to-questionnaire` | `Adapt [SPIKE-FIRST]` | Safe to spike |
| `wait-what` / `handoff` / `teach` | `Flag-for-Ivan` | GLOSSARY/session-state dependencies need ruling |
| `setup-matt-pocock-skills` | `Discard` | Conflicts with MOVE staging conventions |

---

## Ivan Sign-Off (pending)

- **Signed By:** (pending)
- **Date:** (pending)
- **Ruling:** (pending — Keep / Adapt / Discard / Flag-for-Ivan per concept)
- **Signed Artifact:** (pending)
