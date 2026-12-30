---
name: author-skill
capability_id: cap-author-skill
description: "Authors, refactors, and standardizes vendor-free, harness-agnostic MOVE skills with strict DAG composition, privacy-tier placement, and deterministic script verification. Use when creating or refactoring a MOVE skill."
version: "1.1.1"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: capability-engineering
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-12-22"
  source_agent: antigravity
  source_tool: author-skill
  context: greenfield-skill-scaffolder
  imported_from: null
compatible_participants:
  - antigravity
  - hermes
  - codex
  - ivan-bezich
tags: ['author-skill', 'capability-engineering', 'skill-scaffolding', 'dag', 'registry']
related_skills: ['davinci', 'concept-vetting', 'import-skill', 'harvest', 'concept-ideation', 'execution-blueprint-planner', 'implementation-guard', 'scriba']
---

# Author MOVE Skill

## When to Use

Invoke when creating a **new native MOVE skill** from scratch, or when refactoring/standardizing an existing skill to match MOVE contracts.

**Boundary vs. Sibling Skills:**
- **Lead-Routing Pre-Check (`AGENTS.md` Rule 13):** Before authoring or refactoring a shared MOVE capability, bind `davinci` (`capabilities/skills/davinci/SKILL.md`) and the matching Design Lead from its **Design dispatch** table (`cap-ai-systems-engineer`, `cap-business-org-architect`, or `cap-solution-architect`).
- Use `import-skill` when starting from an **existing external** skill (Cursor, Codex, Antigravity plugin, Hermes, or pasted `SKILL.md`).
- Use `harvest` when extracting a reusable skill delta from **session learnings**.
- Apply the [internal naming standard](../../../governance/internal-naming.md) to new or deliberately changed skill identities. Use plain, self-explanatory kebab-case. Keep governance references in metadata.

## Mandatory Design Rules

1. **Vendor & Harness Agnostic:**
   - Never hardcode proprietary slash commands, model names, provider routing, or vendor-locked frontmatter blocks.
   - Describe tool capabilities generically (e.g., *"parallel worker delegation"*, *"web page fetcher"*, *"local shell"*) so Antigravity, Hermes, Codex, and future harnesses can all execute the skill.
2. **Strict DAG Hierarchy (`depth <= 2`):**
   - **Orchestrator Skills** coordinate bounded multi-step flows, may declare top-level `requires_skills:` referencing active MOVE skill slugs and relative repo paths (`capabilities/skills/<slug>/SKILL.md`), and respect the max fractal depth cap of `2`.
   - **Atomic Skills** perform one focused job and **never** invoke other skills or spawn subagents.
