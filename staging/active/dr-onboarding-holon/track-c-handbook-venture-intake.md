# Track C — Handbook-First & Venture/Initiative Intake

> **Role:** Depth-2 atomic GALILEO research leaf (`return_report`, `tier-0-public`)
> **Date:** 2026-12-29
> **Scope:** GitLab Handbook, PostHog Handbook, Basecamp Shape Up, `AGENTS.md` / `CLAUDE.md` open standards — intake mechanisms, onboarding, anti-bloat/scope control, real-world friction, and failure modes.

---

## Executive Summary

- **Handbook-first scales async truth but rots into searchability bloat.** GitLab's single-source-of-truth (SSoT) handbook and automated onboarding issue templates enable all-remote self-service, yet routinely degrade into multi-thousand-page sprawl, stale "zombie processes," and "validation theater" unless paired with DRIs, MR-on-sight fixes, and human onboarding buddies.
- **Small autonomous teams optimize speed by accepting a fuzzy-ownership tax.** PostHog pairs 2–6 person cross-functional teams with rare/purposeful RFCs, a four-stage feature lifecycle (`Concept -> Alpha -> Beta -> GA`), and "fill the gap" onboarding—explicitly trading clean corporate boundaries for velocity while absorbing high IC context-switching load.
- **Fixed-appetite pitching replaces bottom-up estimation and rolling backlogs.** Basecamp Shape Up enforces strict scope control via 5-part pitches (`Problem`, `Appetite`, `Solution`, `Rabbit Holes`, `No-Gos`), no-backlog Betting Tables, and mandatory 2-week cool-downs—breaking down when shaping lacks technical depth, teams carry external dependencies, or leadership lacks trust in Hill-Chart visibility.
- **Agent instruction budgets empirically penalize bloat.** Both Anthropic's `CLAUDE.md` guidance (`< ~200 lines`) and the Linux Foundation-stewarded `AGENTS.md` open standard converge on minimal, non-inferable rules plus progressive disclosure; ETH Zurich / LogicStar.ai evaluation (*Gloaguen et al.*) found auto-generated context files *reduced* task success (~0.5%–2%) while inflating inference costs by 20%–23% via unnecessary over-exploration.
- **Synthesis for project onboarding:** Keep the always-loaded entry surface ruthlessly small (an index + hard non-obvious boundaries), bind every new initiative to an explicit appetite and no-gos list *before* creating tickets, stage maturity explicitly (`Concept -> Alpha -> Beta -> GA`), and make "fix the gap you hit" a day-one obligation rather than a separate documentation project.

---

## Per-Source Verified Matrix

