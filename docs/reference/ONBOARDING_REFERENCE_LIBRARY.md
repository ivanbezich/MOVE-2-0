# MOVE Project Onboarding Reference Library (`tier-0-public`)

> **Status:** Reusable Research Baseline (C.O.R.E. Phase 1 — `CONCEIVE`)  
> **Source Run:** `dr-onboarding-holon-20261229` (Tracks A–D + Round-2 primary-source checks + NotebookLM cross-source contradiction audit)  
> **Privacy:** Strictly `tier-0-public` — zero personal/private notebook IDs, zero `tier-1-*` workspace paths.  
> **Purpose:** Durable reference library for designing the **MOVE Onboarding Holon** and for any future multi-repo, agentic, or venture-onboarding project.

---

## 1. Detailed Research Reports (Working Artifacts)

- [Track A — Template & Lifecycle Engines](../../staging/active/dr-onboarding-holon/track-a-template-lifecycle.md) (`copier-org/copier`, `cookiecutter` + `cruft`, `backstage/backstage`)
- [Track B — Agentic & Brownfield Onboarding Repos](../../staging/active/dr-onboarding-holon/track-b-agentic-brownfield.md) (`open-gsd/gsd-core`, `github/gh-aw`, `hyurtseven81/agentic-bootstrap`, `bmad-code-org/BMAD-METHOD`, `SapienXai/AgentOS`, `RudraSharma3/ai-operating-system`, `github/spec-kit`, `Fission-AI/OpenSpec`)
- [Track C — Handbook-First & Venture/Initiative Intake](../../staging/active/dr-onboarding-holon/track-c-handbook-venture-intake.md) (GitLab Handbook, PostHog Handbook, Basecamp *Shape Up*, `AGENTS.md` / `CLAUDE.md`)
- [Track D — MOVE Baseline Audit](../../staging/active/dr-onboarding-holon/track-d-move-baseline.md) (`S-114` spike, `onboarding-projects.md`, `WORKFLOW_business_holon_onboarding.md`, `workspace_service.py`)
- [Stage 2 — NotebookLM Cross-Source Synthesis](../../staging/active/dr-onboarding-holon/stage2-notebooklm-synthesis.md)

---

## 2. Verified Archetype Matrix

| Archetype / Repo | Status | Core Strength | Critical Failure Mode / Limit |
| :--- | :--- | :--- | :--- |
| **`copier-org/copier`** | `VERIFIED` (MIT) | Machine-owned `.copier-answers.yml`, typed YAML validators, Git 3-way `copier update`, version-gated `_migrations` | Issue #2954: `git apply` with `retcode=None` silently overwrites user edits on patches `>= 1 GiB`; `.rej` neglect; adjacent-line micro-conflicts |
| **`cookiecutter` + `cruft`** | `VERIFIED` | Huge template ecosystem; simple one-shot generation (`cookiecutter`); retrofit commit tracking (`cruft`) | Stateless generate-once drift (`cookiecutter`); brittle non-3-way merge & ownership blur (`cruft`) |
| **`backstage/backstage`** | `VERIFIED` (CNCF) | RJSF JSON Schema intake (`template.yaml`), Golden Paths, `catalog-info.yaml` discovery, TechDocs | Zero native Day-2 template inheritance/drift reconciliation; 20–30% small-team platform maintenance tax |
| **`open-gsd/gsd-core`** *(formerly `gsd-build/get-shit-done`)* | `VERIFIED` *(original archived)* | Brownfield `/gsd-onboard` + `/gsd-map-codebase` (`--fast`, `--focus`); fresh-context disk-state handoffs | Token explosion from parallel sub-agent waves; ecosystem-churn risk when coupling tightly to upstream prompts |
| **`github/gh-aw`** | `VERIFIED` | Recon-first `.github/aw/repo-factory.md`, read-only defaults, "safe outputs", hard credit caps (AIC/run, AIC/day) | Human PR-review flood unless scoped to ~30-second skim |
| **`bmad-code-org/BMAD-METHOD`** | `VERIFIED` | Mandatory brownfield "Document First" gate (`*document-project`) before Architect/PM act | Heavy skill/persona bloat ("enterprise theater") on small/medium tasks |
| **`Fission-AI/OpenSpec`** | `VERIFIED` | Lightweight delta-only specs (`ADDED`/`MODIFIED`/`REMOVED`) merged on archive | Comprehension–performance gap; weak cross-repo dependency tracking |
| **`github/spec-kit`** | `VERIFIED` | `specify init` + `constitution.md` + structured slash-command pipeline | Fixed-cost bureaucracy on small edits; executes flawed specs efficiently |
| **`SapienXai/AgentOS`** | `VERIFIED` | Dedicated `"Learn the project"` first mission before unlocking execution tasks | Tight runtime/kernel coupling |
| **`RudraSharma3/ai-operating-system`** | `VERIFIED` | Deterministic kickoff handshake verifying Git baseline & constraints | Temp-dir isolation is not an OS security sandbox (SSH/network exposure) |
| **`hyurtseven81/agentic-bootstrap`** | `PARTIALLY_VERIFIED` | Profile branching + live-project audit mode + progressive disclosure | Companion site indexed; public GitHub repo visibility unconfirmed |
| **GitLab Handbook** | `VERIFIED` | Handbook-first SSoT, 30-day onboarding issue templates, Buddy + MR-on-sight + DRIs | Multi-thousand-page sprawl, "zombie processes", silent async stalls, validation theater |
| **PostHog Handbook** | `VERIFIED` | 2–6 person autonomous teams, rare RFCs, `Concept -> Alpha -> Beta -> GA`, "fill the gap" day-one norm | ~10% fuzzy-ownership overlap tax; high IC cognitive load |
| **Basecamp *Shape Up*** | `VERIFIED` | 5-part Pitch (`Problem`, `Appetite`, `Solution`, `Rabbit Holes`, `No-Gos`), Betting Table, Circuit Breaker, Cool-Down | Breaks on undershaped non-technical work, external legal/compliance dependencies, low-trust teams |
| **`AGENTS.md` / `CLAUDE.md`** | `VERIFIED` *(incl. ETH Zurich / Gloaguen et al.)* | Minimal non-inferable root file (`<= 150–200` lines) + progressive disclosure | Auto-generated `/init` context files reduce/flatten success and inflate inference cost **>20%** (unnecessary over-exploration) |

