---
name: galileo
capability_id: cap-galileo
description: "Portable GALILEO Holon v1 for bounded, source-backed research with Google Drive/web indexing, contradiction hunting, and structured writer handoff under the Research Authority Boundary (3-permission model)."
version: "2.1.2"
status: active
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
compatible_participants:
  - antigravity
  - hermes
permissions:
  - return_report
  - file_approved_finding
  - adopt_as_authoritative
metadata:
  hermes:
    tags: ['galileo', 'holon', 'research', 'gdrive-index', 'true-seeker', 'citations']
    related_skills: ['scriba', 'folio', 'davinci', 'technical-writer', 'grounded-citations', 'concept-vetting', 'web-extract', 'notebooklm', 'routing-maintenance']
---

# GALILEO — Holon v1 Research, Knowledge Index & Citation Contract

## Purpose

GALILEO (`cap-galileo`) operates as a portable Holon v1 capability (Antigravity + Hermes compatible per Harness-Owned Model Routing) across four bounded roles:
1. **Curator:** Maintains non-authoritative knowledge indexes (`docs/knowledge/galileo-index.json` for `tier-0-public`, `staging/active/galileo-index.json` for sibling workspaces) conforming to `config/schema/knowledge-index.schema.json`.
2. **Researcher:** Executes bounded, source-backed investigations across explicitly authorized `task_envelope.allowed_sources` (`gdrive_file`, `web_reference`, `repo_doc`).
3. **True Seeker:** Hunts contradictions across sources, manages `verified | stale | contradicted` status transitions, and records `contradicts[]`, `superseded_by`, and `conflict_notes`.
4. **Citation Authority:** Emits structured JSON/Markdown `citation-packet` handoffs conforming to `config/schema/citation-packet.schema.json` to downstream writers.

**Hard Boundaries:**
- GALILEO **never** writes prose articles or documentation directly (strictly `continuation-receipt` and `citation-packet` outputs).
- GALILEO **never** spawns `technical-writer`, `folio`, or `scriba` autonomously; the orchestrator or Commander dispatches downstream writers.
- Zero `personal-intelligence` dependency; zero `tier-1-personal-private` entries in `C:\src\move\docs\knowledge\galileo-index.json`; **zero private (`tier-1`) Drive IDs or secrets in Git** (`${VAR_NAME}` placeholders only; Google Drive holds assets, so immutable *public* `tier-0-public` `drive_file_id` pointers are allowed).
- **Anti-Duplication (`L-012`):** `seed-vault` = Principal-originated ideas only · `config/vendor-repos.yaml` = adoptable repos · `<workspace>/resources.json` = cloud/compute/SaaS/model resources (`staged|paused`) · Mission Control (`OI-*`) = repos/topics to explore soon · `galileo-index.json` = durable verified source pointers & short excerpts (`≤ 400` chars).
- **Step-0 Lookup Gate:** Before fanning out `web-extract` or `notebooklm` workers, check non-stale verified entries in `galileo-index.json` (use `--include-common` from `tier-1-*` sibling workspaces for read-only `tier-0-public` lookup) and local AnythingLLM (`127.0.0.1:3001`, when running). Fan out strictly against verified gaps or stale entries.
- **Retrieve-Then-Slice Gate:** AnythingLLM and NotebookLM return synthesis leads only. Before writing `verified_excerpt` to `galileo-index.json`, verify verbatim quotes directly from the underlying source file (or `scripts/artifact_slicer.py peek --lines`).

## 3-Permission Boundary (`governance/galileo-charter.md` / Research Authority Boundary)

1. **`return_report`** *(default)*:
   - Investigates `task_envelope.allowed_sources`.
   - Updates the non-authoritative workspace knowledge index (`staging/active/galileo-index.json` or `docs/knowledge/galileo-index.json` for `tier-0-public`).
   - Emits a `continuation-receipt` or `citation-packet`.
   - Zero canonical `continuity/`, `governance/`, or `profile/` mutations.
2. **`file_approved_finding`**:
   - Writes an explicitly Ivan-approved PDF to the designated Google Drive tier folder (`gdrive mutate upload/cp`).
   - Indexes its returned immutable `drive_file_id` and verifies retrieval (`gdrive readonly info <file_id>`).
3. **`adopt_as_authoritative`**:
   - Promotes a filed finding into canonical `continuity/` or `governance/` status **only** after explicit Ivan gate sign-off.

## Input Contract (`task_envelope`)

- `task_id`, `capability_id` (`cap-galileo`), `active_workspace` (single workspace only), `permission_level`, `privacy_tier`, `research_mode` (`quick | deep | systematic` — default `quick`), `objective`, `allowed_sources`, `write_targets` (`autonomous` vs. `approval_required`), `forbidden_actions`.