| Source | Verified Canonical URL(s) | Intake Mechanism | Onboarding Mechanism | Anti-Bloat / Scope Control | Real-World Failure Modes / When It Breaks |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GitLab Handbook** | `https://handbook.gitlab.com/handbook/all-remote/handbook-first/`<br>`https://handbook.gitlab.com/handbook/people-group/general-onboarding`<br>`https://handbook.gitlab.com/handbook/product/product-development-flow` | Product Development Flow validation track managed via standardized GitLab issue templates and labels; problem validation precedes building. | Dogfooded, self-driven, async onboarding issue template (30-day main section + role/department subsections) linking directly into SSoT handbook pages, paired with an Onboarding Buddy. | **Handbook-First + MR Rule:** processes live in the handbook before meetings; anyone (including day-1 hires) may open an MR to fix broken/stale docs. Content DRIs own sections; aggressive archiving/staleness bots combat decay. | **Handbook fatigue / bloat:** thousands of pages bury policies 4–5 levels deep; native search returns overlapping stale/active hits so people fall back to Slack. **Stale documentation ("zombie processes"):** templates point to deprecated tools/URLs. **Silent failure:** introverted hires check boxes or stall silently on day-1 async blockers across time zones. **Validation theater:** teams fill the Problem Validation template as red tape to rubber-stamp pre-decided builds. |
| **PostHog Handbook** | `https://posthog.com/handbook/company/small-teams`<br>`https://posthog.com/handbook/people/onboarding`<br>`https://posthog.com/handbook/product/feature-previews` | Rare, purposeful **RFCs** (and direct GitHub issues/PRs for smaller changes) inside autonomous small teams; new products/features enter an explicit 4-stage lifecycle: **`Concept`** (Coming soon / waitlist) → **`Alpha`** (feature-flagged, closed hand-picked testing) → **`Beta`** (opt-in Previews tab) → **`GA`** (pricing, packaging, launch docs). | Self-serve, fast ramp-up straight into real work (shipping code or owning customers) with no multi-week training room. **"Fill the gap" rule:** new hires who hit missing/unclear docs update the handbook themselves and ask questions in public channels. | **Small teams (2–6 people)** with end-to-end ownership; "no design by default" and PMs as non-gatekeepers prevent approval chains. RFCs are reserved for cross-cutting decisions requiring collaboration rather than routine work. | **Fuzzy ownership / "no-man's land":** edge cases fall between teams or two teams overlap (~10% confusion tax accepted for speed). **High IC cognitive load / context switching:** engineers juggle code, support, docs, releases, and strategy without PM/QA buffers. **Creeping process vs. autonomy:** scaling past 200+ people pulls toward layers; hires from traditional orgs struggle with radical accountability. **Org-change friction:** dissolving/merging teams stalls velocity (often better to move ownership than reshuffle people). |
| **Basecamp Shape Up** | `https://basecamp.com/shapeup` *(book chapters returned via redirect; see Full Source URLs)* | **5-part Pitch** replacing raw backlog items: (1) Problem, (2) Appetite, (3) Solution (breadboards / fat-marker sketches), (4) Rabbit Holes, (5) No-Gos. **Betting Table** selects bets for the next 6-week cycle; unselected pitches do *not* roll into a permanent backlog. | Built-in **Cool-Down** (2-week break between 6-week cycles) for ad-hoc bugs, exploration, tech debt, and betting; low-fidelity shaping preserves implementation autonomy for the build team rather than prescribing tasks upfront. | **Fixed time, variable scope (`Appetite`):** asks "how much time is this worth?" instead of "how long will it take?" **Rabbit holes** de-risk traps before coding. **No-Gos** explicitly block scope creep. **Circuit Breaker:** unfinished bets do not auto-extend; they reset or die. | **Undershaped work:** non-technical shapers miss architectural traps, causing build teams to burn the cycle on surprises. **Over-specified UI too early:** pixel-perfect mockups during shaping lock teams into rigid assumptions. **Circuit-breaker panic:** hard cutoffs feel punishing or clash with fixed enterprise customer commitments. **Hidden cross-team dependencies:** breaks down when teams are blocked by platform squads, legal/compliance, or external QA gates. **High-trust/seniority requirement:** removing standups and task tracking (Hill Charts instead) triggers management panic back into command-and-control in low-trust or junior orgs. |
| **`AGENTS.md` / `CLAUDE.md` Open Standards** | `https://agents.md/`<br>Linux Foundation AAIF announcement (`linuxfoundation.org`)<br>Anthropic `CLAUDE.md` docs (`claude.com`)<br>ETH Zurich / LogicStar.ai evaluation (`Gloaguen et al.`) | Repository-level Markdown instruction files loaded automatically at session start (`AGENTS.md` stewarded by Linux Foundation's AAIF; `CLAUDE.md` native to Claude Code, often symlinked `AGENTS.md -> CLAUDE.md`). Nested subdirectory files override root rules. | Acts as a minimal **"README for Agents"** holding only non-inferable facts: exact build/test/lint commands, architectural boundaries, and safety landmines. **Progressive disclosure:** root index stays thin; detailed playbooks load on demand from modular `SKILL.md` files or deep reference docs. | **Instruction budget (`~150–200 lines` max for root files; 30–50 lines for pure rules).** Checkable directives with a 1-line "why." Rules enforceable by linters, git hooks, permission denies, or CI are *removed* from Markdown guidance. PR review gate prevents append-only "Never do X" sprawl. | **Context rot / "ball of mud":** append-only rules dilute LLM attention when everything is marked `CRITICAL`/`ALWAYS`, reducing rule compliance. **Empirical cost & accuracy penalty (*Gloaguen et al.*):** auto-generated `/init` context files *lowered* success rates (~0.5% SWE-bench Lite, ~2% context-file benchmark) and *raised* inference costs 20%–23% via redundant exploration/tests; even human-written files carried a ~19% token cost penalty for modest (~2.4%) or flat gains. **Guidance ≠ enforcement:** Markdown rules cannot substitute for deterministic hooks/permissions on hard safety boundaries. |

---

## Transferable Patterns for Business + Technical Project Onboarding

1. **Two-Layer Onboarding Surface (Thin Root + Progressive Depth)**
   - Combine the `AGENTS.md` / `CLAUDE.md` **≤ 150–200 line root budget** with **progressive disclosure**: a single minimal entry file holding only non-inferable facts (exact commands, canonical owners/DRIs, hard safety boundaries, links to conditional playbooks), keeping deep SOPs and specs on disk until triggered.
   - Avoid auto-generating bloated onboarding docs; treat every line added to the root surface as a recurring tax on both human and agent attention.

2. **Issue-First Onboarding With a Human Escape Hatch**
   - Adopt GitLab's **self-driven onboarding checklist issue** (30-day core + role-specific track) pointing to canonical SSoT pages rather than copying prose into slides/emails—*and* pair it with an explicit **human buddy / escalation path** so async blockers or silent stalls surface immediately.

3. **"Fill the Gap" as Day-One Maintenance (Not a Separate Doc Sprint)**
   - Adopt PostHog's **"fill the gap"** norm (plus GitLab's MR-on-sight rule): the onboarding user (human or agent) fixes missing, ambiguous, or stale instructions *at the moment of friction* via PR/MR. Pair each handbook area with a single DRI and periodic pruning so old rules are deleted rather than appended forever.

