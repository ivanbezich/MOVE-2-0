---
report_id: GALILEO_REPORT_agent_memory_and_galileo_2026-12-29
capability_id: cap-galileo
permission_executed: return_report
active_workspace: c:\src\move
privacy_tier: tier-0-public
status: draft
date: "2026-12-29"
sources_checked:
  - https://arxiv.org/abs/2510.04618 (note: redirect via search_web for Zhang et al. ACE paper; exact URL to verify before index promotion)
  - https://mem0.ai
  - https://github.com/getzep/graphiti (via search_web Zep/Graphiti summary)
  - https://www.letta.com (via search_web Letta/MemGPT summary)
  - https://unmarkdown.com (file-based markdown vs vector DB)
  - https://datalumina.com (TurnRegistry / deterministic hooks vs prompt rules)
  - https://arxiv.org (HALLMARK bibliographic verification cascade)
---

# GALILEO Report: External Agent Memory, ACE Playbooks & Grounded Citation Verification

> **Permission:** `return_report` (non-authoritative research output staged in `staging/active/` — zero `continuity/`, `governance/`, or `profile/` mutations).
> **Note on URLs:** Web search returned vertexaisearch redirect links; before promoting any entry into `docs/knowledge/galileo-index.json`, resolve canonical URLs directly via `cap-web-extract` (`mode: verbatim-text`) to satisfy `verified_excerpt` requirements.

## 1. Executive Synthesis (4 External Findings)

### A. File-Based Markdown + Git Is Winning for Coding / Governance Agents
- **External consensus (2025–2026):** While multi-tenant consumer apps use vector DBs (`Mem0`) or bi-temporal knowledge graphs (`Zep`/`Graphiti`), **coding and engineering agents heavily favor Markdown/JSON + Git as the authoritative store of record** (with lightweight local BM25/SQLite indexing only when file count outgrows prompt budgets).
- **Why:**
  - *Inspectability & debugging:* If you can't `grep` it, `diff` it, and delete a line from it, staleness and contradiction become black-box failures.
  - *Contradiction resolution:* Vector retrieval pulls competing old and new chunks together and leaves reconciliation to stochastic LLM attention. Explicit files with frontmatter (`status: deprecated`, `superseded_by`) + `git diff` make supersession deterministic.
  - *KV-cache economics:* Keeping a concise, static core index (`<200` lines) loaded consistently at session start preserves prompt-cache hit rates rather than injecting variable vector chunks every turn.
- **Implication for MOVE:** MOVE's bet on **zero-DB, Git-tracked JSON/Markdown** (`galileo-index.json`, `lessons.json`, `continuity/`) is **aligned with current external practice**. Do **not** add a vector DB or graph DB.

### B. Memory Framework Patterns Worth Borrowing (Without Adopting Their Infra)

| Framework | Core Pattern | Borrow for MOVE? | Reason |
| :--- | :--- | :--- | :--- |
| **ACE** (Zhang et al., *Agentic Context Engineering*) | **3-role loop:** Generator -> Reflector -> deterministic Curator merging itemized delta bullets with `helpful`/`harmful` counters | **YES — partially already built** | Prevents *brevity bias* & *context collapse*. MOVE already has `lessons.json` with `helpful_count`/`harmful_count`, **but no Reflector/Curator hook increments them**. |
| **Letta (MemGPT)** | Tiered memory: Core (resident in prompt) / Recall (searchable history) / Archival (long-term) | **YES — conceptually** | Maps cleanly to `AGENTS.md` + `lessons.json` (Core, queried by tag), `continuity/quarantine/` + handoffs (Recall), and `staging/outputs/archive/` + Drive Reference Library (Archival). |
| **Zep / Graphiti** | Bi-temporal validity intervals (`valid_from`, `superseded_at`) | **Lightweight field only** | No graph DB needed; keep explicit `status: verified|stale|contradicted` + `superseded_by` + `updated_at` in `galileo-index.json` and `lessons.json`. |
| **Mem0** | Automated fact/vector extraction + multi-signal fusion | **NO for `move-common`** | Adds embedding/DB infra and risks silent extraction drift; acceptable only as an opt-in experiment in `tier-1` personal apps if scale demands it. |
| **LangMem** | LangGraph-native memory nodes | **NO** | Framework-coupled; MOVE is harness-agnostic. |