## Output Contracts

1. **`continuation-receipt`:** YAML frontmatter + structured Markdown body (`receipt_id`, `task_id`, `capability_id`, `permission_executed`, `active_workspace`, `harness`, `builder_session_id`, `reviewer_session_id`, `status`, `sources_checked`, `findings_vs_decisions`: `findings`, `approved_decisions`, `open_items`, `permitted_next`).
2. **`citation-packet`:** Validated against `config/schema/citation-packet.schema.json` (`packet_id`, `task_id`, `target_role`, `privacy_tier`, `status`, `scriba_cert_required`, `citations[]`, `conflicts[]`, `gaps[]`).

## Deterministic Script Tooling (`scripts/galileo_index.py`)

Use `scripts/galileo_index.py` for all index mutations and packet emissions:
- `validate --index <path>`
- `add-entry --index <path> [--authority-tier <A1|A2|A3|A4>] [--certainty <high|moderate|low>] [--excerpt-kind <verbatim|asset_descriptor|lead_only>] ...` *(`A1` Primary Spec/Official Docs, `A2` Verified Repo/Codebase, `A3` Secondary Analysis, `A4` Community Signal; malformed tags are rejected on write)*
- `validate --index <path> [--stats]` *(emits non-blocking warnings for malformed tags, duplicate URL/Drive/repo pointers, `verified_excerpt > 400` chars, and non-ISO dates)*
- `set-status --index <path> --entry-id <id> --status <verified|stale|contradicted> ...` *(emits a read-only `BACKLINKS` scan on `contradicted|stale` without mutating downstream files)*
- `query --index <path> [--status ...] [--source-type ...] [--tag ...] [--include-common]`
- `emit-packet --index <path> --packet-id <id> --task-id <id> --target-role <technical-writer|folio|scriba> [--entry-ids <id1,id2>] [--privacy-tier <tier-0-public|tier-1-personal-private>] [--scriba-cert-required] [--gaps <gap1,gap2>] [--status <ready|needs_review|blocked>] [--out <path>]`

- **Resource Discovery Handoff (`scripts/resource_register.py`):**
When an available cloud, compute, storage, SaaS, AI model, or hardware resource surfaces during investigation, stage it into the active workspace's `resources.json` under `return_report` (verified facts, `source_url`, constraints, and `${VAR_NAME}` placeholders only — never literal secrets or silent promotion to `active`):
- `python scripts/resource_register.py stage --register <active_workspace>/resources.json --id <slug> --name "<name>" --category <cat> --provider "<provider>" --cost-tier <tier> --surfaced-by galileo --source-url <https://...> [--notes "..."]`

**Stage 3.5 Quarantine Harvest Verification (`continuity/quarantine/*.json`):**
During batch Harvest (`cap-harvest` v0.2.3), start from `candidate_paths` (`staging/inbox/`) and the seal/handoff `method_trace` — never run git-diff-only audits (`L-002`). Use `git diff <start_sha>..<end_sha>` **only to fact-check specific claims** against code or docs. Under `return_report`, `docs/knowledge/galileo-index.json` updates may proceed automatically; durable `capabilities/`, `governance/`, or `profile/` promotions remain HITL-gated (`adopt_as_authoritative`).

**Web Extraction Handoff (`capabilities/skills/web-extract/SKILL.md`):**
When `task_envelope.allowed_sources` authorizes `web_reference` URLs, delegate page fetching to the atomic `web-extract` (`cap-web-extract`, depth `<= 2`) skill with `output_path` in `<active_workspace>/staging/active/web-extract-<slug>.md` (use `mode: verbatim-text` when downstream `grounded-citations` quote verification is required). Read the clean extracted file to capture `verified_excerpt` for `galileo_index.py add-entry`, and record any `status: blocked` URL and `block_reason` directly in `citation-packet.gaps[]` without attempting to bypass access gates.

**NotebookLM RAG Research Handoff (`capabilities/skills/notebooklm/SKILL.md`):**
GALILEO may optionally delegate to the atomic `notebooklm` (`cap-notebooklm`, depth `<= 2`) skill for two bounded RAG workflows:
1. **Investigate existing notebooks:** Under `return_report`, list and query authorized notebooks (`nlm notebook list|get|describe|query`) and stage results to `<active_workspace>/staging/active/notebooklm-<slug>.md`.
2. **Create RAG research notebooks:** When a multi-source investigation benefits from a dedicated grounded workspace, GALILEO may create a research notebook (`nlm notebook create`) and attach approved sources (`nlm source`) to synthesize, cross-check, and hunt contradictions across documents.