3. **Privacy-Tier Placement:**
   - **`tier-0-public`:** Place at `C:\src\move\capabilities\skills\<slug>\SKILL.md` (use the `domain:` frontmatter key for categorization, never nested `skills/<domain>/` folders), set `dependencies: "zero personal-intelligence dependency"`, and register in `C:\src\move\capabilities\registry.yaml`.
   - **`tier-1-personal-private`:** Place at `C:\src\users\<user>\skills\<slug>\SKILL.md` (or stage in `C:\src\users\<user>\staging\inbox\`). **Never** add to `C:\src\move\capabilities\registry.yaml`.
4. **Deterministic File Handoffs:**
   - Never rely on long conversational memory between skills.
   - Route transient or inter-skill artifacts to the active workspace's `staging/{inbox,active,outputs}/` directory (e.g., `<active_workspace>/staging/active/<slug>-<artifact>.json`). Never write `./.tmp/` scratch files inside `C:\src\move\`.
5. **Human-in-the-Loop (HITL) Gate:**
   - Present the full draft `SKILL.md`, target path, privacy tier, and `registry.yaml` diff (or overwrite diff if refactoring) and wait for explicit user approval before writing any canonical file.
6. **Due Diligence, Spike & Operationalization — No Shelfware (`AGENTS.md` Rule 12):**
   - Never treat `write SKILL.md -> register -> lint` as complete. Before authoring, run external current-practice due diligence (gaps, gotchas, opportunities, 12-month trajectory — or stamp `UNVERIFIED` if offline) and spike-test any unverified runtime assumption.
   - Every new skill must declare **callers, entrypoints, and trigger conditions**, wire into the relevant MOVE orchestrators/flows/configs (or explicitly justify `standalone-on-demand`), and pass a bounded operational smoke/spike check.

## Inputs

- Target skill intent, trigger conditions, and expected inputs/outputs.
- Privacy tier (`tier-0-public` or `tier-1-personal-private`).
- Archetype (`Orchestrator` or `Atomic`) and any child skills (`requires_skills`).

## Execution Steps

1. **Classify Tier & Archetype:** Lock `privacy_tier`, `domain`, and `Orchestrator` vs. `Atomic` classification. Confirm the slug is plain kebab-case.
2. **Duplicate, Overlap & Due-Diligence Check:** Compare the proposed slug and job with sibling declarations in the authorized registry and active workspace. Reuse the existing decision if scope is unchanged. Run external current-practice research (gaps, gotchas, 12-month trajectory) and spike-test any unverified runtime assumptions (`AGENTS.md` Rule 12). Return unresolved overlap to the caller before drafting. Do not search another workspace.
3. **Draft `SKILL.md`:** Author a concise, imperative `SKILL.md` containing:
   - Required MOVE frontmatter: `name`, `capability_id` (`cap-<slug>`), `description` (`<=250` chars, trigger-focused; keep always-on catalog lean), `version`, `author`, `license`, `platforms`, `domain`, `privacy_tier`, `dependencies`, `maturity`, `provenance`, `compatible_participants`, `tags`, `related_skills`, and (for Orchestrators) optional `requires_skills`.
   - Structured body: **When to Use**, **Inputs**, **Execution Steps**, **Outputs**, and **Guardrails**.
   - Place companion docs (e.g., `setup.md`) under `references/` (or `scripts/`, `assets/`, `examples/`, `templates/`) — never at the skill root, which allows `SKILL.md` only (`Strict/SkillLayout`).
4. **HITL Approval Gate:** Present the complete draft, target path, privacy tier and registry entry (or diff for refactors). For new or renamed skills, include the job, proposed slug, closest sibling, distinction and any compatibility gaps in the same proposal. Wait for explicit user approval.
5. **Write & Register:**
   - Write the approved `SKILL.md` to its target path.
   - If `tier-0-public`, append the matching entry to `C:\src\move\capabilities\registry.yaml`:
     ```yaml
       - id: "cap-<slug>"
         name: "<slug>"
         status: "active"
         path: "capabilities/skills/<slug>/SKILL.md"
         privacy_tier: "tier-0-public"
     ```
6. **System Integration, Operationalization & Verify (deterministic script):**
   - Wire the new skill into its upstream callers/orchestrators (e.g., `davinci`, `implementation-guard`, `lifecycle-gate-router`, or runtime configs) or record an explicit `standalone-on-demand` justification so it does not become shelfware.
   - Run a bounded non-destructive operational smoke/spike check confirming the skill works in its target flow.
   - Run `py -3 -B scripts/skill_context_reporter.py --line-threshold 150 --fail-over-lines` to verify skills stay within the `<=150`-line progressive-disclosure cap (repo-wide check; advisory token report, zero LLM calls).
   - For `tier-0-public` skills, run `py -3 -B scripts/verify_move_contracts.py --root . --strict` from `C:\src\move\` (or `python3 -B ...` on Unix) and confirm exit code `0` with zero registry parity, frontmatter, or secret-scan errors.

## Outputs

- Validated `SKILL.md` at the tier-appropriate canonical path.
- Matching `capabilities/registry.yaml` entry (for `tier-0-public` only).
- Fresh `verify_move_contracts.py --strict` pass confirmation.

## Guardrails

- Never write secrets, literal Drive IDs, or `.env` values into a `SKILL.md` (`${VAR_NAME}` placeholders only).
- Place vendored `data/` and `LICENSE*` files inside `references/` (never at skill root) and verify vendored files against Check 5 secret-scan (`sk-*` URL false positives) before `--strict`.
- Never introduce active `personal-intelligence` references or dependencies in `tier-0-public` skills.
- Never silently overwrite existing skills, mutate `profile/`, or commit without user approval.
