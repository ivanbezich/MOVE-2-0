---
title: "GALILEO Mode-A Vet: last30days-skill, graphify, ECC, orca"
date: 2026-12-29
status: staged
privacy_tier: tier-0-public
lead: galileo
permission_level: return_report
tags: [evaluation, galileo, last30days, graphify, ecc, orca, spike-candidates]
---

# GALILEO Mode-A Evaluation — Dec 2026 Agent Repos

Discovery-only `return_report` comparing four trending repos against MOVE 2.1 (`artifact_slicer.py`, `local-anythingllm`, `cap-harvest`/`lessons.json`, `git-worktree-isolation`, Sync-Tower).

| Repo | License & Stack | Core Value | MOVE 2.1 Verdict |
| :--- | :--- | :--- | :--- |
| **`mvanhorn/last30days-skill`** | MIT · Python 3.12+, optional `yt-dlp` / `gh` / BYOK | 30-day engagement-ranked social/community search (zero-config: Reddit JSON, HN, Polymarket, GitHub; optional X/YouTube/Bluesky) | **Pilot / Adopt selectively** *(strongest net-new gap)* |
| **`Graphify-Labs/graphify`** | Apache-2.0 · Python (`graphifyy` via `uv`) + Tree-sitter | Deterministic local AST knowledge graph (`extracted` + `inferred` edges), no vector DB | **Bounded `SPIKE`** *(complements `artifact_slicer.py`)* |
| **`affaan-m/ECC`** | MIT *(ECC Pro commercial tier)* | Full agent harness (agents, skills, memory/instincts, **AgentShield** security checks) | **Deconstruct patterns only** *(do not install)* |
| **`stablyai/orca`** | MIT · Desktop (Win/Mac/Linux) + Mobile + BYOS | Multi-bot Agent IDE with Git worktree isolation per worker & chat/raw-CLI sync | **Park / UX reference only** *(don't split control plane)* |

## Candidate Bounded Spikes
1. **`last30days-skill` (zero-config sources only):** Test Reddit, HN, GitHub, and Polymarket under `tier-0-public` discovery-only rules (`OWASP ASI01` untrusted leads, verify primary sources via `cap-web-extract`). Keep cookie/paid-key sources (X, ScrapeCreators) off.
2. **`graphify` (`graphifyy`, AST-only local mode):** Test Windows install via `uv tool install graphifyy` on `c:\src\move`; verify no external LLM calls in AST-only mode and pin package name cleanly.

## Stealworthy Patterns (No Install)
- **From `ECC`:** Compare **AgentShield** security-review severity checklist against `cap-security-audit` / `implementation-guard`.
- **From `orca`:** Reference its worker queue state machine (`pending -> ready -> dispatched -> completed -> failed`) and chat-vs-raw-CLI toggle if Sync-Tower's live-runtime view expands.

## Sources
- `https://github.com/mvanhorn/last30days-skill`
- `https://github.com/Graphify-Labs/graphify`
- `https://github.com/affaan-m/ECC`
- `https://github.com/stablyai/orca`