4. **Bound Initiatives Before Creating Backlogs (Pitch + Appetite + No-Gos)**
   - For both business and technical initiatives, require a lightweight **5-part Shape Up Pitch** (`Problem`, `Appetite`, `Rough Solution`, `Rabbit Holes`, `No-Gos`) before moving into execution. Replace infinite rolling backlogs with explicit periodic selection (Betting Table) and mandatory **Cool-Down** windows for cleanup, tech debt, and learning.
   - Keep shaping cross-functional (technical + product/business) to prevent "undershaped" surprises.

5. **Explicit 4-Stage Feature/Venture Maturity (`Concept -> Alpha -> Beta -> GA`)**
   - Adopt PostHog's lightweight lifecycle vocabulary with clear producer/consumer expectations: `Concept` (interest/validation, no heavy build), `Alpha` (flagged/hand-picked test), `Beta` (opt-in preview + feedback loop), `GA` (docs, pricing/SLA, operational readiness).

6. **Separate Deterministic Enforcement From Markdown Guidance**
   - Never rely on handbook prose or `AGENTS.md` bullets for hard security, compliance, or secret-handling boundaries. Enforce those via CI checks, linters, hooks, and permissions; reserve Markdown for non-obvious context and rationale ("why").

---

## Contradictions / `gaps[]`

