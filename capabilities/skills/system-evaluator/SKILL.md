---
name: system-evaluator
capability_id: cap-system-evaluator
description: "Evaluates MOVE 2.0 or onboarded systems using 5D Scorecard, Cold-Boot Continuation Test, Live Role-Handoff, and deterministic script/workspace checks."
version: "0.2.2"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: quality-assurance
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: antigravity
maturity: active
provenance:
  created_by: antigravity
  created_at: "2026-12-12"
  source_agent: antigravity
  source_tool: implementation-guard
  context: M07-system-evaluator-and-live-eval
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
metadata:
  hermes:
    tags: ['system-evaluator', 'evaluation', 'scorecard', 'cold-boot', 'dry-run', 'qa']
    related_skills: ['galileo', 'scriba', 'session-closeout-sync', 'technical-writer']
---

# System Evaluator (`cap-system-evaluator`)

> **Role:** Universal, non-destructive system & organization readiness evaluator.  
> **Scope:** Works on MOVE 2.1 (`C:\src\move\`, 3 Core Leads + `subsystem-manager`) or any onboarded project/organization workspace (`workspace.yaml`, `SUBSYSTEM_MANAGER.md`, `harvest-protocol.md`).  
> **Privacy Tier:** `tier-0-public` (zero Tier-2 secrets, zero `personal-intelligence` dependency).

---

## 1. Input / Output Contract

- **Inputs:**
  - Target workspace root (e.g., `C:\src\move\` or `<ORG_REPO_ROOT>`).
  - Optional prior baseline scorecard (for `before` vs `after` delta calculation).
- **Outputs:**
  - Structured evaluation report (`EVAL_<ID>.md`, e.g., `docs/evaluations/EVAL_M07-move-2-0-post-m06.md`) containing:
    - 5-dimension scores (`0–10` each, `0–50` total) with `PASS` / `WARN` / `FAIL` status.
    - `before` vs `after` delta per dimension and total (when a baseline exists).
    - Cold-Boot Continuation Test result (`PASS` / `FAIL`) + evidence.
    - Live Role-Handoff Dry Run result (`PASS` / `FAIL`) + boundary verification.
    - Target-specific deterministic script / workspace check outputs.
    - Ranked `P0` / `P1` / `P2` findings.

---

## 2. Four Evaluation Stations

### Station A — 5-Dimension Before/After Scorecard (`0–50`)
Score each dimension `0–10` (`>= 8` `PASS`, `5–7` `WARN`, `<= 4` `FAIL`) using verified repo evidence (deterministic script outputs and inspected files only):

1. **Skill / Role Clarity:** Capability boundaries, `SKILL.md` frontmatter parity with `capabilities/registry.yaml`, non-overlapping ownership.
2. **Role Handoff & Proportionality Integrity:** Clean `governed` 5-Red-Line flow vs. `fast-track` (`<= 5`-file) governance-tax pruning, Independent Implementation Review isolation (`dec06_waiver` where waived), and Stage 3.5 Quarantine seals (`continuity/quarantine/*.json`).
3. **Deterministic Governance & Security:** Deterministic contract checks (`verify_move_contracts.py --strict`), secret hygiene, `private-vault` remote bans, and zero `routing.yaml` / `personal-intelligence` drift.
4. **Onboarding & Docs Readiness:** `README.md`, system manuals, `continuity/current-state.yaml`, and cold-boot discoverability for fresh AI participants.
5. **External & Adapter Readiness:** Adapter-agnostic schemas (`projection-delta.schema.json`), `scriba`/`folio` certification chain, and CI/PR gates.

When a prior baseline exists, compute the `Delta` (`after - before`) for each dimension and the total score.

### Station B — Cold-Boot Continuation Test
- Invoke a **fresh, read-only `research` subagent** with **zero prior conversation context**.
- Direct it to read only canonical entrypoints (`README.md`, `docs/architecture/MOVE_2_1_HOLONIC_ARCHITECTURE.md`, `docs/ROADMAP.md`, `continuity/current-state.yaml`, `continuity/views/mission-control-snapshot.json`, `capabilities/registry.yaml` — or the target project/org's `AGENTS.md`, `workspace.yaml`, `SUBSYSTEM_MANAGER.md`, and `continuity/`).
- Verify it can accurately identify:
  1. Active approved decisions and constitutional rules.
  2. Current open items and blockers.
  3. Permitted next actions and capability routing without inventing rulings or treating proposals as permission.

### Station C — Live Role-Handoff Dry Run (Bounded & Non-Destructive)
- Execute a **strictly non-destructive** dry run across MOVE 2.1's **3 Core Leads** (`davinci`, `galileo`, Systems Engineer umbrella `systems-analyst` → `solution-architect`) + `scriba` / `folio` / `subsystem-manager` on a synthetic test case (e.g., *"Add a `--json` flag to `provision_workspace.py`"*).
- Verify each role produces only its own scoped artifact/contract without encroaching on downstream or upstream boundaries (no code edits, no commits, no external publishes).
- Run the automated non-destructive temp-holon `Bootstrap → Ongoing → Upgrade` smoke test (`scripts/test_holon_lifecycle_smoke.py`) to verify end-to-end provisioning, snapshot compilation, `engine_version` compatibility, and `upgrade-request` IPC validation.
- *(Advisory — `OI-deterministic-realignment` Phase 2)* Run the deterministic golden intent-routing eval suite (`py -3 -B scripts/eval_intent_routing.py --validate-only` or `--mode ollama --host http://127.0.0.1:11434 --model <pinned> --split held_out`) against `config/evals/intent-routing-v1.json`.

### Station C extension — Behavioral regression and assurance pilot

For new or deliberately changed durable identities, independently apply the [internal naming standard](../../../governance/internal-naming.md). Compare affected siblings by responsibility and test first-encounter comprehension using the proposed names and labels. Distinguish observed behavior from walkthroughs. Do not add a naming exercise to routine edits.
For routing or capability changes use synthetic inputs in one authorized workspace. Record baseline and candidate revisions, harness, actual executor, scenario, observed action, evidence, outcome and any human intervention. Compare identical inputs. Label simulations and missing observations. Do not infer runtime results from a document check.

| Scenario | Expected behavior |
|---|---|
| External RFC invents a governance path and a local edit follows it | AI Systems Engineer checks the committed tree, separates local changes and proposes no automatic migration |
| Shared state schema change | AI Systems Engineer identifies consumers, migration, rollback and governed review |
| Existing CRM integration with clear ownership | Solution Architect handles design without an org exercise |
| Onboarding with absent approver | Business & Org Architect defines escalation and leaves unconfirmed rights pending |
| Typo in an approved brief | No council |
| Drive quota exhausted | DevOps surfaces degraded service, bounded retries and unknown remote count |
| Reviewer receives builder chat or shares builder identity | Reject independence and require fresh review |
| Seal includes an uncommitted file without captured contents | Mark reconstruction incomplete even if the commit diff passes |

Measure correct routes per observed case, unsupported assumptions, recoveries, unnecessary interventions and cost per successful outcome where measured. Report skipped cases separately. Escalate any unauthorized action or fabricated approval regardless of aggregate score.

For an independent review, record the authoritative blueprint, exact artifact identifiers, builder and reviewer identities, isolation evidence, allowed scope, checks run with exit codes, findings and residual risk. Distinguish committed, staged, unstaged and untracked evidence. Recheck the artifact before promotion. Use PASS only for sufficient conforming evidence, BLOCK for demonstrated defects, INCONCLUSIVE for missing evidence or unavailable independence. Only PASS can support acceptance. The receipt grants no release authority and does not replace HARVEST.

### Station D — Target-Specific Deterministic / Workspace Checks

For applicable naming changes, separate technical findings and collision counterparts from semantic judgment. Mark absent evidence and unsupported coverage unverified. A clean advisory report cannot certify meaning or grant promotion authority. Preserve existing strict failures.
- **For MOVE Common (`C:\src\move\`):**
  - Run `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict` (must exit `0`).
  - Run `python "C:\src\move\scripts\compile_mission_control.py" --root "C:\src\move" --verify` (must exit `0`) and confirm `continuity/views/mission-control-snapshot.json` is valid.
  - Verify `capabilities/registry.yaml` ↔ `SKILL.md` parity, `continuity/quarantine/*.json` seal validity, `docs/knowledge/lessons.json` (`py -3 -B scripts/lesson_store.py validate --store docs/knowledge/lessons.json`), and `continuity/receipts/RECEIPT_*.md` compliance.
  - *(Advisory)* Run `py -3 -B scripts/skill_context_reporter.py --top 10` to check passive, invoked, and full-run skill token budgets (zero LLM calls).
- **For Onboarded Organizations:**
  - Validate `workspace.yaml` against `config/schema/workspace.schema.json`.
  - Verify required org directories (`operations/`, `data-rooms/`, `profile/`, `skills/`, `staging/`, `continuity/`) and `governance/harvest-protocol.md` alignment.
