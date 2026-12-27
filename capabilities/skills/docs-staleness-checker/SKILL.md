---
name: docs-staleness-checker
capability_id: cap-docs-staleness-checker
description: Deterministic staleness checker for MOVE Documentation Operating Model (docs/catalog.yaml).
version: "0.1.0"
author: davinci
license: MIT
platforms: [windows, linux, macos]
domain: documentation
privacy_tier: tier-0-public
dependencies: "PyYAML; git available on PATH"
maturity: active
provenance:
  created_by: davinci
  created_at: "2026-12-23"
  source_agent: hermes-agent
  source_tool: skill_manage
  context: oi-documentation-system-gate-3
  imported_from: null
compatible_participants:
  - hermes
  - antigravity
  - ivan-bech
tags: ['docs-staleness-checker', 'documentation', 'r0', 'move', 'catalog']
related_skills: ['folio', 'session-closeout-sync']
---

# docs-staleness-checker — MOVE Documentation Staleness Checker

Deterministic staleness check for `docs/catalog.yaml` (Living System Docs + Role Packs).
Compares current git SHA of each entry's `watched_paths` against `last_verified_sha`.
Report-only: always exits 0; never blocks verification. Closeout decides action on stale docs.

## CLI

```powershell
py scripts/docs_staleness_checker.py --catalog docs/catalog.yaml --root C:\src\move
```

Output: JSON with `catalog_hash`, `entries_checked`, `stale_docs[]`, `unverified[]`,
`summary_counts` (stale / unverified / fresh). Exit 0 always.

## Rules

- `last_verified_sha` is `null` → `unverified` (first baseline, not stale)
- Watched path missing/unreadable in git → `stale` (`watched_path_missing_or_unreadable`)
- Current SHA != `last_verified_sha` → `stale` (`sha_mismatch`)
- Match → fresh; empty `watched_paths` → skipped (placeholders)

## Gate Contract

Run at session closeout via `session-closeout-sync` Stage 3.5 Exit-Seal.
Closeout report shows only: (a) docs created/updated this cycle, (b) docs flagged stale,
(c) single link/count to `docs/catalog.yaml`.

## Privacy

`tier-0-public` only. Zero Tier-2 secrets. Zero `personal-intelligence` dependency.
Read-only: never mutates any file.
