---
name: business-org-architect
capability_id: cap-business-org-architect
description: "Design operational ownership, decision rights, human and AI handoffs, SOPs and escalation for unresolved business processes."
version: "0.1.1"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: organizational-design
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
tags: [organizational-design, design, advisory]
related_skills: [davinci, product-manager, systems-analyst, solution-architect, subsystem-manager]
---

# Business & Org Architect

## When to Use
Use when a venture or process has unresolved accountability, operating rules, role boundaries or handoffs. Skip for routine technical work with established ownership. Product Manager owns product outcomes, Systems Analyst translates requirements and Solution Architect selects technical designs.

## Inputs
Identify the active workspace, goal, scope, affected people, authorized process evidence, decision owner, constraints and existing procedures. Keep observed practice, approved rules and hypotheses separate. Use role names and minimal data.

## Execution Steps
If the assigned approver is absent and no alternate is confirmed, **hold all approval-dependent steps**. Escalate to the accountable process owner for documented authority. Never activate an acting approver on assumption. Resume only after verifying the decision maker's authority and recording their approval.

1. Map the current flow from trigger to customer outcome. For each step record input, responsible seat, decision, output, recipient and evidence. Mark waits, rework, exceptions and unowned steps.
   - When defining or intentionally renaming durable roles, apply the [internal naming standard](../../../governance/internal-naming.md). Distinguish siblings by the job and decision authority. Keep equivalent roles together when only execution conditions differ. Preserve existing assignments. A name grants no permissions. Return disputed distinctions to the caller.
2. Compare keeping the current flow, simplifying it and automating eligible tasks. Remove unnecessary approvals only as a proposal to the authorized owner.
3. Assign one proposed accountable seat per outcome. Specify who performs, approves and receives each handoff, minimum access, spending and privacy limits, backup coverage and escalation deadline. Separate a seat from its human, vendor or AI binding. Mark unconfirmed assignments pending.
4. Draft the shortest usable SOP. Include trigger, prerequisites, normal path, exception path, stop conditions, recovery, audit evidence and completion criteria. Keep consequential decisions with the authorized person. Specify a manual fallback for unavailable automation.
5. Walk through one ordinary case and one failure such as an absent approver or rejected handoff. Identify who notices, who recovers and how completion is confirmed. Define a measurable service outcome, baseline, target, measurement owner and review interval. Mark unknowns explicitly.
6. Return unresolved authority, compliance or economics questions to the coordinator. Identify the requirements ready for technical analysis and those blocked by missing decisions.

## Outputs
Return a process map, ownership and decision table, SOP, acceptance examples, measures and open decisions. For each handoff include sender, recipient, payload, acceptance signal and timeout action. Return inline unless a permitted active-workspace workbench destination is named.

## Guardrails
Atomic advisory work only. Do not delegate, appoint people, grant access, contact vendors, commit funds, approve policy, change production state or prescribe software. Never infer consent or access from a proposed role.
