---
corestream_state:
  item_id: OI-internal-naming
  phase: EVOLVE
  subsystem: COREpurify
  gate_status: CLOSED
  builder_session_id: S-035
  reviewer_session_id: /root/revalidate
  privacy_tier: tier-0-public
  active_agent: codex
  artifact_pointer: docs/blueprints/BLUEPRINT_OI-internal-naming-phase-1.md
execution_mode: governed
execution_hints: {strength: standard, locality: local, scheduling: sequential, autonomy: bounded}
---

# Internal naming · Phase 1

Ivan selected Phase 1 in S-034. Target MOVE Common, public-engine, tier-0-public, engine, baseline 96c4dbb. Ivan approves the draft. COREpump builds from this packet after approval. COREpurify reviews the gate artifact in a separate fresh session under DEC-06, without builder chat. No automatic enforcement, workflow integration, alias registration, migration, commit or push.

## Exact file touchlist

1. Create `governance/internal-naming.md` from the standard below.
2. Create `capabilities/skills/internal-naming/SKILL.md` from the complete draft below.
3. Edit `capabilities/registry.yaml` and `capabilities/skills/system-naming/SKILL.md` as shown. Keep the current registry schema and branded workflow.

## Standard

```markdown
# Internal naming

A reader should understand what an artifact does without looking anything up. Keep governance codes in metadata only. This applies to new or deliberately renamed internal roles, controls, components, folders, utilities and skills. Use system-naming for branded systems and major products. Preserve existing identities until a migration is approved.

## Identity and invocation

Give each artifact one canonical lowercase English kebab-case slug. Prefer familiar words accessible to English and Spanish readers. Avoid acronyms, backronyms, invented abbreviations, wordplay, harness names and version numbers. Use the shortest wording that preserves the responsibility.

For qualified names use domain-purpose-function. Classify by what the artifact is. Use role for actors, gov for governance controls, comp for software components, script for utilities and skill for qualified skill identities. These prefixes are controlled exceptions. Use plain descriptive slugs in the existing skill namespace, where the path already identifies the type. Keep native filenames where required by the language. Do not invent a second identity for the same artifact.

Choose a precise function. A reviewer evaluates work, an auditor examines compliance, a verifier confirms a condition, a validator checks input, and a guard blocks prohibited actions. A router directs work, a monitor observes, a manager coordinates a lifecycle, a generator produces output, a panel displays information, an adapter connects interfaces and a registry maintains authoritative entries. Reuse established terms. Propose additions for shared review before adopting them.

An executable artifact may have one short descriptive alias. Reserve one meaning across harnesses and check native command collisions. Never silently reassign a trigger. Prefer canonical invocation when no alias exists and the harness supports it. A proposed alias does not establish runtime support.

## Example

Use role-independent-reviewer for the actor evaluating someone else's work. Record governing decision DEC-06 and the fresh-context requirement in its metadata. Only name a separate gov-review-independence-verifier if a distinct control actually checks independence. A component that only reports a problem is not a guard.

## Acceptance

Check each name for immediate comprehension, specific responsibility, stability across policy changes, portability across harnesses and distinction from nearby names. Revise any failure. Mark missing evidence unverified. Check existing identities before proposing a new one. Keep historical identifiers in provenance and preserve compatibility until an approved migration.
```

## Complete skill draft

```markdown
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
```

## Registry and companion changes

```diff
--- a/capabilities/registry.yaml
+++ b/capabilities/registry.yaml
@@ -89,1 +89,6 @@
+  - id: "cap-internal-naming"
+    name: "internal-naming"
+    status: "active"
+    path: "capabilities/skills/internal-naming/SKILL.md"
+    privacy_tier: "tier-0-public"
   - id: "cap-system-naming"
--- a/capabilities/skills/system-naming/SKILL.md
+++ b/capabilities/skills/system-naming/SKILL.md
@@ -4,1 +4,2 @@
 description: >-
+  For functional internal names, use internal-naming. For branded identities, follow this skill.
@@ -28,1 +29,1 @@
-related_skills: []
+related_skills: [internal-naming]
@@ -35,1 +36,3 @@
 ## Scope & Guardrails
+
+Check the requested output first. If the request clearly calls for a branded identity, proceed here, even after a redirect. If the intended identity is unclear, ask for clarification and stop. If the request clearly calls for a functional internal name and has not been redirected, return the original request and [internal-naming](../internal-naming/SKILL.md) to the harness for one redirect, then stop without suggesting names. If another redirect would be needed, ask for clarification instead. Never redirect twice.
```

## Verification and recovery

Test both wrong selections. A request to name a reviewer role sent to system-naming should point to internal-naming. A request to brand a standalone product sent to internal-naming should point to system-naming. Neither should generate candidates before handoff. In both directions, the receiving skill must proceed on a clear in-scope request without asking the user to confirm the identity or redirecting again. For “name this tool” without context, clarify the intended use. If a handoff returns unresolved, clarify once instead of bouncing back.

Run `git diff --check` and `py -3 -B scripts/verify_move_contracts.py --root . --strict`. Require exit 0, one matching registration, working reciprocal references and no secret findings. Exercise Name with an independent reviewer, Evaluate with a decision-coded slug and Audit with two names for the same job. Expect a descriptive role, a rejected opaque name and a reuse recommendation. Check branded requests exit before internal naming. If blocked, stop and report evidence. Roll back only the four approved changes, preserving unrelated edits.
