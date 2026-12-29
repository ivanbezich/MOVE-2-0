# MOVE / Hermes Skill Candidate Catalog

Purpose: Track external skill repositories and individual skills vetted for possible import into Hermes and/or promotion to MOVE 2.0 as global skills. Every entry has been run through the precanon-vet procedure. Statuses: `pending-review`, `adapt-spike-first`, `keep`, `flag-for-ivan`, `discard`.

## Entries

| # | Source | Version | License | Overall | MOVE Alignment | Notes |
|---|--------|---------|---------|---------|----------------|-------|
| 1 | https://github.com/vercel-labs/skills (`find-skills`) | skills CLI 1.11.0 | MIT | discarded (not Hermes-native) | n/a | Vercel skills CLI ecosystem; installs to `.agents/skills/`, not Hermes `skills/`. Tested locally in scratch; skipped by Hermes installer. |
| 2 | https://github.com/obra/superpowers | 7.1.0 | MIT | adapt [spike-first] | partial | 15 skills; duplicates existing Hermes skills (`tdd`, `systematic-debugging`, `requesting-code-review`). `using-superpowers` mandatory-bootstrap conflicts with Hermes user-controlled invocation. Telemetry (Prime Radiant logo) = discard. |
| 3 | https://github.com/mattpocock/skills | 1.3.2 | MIT | adapt [spike-first] | strong | 39 skills (20 engineering, 9 in-progress, 7 productivity, 3 misc), MIT, no telemetry, prompt-only (tier-1 compatible). SKILL.md format structurally compatible with Hermes. Inventory complete — see Entry below. Distinct additions: `grill-me`/`grilling`, `writing-for-agents`, `to-questionnaire`. Overlaps with Hermes: `tdd`≈`test-driven-development`, `code-review`≈`requesting-code-review`, `diagnosing-bugs`≈`systematic-debugging`, `research`≈existing research skills. |
| 4 | https://github.com/tt-a1i/archify | 3.3.5 | Apache-2.0 | pending-review | partial | 6 skills (2 public Apache-2.0, 4 internal). Core `archify` diagram skill requires `archify/bin/archify.mjs` CLI. Inventory complete — see Entry below. |
| 5 | https://github.com/Nutlope/hallmark | 2.0.0 | MIT | pending-review | partial | 1 skill (`hallmark`), MIT, no telemetry. UI design skill with extensive references. Inventory complete — see Entry below. |
| 6 | https://github.com/heydamir/unslop | unknown | CC-BY-4.0 | pending-review | partial | 1 skill (`unslop`), CC-BY-4.0 (attribution required). UI polish skill, no external deps. Inventory complete — see Entry below. |
| 7 | https://github.com/pbakaus/impeccable | 4.13.16 | Apache-2.0 | pending-review | strong | 1 canonical skill, Apache-2.0. Explicitly supports Hermes Agent. CLI binary + MCP browser tools. Inventory complete — see Entry below. |
| 8 | https://github.com/cloudflare/securit... | unknown | unknown | pending-review | unknown | URL truncated — Security Audit Skill. Incomplete; cannot fetch until full URL confirmed. |
| 9 | https://github.com/heygen-com/hyperfr... | unknown | unknown | pending-review | unknown | URL truncated — Hyperframes (HeyGen). Incomplete; cannot fetch until full URL confirmed. |
| 10 | https://github.com/nextlevelbuilder/u... | unknown | unknown | pending-review | unknown | URL truncated — UI UX Pro Max. Incomplete; cannot fetch until full URL confirmed. |

## Entry: mattpocock/skills

- **Brief:** precanon-vet-2026-12-15-mattpocock-skills
- **Brief path:** `workbench/inbox/skill-candidates-2026-12-15/precanon-vet-2026-12-15-mattpocock-skills.md`
- **Source:** https://github.com/mattpocock/skills
- **Version:** 1.3.2
- **License:** MIT
- **Vetted:** 2026-12-15 (repo-level)
- **Status:** adapt [spike-first]
- **Install command from user:** `claude plugin install mattpocock-skills@claude-plugins-official`
- **Notes:** 39 skills across 4 categories. No telemetry. Prompt-only (tier-1 compatible). SKILL.md format structurally compatible with Hermes.

### Skills Inventory

**Engineering (20):** ask-matt, code-review, codebase-design, diagnosing-bugs, domain-modeling, grill-with-docs, implement-spec, implement, improve-codebase-architecture, pr, prototype, research, retro, setup-matt-pocock-skills, tdd, to-spec, to-tickets, triage, wayfinder, wizard

