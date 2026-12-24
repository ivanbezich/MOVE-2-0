---
name: internal-naming
capability_id: cap-internal-naming
description: Name, evaluate or audit functional internal names. For a branded identity, use system-naming.
version: "0.1.0"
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
Obtain the mode, artifact type, actual responsibility, intended users, namespace and authorized evidence. Include current names, possible triggers and governing references when available.

## Execution Steps
1. Read governance/internal-naming.md. If unavailable, report the missing standard and stop. Describe the job in ordinary words. Ask for the missing responsibility if the name is the only evidence.
2. Inspect the registry and relevant source paths for equivalents, synonyms and collisions. Prefer reuse when the responsibility is already covered.
3. In Name mode propose one descriptive identity. In Evaluate mode test the supplied name first. In Audit mode repeat per item and compare the set for duplicates.
4. Test first encounter, responsibility, policy independence, portability and distinction. Record pass, fail or unverified with evidence for each. Revise failures and retest. Keep decision codes in metadata only.
5. Suggest an alias only for an invocable artifact. Check available command lists and report unchecked harnesses. Never claim a command is installed based on a proposal.

## Outputs
Return an inline recommendation per artifact with its job, current and preferred names, optional alias, separate governance metadata, test findings and conflicts. Flag unresolved evidence and proposed vocabulary additions for the owner.

## Guardrails
Atomic and advisory. Do not invoke other skills, delegate, register commands, rename files, change policy or write state. Stay within the authorized workspace and evidence.
