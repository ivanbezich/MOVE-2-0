---
name: internal-naming
capability_id: cap-internal-naming
description: Name, evaluate or audit functional internal names. For a branded identity, use system-naming.
version: "0.2.0"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: naming
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: codex
  created_at: "2026-12-24"
  source_agent: codex
  source_tool: author-skill
  context: S-034 internal naming phase 1
compatible_participants: [codex, hermes, antigravity, ivan-bezich]
tags: [naming, terminology, clarity]
related_skills: [system-naming]
---

# Internal naming

## When to Use
Check the requested output first. If the request clearly calls for a functional internal name, proceed here, even after a redirect. If the intended identity is unclear, ask for clarification and stop. If the request clearly calls for a branded identity and has not been redirected, return the original request and [system-naming](../system-naming/SKILL.md) to the harness for one redirect, then stop without suggesting names. If another redirect would be needed, ask for clarification instead. Never redirect twice.

Use Name for a new internal artifact, Evaluate for one existing or proposed identity, or Audit for a specified collection.

## Inputs
Identify the mode, durable job, intended users, owner, artifact type, native location and authorized evidence. Collect siblings, current names, proposed triggers and governing references when available.

## Execution Steps
1. Read governance/internal-naming.md and governance/internal-naming-vocabulary.yaml. Stop and report a missing source. Apply ordinary native conventions to transient details. For durable artifacts, establish the responsibility before proposing a name.
2. Check authoritative declarations and nearby siblings for equivalent jobs. Compare subject, inputs, output and authority. Reuse equivalent identities. Ask for clarification when several responsibilities remain plausible.
3. In Name mode propose the shortest distinguishing slug. In Evaluate mode assess the current name first. In Audit mode compare all supplied artifacts and flag duplicates. Preserve existing identities pending approved migration.
4. Check comprehension, responsibility, stability, portability, sibling distinction, specificity, namespace integrity and invocation safety. Record pass, fail, unverified or inapplicable with evidence. Revise failed proposals and retest. Keep governance codes in metadata.
5. Assess native representations and ownership. For invocable targets check available command inventories after native normalization. Hold conflicting or unverified exposure. Never claim installation. For a new application identify inherited version, owner, sources, extensions and verification gaps.

## Outputs
Return an inline recommendation per artifact with its job, current and proposed slug, sibling comparison, applicable qualified identity, native representation, display label, optional alias, governance metadata, test findings and unresolved evidence. Flag vocabulary additions for review.

## Guardrails
Atomic and advisory. Do not invoke other skills, delegate, register commands, rename files, change policy or write state. Stay within the authorized workspace and evidence.