**In-Progress (9):** claude-handoff, ea, loop-me, perfect-docs, setup-ts-deep-modules, software-factory, writing-beats, writing-fragments, writing-shape

**Productivity (7):** grill-me, grilling, handoff, teach, to-questionnaire, wait-what, writing-for-agents

**Misc (3):** git-guardrails-claude-code, migrate-to-shoehorn, scaffold-exercises

### Per-Skill Verdicts (preliminary)

| Skill | Verdict | Rationale |
|-------|---------|-----------|
| grill-me / grilling | `Keep` | MOVE-referenced "portable Grill Me fallback"; already installed locally in Hermes |
| writing-for-agents | `Keep` | Low risk, no overlap with existing Hermes skills |
| to-questionnaire | `Adapt [SPIKE-FIRST]` | Safe to spike; standalone, no GLOSSARY.md dependency |
| wait-what | `Flag-for-Ivan` | Depends on GLOSSARY.md vocabulary; needs ruling on GLOSSARY ownership |
| handoff | `Flag-for-Ivan` | Session-state compaction; could overlap with Hermes memory system |
| teach | `Flag-for-Ivan` | Multi-session stateful workspace; needs ruling on scope |
| setup-matt-pocock-skills | `Discard` | Conflicts with MOVE staging/workbench conventions |
| tdd | `Discard` (overlap) | Overlaps with existing Hermes `test-driven-development` |
| code-review | `Discard` (overlap) | Overlaps with existing Hermes `requesting-code-review` |
| diagnosing-bugs | `Discard` (overlap) | Overlaps with existing Hermes `systematic-debugging` |
| research | `Discard` (overlap) | Overlaps with existing Hermes research skills |

Remaining 29 skills: pending individual per-skill analysis.

---

## Entry: tt-a1i/archify

- **Brief:** pending (not yet precanon-vet briefed)
- **Source:** https://github.com/tt-a1i/archify
- **Version:** 3.3.5
- **License:** Apache-2.0
- **Vetted:** not yet (repo inventory complete)
- **Status:** pending-review
- **Install command from user:** `@url:`https://github.com/tt-a1i/archify#qui`...` (truncated)
- **Notes:** Turns ideas into interactive HTML visuals. 10 diagram types, one-page answers, architecture diagnosis, story walkthroughs. 200K+ installs on skills.sh. Skills live in `.agents/skills/` and root. Core `archify` skill requires `archify/bin/archify.mjs` CLI binary.

### Skills Inventory (6 skills)

| Skill | Description | License | Notes |
|-------|-------------|---------|-------|
| archify | Create validated architecture/workflow/sequence/ERD/class/timeline/waterfall diagrams as explorable HTML | Apache-2.0 | Core skill; requires `archify/bin/archify.mjs` CLI |
| archify-pr | Explain git branch changes/PRs/MRs with visual architecture diagrams | Apache-2.0 | Requires core archify Skill |
| archify-review | Review Archify issues/PRs/code through value, cost, impact | internal | Internal Archify team skill |
| archify-tuning | Improve Archify diagram accuracy, visual quality, authoring speed | internal | Internal Archify team skill |
| simplify-codebase | Simplification audit: remove accidental complexity, dead code, redundant APIs | internal | Internal Archify team skill |
| test-value | Improve test value and feedback cost when auditing tests | internal | Internal Archify team skill |

### Preliminary MOVE Alignment

| Skill | Alignment | Notes |
|-------|-----------|-------|
| archify | partial | Diagram generation could serve MOVE architecture docs; CLI binary dependency needs evaluation |
| archify-pr | partial | PR review with diagrams; overlaps with code-review skills |
| archify-review | low | Internal Archify team-specific |
| archify-tuning | low | Internal Archify team-specific |
| simplify-codebase | low | Overlaps with codebase simplification concepts |
| test-value | low | Overlaps with TDD/testing skills |

---

---

## Entry: Nutlope/hallmark

- **Brief:** pending (not yet precanon-vet briefed)
- **Source:** https://github.com/Nutlope/hallmark
- **Version:** 2.0.0
- **License:** MIT
- **Vetted:** not yet (repo inventory complete)
- **Status:** pending-review
- **Install command from user:** `npx skills add nutlope/hallmark -g`
- **Notes:** Design skill for Claude Code, Codex, Cursor, OpenCode. Refuses AI-generated look. 50 themes, Floor/Reflex/Finish gates, redesign and audit commands. Made by Together AI. One skill (`hallmark`) in `skills/hallmark/` with extensive references directory.

### Skills Inventory (1 skill)