### C. Why Prompt-Only "Facts, Not Priors" Rules Keep Failing
- **External consensus:** Pure prompt rules fail in long agent loops due to attention drift and the model's helpfulness bias. Production research systems split **Proposer (probabilistic LLM)** from **Validator (deterministic hook/script)** and **fail closed**.
- **Two high-leverage patterns:**
  1. **`TurnRegistry` / Allowlist Checkers:** Retrieval tools register fetched source IDs/URLs for the active turn; a deterministic post-check verifies cited markers exist in that registry (rejects unverified IDs instead of trusting prose).
  2. **Two-Stage Citation Cascade (`HALLMARK` pattern):** Stage 1 runs fast deterministic checks (schema, link/file existence, regex, date/status) -> Stage 2 runs semantic entailment only on surviving claims.
- **Implication for MOVE:** Closing `OI-galileo-facts-not-priors` with prose edits to `AGENTS.md`/`davinci/SKILL.md` alone explains why it can still drift. Keep prompt rules lean and enforce citation/lesson invariants with **deterministic scripts** (`verify_move_contracts.py`, `galileo_index.py`, `lesson_store.py`, pre-commit/closeout checks).

### D. Context Compression Fits *Alongside* Memory (Not as a Global Proxy)
- Matches MOVE's already-signed vetting in `staging/active/VET_2026-12-28-headroom-context-compression.md`: reject global HTTP proxy (`localhost:8787` collides with Sync-Tower); keep the **CCR pattern** as a deterministic stdlib slice/skeletonizer CLI (`OI-artifact-slicer-ccr`, currently `ready`).

---

## 2. MOVE Current State vs. External Patterns (Gap Matrix)

| Dimension | External Best Practice | MOVE Verified State (`2026-12-29`) | Gap / Action |
| :--- | :--- | :--- | :--- |
| **Store of Record** | File-based Markdown/JSON + Git; concise static core | `galileo-index.json` (35 entries), `lessons.json` (3 entries), `HERMI_memory.md` (1.1 KB) | **Aligned** — keep zero-DB. Clarify single owner per layer so `HERMI_memory.md` doesn't drift separately. |
| **ACE Feedback Loop** | `helpful`/`harmful` counters updated by Reflector/Curator; grow-and-refine pruning | Schema has `helpful_count`/`harmful_count`, all **`0`**. No automated updater or tag-query trigger. | **High-value gap** — wire counter updates & closeout triage into `lesson_store.py` + `cap-harvest`. |
| **Temporal / Contradiction State** | Explicit `superseded_by` + `valid/stale/contradicted` | `galileo-index.json` tracks 1 `stale` entry (`gdrive-intake-davinci-org-bundle-v2`), but **6+ `GALILEO_*` reports** sit unindexed in `staging/active/`. | **Medium gap** — triage/index/archive active reports; add staleness age check to `galileo_index.py validate`. |
| **Anti-Hallucination Guardrail** | Deterministic Proposer/Validator split (`TurnRegistry` / 2-stage cascade) | `OI-galileo-facts-not-priors` is `done` (`S-128`) as **prompt text only** (`builder_session_id: null`, `receipt_ref: null`). | **High-value gap** — stop adding prompt rules; add lightweight deterministic citation-packet / `UNVERIFIED` check in closeout/review scripts. |
| **Retrieval Cost & Context Budget** | Core `<200` lines + progressive disclosure + CCR slicing | `OI-artifact-slicer-ccr` is `ready`; `AGENTS.md` + skills already use progressive disclosure. | **Ready** — build `OI-artifact-slicer-ccr` when prioritized. |

## 3. Conflicts & Gaps Found

