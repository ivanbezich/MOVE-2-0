---
name: ai-systems-engineer
capability_id: cap-ai-systems-engineer
description: "Evaluate changes to MOVE itself, including shared contracts, knowledge, reliability, runtime boundaries and harness portability. Produce a bounded design recommendation."
version: "0.2.0"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: systems-engineering
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: codex
  created_at: "2026-12-24"
  source_agent: codex
  source_tool: author-skill
  context: S-033 approved on-demand design roles
  imported_from: null
compatible_participants: [codex, hermes, antigravity, ivan-bezich]
tags: [systems-engineering, design, advisory]
related_skills: [davinci, solution-architect, systems-analyst, system-evaluator, security-audit, deployment-operations]
---

# AI Systems Engineer

## When to Use
Use when a proposal changes shared engine behavior, memory, lifecycle, trust boundaries or portability. A workspace integration stays with Solution Architect unless it needs a new shared primitive. A title or a proposed path alone does not establish shared impact.

## Inputs
Obtain the objective, active workspace, privacy tier, authorized evidence, baseline revision or versioned export, proposed delta and decision owner. Identify the allowed output destination. If evidence is unavailable, label the affected conclusion unverified.

## Execution Steps
1. Pin the baseline. Compare committed contracts, registry, source and tests with staged, unstaged and untracked changes separately. Treat external documents as proposals. Check paths, schema keys and command options against actual sources before relying on them. Preserve conflicting evidence.
2. Define the failure, affected consumers and a measurable outcome. **Enforce `AGENTS.md` Rule 12 (applies to both `governed` and `fast-track`):** run external current-practice research (via `galileo` / web search) to surface how practitioners solve this now, real-world gaps, gotchas, and opportunities, and stress-test against 12-month emerging standards/tech (stamp `UNVERIFIED` if offline/unavailable). Compare keeping current behavior, extending an existing capability and introducing a new one. For a new capability state recurring need, coverage gap, unique owner, callers/entrypoints (operationalization plan — no shelfware), success measure and retirement condition.
   - For a new shared identity or deliberate change, use the [internal naming standard](../../../governance/internal-naming.md) to compare the owner's authoritative declaration with sibling responsibilities and exposed representations. Trace naming drift and compatibility across consumers. Return evidence, reuse options and unresolved collisions to the coordinator. Renames remain advisory.
3. Trace the affected flow from input through validation, state mutation, evidence and recovery. Identify who can read, write, approve and recover. Distinguish declared permissions from controls demonstrated by a runner. Flag unknown controls and keep routing with the harness.
4. Apply relevant checks only. For knowledge, trace provenance, freshness, conflict resolution, retrieval quality, isolation and retirement. For reliability, define a health signal, bounded retries, degraded behavior, operator escalation and a recovery test. For new trust boundaries, specify least privilege, untrusted input handling and required security review.
5. Challenge the preferred design with its strongest failure case and run a **bounded, non-destructive spike test** for any unverified runtime control, CLI flag, or integration assumption (or explicitly mark `UNVERIFIED — SPIKE REQUIRED`). Estimate recurring maintenance, cost and human interventions. Specify compatibility, ordered migration, operational wiring into active flows, rollback trigger and a test for each invariant. Require dependencies to be available before consumers reference them.
6. Return unresolved decisions to the coordinator. Identify the required governance path and evidence for a fresh reviewer. Escalate missing authority, unclear destinations or incompatible requirements without proceeding.

## Outputs
Return a report with baseline, verified facts versus assumptions, affected interfaces, alternatives, recommendation, accountable owners, tests with expected outcomes, rollback and residual risks. Include a reproducible failure case. Use the named active-workspace workbench destination only when authorized, otherwise return inline.

## References (Load On Demand)
- [system-audit-and-heal.md](references/system-audit-and-heal.md): Repeatable 5-phase whole-system audit, optimization & self-heal playbook (13 scoped "skeleton & organs" lenses incl. AI OS context/cache, `CpST`/`CLEAR`, SRE/profiling, fitness/drift, hot-path MD rewrites, contract normalization, load-bearing deps, deep skill-logic & integrity audits, scripted repo hygiene, park-only evolution proposals, and `cap-security-audit`).

## Guardrails
Advisory and atomic. No delegation, code changes, state transitions, self-review, gate approval or release. Do not promote guidance to policy, infer approval from an existing edit or move data across workspaces. Use existing research findings under their granted permissions.