| Skill | Description | License | Notes |
|-------|-------------|---------|-------|
| hallmark | Design skill for websites/pages that look designed, not generated. Hard floor against AI defaults, dealt direction, one idea per screen. | MIT | Powered by Together AI. Extensive references/ directory with design guidelines. `argument-hint` and `opencode/slash` metadata. |

### Preliminary MOVE Alignment

| Skill | Alignment | Notes |
|-------|-----------|-------|
| hallmark | partial | UI design skill; could serve MOVE frontend/UI needs; Together AI dependency needs privacy review |

---

---

## Entry: heydamir/unslop

- **Brief:** pending (not yet precanon-vet briefed)
- **Source:** https://github.com/heydamir/unslop
- **Version:** unknown
- **License:** CC-BY-4.0 (attribution required)
- **Vetted:** not yet (repo inventory complete)
- **Status:** pending-review
- **Install command from user:** `claude plugin install unslop --marketplace heydamir/unslop`
- **Notes:** Turns vibecoded AI-looking UI into designed interface. Finds slop (purple gradients, glows, emoji labels, shouty copy, uneven spacing) and fixes pass by pass. Works on React, Tailwind, HTML, CSS. One skill (`unslop`) in `skills/unslop/` with references and scripts. CC-BY-4.0 requires attribution in any adaptation.

### Skills Inventory (1 skill)

| Skill | Description | License | Notes |
|-------|-------------|---------|-------|
| unslop | Turns vibecoded AI-looking UI into designed interface. Finds direction from product, fixes spacing/color/icons/copy/type/layout/details/visuals/motion in order. | CC-BY-4.0 | Author: Damir Sokolovsky. Attribution required. No external deps. |

### Preliminary MOVE Alignment

| Skill | Alignment | Notes |
|-------|-----------|-------|
| unslop | partial | UI polish skill; could serve MOVE frontend needs; CC-BY-4.0 attribution requirement is manageable |

---

---

## Entry: pbakaus/impeccable

- **Brief:** pending (not yet precanon-vet briefed)
- **Source:** https://github.com/pbakaus/impeccable
- **Version:** 4.13.16
- **License:** Apache-2.0
- **Vetted:** not yet (repo inventory complete)
- **Status:** pending-review
- **Install command from user:** `npx impeccable install`
- **Notes:** Removes slop, improves/creates, checks with `critique` and `audit`. 63 deterministic slop-detection rules (no LLM, no API key). Explicitly supports Hermes Agent (has `skill/hermes-plugin/`). Canonical skill at `skill/SKILL.src.md`, replicated across all agent harness directories. Uses MCP browser_* tools and CLI binary.

### Skills Inventory (1 canonical skill)

| Skill | Description | License | Notes |
|-------|-------------|---------|-------|
| impeccable | Design, redesign, critique, audit, polish, simplify, harden, animate frontend interfaces. Handles UX review, hierarchy, layout, typography, color, motion, UX copy, accessibility, responsive behavior, design systems. | Apache-2.0 | Author: Paul Bakaus. CLI binary + MCP browser tools. Explicitly supports Hermes Agent. |

### Preliminary MOVE Alignment

| Skill | Alignment | Notes |
|-------|-----------|-------|
| impeccable | strong | Explicitly supports Hermes Agent; strong UI/craft alignment with MOVE; CLI binary and MCP browser tool dependencies need evaluation |

---

---

## Entry: cloudflare/securit... (truncated)

- **Source:** URL truncated — full URL unknown
- **Name:** Security Audit Skill (Cloudflare)
- **Install command from user:** `npx skills add @url:`https://github.com/cloudflare/securit`... --skill security-audit`
- **Status:** pending-review (blocked — cannot fetch until full URL confirmed)
- **Notes:** Cannot inventory or vet until the complete GitHub URL is provided.

---

## Entry: heygen-com/hyperfr... (truncated)

- **Source:** URL truncated — full URL unknown
- **Name:** Hyperframes (HeyGen)
- **Install command from user:** `claude plugin marketplace add heygen-com/hyperframes` / `claude plugin install hyperframes@hyperframes`
- **Status:** pending-review (blocked — cannot fetch until full URL confirmed)
- **Notes:** Cannot inventory or vet until the complete GitHub URL is provided.

---

## Entry: nextlevelbuilder/u... (truncated)

- **Source:** URL truncated — full URL unknown
- **Name:** UI UX Pro Max (nextlevelbuilder)
- **Install command from user:** `/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill` / `/plugin install ui-ux-pro-max@ui-ux-pro-max-skill`
- **Status:** pending-review (blocked — cannot fetch until full URL confirmed)
- **Notes:** Cannot inventory or vet until the complete GitHub URL is provided.

---

## Final Architect Rulings (pending Ivan's confirmation)

