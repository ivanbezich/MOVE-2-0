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
