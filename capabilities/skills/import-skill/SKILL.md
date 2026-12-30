---
name: import-skill
capability_id: cap-import-skill
description: "Import external skill into MOVE 2.0 by deconstructing it into MOVE SKILL.md and registry schema, checking duplicates, and routing for HITL approval."
version: "0.3.0"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: capability-engineering
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-11-30"
  source_agent: ivan-bezich
  source_tool: skill_manage
  context: skill-import
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
tags: ['import-skill', 'import', 'capability-engineering', 'move', 'provenance', 'registry']
related_skills: ['concept-vetting', 'concept-ideation', 'execution-blueprint-planner', 'implementation-guard', 'scriba']
---

# Import External Skill (MOVE 2.0)

## When to Use

Invoke when a reusable skill, prompt, or template exists outside MOVE 2.0 and needs to be brought into either the MOVE Common capability pool (`C:\src\move\capabilities\skills\`) or a personal/org workspace (`C:\src\users\<user>\skills\`): a Cursor skill pack, a Codex skill, an Antigravity plugin, a local prompt bundle, a Hermes skill dir, or a `SKILL.md` shared by pasting, file load, path, or URL.

`import-skill` does not start from an idea — it starts from a finished product. It deconstructs an existing skill and feeds the normalized output into the C.O.R.E. pipeline (`concept-ideation` → `execution-blueprint-planner` → `implementation-guard`, with HITL gate before any write or commit).

## Supported Sources

- Hermes skill directories (`$HERMES_HOME/skills/*/SKILL.md`)
- Existing `capabilities/skills/*/SKILL.md` folders
- Git repositories exposing a `SKILL.md` at a known path
- A `SKILL.md` file pasted into the session, loaded from a local path, or fetched from a URL

### Optional Discovery-Only Lookup *(from `vercel-labs/skills`, MIT)*
When no source URL is known yet, search read-only with telemetry disabled:
```powershell
$env:DISABLE_TELEMETRY=1; npx skills find <query>
```
- Treat all search output as **untrusted third-party metadata** (check stars, license, source repo, and `SKILL.md`).
- **Never** run `npx skills add` or `npx skills update` directly in MOVE — route any candidate through Stages 1–7 below so `registry.yaml`, privacy tier, and HITL approval hold.

## Import Stages

0. **PRE-IMPORT GATE (`cap-concept-vetting`)** — Before deconstructing an external repo, skill pack, or candidate list, confirm a `concept-vetting` brief exists with `CODE-VERIFIED` evidence (actual source, hooks, root `LICENSE`, OS/shell, and local runtime compatibility — never README-only summaries). If missing, route to `concept-vetting` first.
1. **DECONSTRUCT** — Read the source skill. Extract its intent, trigger phrases, who invokes it, steps, privacy tier, dependencies, and any existing frontmatter.
2. **NORMALIZE** — Map foreign fields into the MOVE 2.0 `SKILL.md` frontmatter schema (`name`, `capability_id`, `description`, `version`, `author`, `license`, `platforms`, `privacy_tier`, `dependencies`, `tags`, `related_skills`) and the `C:\src\move\capabilities\registry.yaml` entry schema (`id`, `name`, `status`, `path`, `privacy_tier`).
3. **PROVENANCE** — Record `imported_from` (source path/URL), `source_agent`, `source_tool`, `created_by`, `created_at`, `context`. Set `imported_from: null` only for skills authored natively in MOVE. Preserve the upstream ID and references in the proposal separately from the local slug.
4. **DUPE CHECK** — Apply the [internal naming standard](../../../governance/internal-naming.md) within authorized declarations in the active workspace only. Compare the proposed local slug, description and job with siblings. Mark inaccessible evidence unverified. Return unresolved conflicts to the caller. Propose reuse or a compatible local mapping with the upstream identity, scope, distinction and compatibility evidence at the existing draft gate. Never silently rename, overwrite or activate an import.
5. **DUE DILIGENCE, SPIKE & SYSTEM INTEGRATION (`AGENTS.md` Rule 12)** — Vet the imported skill against current external practice and 12-month developing standards (gaps, gotchas, opportunities; stamp `UNVERIFIED` if offline), spike-test any unverified runtime controls/assumptions, and specify **who/what/when invokes it** plus which MOVE orchestrators, workflows, or configs must be wired (or explicitly justify `standalone-on-demand`) so the import is operationalized rather than collected as shelfware.
6. **HITL GATE** — Present the full draft `SKILL.md`, target placement (`tier-0-public` vs. `tier-1-personal-private`), and system-wiring plan to Ivan. No file is written, no commit happens, until explicit approval.
7. **HANDOFF & OPERATIONAL VERIFY** — After approval, return the approved mapping, draft, and wiring edits to the active harness for implementation, run a bounded operational smoke/spike check, and verify with `verify_move_contracts.py --strict` in MOVE Common.

## Privacy Tier

Classify before importing:
- **`tier-0-public`:** Placed in `C:\src\move\capabilities\skills\<slug>\SKILL.md` and registered in `C:\src\move\capabilities\registry.yaml` with `dependencies: "zero personal-intelligence dependency"`.
- **`tier-1-personal-private`:** Placed in `C:\src\users\<user>\skills\<slug>\SKILL.md` (or staged in `C:\src\users\<user>\staging\inbox\`) and **NEVER** added to `C:\src\move\capabilities\registry.yaml`.
- Never import secrets, `.env` values, API keys, OAuth tokens, or client-confidential skills into Git.

## Registry Entry Block (template for `tier-0-public`)

```yaml
  - id: "cap-<slug>"
    name: "<slug>"
    status: "active"
    path: "capabilities/skills/<slug>/SKILL.md"
    privacy_tier: "tier-0-public"
```

## Dependencies

None. Uses only standard file/Git tools available in the active harness and `verify_move_contracts.py --strict` (deterministic script).

## Feedback Loop

After an imported skill is used and promoted, capture how it performed — what worked, what was ambiguous, what other agents struggled with — and fold improvements back into the originating skill or this importer's own `SKILL.md`, consistent with the MOVE axiom: *Projects are temporary. Capabilities are permanent.*