- **Conflict (internal):** `OI-galileo-facts-not-priors.yaml` is marked `done` (`S-128`), while its source note `staging/outputs/archive/FOLLOWUP_galileo_facts_not_priors.md` still reads `status: open`.
- **Gap (external URLs):** This report was gathered via `search_web` summaries (redirect URLs). Before indexing any external paper/blog into `docs/knowledge/galileo-index.json`, fetch canonical URLs with `cap-web-extract` (`mode: verbatim-text`) to verify exact excerpts and dates.
- **Gap (benchmark caveat):** Reported `92–94%` LoCoMo/LongMemEval scores come primarily from vendor/community summaries (e.g., `mem0.ai`, blog benchmarks) — treat exact leaderboard percentages as **contested / vendor-reported** until checked against primary papers/reproducible evals.

## 4. Permitted Next Steps (for Principal Decision)

1. **Tighten & unify existing layers (recommended first):** Triage the unindexed `GALILEO_*` / `RESEARCH_OI-*` files in `staging/active/`, reconcile `FOLLOWUP_galileo_facts_not_priors.md` status, and document the 3-tier memory map (Core: `AGENTS.md` + `lessons.json`; Recall: `continuity/quarantine/` + handoffs; Archival: Drive + `staging/outputs/archive/`) — clarifying `HERMI_memory.md`'s narrow scope.
2. **Wire the ACE feedback loop + deterministic guardrail:** Add a `record-outcome` (`helpful`/`harmful`) + staleness audit to `scripts/lesson_store.py` / `scripts/galileo_index.py`, and specify when agents *must* run `lesson_store.py query` (zero new infra, small stdlib changes).
3. **Verify canonical URLs & index:** Run `cap-web-extract` on the primary ACE paper & 1–2 authoritative sources to promote verified entries into `docs/knowledge/galileo-index.json`.
4. **Move to `OI-artifact-slicer-ccr`:** Build the already-approved `ready` CCR slice reader.

## 5. `staging/active/` Research Triage (Verified `2026-12-29`)

All **15** `GALILEO_*` / `galileo-*` / `RESEARCH_*` files currently in `staging/active/` are **unindexed** in `docs/knowledge/galileo-index.json`. Safe disposition proposal (no files moved yet — awaiting Principal sign-off where shared links might exist):

| File | Size | Linked `OI-*` Status | Suggested Disposition |
| :--- | ---: | :--- | :--- |
| `RESEARCH_OI-automated-deployment-gate.md` | 3.7 KB | `done` | Archive to `staging/outputs/archive/` |
| `RESEARCH_OI-builder-devops-pod_agentic-devops.md` | 2.1 KB | `done` | Archive to `staging/outputs/archive/` |
| `RESEARCH_OI-enforce-rule12-research-gate.md` | 2.9 KB | `done` | Archive to `staging/outputs/archive/` |
| `RESEARCH_OI-seed-module-review.md` | 2.8 KB | `done` | Archive to `staging/outputs/archive/` |
| `GALILEO_SCOPING_OI-a2a-acp-inter-agent-protocol_2026-12-25.md` | 8.6 KB | `done` | Archive or index summary entry |
| `RESEARCH_OI-aside-skill.md` | 2.3 KB | `NOT_IN_SNAPSHOT` | Confirm status -> archive |
| `GALILEO_REPORT_ai_bus_drive_scheduling_2026-12-27.md` + packet | 15.8 KB | Reference | Keep active or index into `galileo-index.json` |
| `GALILEO_REPORT_deterministic_realignment_phase2_evals_2026-12-28.md` | 6.8 KB | Reference | Keep active or index |
| `GALILEO_REPORT_free_llm_apis_2026-12-25.md` | 6.0 KB | Reference | Check freshness / `routing-maintenance` |
| `GALILEO_REPORT_mcp_router_resource_hub_2026-12-25.md` | 6.6 KB | Reference | Archive or index |
| `GALILEO_REPORT_whatsapp_ai_channel_2026-12-27.md` | 3.0 KB | Reference | Keep while WA bridge active |
| `GALILEO_personal_holon.md` | 7.1 KB | Reference | Archive (older `2026-12-13` scoping) |
| `galileo-packet-agent-delegation.json` | 6.2 KB | Reference | Archive or verify packet status |
| `GALILEO_REPORT_agent_memory_and_galileo_2026-12-29.md` | this file | Active review | Keep active until canonical URLs extracted |
