---
title: "Follow-up: Governance-to-Execution Gap (Proactive Parallel Teamwork & Delegated Writes)"
date: "2026-12-26"
source_session: "S-077"
privacy_tier: "tier-0-public"
status: "candidate"
proposed_track: "sprint"
proposed_lead: "davinci + ai-systems-engineer"
---

# Governance-to-Execution Gap: Proactive Multi-Slice / Multi-Lens Delegation

## Observation (S-077)
MOVE already has the governance, protocols, tools, and state engine for:
- A2A / ACP inter-agent handoffs (`governance/inter-agent-protocol.md`)
- Multi-slice builds & multi-lens Discovery Councils (`cap-parallel-teamwork`)
- Delegated execution / worker routing (`config/delegation-scopes.yaml`, `ollama-local`, harness subagents)

Yet in live execution, harnesses **still fall back to inline, single-threaded execution** unless the Principal manually intervenes ("who am I talking to?", "use teamwork", "are you delegating writes?").

## Root Cause
Prose rules are passive. Without a concrete **execution default / pre-flight checkpoint** (analogous to how `session_banner.py` now forces concrete stdout for greeting + Routing Stamp), agents default to the shortest inline path inside the parent thread.

## Candidate Fixes for Next Session
1. Add a **Delegation Pre-Flight Gate** inside `davinci` (and/or `execution-blueprint-planner` / `implementation-guard`) that forces an explicit **inline vs. delegated/parallel** decision *before* the first multi-file edit or multi-angle investigation.
2. Add deterministic **slice-partition detection** where tasks with 2+ independent lenses or disjoint file targets automatically fan out via `cap-parallel-teamwork` / `invoke_subagent` / local delegation router.
3. Measure compliance at closeout/quarantine (did a multi-file session actually delegate, or execute everything inline on the paid parent model?).

## Verified Disconnection in Implementation -> Deployment Chain (S-077 Follow-up)
MOVE's actual execution spine **never calls** `devops-pod`, `deployment-operations`, or `ux-ui-engineer`:
- `davinci/SKILL.md` — mentions `deployment-operations` only once (in a reference-table row pointing to `primary-council-roster.md`); **zero** mention of `devops-pod` or `ux-ui-engineer`.
- `lifecycle-gate-router/SKILL.md` — routes all Phase 3 work solely to `implementation-guard`; **zero** mention of `devops-pod` or `deployment-operations`.
- `execution-blueprint-planner/SKILL.md` — **zero** mention of `devops-pod` or `deployment-operations`.
- `implementation-guard/SKILL.md` — `STAGE -> SCAFFOLD -> FABRICATE -> SMOKE-TEST -> Gate 3 (session-closeout-sync)`; **zero** post-build handoff to `deployment-operations` or `devops-pod`.
- Only `ux-ui-engineer/SKILL.md` hands off to `deployment-operations` — and nothing in the spine calls `ux-ui-engineer` either.

**Result:** `devops-pod`, `deployment-operations`, and `ux-ui-engineer` form an isolated island referencing each other instead of being wired into `implementation-guard` (post-build Station 4/Gate 3) and `davinci`/`lifecycle-gate-router`.

## Core Principle (Ivan, S-077)
**Integration & operationalization apply to *every* new or modified component — not just DevOps app builds.** Regardless of who designs or builds it (skill, script, schema, service, UI panel, or governance rule), a component is NOT complete until:
1. It is wired into its actual live callers/orchestrators/entrypoints (not just declared in `registry.yaml` or a reference doc).
2. A fresh end-to-end check proves the live caller actually invokes it (zero shelfware).


