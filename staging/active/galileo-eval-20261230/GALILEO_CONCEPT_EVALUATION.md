# GALILEO (`cap-galileo` v2.1.2) — Concept Evaluation & Deep Research Report

- **Session:** `S-170` (`main@1bd7785`, sandboxed in `staging/active/galileo-eval-20261230/` — zero canonical edits)
- **Lead:** DAVINCI (`cap-davinci` v0.3.6) + 3-Lens Advisory Council (`ai-systems-engineer`, `business-org-architect`, `solution-architect`)
- **Privacy Tier:** `tier-0-public`
- **Permission Executed:** `return_report`

---

## 1. Pushback Gate: Critique of the Original Goal

### Verified SoT vs. Hypotheses/Priors
- **Verified SoT:**
  - `cap-galileo` v2.1.2 parity between `capabilities/skills/galileo/SKILL.md` and `.agents/skills/galileo/SKILL.md` is `True`.
  - `docs/knowledge/galileo-index.json` passes `galileo_index.py validate` with **44 entries** (`43 verified`, `1 stale`, `0 contradicted`), size **41.4 KB (~10,354 est. tokens)**.
  - Live defects verified deterministically in `galileo-index.json` and `scripts/galileo_index.py` (detailed in §2 below).
- **Hypotheses/Priors in the Principal's prompt:**
  - *"Its already pretty good"* — **Partially false.** Structurally the charter, schemas, and 3-permission boundary are strong, but runtime data integrity and True Seeker adoption have real P0/P1 defects.
  - *"it need some skill references of how to perform academic and structured research... a playbook of knowledge seeking frameworks"* — **Risk of shelfware & context bloat.** Adding a passive playbook reference *without* fixing CLI validation, schema passthrough, and the KCS loop will just add tokens to load while leaving the actual defects untouched.

### (a) Challenge (Zero Softening)
Adding 5–9 knowledge engineering frameworks (SECI, Zettelkasten, PARA & CODE, KCS, ADR/RFD, plus academic frameworks) as prose reference docs **before** fixing `galileo_index.py`'s silent data corruption and unused True Seeker fields treats a **validation and workflow-adoption problem** as a **missing-text problem**. Worse, combining PARA, Zettelkasten, SECI, and KCS inside a single skill risks duplicating existing MOVE stores (`staging/{inbox,active,outputs}/`, `lessons.json`, ADRs/receipts, `grounded-citations/sources.py`) and blowing up context-window cost.

### (b) Concrete Failure Case
If we drop a rich "Knowledge-Seeking Playbook" into `capabilities/skills/galileo/references/` without tightening `galileo_index.py` and `citation-packet.schema.json`:
1. Agents keep pasting stringified Python lists (`"['drive'"`) into tags because `cmd_add_entry` doesn't validate tag format.
2. Agents keep storing meta-descriptions in `verified_excerpt` because nothing flags non-quote stubs.
3. Even when an agent dutifully assigns `authority_tier: A1`, `build_citation_snapshot()` **silently strips it** before handing the packet to `technical-writer`, `folio`, or `scriba`.

### Improved Goal (Taken Over for This Run)
> **Improved Goal:** Audit `cap-galileo` v2.1.2's **actual code, schemas, live index, and contracts** empirically; benchmark against current academic/agentic research practice (PRISMA 2020, SIFT/lateral reading, Toulmin, GRADE, HippoRAG/LightRAG/A-MEM); distill **only the minimal non-duplicative mechanisms** from the 5 named frameworks into a concise draft playbook reference; convene the 3-lens council (`ai-systems-engineer`, `business-org-architect`, `solution-architect`); and deliver a **surgical, backward-compatible, rollback-ready Deployment Plan** in `staging/active/galileo-eval-20261230/` — using free/local endpoints for synthesis and logging every step.

---

## 2. Empirical Audit — 10 Verified Defects in `cap-galileo` v2.1.2

