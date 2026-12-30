# DRAFT — GALILEO Knowledge-Seeking Framework Playbook

> **Status:** SANDBOX DRAFT (target home after approval: `capabilities/skills/galileo/references/knowledge-seeking-playbook.md`)
> **Design rule:** Progressive disclosure only — load *only* when executing deep research, multi-source synthesis, or contradiction hunting. Zero new databases, zero duplicate MOVE stores.

## 1. Framework Selection Matrix (9 Frameworks Mapped to GALILEO's 4 Roles)

| Framework | Core Mechanism | GALILEO Role | What to Borrow (Minimal, MOVE-Native) | What to Reject (Bloat / Anti-Pattern) |
| :--- | :--- | :--- | :--- | :--- |
| **SECI Model** *(Nonaka & Takeuchi)* | Tacit → Explicit → Combined → Internalized spiral | Curator / Researcher | **Externalization** (turn raw research leads into structured index entries + receipts) & **Combination** (merge multi-worker findings in `staging/active/`). | Heavyweight "Ba" rituals, recurring workshops, or auto-promoting session notes into `profile/`. |
| **Zettelkasten / Atomic Notes + A-MEM** | Single-idea atomic units, bidirectionally linked & evolving | Curator / True Seeker | Optional `related_to[]` entry IDs on `galileo-index.json` + one-claim-per-line discipline in `claims[]`. | New slip-box app, manual numbering schemes, or graph DB at `<250` entries. |
| **PARA & CODE** *(Tiago Forte)* | Organize by actionability (Projects, Areas, Resources, Archives) via Capture–Organize–Distill–Express | Curator | Map **CODE** directly onto existing MOVE lifecycle: Capture (`staging/inbox/` + `web-extract`) → Organize (`galileo-index.json` + tags) → Distill (`verified_excerpt` + `claims[]`) → Express (`citation-packet` to writer). | Creating a parallel `PARA/` folder tree or using `lessons.json` as a general Resources dump. |
| **KCS** *(Knowledge-Centered Service)* | *Solve Loop* (Use it, Flag it, Fix it) & *Evolve Loop* as byproduct of work | Curator / True Seeker | **Use it, Flag it, Fix it:** whenever a consumer uses an entry and finds it outdated/wrong, call `galileo_index.py set-status --status stale\|contradicted` immediately (no separate ticket system). | Dedicated ticketing platforms or mandatory human Gate-4 sign-off on routine `return_report` index fixes. |
| **ADR / RFD Method** | Immutable, Git-tracked decision records preserving *why* | Researcher / Citation Authority | Optional `decision_refs[]` linking an index entry to the ADR / receipt (`continuity/receipts/` or `docs/decisions/`) that relied on it. | Over-formal RFD review boards for reversible local changes. |
| **PRISMA 2020** *(Systematic Review)* | Transparent audit trail: Identification → Screening → Eligibility → Inclusion | Researcher | Optional compact `staging/active/dr-<run-id>-search-log.jsonl` recording exact query, source/engine, date, included/excluded reason, and blocked count. | Heavyweight systematic-review SaaS (Covidence/RevMan) or bloating `galileo-index.json` with rejected URLs. |
| **SIFT & Lateral Reading** | **S**top, **I**nvestigate source, **F**ind better coverage, **T**race claim to origin | True Seeker | Before accepting any `A3/A4` or surprising claim, run **1 independent cross-check** via a separate primary source (`A1/A2`) — never judge credibility from a single page vertically. | Treating fluent AI summaries or landing-page marketing copy as primary evidence. |
| **Toulmin Argumentation** | Claim → Evidence (Data) → Warrant → Backing → Qualifier → Rebuttal | True Seeker / Citation Authority | Use compact `{claim, evidence_ref, warrant, rebuttal}` structure **only** for disputed or high-blast-radius `A1/A2` architectural claims. | Forcing full 6-part Toulmin JSON onto every simple API quota or docs reference. |
| **GRADE** *(Evidence Quality)* | Structured evidence quality + certainty rating | Citation Authority | Pair existing **`authority_tier` (`A1–A4`)** with optional **`certainty` (`high \| moderate \| low`)** and **pass both through** `citation-packet.schema.json`. | Complex meta-analysis scoring calculators for qualitative software docs. |

## 2. Store Ownership Anti-Duplication Rule (Where Everything Lives)

| Artifact Kind | Canonical Home (Existing MOVE Store) | Size / Content Rule | Never Put Here |
| :--- | :--- | :--- | :--- |
| **Ephemeral raw web extracts & PRISMA search logs** | `<active_workspace>/staging/active/dr-<run-id>-*` | Run-scoped scratch; safe to prune after synthesis | `docs/knowledge/galileo-index.json`, `seed-vault` |
| **Task-scoped `[n]` citations & quote checks** | `capabilities/skills/grounded-citations/scripts/sources.py` ledger | Single report/review `[n]` ledger | `lessons.json`, `seed-vault` |
| **Durable verified source pointers & short excerpts** (`web_reference`, `repo_doc`, `gdrive_file`) | `docs/knowledge/galileo-index.json` (`tier-0-public`) · sibling `staging/active/galileo-index.json` (`tier-1-*` — *flagged for future move out of ephemeral `staging/active/` to sibling `docs/knowledge/`*) | Pointer + short excerpt only (target `≤ 400` chars; mark non-quotes `excerpt_kind: asset_descriptor`). Full docs stay at source / Drive. | `seed-vault` (`L-012`), `lessons.json`, `tier-1-*` in `move-common`, full articles/tables, or `artifact_slicer` `.cache/raw/` hashes |
| **Adoptable upstream repos** | `config/vendor-repos.yaml` (`L-012`) | Metadata, license, upstream URL | `seed-vault`, `galileo-index.json` as primary tracker |
| **Cloud / compute / SaaS / AI model resources** | `<active_workspace>/resources.json` (`status: staged\|paused`, `L-012`) | `${VAR_NAME}` placeholders only | `seed-vault`, `docs/knowledge/galileo-index.json` |
| **Repos / topics to explore soon** | Mission Control backlog (`OI-*`, `L-012`) | Scoped work item | `seed-vault` |
| **Principal-originated raw ideas & concepts** | `C:\src\seed-vault` (`cap-seed`, local-only, `L-012`) | Human-sparked concepts being incubated before Gate-1 | External repos, tools, URLs, or verified research pointers |
| **Agent traps, corrections & gotchas** | `docs/knowledge/lessons.json` (ACE loop) | `what failed / why / scope_tags` | Research notes, PARA Resources, or raw ideas |
| **Approved architectural/strategic decisions** | `continuity/receipts/` & repo ADRs / `docs/` | Immutable record of *why* | Unreviewed `staging/active/` drafts |

## 3. Research Mode Selector (Proportional Effort)

| Mode | When to Use | Minimum Playbook Steps |
| :--- | :--- | :--- |
| **Quick Lookup** | 1–2 official docs / CLI flag check | Step-0 Lookup Gate → fetch via `web-extract` → `A1/A2` tag + `verified_excerpt` |
| **Deep Evaluation** | Architecture choice, vendor/tool vetting, Rule 12 check | Step-0 → `dr-<run-id>-search-log.jsonl` (PRISMA-lite) → SIFT lateral check on claims → True Seeker contradiction check → `citation-packet` |
| **Systematic Review** | High-blast-radius core governance / multi-system RFC | Full `deep-research-fanout.md` + PRISMA-lite log + SIFT + Toulmin on disputed claims + GRADE (`authority_tier` + `certainty`) + Fresh reviewer |