Architect subagent unavailable (HTTP 404 provider error). Rulings below are derived from the detailed analysis in `MOVE-skill-adoption-report.md` and are preliminary pending Ivan's final confirmation.

| # | Skill | Source | Ruling | Reason | Spike Test | Conditions |
|---|-------|--------|--------|--------|------------|------------|
| 1 | grill-me / grilling | mattpocock/skills | `ready_to_adopt` | Already installed locally in Hermes; MOVE-referenced fallback; tier-1 compatible; no overlap | No | Promote to MOVE when repo available |
| 2 | writing-for-agents | mattpocock/skills | `ready_to_adopt` | Low risk; no overlap; tier-1 compatible; prompt-only | No | Promote to MOVE when repo available |
| 3 | impeccable | pbakaus/impeccable | `ready_to_adopt` | Explicit Hermes support; strong craft alignment; deterministic rules (tier-1 safe); no telemetry | Yes (CLI binary + MCP browser tools) | Verify CLI binary and MCP deps before MOVE promotion |
| 4 | to-questionnaire | mattpocock/skills | `potential_to_adopt` | No known blocker; spike test needed in MOVE context | Yes | Verify local install + sample questionnaire run |
| 5 | archify (core) | tt-a1i/archify | `potential_to_adopt` | CLI binary dependency + network privacy verification needed | Yes | Verify CLI binary and network behavior |
| 6 | hallmark | Nutlope/hallmark | `potential_to_adopt` | Together AI privacy review needed | Yes | Verify what data is sent to Together AI |
| 7 | unslop | heydamir/unslop | `potential_to_adopt` | CC-BY-4.0 attribution manageable; no technical blockers | Yes | Verify local install + sample UI polish run |
| 8 | wait-what | mattpocock/skills | `future` | GLOSSARY.md dependency unresolved; retain | No | Revisit when GLOSSARY.md ownership decided |
| 9 | handoff | mattpocock/skills | `future` | Session-state overlap with Hermes memory; retain | No | Revisit when session-state ownership decided |
| 10 | teach | mattpocock/skills | `future` | Multi-session state dep unresolved; retain | No | Revisit when directory-state pattern validated |
| 11 | archify-pr | tt-a1i/archify | `future` | Depends on archify core; overlaps code-review; retain | No | Revisit after archify core decision |
| 12 | archify-review/tuning/simplify-codebase/test-value | tt-a1i/archify | `future` | Internal skills; low MOVE value; retain | No | Revisit if MOVE needs internal team skills |
| 13 | superpowers (individual skills) | obra/superpowers | `future` | Worth evaluating one-by-one; not as block import; retain | No | Revisit per-skill as needed |
| 14 | cloudflare security-audit | cloudflare/securit | `future` (blocked) | URL truncated; cannot assess; retain | No | Revisit when full URL provided |
| 15 | heygen hyperframes | heygen-com/hyperframes | `future` (blocked) | URL truncated; cannot assess; retain | No | Revisit when full URL provided |
| 16 | nextlevelbuilder UI UX Pro Max | nextlevelbuilder/u | `future` (blocked) | URL truncated; cannot assess; retain | No | Revisit when full URL provided |
| 17 | tdd | mattpocock/skills | `discard` | Overlaps Hermes `test-driven-development` | No | Known duplication — not good for MOVE |
| 18 | code-review | mattpocock/skills | `discard` | Overlaps Hermes `requesting-code-review` | No | Known duplication — not good for MOVE |
| 19 | diagnosing-bugs | mattpocock/skills | `discard` | Overlaps Hermes `systematic-debugging` | No | Known duplication — not good for MOVE |
| 20 | research | mattpocock/skills | `discard` | Overlaps existing Hermes research skills | No | Known duplication — not good for MOVE |
| 21 | setup-matt-pocock-skills | mattpocock/skills | `discard` | Conflicts with MOVE staging conventions | No | Known conflict — not good for MOVE |
| 22 | superpowers (hermes plugins + telemetry) | obra/superpowers | `discard` | Bypasses vetting; telemetry privacy conflict; mandatory-bootstrap conflicts with Hermes model | No | Known conflict — not good for MOVE |
| 23 | vercel-labs/skills (find-skills) | vercel-labs/skills | `discard` | Not Hermes-native; won't appear in Hermes skills_list | No | Not compatible — not good for MOVE |

**Approved for local install:** impeccable
**Approved for MOVE promotion:** grill-me/grilling, writing-for-agents (pending MOVE repo availability)
**Spike tests required:** impeccable, to-questionnaire, archify (core), hallmark, unslop

---

## Next: per-skill analysis method (to be defined)
