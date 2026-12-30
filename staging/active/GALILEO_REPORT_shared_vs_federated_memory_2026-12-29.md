---
report_id: GALILEO_REPORT_shared_vs_federated_memory_2026-12-29
capability_id: cap-galileo
permission_executed: return_report
active_workspace: c:\src\move
privacy_tier: tier-0-public
status: draft
date: "2026-12-29"
prior_report_ref: staging/active/GALILEO_REPORT_agent_memory_and_galileo_2026-12-29.md
sources_checked:
  - "web_reference (search_web summary + vertexaisearch redirects; exact canonical URLs require cap-web-extract before galileo-index.json promotion): taskade.com, sentra.app, github.com, reddit.com, mindstudio.ai, inovabeing.com, neo4j.com, aaif.io, medium.com, taktile.com, youtube.com (LLM Wiki & OKF)"
  - "web_reference (search_web summary + vertexaisearch redirects): unabyss.com, substack.com, zentor.ai, ivgraph.com, theaioperator.io, aibuilderclub.com, hjarni.com, ranjankumar.in, mono.software, towardsai.net, iqsource.ai, epsilla.com, mpt.solutions, gnu.support, effortlessacademic.com (Karpathy llm-wiki.md scale, QMD & failure critiques)"
  - "web_reference (search_web summary + vertexaisearch redirects): medium.com, github.com, memorylake.ai, codewithandrea.com, alook.ai, moring.ai, augmentcode.com, betterclaw.io, clockedcode.com, noriagentic.com, ayautomate.com (multi-repo AGENTS.md, CLAUDE.md, workspace root index & MCP memory)"
  - "web_reference (search_web summary + vertexaisearch redirects): martinfowler.com, cabinet-office.gov.uk, stackable.tech, github.io, dortort.com (multi-repo ADRs, co-located vs separate docs repo drift & PR friction)"
  - "web_reference (search_web summary + vertexaisearch redirects): claude.com, letsweft.com, sahaj.ai, iconikai.com, claudecodeguide.dev (Claude Code MEMORY.md 200-line/25KB rule, worktree scoping & PreToolUse hooks)"
  - "web_reference (search_web summary + vertexaisearch redirects): owasp.org, aurascape.ai, alice.io, microsoft.com, langprotect.com, maximem.ai, newordergroup.net, zealynx.io, infranodus.com, prava.dev, mem0.ai, cognee.ai, cockroachlabs.com, supermemory.ai, heym.run, couchbase.com, agent-context.org, promethium.ai, atolio.com (OWASP ASI06, tenant isolation, KV-cache & cognitive memory taxonomy)"
  - "repo_doc (dedup reference only): c:\\src\\move\\staging\\active\\GALILEO_REPORT_agent_memory_and_galileo_2026-12-29.md"
---

# GALILEO Report: Shared vs. Federated Agent Memory Topologies, Privacy Isolation & LLM Wiki Scale Thresholds