| # | Severity | Root Cause | Verified Evidence (`main@1bd7785`) | Concrete Failure Mode | Minimal Fix |
| :---: | :---: | :--- | :--- | :--- | :--- |
| **1** | **P0** | `doc-contract` | `SKILL.md` says *"zero literal Drive IDs or secrets in Git"*, while `gdrive-knowledge-hosting.md` **requires** immutable `drive_file_id` and `galileo-index.json` has **11 literal public `drive_file_id` values**. | Agents either violate `SKILL.md` or break `gdrive_file` schema validation; false-positive security reviews. | Clarify `SKILL.md`: ban literal *tier-1/private* Drive IDs & secrets; allow immutable *public* `tier-0-public` `drive_file_id` pointers. |
| **2** | **P1** | `cli` | **6 `web_reference` entries** have corrupted tags starting with `"['drive'"` (`web-apps-script-quotas-2026`, `web-apps-script-time-triggers-2026`, `web-drive-api-quotas-2026`, `web-workspace-api-usage-tiers-2026`, `web-drive-for-desktop-mount-2026`, `web-cloud-run-scheduled-jobs-2026`). | Tag-filtered `galileo_index.py query --tag drive` silently misses all 6 entries. | Add tag regex check in `cmd_add_entry` / `validate_index_data()` (warn first, error on strict); repair the 6 entries in one surgical commit. |
| **3** | **P1** | `workflow-adoption` | **11 `gdrive_file` entries** (`gdrive-ref-001..004`, 7 brand assets) store meta-descriptions (*"Verified public ... housed in 00_MOVE_Engine/..."*) in `verified_excerpt` instead of verbatim quotes. | Violates `true-seeker-and-citations.md` ("excerpt rule"); gives downstream writers false confidence that quotes are verified. | Add optional `excerpt_kind` (`verbatim \| asset_descriptor \| lead_only`) so non-quote assets are explicitly typed rather than disguised as quotes. |
| **4** | **P1** | `schema` + `cli` | **38/44 entries (86%)** omit `authority_tier` (`0 A1, 6 A2, 0 A3, 0 A4`). Worse, `citation-packet.schema.json` omits `authority_tier`, and `build_citation_snapshot()` **strips it** on handoff! | Even when GALILEO grades a source, writers & `SCRIBA` never receive the tier. | Add optional `authority_tier` (`A1–A4`) to `citation-packet.schema.json` and pass it through in `build_citation_snapshot()`. |
| **5** | **P1** | `cli` | `validate_index_data()` checks duplicate `entry_id` only — **no URL, `drive_file_id`, or `repo_path` dedup**. | Duplicate entries under different `entry_id` slugs split backlinks and double index bloat. | Add normalized URL / `drive_file_id` / `repo_path` duplicate **warning** (not hard error on existing baseline until reviewed). |
| **6** | **P2** | `workflow-adoption` | **0/44 entries** populate `contradicts[]`, **0/44** populate `superseded_by`; only `1 stale` entry (`gdrive-intake-davinci-org-bundle-v2`). | True Seeker contradiction hunting is designed in prose but barely triggered in live runs. | Wire a lightweight KCS "Use it, Flag it, Fix it" trigger + `related_to[]` cross-links into `deep-research-fanout.md` and Harvest. |
| **7** | **P2** | `schema` | `accessed_date` is only `type: string, minLength: 10` (no ISO date check); **no TTL / `stale_after` / `review_cadence`**. | Time-sensitive quota/pricing/API docs stay `verified` indefinitely until manually noticed. | Add optional `stale_after` (ISO date) and validate `accessed_date` format as warnings first. |
| **8** | **P2** | `cli` / scale | `galileo-index.json` is **41.4 KB (~10.3k tokens)** at 44 entries. `cmd_query` scans linearly; no `related_to[]` links. | Fine at 44 entries, fragile at 500+; agents waste context if they read it raw without `artifact_slicer.py`. | **Do NOT** add SQLite/Graph DB yet. Keep JSON + enforce `artifact_slicer.py` (`>16 KB`) and add optional `related_to[]` links; revisit SQLite only at `>= 250` entries. |
| **9** | **P2** | `workflow-adoption` | No structured **PRISMA 2020 search audit trail** (queries run, databases/sources checked, exclusion rationale, blocked count). | Cannot reproduce *why* a deep research run missed a key paper or source. | Add a compact `search-log.jsonl` template in `staging/active/` for `deep-research-fanout.md` runs (never bloated into `galileo-index.json`). |
| **10** | **P2** | `schema` | `claims[]` is optional flat strings (11/44 entries) — not linked to evidence/warrant/rebuttal or automated SIFT/lateral check. | Conflates claims with raw quotes; makes faithlessness audits harder. | Document optional Toulmin fields inside the playbook (`claim`, `evidence_ref`, `warrant`, `rebuttal`) for high-stakes `A1/A2` disputed claims only. |

---

## 3. External Research Synthesis (Current Practice, 2025–2026)

1. **Citation Hallucination Taxonomy:** Deep research agents fail in two distinct ways — *existence failure* (fabricated refs/DOIs) and *faithfulness failure* (real source exists, but agent distorts what it claims). Our Defect #3 (`verified_excerpt` meta-descriptions) creates a direct faithfulness blind spot.
2. **Process-Aware Evaluation & PRISMA 2020:** End-to-end report grading hides intermediate trajectory failures (bad search tree, premature convergence, compounding summarization drift). PRISMA 2020 counters this via structured identification → screening → eligibility → inclusion logs.
3. **SIFT & Lateral Reading:** LLMs default to *vertical reading* (trusting fluent single-page text). Programmatic lateral reading forces a separate cross-check against independent primary sources (`authority_tier` A1/A2) before adopting a claim.
4. **GraphRAG vs. HippoRAG 2 vs. LightRAG vs. A-MEM:**
   - Full Microsoft GraphRAG incurs massive indexing/query token overhead (overkill for MOVE's 44-entry repo index).
   - **HippoRAG 2** excels at multi-hop retrieval with flat-RAG prompt sizes; **LightRAG** excels at incremental updates/deletions.
   - **A-MEM** (Zettelkasten-inspired agentic memory) shows that **atomic, bidirectionally linked notes that evolve when new evidence arrives** beat static flat stores — directly achievable in MOVE with lightweight `related_to[]` + `superseded_by` + `contradicts[]` fields, **without** standing up a graph database!

---

## 4. What Not to Change (Verified Strengths)
- The **3-Permission Boundary** (`return_report` / `file_approved_finding` / `adopt_as_authoritative`) is clear and safe.
- **Privacy-tier isolation** (`tier-0-public` vs `tier-1-personal-private`) is schema-enforced and tested by `galileo_index.py`.
- **`artifact_slicer.py`** (`>16 KB` skeletonize/peek) already solved raw JSON context bloat (15.83x compression on `galileo-index.json`, 5.51 ms!).
- **`grounded-citations/scripts/sources.py`** already handles task-scoped `[n]` ledgers and verbatim quote verification cleanly.
- **Non-prose / non-spawning boundary** prevents GALILEO from drifting into unverified blog writing or uncontrolled subagent recursion.

*Note on source pointers:* External synthesis was gathered via `search_web` during `S-170` (vertexaisearch redirect links; direct canonical URL verification via `cap-web-extract` is recommended before promoting any external entry into `docs/knowledge/galileo-index.json`).
