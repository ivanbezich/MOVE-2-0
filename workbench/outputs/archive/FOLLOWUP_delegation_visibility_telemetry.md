---
title: "Follow-up: Delegation Visibility (Who/What, Model, Task Coordination & OS Orchestration)"
date: "2026-12-26"
source_session: "S-078"
privacy_tier: "tier-0-public"
status: "candidate"
proposed_track: "sprint"
proposed_lead: "davinci + ai-systems-engineer"
---

# Delegation Visibility Requirement (Ivan, S-078)

Whenever MOVE delegates work (subagents, `cap-parallel-teamwork`, local/Oracle/Kaggle Ollama, CLI/MCP workers, or `/aside`), surface a compact **live orchestration stamp** showing:

- **Who / What:** worker role/name, capability/skill, or tool/script (e.g., `Wave 2 Blueprint Drafter` subagent, `ollama-local` CLI/MCP)
- **Model & Cost Tier:** exact active model (or `inherited: <model>`) + cost tier (`local_owned | always_free | free | paid`)
- **Scope & Mode:** `delegation-scopes.yaml` scope (`compression | triage | drafting | bulk_synthesis | deep_reasoning | coding`) and `parallel | sequential | read_only | bounded_write`
- **Target / Boundary:** exact file path(s) or disjoint slice owned, and live status (`queued | running | done | failed`)

## Candidate Integration Points
1. Inline delegation receipts in `davinci`, `cap-parallel-teamwork`, `cap-aside`, and `implementation-guard`.
2. Structured telemetry emission to `workbench/active/dispatch/routing_telemetry.jsonl` / Sync-Tower live view for OS orchestration visibility.
