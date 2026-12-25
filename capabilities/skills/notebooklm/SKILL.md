---
name: notebooklm
capability_id: cap-notebooklm
description: >-
  Vendor-free MOVE wrapper for reading, querying, and managing Google NotebookLM notebooks via the external notebooklm-mcp-cli tool (nlm CLI and notebooklm-mcp server). Only loads references/setup.md for one-time install/clone/MCP setup when nlm is missing.
version: "1.0.0"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: knowledge-retrieval
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-12-25"
  source_agent: antigravity
  source_tool: author-skill
  context: notebooklm-cross-harness-wrapper
  imported_from: "https://github.com/jacob-bd/gemini-notebook-mcp-cli"
compatible_participants:
  - antigravity
  - hermes
  - codex
  - ivan-bezich
tags: ['notebooklm', 'knowledge-retrieval', 'mcp', 'cli', 'research', 'r0']
related_skills: ['galileo', 'grounded-citations', 'web-extract', 'learn']
---

# `notebooklm` — Google NotebookLM CLI & MCP Wrapper (`cap-notebooklm`)

## When to Use

Use when reading, listing, summarizing, or querying Google NotebookLM notebooks (or managing their sources, notes, and studio artifacts) from any harness via a local shell or MCP server.

**Boundary vs. Sibling Skills:**
- Use `web-extract` for public, unauthenticated URLs.
- Use `galileo` when running a governed, multi-source investigation under the 3-permission boundary (`return_report`, `file_approved_finding`, `adopt_as_authoritative`).

## Inputs

- Target notebook ID or title (discover via `nlm notebook list`).
- Query prompt or requested action (`list`, `get`, `describe`, `query`, `source`, `note`).
- Optional active workspace output path under `<active_workspace>/workbench/{inbox,active,outputs}/` when saving extracted content.

## Execution Steps

1. **Fast Preflight (No Reinstall):** Check if `nlm` is already available (`nlm --version` or check the persistent Windows Python Scripts folder). **Skip installation completely when present.** Only if `nlm` is missing or broken, read [references/setup.md](references/setup.md) for one-time installation, optional sibling repo cloning, and MCP registration.
2. **Verify Authentication (Human-Gated First Login):** Authenticated profiles live locally under `~/.notebooklm-mcp-cli/profiles/<profile>/` (encrypted via OS keyring on Windows). If unauthenticated or expired, ask the human operator to run `nlm login` interactively — never extract or print cookies/tokens.
3. **List & Inspect Notebooks:**
   - `nlm notebook list` — list notebooks with `id`, `title`, `source_count`, and `updated_at`.
   - `nlm notebook get <NOTEBOOK_ID>` — inspect notebook details.
   - `nlm notebook describe <NOTEBOOK_ID>` — get AI-generated summary and suggested topics.
   - `nlm notebook query <NOTEBOOK_ID> "<question>"` — query grounded notebook sources.
   - `nlm source --help` / `nlm note --help` / `nlm --ai` — discover additional subcommands.
4. **Stage Outputs Deterministically:** When feeding results to downstream MOVE skills, write outputs to `<active_workspace>/workbench/active/notebooklm-<slug>.md` (or `.json`) rather than leaving transient scratch files in `C:\src\move\`.

## Outputs

- Structured CLI/MCP results or grounded notebook answers.
- Optional saved artifact at `<active_workspace>/workbench/active/notebooklm-<slug>.md`.

## Guardrails

- **Secrets & Auth (`Rule #7`):** Never commit, copy, log, or print anything inside `~/.notebooklm-mcp-cli/` (profiles, cookies, tokens, keyring data).
- **Privacy Tiers (`LAW-06`):** Individual NotebookLM notebooks may contain `tier-1-personal-private` material. Do not write private notebook contents, IDs, or personal emails into `tier-0-public` repos (`C:\src\move\`) without explicit sanitization and approval.
- **No Unapproved Mutations:** Default to read/query commands. Confirm with the human operator before running `notebook delete`, `share`, `export`, or bulk edits.
- **No Ephemeral Venvs or Nested `.git`:** Keep `notebooklm-mcp-cli` installed in a persistent user tool env or an independent sibling repo under `<SRC_ROOT>` (never nested inside `C:\src\move\`).