---

## 3. Four Universal Onboarding Patterns (Converged Across Repos)

1. **Reconnaissance Precedes Interview (`map-first, ask-delta`):** Scan the existing directory/assets first into a compact 1-page inventory; interview the human *only* for missing decisions.
2. **Negative Constraints Go in the Root Contract First:** Populate hard **"Do NOT build/touch X"** limits in the root instruction file *before* creating a single backlog ticket (for non-software ventures: *"No custom code; use existing tools"*).
3. **Side-Capture for Stray Ideas (`capture` / `parking-lot`):** Route tangential ideas immediately to a flat parking lot (e.g., `CAPTURES.md` / `.move/parking-lot.md`) so Day-0 scope stays clean.
4. **Profile-Based Scaffolding (Not One-Size-Fits-All):** Branch one intake into lightweight, domain-specific starter profiles instead of forcing every initiative through a full software SDLC.

---

## 4. Five Core Tensions Any Onboarding Holon Must Resolve

1. **Comprehensive Docs vs. Minimal Root Context:** Separate always-loaded root context (`<= 150–200` lines, non-inferable boundaries/commands only) from on-demand indexed reference docs.
2. **Machine-Owned Immutable State vs. "Fill the Gap" Editing:** Strictly partition **Managed Core** (machine-owned, manifest-tracked) from **User-Owned Extensions** (human/agent editable, never overwritten on Day-2 update).
3. **Multi-Gate Venture Ceremony vs. Anti-Ceremony Velocity:** Size onboarding proportionally to blast radius & project type — zero enterprise theater for small repos; explicit blockers/compliance gates for real ventures.
4. **Deterministic Ownership / Safe Outputs vs. Fuzzy Autonomy:** Default to read-only recon, explicit DRIs at security/billing/cross-repo boundaries, and lightweight autonomy inside bounded pods.
5. **Manual-First Startup (`M1`) vs. Day-1 Automated Scaffolding:** Provision the minimum clean shell + descriptor + manifest on Day 1; defer custom software, SaaS, and heavy automation until real friction justifies it.

---

## 5. Five Unsolved Blind Spots (Where MOVE Can Differentiate)

1. Cross-repo & multi-venture dependency coordination *without* a 20–30% Backstage-style portal tax.
2. Bridging Git codebases with non-code business operations (Drive, Sheets, Calendar, legal/compliance).
3. Human review bottlenecks & comprehension gaps (keep diffs/briefs within a ~30-second human skim).
4. Unified lightweight security isolation + local/token compute budget governance.
5. Sustaining the onboarding holon itself without bitrot, silent overwrites, or upstream-repo churn.

---

## 6. Six Mandatory Red-Team Failure Modes

1. **Silent Large-Patch Overwrite & `.rej` Neglect** (`copier` #2954) — verify managed-path scoping & fail-closed exit codes.
2. **Context-Bloat Degradation & Token Burn** (Gloaguen et al. / `GSD`) — enforce minimal root budget + bounded sub-agent spend.
3. **Host Sandbox Escape & Prose-Only Guardrail Bypass** (`ai-operating-system`) — deterministic checks/hooks over Markdown prose.
4. **Static-Pass / Runtime-Fail & PR Flood** (`gh-aw` / `OpenSpec`) — require runtime smoke check + human-skim size bounds.
5. **Brownfield Legacy Stall & Doc Rot** (`spec-kit` / GitLab) — recon-first delta onboarding + staleness/pruning hooks.
6. **Business-Venture Dependency & Tooling Traps** (Shape Up / `S-114`) — compliance gates, Pre-Revenue Cutline, Windows `.gdoc`/`.cmd` guards.
