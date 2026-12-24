---
name: system-naming
capability_id: cap-system-naming
description: >-
  For functional internal names, use internal-naming. For branded identities, follow this skill.
  Use after brainstorming or conceiving a new system, subsystem, holon, product, standalone tool, or major artifact to generate and evaluate cohesive, commercially marketable dual-layer names (ideally 4-6 letters, flexible up to 7+, including nouns, historical, or mythological names paired with a clean acronym/backronym or intentional typographic wordplay, in the style of MOVE, DAVINCI, SAGE, CORE, AXIS, ORBIS, and DomAIn AdvAIsory). Stops strictly at the user's final name selection—no skill drafting or code generation. Do NOT use to name agent skills, internal utility scripts, or routine config files, which must stay plain, self-explanatory kebab-case for routing accuracy and tokenomics.
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: naming
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-11-30"
  source_agent: ivan-bezich
  source_tool: skill_manage
  context: system-naming-convention
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
tags: ['system-naming', 'naming', 'dual-layer', 'acronym']
related_skills: [internal-naming]
---

# Dual-Layer System Naming

Names conceived systems, subsystems, holons, products, and major artifacts using Ivan Bezich's signature two-layer method: a memorable standalone word, noun, or historical/mythological figure paired with a meaningful, non-forced acronym or typographic wordplay.

## Scope & Guardrails

Check the requested output first. If the request clearly calls for a branded identity, proceed here, even after a redirect. If the intended identity is unclear, ask for clarification and stop. If the request clearly calls for a functional internal name and has not been redirected, return the original request and [internal-naming](../internal-naming/SKILL.md) to the harness for one redirect, then stop without suggesting names. If another redirect would be needed, ask for clarification instead. Never redirect twice.

- **Use for:** Systems, subsystems, holons, products, standalone tools, commercial offerings, and major artifacts (inside MOVE, an ideas incubator, standalone projects from scratch, or DomAIn AdvAIsory).
- **Do NOT use for:** Agent skills, internal scripts, or routine config files. Keep skill slugs plain and self-explanatory (e.g., `system-naming`, `session-closeout-sync`) to avoid mistypes, ambiguity, and wasted tokens.
- **Trigger timing:** Invoke **only after** the concept has been brainstormed or drafted so candidates are derived from real essence, never named in a vacuum.
- **Hard Stop Boundary:** This skill ends strictly when the user chooses a name. Never draft a `SKILL.md`, generate code, or build artifacts automatically after name selection unless explicitly requested in a separate follow-up turn.

## Signature Reference Examples

- **`MOVE` / `M.O.V.E.`** — *Model for Virtuous Operational Evolution* (motion, momentum, forward action; dotted and plain forms are practical synonyms).
- **`DAVINCI` / `D.A.V.I.N.C.I.`** — *Dynamic Architecture for Vision, Integration, Neural Collaboration & Intelligence* (7-letter historical polymath blueprint holon).
- **`S.A.G.E.`** — *System for Applied Guidance & Enlightenment* (wisdom / guide).
- **`C.O.R.E.` / `A.X.I.S.` / `O.R.B.I.S.`** — foundation, central alignment, sphere/world.
- **`DomAIn AdvAIsory`** — intentional typographic wordplay embedding `AI`.

## Workflow

### Phase 1: Discovery & Initial Candidate Proposal

1. **Understand What We Are Naming:** Inspect the active conversation, draft, spec, or repo to distill core function, ecosystem role, metaphorical energy, and hard constraints (bilingual EN/ES needs, zero collision with existing MOVE pillars, OS/CLI/PowerShell builtins such as `move` vs. `Move-Item`, or major package/repo/domain names).
2. **Propose Minimum 5 Candidates:**
   - Target **4 to 6 letters** ideally, staying flexible (e.g., 7 letters like `DAVINCI` or `GALILEO` when a stronger fit earns the length).
   - Accept nouns, historical figures, or mythological names as long as their literal or symbolic meaning maps cleanly to the scope of the named system.
   - Pair each candidate with a non-forced dual-layer acronym/backronym (`WORD` / `W.O.R.D.`) or intentional typographic wordplay.
   - Present **no fewer than 5 candidates** in a compact comparison table:
     `| Name | Letters | Surface Metaphor | Acronym Expansion | Best Fit / Trade-off |`
   - Pause for the user to select the best candidate(s).

### Phase 2: Candidate Evaluation (5-Point Structured Review)

Whenever evaluating the user's selected or refined candidates, structure the evaluation strictly around these 5 points:

1. **Essence & Fit Analysis:** Evaluate alignment between the candidate's core function, ecosystem role, and metaphorical energy against the target system's scope.
2. **Evaluation of Exact Expansion:**
   - *For acronyms/backronyms:* Audit every letter slot for precision, zero forced filler, and bilingual EN/ES clarity—proposing alternative words with the same initial where a slot can be sharpened.
   - *For typographic wordplay:* Audit visual legibility, embedded token clarity (e.g., `AI`), and spoken vs. written ambiguity.
3. **Cadence:** Test the say-it-out-loud rhythm, avoiding awkward modifier pile-ups and tightening phrasing into a clean, natural cadence with the same meaning. Verify that both `WORD` and `W.O.R.D.` read naturally and can be used interchangeably.
4. **Name Mapping:** Map each letter or semantic cluster of the name directly onto the concrete architectural layers, responsibilities, or capabilities of the target system.
5. **Verdict:** Deliver a candid assessment of strengths, trade-offs, and any operational guardrails needed so the name holds up in practice.

### Phase 3: Final Rating & Exit Gate

1. **Final Rating Evaluation:** After evaluating the user's candidate(s) and refinements, present a scored comparison table (**1–10 scale**) rating candidates across `Fit`, `Clarity & Zero Ambiguity`, `EN/ES & Cadence`, and `Overall Score` (holistic weighted judgment prioritizing `Fit`, not a blind average).
2. **User Chooses Name (Terminal Output):** Prompt the user to lock their final name choice—or request a fresh Phase 1 batch if no candidate earns ≥8/10. Once the user selects a name, confirm the locked name and stop immediately—no further developing, skill drafting, or artifact generation.

## Gotchas

- **Never name in a vacuum:** Wait until the concept or system scope is clear before proposing candidates.
- **Never propose fewer than 5 candidates** in the initial proposal round.
- **Keep skills and scripts plain:** Do not apply dual-layer naming to agent skill slugs, helper scripts, or routine config files.
- **Respect the Hard Stop:** Naming ends at name selection; do not transition into building or drafting skills automatically.
