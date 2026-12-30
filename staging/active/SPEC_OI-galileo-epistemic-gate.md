---
spec_id: SPEC_OI-galileo-epistemic-gate
title: "GALILEO Minimal Final Upgrade & Federated Tiered Memory Topology"
status: proposed
privacy_tier: tier-0-public
created_at: "2026-12-29"
lane: Governed
appetite: S
sources:
  - docs/knowledge/galileo-index.json (entries=38; web-karpathy-llm-wiki-2026, web-claude-code-memory-docs, web-owasp-agentic-top10-2026)
  - staging/active/GALILEO_REPORT_agent_memory_and_galileo_2026-12-29.md
  - staging/active/GALILEO_REPORT_shared_vs_federated_memory_2026-12-29.md
---

# SPEC: GALILEO Minimal Upgrade & Federated Tiered Memory

## 1. Locked Topology Decision

**Co-located `tier-0-public` + Federated `tier-1-*` Isolation** *(no mixed-tier `move-memory` sibling repo)*:
- **Shared `tier-0-public` memory** stays inside `C:\src\move\docs\knowledge\` (`galileo-index.json`, `lessons.json`) so governance, skills, and lessons evolve atomically in one repo and pass `verify_move_contracts.py --strict`.
- **Private `tier-1-personal-private` / `tier-1-org-private` memory** stays physically isolated inside each owning sibling repo (`users/<id>/...`, `organizations/<org>/...`).
- **One-way flow:** `tier-1-*` workspaces may read `C:\src\move\docs\knowledge\` read-only. Nothing promotes from `tier-1-*` to `tier-0-public` without stripping entity names/PII/secrets and explicit HITL approval.
- **Revisit trigger:** Spin up a dedicated `tier-1-only` LLM-Wiki sibling repo only when immutable raw sources reach **~100+ / hundreds of pages**.

## 2. In-Scope Changes (Minimal, Additive, Zero-DB)

1. **`capabilities/skills/galileo/SKILL.md` (Step-0 + Retrieve-Then-Slice):**
   - **Step-0 Lookup Gate:** Before fanning out `cap-web-extract` or `cap-notebooklm` workers, check non-stale entries in `galileo-index.json` and local AnythingLLM (`127.0.0.1:3001`, when running). Fan out strictly against verified gaps or stale entries.
   - **Retrieve-Then-Slice Gate:** AnythingLLM and NotebookLM return synthesis leads only. Before writing `verified_excerpt` to `galileo-index.json`, verify verbatim quotes directly from the source file (or `scripts/artifact_slicer.py peek --lines`).
2. **`config/schema/knowledge-index.schema.json` + `scripts/galileo_index.py`:**
   - Add optional backward-compatible `authority_tier` (`A1` Primary Spec/Official Docs, `A2` Verified Repo/Codebase, `A3` Secondary Analysis, `A4` Community Signal).
   - On `set-status --status contradicted|stale`, emit a **read-only backlink scan** listing repo files that reference the `entry_id` (never silently auto-mutates downstream Markdown frontmatter).
3. **Gitignored NotebookLM Registry Manifest:**
   - Local cache at `staging/.cache/notebooklm-registry.json` (gitignored) to track notebook-to-corpus mappings without duplicate notebooks or literal IDs in Git.
4. **Optional Read-Only Federation Flag (`--include-common`):**
   - Add read-only `--include-common` to `scripts/lesson_store.py query` and `scripts/galileo_index.py query` when invoked from a sibling `tier-1-*` workspace, so agents can read their active workspace store + `C:\src\move\docs\knowledge\` (`tier-0-public`) in one command.
   - Keep `docs/knowledge/lessons.json` as the single `tier-0-public` lesson store (use `lesson_store.py audit` for human-reviewed staleness — **never** fork to `continuity/lessons.jsonl` and **never** silently auto-archive rare safety lessons).

## 3. Explicitly Deferred / Rejected

- **Mixed-tier `move-memory` sibling repo** — rejected ("unpermissioned summary" leak + dual-PR staleness).
- **Karpathy `docs/wiki/` compilation layer** — deferred until corpus reaches ~100+ raw sources (currently 38 index entries, 11 lessons).
- **Mandatory Docling/MarkItDown intake pipeline** — deferred (keeps `scripts/` stdlib-only).
- **`auto-ingest` by file size (>250 KB) into NotebookLM** — rejected (NotebookLM is not ZDR; uploads stay explicit/opt-in).
- **`scripts/context_pack.py` & Night Crew Gap Radar** — deferred until real multi-doc/scale friction emerges.

## 4. Verification Criteria (When Built)

- `py -3 -B scripts/galileo_index.py validate --index docs/knowledge/galileo-index.json` passes with `entries >= 38` and optional `authority_tier`.
- `py -3 -B -m unittest scripts/test_galileo_index.py scripts/test_lesson_store.py` passes (covering `authority_tier`, read-only backlink scan, and `--include-common`).
- `py -3 -B scripts/verify_move_contracts.py --root . --strict` passes.
- Fresh-session Independent Implementation Review (`builder_session_id != reviewer_session_id`) before commit/push.