> **Permission:** `return_report` (non-authoritative research output staged in `staging/active/` — zero `continuity/`, `governance/`, `profile/`, or `docs/knowledge/` mutations).
> **Scope & Provenance Note:** External findings below come from `search_web` summaries (returned with `vertexaisearch.cloud.google.com` redirect links). Exact canonical URLs and verbatim excerpts were **not** extracted via `cap-web-extract` in this pass and must be verified before promoting any source into `docs/knowledge/galileo-index.json`. Per `task_envelope`, this report avoids duplicating [GALILEO_REPORT_agent_memory_and_galileo_2026-12-29.md](file:///c:/src/move/staging/active/GALILEO_REPORT_agent_memory_and_galileo_2026-12-29.md) (which already established Markdown+Git over vector/graph DBs, ACE counters, and deterministic validators) and focuses specifically on **multi-repo topology, mixed-tier isolation, and LLM Wiki scale thresholds**.

---

## 1. Executive Synthesis

1. **Pure separate "shared memory/docs" repos fail primarily from staleness and PR friction, while pure per-repo memory fails from global blind spots.**
   External engineering practice across multi-repo coding agents (`AGENTS.md`, `CLAUDE.md`) and Architecture Decision Records (ADRs) converges on a **scope-split hybrid**: repo-local facts and component decisions stay co-located inside each repository, while cross-cutting rules, shared skills, and system-wide architecture live in a lightweight workspace root / core governance repo — optionally bridged by read-only aggregation or scoped MCP lookup.
2. **Mixed-tier privacy requires physical/repository isolation plus strict write-path governance — never a shared mixed-tier pool.**
   Under OWASP Agentic Applications (`ASI06: Memory & Context Poisoning`) and multi-tenant RAG research, the top failure mode is the **"unpermissioned summary" flaw**: an agent summarizes confidential data into a shared memory store without preserving source ACLs, leaking across workspaces later. In addition, **procedural memory** (skills, runbooks, tool rules) carries the highest blast radius if contaminated by **episodic/entity** memory from private sessions. Public procedural memory and private entity/episodic memory must live in physically separated stores with one-way or HITL-gated promotion.
3. **Karpathy-style "LLM Wikis" pay off as a personal/single-writer synthesis layer around ~50–100+ raw sources, but degrade silently under multi-writer concurrency or unlinted "summary-on-summary" drift.**
   The April 2026 `llm-wiki.md` pattern (`raw/` immutable sources -> LLM-compiled `wiki/` -> periodic `lint` -> `QMD` hybrid search beyond flat `index.md`) works well up to roughly **~100 sources / ~400,000 words / a few hundred pages**. Below that threshold, a separate compiled wiki repo adds maintenance overhead, schema creep, and out-of-sight drift; beyond ~200 lines of startup context (`MEMORY.md` 200-line / 25 KB rule) or a few hundred pages, flat indexes saturate and require hybrid BM25/local search plus mandatory periodic lint/provenance checks.

---

## 2. Multi-Repo Agent Memory Topologies (What Works vs. What Fails)

*(Findings synthesized from 2025–2026 `search_web` summaries covering `AGENTS.md`/`CLAUDE.md`, ADR practice, Claude Code `MEMORY.md`, and enterprise RAG/MCP memory.)*

| Dimension | Option A: Separate Shared Memory / Wiki Sibling Repo | Option B: Shared Governance/Procedural Core Repo + Per-Repo Local Memory | Option C: Pure Federated Per-Repo Memory (with Read-Only Cross-Repo Lookup) |
| :--- | :--- | :--- | :--- |
| **Where Memory Lives** | Dedicated central repo (e.g., `org/memory`, `org/adrs`, or central LLM wiki) separate from all codebases. | Cross-cutting rules, reusable skills (`SKILL.md`), and core governance/lessons in a core repo; build/test/component ADRs inside each repo. | Every repo owns its own `AGENTS.md`, `docs/adr/`, and local memory; cross-repo context is discovered on demand via workspace-root index or read-only MCP/file reads. |
| **What Works in Practice** | Works for **non-engineer / Tech Writer / PM workflows** and decoupled public documentation portals where application CI noise blocks contributors. | **Industry convergence for multi-repo coding agents:** thin per-repo `AGENTS.md` (with `@AGENTS.md` bridge in `CLAUDE.md`), centralized shared skill packs, and a workspace-root map of sibling repos. | Lowest developer friction: PRs touch code and local docs/ADRs together (`docs/adr/`), preserving local ownership and zero cross-repo context-switching. |
| **Primary Failure Modes** | **1. "Out-of-sight, out-of-mind" drift:** Code changes in Repo X rarely trigger PRs in the separate memory repo.<br>**2. Dual-PR friction:** Engineers skip updating a second repo.<br>**3. Bottlenecked ownership:** Feels like external bureaucracy.<br>**4. Mixed-tier blast radius:** Combining public + private knowledge in one repo risks leaking private summaries to public-tier sessions. | **1. Scope creep into Core:** Dumping repo-specific quirks or fast-changing details into the core repo bloats startup context (`>200` lines) and lowers instruction compliance.<br>**2. Split-brain risk** if core rules and per-repo `AGENTS.md` contradict without clear precedence. | **1. Global blind spot:** Cross-cutting decisions (auth, shared protocols, ecosystem conventions) have nowhere natural to land.<br>**2. Fragmented discovery:** Agents/engineers must search across *N* repos.<br>**3. Orphaned decay:** Deprecated or low-traffic repos accumulate stale guidance.<br>**4. Multi-hop latency & token overhead** for cross-repo fan-out queries. |
| **Failure Prevention Pattern** | Requires automated CI drift detectors / webhooks from code repos or Git-backed CMS workflows; otherwise staleness is chronic. | Enforce strict scope split: Core holds **only** cross-cutting procedural rules & verified ecosystem lessons; repos hold local mechanics; workspace root holds a compact repo index. | Pair per-repo files with an automated read-only aggregator/catalog (or `QMD` / Backstage-style index) so global discovery does not require manual hunting. |

### Key Practical Findings on Coding-Agent Scoping
- **`AGENTS.md` + `CLAUDE.md` Bridge Pattern:** `AGENTS.md` has emerged as the open cross-agent standard (Agentic AI Foundation / Linux Foundation, read by Codex, Copilot, Cursor, and Claude Code). Teams avoid split-brain config by keeping shared build/repo instructions in `AGENTS.md` and placing `@AGENTS.md` inside `CLAUDE.md` when tool-specific overrides are needed.
- **Startup Budget Ceiling (Claude Code `MEMORY.md` benchmark):** Auto-memory loads only the **first 200 lines or 25 KB** of `MEMORY.md` at session start, keeping deeper topic files on-demand. Worktrees within the same Git repo share a single project memory pool (`~/.claude/projects/<project>/memory/`), whereas separate sibling repos are isolated unless booted from a shared workspace-root index (`mani`-style parent folder).
- **Enforcement Reality:** Prompt instructions (`AGENTS.md`/`CLAUDE.md`) do not reliably enforce cross-repo write boundaries on their own; teams rely on deterministic **tool hooks (`PreToolUse`)** and filesystem/repo permissions for hard isolation.

---

## 3. Privacy & Tenant Isolation in Mixed-Tier Agent Memory

*(Findings synthesized from 2025–2026 `search_web` summaries on OWASP ASI06, multi-tenant RAG isolation, and cognitive memory taxonomies.)*

### A. Specific Leakage & Poisoning Vectors
1. **The "Unpermissioned Summary" Flaw:** Even when raw private sources are access-controlled, an agent reading private data during a session often writes an abstracted summary (e.g., client names, contract figures, personal preferences) into a shared long-term memory store **without inheriting the source ACL/tier label**. Subsequent sessions in lower-trust contexts retrieve that summary, causing a silent leak with zero malicious prompt injection.
2. **OWASP `ASI06` — Persistent Memory & Context Poisoning ("MemoryTrap"):** Unlike stateless prompt injection (single turn), seeding untrusted instructions or false facts into persistent Markdown memory (`MEMORY.md`, shared wikis, or vector stores) survives session resets and reboots. Research highlighted how inspecting an untrusted repo, web page, or dependency output can trick an agent into writing standing poisoned instructions into its own memory layer.
3. **Shared Embedding / Pooled Index Filter Bypass:** In pooled vector stores relying solely on application-layer metadata filters (`WHERE tenant_id == X`), a single query bug or filter omission exposes adjacent tenant chunks. Post-retrieval filtering is considered unsafe; production systems enforce **mandatory pre-filtering** at the storage layer or **physical/index-level isolation**.
4. **Inference KV-Cache Side Channels:** On shared LLM serving infrastructure, prefix-caching / KV-cache reuse across unpartitioned tenants can leak prior session context if caching layers are not strictly keyed/partitioned by tenant identity.

### B. Separating Public Procedural Memory from Private Entity/Episodic Memory

Cognitive agent memory literature consistently separates three classes with distinct governance rules:

| Memory Class | What It Stores | Primary Risk | Isolation & Promotion Rule |
| :--- | :--- | :--- | :--- |
| **Procedural Memory** | Skills, runbooks, workflow rules, tool-use patterns, architectural lessons. | **Highest execution risk:** Poisoned or ad-hoc rules alter future tool behavior and bypass safety gates across all workspaces. | Store in `tier-0-public` (versioned in Git, code-reviewed, human-gated). **Never** allow unreviewed episodic/private-session writes to mutate procedural memory directly. |
| **Semantic Memory** | Verified domain facts, entity definitions, policies, source-backed syntheses. | **Drift & poisoning:** Unverified claims or private entity facts leaking into shared baseline truth. | Separate **shared public semantics** (source-backed, citable) from **private entity semantics** (physical repo/store boundary). Require provenance metadata. |
| **Episodic Memory** | Session transcripts, handoffs, timestamps, user corrections, private interactions. | **Highest privacy exposure:** Contains raw personal/org context, PII, and ephemeral workarounds. | Keep strictly isolated in private/workspace-local stores (`tier-1-*`) with TTL/purge paths. Never auto-promote an episodic workaround ("retry 5x worked once") into a global procedural rule. |

### C. Consensus Defense-in-Depth Controls
- **Physical / Repository-Level Isolation for Distinct Trust Tiers:** Keep `tier-0-public` and `tier-1-personal-private` in physically separate repositories/indexes (not merely tagged rows inside one shared repo) so a missing filter or accidental `git push` cannot expose private summaries.
- **Asymmetric Read / Zero-Auto-Write Boundary:** Higher-trust / private workspaces (`tier-1`) may safely read `tier-0-public` procedural knowledge; `tier-0-public` sessions must **never** read or ingest `tier-1` entity memory, and findings cannot cross from `tier-1` to `tier-0` without explicit sanitization and human-in-the-loop (HITL) approval.
- **De-Privileged Retrieval Injection:** Treat retrieved memory strictly as low-authority data (not system instructions), attach source provenance + trust scores, and enforce deterministic write gates (quarantine + schema/contract validation) rather than free-form agent self-edits.

---

## 4. Scale Thresholds & "LLM Wiki" (Karpathy-Style) Maintenance

*(Findings synthesized from 2025–2026 `search_web` summaries on Andrej Karpathy's April 2026 `llm-wiki.md` gist, QMD, and practitioner critiques.)*

### A. How the Pattern Works & Observed Numbers
- **3-Layer Structure:** Immutable `raw/` sources -> LLM-compiled `wiki/` Markdown pages with `[[wikilinks]]`, `index.md` catalog, and `log.md` -> schema/rules (`CLAUDE.md`/`AGENTS.md`).
- **Ingest Amplification:** Each new source typically causes the LLM to touch **~10–15 wiki pages** on ingest (trading higher upfront compilation tokens for lower query-time re-derivation).
- **Flat-Index Sweet Spot:** Works smoothly at **personal, single-writer scale up to roughly ~100 raw sources / ~400,000 words / a few hundred Markdown pages**.
- **Search Upgrade Threshold:** Past a few hundred pages (or when `index.md` / startup context exceeds ~200 lines / 25 KB), flat directory catalogs stop scaling cleanly and require a local hybrid search layer such as **QMD** (BM25 + vector + LLM reranking via CLI/MCP) or deterministic slicing.

### B. Where LLM Wikis Fail or Become Net Negative Overhead
1. **"Summary-on-Summary" Compounding Drift (Silent Knowledge Poisoning):** When the wiki grows large enough that subsequent queries and updates read *prior LLM-compiled wiki pages* instead of verifying against `raw/`, minor errors or biased compressions compound into confident-looking fiction while the provenance chain frays.
2. **Schema Creep & Formatting Churn:** Without strict deterministic validators (schemas, frontmatter linters), the LLM gradually drifts on naming, folders, and tags, turning human time into wiki-formatting debugging.
3. **Cognitive Surrender:** Fluent cross-linked Markdown lowers human scrutiny, allowing errors to harden unchallenged.
4. **Below-Threshold Overhead:** For small corpora (dozens of active docs/decisions), maintaining a separate compiled wiki adds ingest amplification (10–15 page edits per source) and sync overhead without outperforming simple indexed raw/curated docs + `grep`/slicing.
5. **Multi-Writer & Multi-Team Breakdown:** Plain Git/Markdown folders lack ACID transactions, row-level RBAC, and real-time concurrency; multiple agents or automated pipelines writing concurrently create merge conflicts, race conditions, and cross-link breakage.
6. **Mandatory Linting Tax:** Keeping an LLM wiki accurate requires recurring **lint passes** (contradiction hunting, orphan/broken-link cleanup, claim verification against `raw/`), which is itself ongoing token and operator cost.

---

## 5. Contradictions, Contested Claims & Research Gaps

- **Vendor / Community Benchmarks vs. Independent Evals:** As noted in the prior report, high accuracy claims (`92–94%` on LoCoMo/LongMemEval) and some LLM-Wiki vs. RAG cost-saving claims originate from vendor blogs or single-author personal setups; no rigorous controlled multi-repo enterprise benchmark was verified in `search_web` summaries comparing separate memory repos against co-located+indexed setups.
- **MCP Shared Memory vs. Git-First Files (Unresolved Tension):** Developer-tool summaries diverge between advocating a centralized dynamic MCP knowledge graph (`search_nodes` across repos) and advocating pure Git-tracked Markdown/JSON (`AGENTS.md` + `QMD`/BM25) for inspectability and diff-based contradiction tracking. In mixed-tier ecosystems, a single shared MCP graph re-introduces cross-tenant leakage risk unless partitioned per tier.
- **Citation / URL Verification Gap:** All web URLs surfaced by `search_web` are `vertexaisearch.cloud.google.com` grounding redirects. Exact canonical URLs, publication dates, and verbatim quotes (e.g., exact Karpathy `llm-wiki.md` gist URL, OWASP ASI06 specification page, Google's June 2026 Open Knowledge Format reference) remain **unverified at primary-source level** until fetched via `cap-web-extract`.
- **Internal Workspace Gap (Intentional per `allowed_sources`):** This task did not inspect `c:\src\move`'s current file counts, `lessons.json` growth trajectory, or sibling repo layouts (such as any existing or proposed `move-memory` repo). Recommendations below therefore separate **verified external patterns** from **architectural synthesis**.

---

## 6. Concrete Implications for MOVE (`move` vs. Sibling `move-memory` vs. Federated Per-Repo)

Evaluating the three candidate topologies against MOVE's mixed-tier constraint (`tier-0-public` common engine vs. `tier-1-personal-private` / org repos) and current zero-DB Git architecture:

### Comparison Against MOVE Constraints

| Option | Fit for `tier-0` Procedural Memory (`lessons`, skills, governance) | Fit for `tier-1` Private Entity / Episodic Memory | Maintenance, Drift & PR Friction | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **1. Keep Shared Procedural Knowledge in `move` + Co-located Repo Memory (Recommended Base)** | **Strong:** `AGENTS.md`, `skills/`, `lessons.json`, and `galileo-index.json` stay next to the engine contracts they govern (`verify_move_contracts.py`). Zero dual-PR drift. | **Strong if physically isolated:** Each `tier-1` sibling repo owns its own local `AGENTS.md` / memory / private `galileo-index.json`, with read-only lookup *into* `move`. | **Lowest drift & lowest overhead** at MOVE's current scale (small curated `lessons.json` + 35-entry `galileo-index.json`). Avoids empty/stale central wiki tax. | **Recommended Primary Topology** |
| **2. Separate Sibling `move-memory` Repo (Mixed or All-Shared)** | **Weak / High Friction:** Splits procedural lessons and skills away from `c:\src\move` contracts, recreating the "separate docs repo" staleness and dual-PR problem. | **Dangerous if mixed:** Any repo holding both `tier-0` and `tier-1` content risks the "unpermissioned summary" leak and accidental public sync/push. | **High overhead below ~100+ raw sources:** Adds a second repo to commit/sync on every lesson, plus cross-repo PR friction. | **Reject for mixed-tier or `tier-0` procedural memory** |
| **3. Pure Federated Per-Repo (No Shared Core Index)** | **Weak:** Cross-cutting lessons and governance skills fragment across sibling repos ("global blind spot"), causing inconsistent agent behavior. | **Strong isolation:** Each repo is an island. | Low per-repo friction, high ecosystem drift and duplicated lessons. | **Reject** (core already solves cross-cutting tier-0 sharing) |

### Actionable Design Guardrails (Synthesis for Principal Decision)

1. **Do NOT create a shared mixed-tier `move-memory` repo, and do NOT move `tier-0-public` procedural memory (`lessons.json`, `AGENTS.md`, skills) out of `c:\src\move`.**
   Keep `tier-0` procedural memory co-located with the MOVE engine in `c:\src\move` so contract checks (`verify_move_contracts.py`), lesson updates, and code/skill edits land in the same PR.
2. **Use Federated Physical Isolation by Privacy Tier (One-Way Read Only):**
   - `tier-1-personal-private` (or future org-private) sibling workspaces maintain their own private `AGENTS.md` / local memory / private `staging/active/galileo-index.json` **inside their own private repo boundary**.
   - Private workspaces may perform **read-only lookups** of `c:\src\move` (`tier-0-public`) procedural skills and lessons.
   - **Hard block on reverse bleed:** `tier-0-public` sessions never read `tier-1` repos; any generalized lesson discovered inside a `tier-1` session must pass through an explicit stripped/sanitized staging step (`tier-0` only, zero entity names/PII/secrets) and HITL sign-off before entering `c:\src\move`.
3. **Only Spin Up a Dedicated `tier-1` Personal Knowledge / LLM-Wiki Repo When Scale Crosses the Threshold — and Keep It Strictly `tier-1`:**
   If personal/domain research corpus growth reaches **~100+ immutable raw sources or hundreds of synthesized entity pages** (beyond what per-repo `AGENTS.md` + `lessons.json` + Google Drive Reference Library handle cleanly), a dedicated **`tier-1-personal-private`-only** knowledge sibling repo (following Karpathy's `raw/` + compiled `wiki/` + periodic `lint` + `QMD`/BM25 local search) becomes justified. Until that corpus volume exists, a separate compiled wiki repo will generate more drift and lint/PR maintenance than value.
4. **Enforce Deterministic Memory Boundaries Regardless of Topology:**
   - Keep startup-loaded instructions concise (`<200` lines, matching the `MEMORY.md` 200-line / 25 KB empirical ceiling) and rely on tag-filtered queries (`lesson_store.py query`) and on-demand slicing (`artifact_slicer.py`) for deeper recall.
   - Enforce cross-repo write boundaries via harness/hook/permission checks rather than prompt prose alone, and require every compiled knowledge page or `galileo-index.json` entry to link back to an immutable primary source (`raw/` or `verified_excerpt`) to prevent summary-on-summary drift.