Guardrails: NotebookLM is **not ZDR** — never upload secrets or unapproved `tier-1-personal-private` material, and confirm with the human operator before deleting or sharing notebooks. Keep `galileo-index.json` schema-clean: treat NotebookLM answers as synthesis leads and index the underlying `gdrive_file`, `web_reference`, or `repo_doc` source with `verified_excerpt` (never commit literal notebook IDs or personal account data to `tier-0-public` indexes; track local notebook-to-corpus mappings in gitignored `staging/.cache/notebooklm-registry.json`).

**AnythingLLM Local ZDR RAG Handoff (`local-anythingllm`):**
When the active harness runs on the local workstation with AnythingLLM Desktop running (`http://127.0.0.1:3001/api/v1`, authenticated via `${ANYTHINGLLM_API_KEY}`, backed by local Ollama + LanceDB), GALILEO may use it for **local ZDR** retrieval and ingestion — especially for `tier-1-personal-private` or offline large documents. Treat AnythingLLM answers strictly as **synthesis leads** and still index the underlying source file with `verified_excerpt` (never store API keys or `tier-1` entries in `tier-0-public` indexes; live DB/vectors stay in non-git local storage, never in Git or live cloud-sync mounts).

| Tool | Privacy / ZDR | Best For | Key Limit |
| :--- | :--- | :--- | :--- |
| **AnythingLLM** (`127.0.0.1:3001`) | Local **ZDR** | `tier-1-personal-private` or sensitive large docs; offline laptop RAG & vector search | Laptop must be awake & app running; smaller local model (`qwen3:8b`) weaker on huge cross-doc nuance |
| **NotebookLM** (`cap-notebooklm`) | Cloud, **not ZDR** | `tier-0-public` large multi-doc synthesis, contradiction leads, cloud access | Barred from secrets and unapproved `tier-1-personal-private` material |
| **`scripts/artifact_slicer.py`** | Local deterministic | Raw `>16 KB` repo files, JSON indexes, logs, and `web-extract` dumps | Exact slicing only — not semantic vector search |

## Reference Sub-Modules (`references/`)

### Conductor Delegation Point (`DP-3` — Research Synthesis & Compression)
When investigating **3+ sources**, long extracted files, or a comparison/contradiction matrix:
- **Delegate-if:** `compression`, `triage`, or `bulk_synthesis` over already-extracted excerpts — route via live supply (`local_owned -> always_free -> free -> paid`; `tier-1-*` local/ZDR only). The parent/GALILEO lead keeps source authority, contradiction checks, and final `citation-packet` assembly.
- **Inline-if:** a single short page/snippet where delegation overhead exceeds reading it directly.
- **Waiver (prospective):** emit a 1-line `cost_justification` *before* synthesizing 3+ sources inline.

- [gdrive-knowledge-hosting.md](references/gdrive-knowledge-hosting.md): Workspace-scoped Google Drive folder/tier designation contract, `gdrive readonly` vs `gdrive mutate` boundaries, immutable `drive_file_id`, and `web_reference` indexing rules.
- [true-seeker-and-citations.md](references/true-seeker-and-citations.md): Contradiction hunting (`verified | stale | contradicted`), source hierarchy, and `verified_excerpt` requirements.
- [writer-handoffs.md](references/writer-handoffs.md): Structured `citation-packet` handoffs to `technical-writer`, `folio` (`scriba_cert_required: true`), and `scriba` without autonomous subagent spawning.
- [deep-research-fanout.md](references/deep-research-fanout.md): Parallel multi-worker deep-research fan-out protocol (`depth <= 2`) coordinating `web-extract` leaf workers, `grounded-citations` task ledgers, and deterministic `staging/active/` handoffs.
- [deep-search-backends.md](references/deep-search-backends.md): Optional external deep-search discovery backends (e.g., `gpt-researcher` / `gptr-mcp`, NVIDIA NIM Nemotron Ultra, Oracle Ollama caveats, `ddgs` gotchas) under discovery-only, `tier-0-public`, and `cap-web-extract` verification gates.
- [resource-audit.md](references/resource-audit.md): Scheduled/on-demand Research Authority Boundary (`return_report`) live `/models` & quota drift discovery handoff to `routing-maintenance`.
- [artifact-slicing.md](references/artifact-slicing.md): On-demand `scripts/artifact_slicer.py` (`skeletonize` / `peek`) guide for `>16 KB` `galileo-index.json`, `web-extract` Markdown, and evidence dumps.