### Key Contradictions Across Sources
- **Write Everything Down (GitLab) vs. Keep Root Minimal (AGENTS.md / ETH Zurich):** GitLab pushes comprehensive "handbook-first" documentation of every process; `AGENTS.md`/`CLAUDE.md` research proves that front-loading comprehensive context degrades agent success and adds ~19%–23% cost. *Resolution:* Separate **always-loaded operating context** (strictly ≤ 200 lines, non-inferable landmines) from **on-demand deep reference** (indexed, DRI-owned, pruned).
- **Zero-Backlog Hard Reset (Shape Up) vs. Continuous Validation Tracks (GitLab):** Shape Up kills unselected/unfinished bets outright (circuit breaker); GitLab tracks multi-stage validation issues continuously. *Resolution:* Use continuous lightweight tracking only for *Concept/Problem discovery*, and apply fixed-appetite bets + hard cutoffs once committing build capacity.
- **Radical Autonomy & Fuzzy Ownership (PostHog) vs. Explicit DRIs & Compliance (GitLab):** PostHog tolerates a ~10% overlap/"no-man's land" tax for speed; GitLab relies on explicit DRIs and standardized templates to stay coherent at larger scale. *Resolution:* Early/small pods can run PostHog-style autonomy, adding DRI boundaries and light gates only where security, billing, or cross-pod dependencies emerge.

### `gaps[]`
1. **Direct canonical URL verification for sub-pages:** Several search results returned Google Grounding redirect URLs rather than final resolved destinations (e.g., exact GitLab MR-rule page, exact `basecamp.com/shapeup` chapter slugs such as `/1.5-chapter-06`, `/2.1-chapter-07`, `/2.2-chapter-08`, and the exact arXiv/PDF URL for Gloaguen et al. *"Evaluating AGENTS.md"*). Direct HTTP fetching was not performed in this leaf run.
2. **Exact PostHog URL path anomaly:** One search snippet printed `posthog.com/handbook/company/small-themes` (apparent typo for `small-teams`); canonical slug should be confirmed before linking externally.
3. **Human vs. Agent quantitative benchmarks:** *Gloaguen et al.* measures **coding agent** performance on Python benchmarks (`SWE-bench Lite` and `CTXbench`/`AGENTbench`, 12 smaller repos). It does **not** directly quantify non-coding business onboarding or human handbook length thresholds (the 150–200 line budget is practitioner/Anthropic consensus rather than a randomized human trial).
4. **Longitudinal failure-mode telemetry:** GitLab and PostHog openly document structural trade-offs, but neither source provides quantitative internal failure rates (e.g., % of onboarding issues blocked >24h or % of validation issues that become "validation theater").

---

## Full Source URLs

- GitLab Handbook — Handbook-First: `https://handbook.gitlab.com/handbook/all-remote/handbook-first/`
- GitLab Handbook — General Onboarding: `https://handbook.gitlab.com/handbook/people-group/general-onboarding`
- GitLab Handbook — Product Development Flow: `https://handbook.gitlab.com/handbook/product/product-development-flow`
- PostHog Handbook — Small Teams: `https://posthog.com/handbook/company/small-teams`
- PostHog Handbook — Onboarding: `https://posthog.com/handbook/people/onboarding`
- PostHog Handbook — Feature Previews / Early Access Lifecycle: `https://posthog.com/handbook/product/feature-previews`
- Basecamp — Shape Up (Online Book): `https://basecamp.com/shapeup`
- `AGENTS.md` Open Standard: `https://agents.md/`
- Linux Foundation (AAIF / `AGENTS.md` announcement — cited via `linuxfoundation.org` search result)
- Anthropic Claude Code `CLAUDE.md` documentation (cited via `claude.com` search result)
- Gloaguen et al., *"Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?"* (ETH Zurich / LogicStar.ai — cited via `upsun.com`, `onext.es`, `infoq.com`, `gitconnected.com`, `aiweekly.co` search summaries; direct preprint URL not resolved in search output)
- Additional practitioner critiques referenced via search summaries: `ryansinger.co`, `37signals.com`, `juststeveking.com`, `learnshapeup.com`, `aihero.dev`, `roughworks.ca`, `xtrace.ai`, `slab.com`, `posthog.com` blog/docs.
