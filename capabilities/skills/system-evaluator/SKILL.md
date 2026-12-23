---
name: system-evaluator
capability_id: cap-system-evaluator
description: >-
  Universal system and workspace evaluator for MOVE 2.0 or any onboarded organization. Executes a 5-dimension Before/After Scorecard, the 007 Cold-Boot Navigation Test, a bounded non-destructive Live Role-Handoff Dry Run, and target-specific R0/workspace checks.
version: "0.1.0"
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
  source_tool: core-render-guard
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
    - `007` Cold-Boot Navigation Test result (`PASS` / `FAIL`) + evidence.
    - Live Role-Handoff Dry Run result (`PASS` / `FAIL`) + boundary verification.
    - Target-specific `R0` / workspace check outputs.
    - Ranked `P0` / `P1` / `P2` findings.

---

## 2. Four Evaluation Stations

### Station A — 5-Dimension Before/After Scorecard (`0–50`)
Score each dimension `0–10` (`>= 8` `PASS`, `5–7` `WARN`, `<= 4` `FAIL`) using verified repo evidence (`R0` outputs and inspected files only):

1. **Skill / Role Clarity:** Capability boundaries, `SKILL.md` frontmatter parity with `capabilities/registry.yaml`, non-overlapping ownership.
2. **Role Handoff & Proportionality Integrity:** Clean `governed` 5-Red-Line flow vs. `fast-track` (`<= 5`-file) governance-tax pruning, `DEC-06` isolation (`dec06_waiver` where waived), and Stage 3.5 Quarantine seals (`continuity/quarantine/*.json`).
3. **`R0` Governance & Security:** Deterministic contract checks (`verify_move_contracts.py --strict`), secret hygiene, `private-vault` remote bans, and zero `routing.yaml` / `personal-intelligence` drift.
4. **Onboarding & Docs Readiness:** `README.md`, system manuals, `continuity/current-state.yaml`, and cold-boot discoverability for fresh AI participants.
5. **External & Adapter Readiness:** Adapter-agnostic schemas (`projection-delta.schema.json`), `scriba`/`folio` certification chain, and CI/PR gates.

When a prior baseline exists, compute the `Delta` (`after - before`) for each dimension and the total score.

### Station B — `007` Cold-Boot Navigation Test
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

### Station D — Target-Specific `R0` / Workspace Checks
- **For MOVE Common (`C:\src\move\`):**
  - Run `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict` (must exit `0`).
  - Run `python "C:\src\move\scripts\compile_mission_control.py" --root "C:\src\move" --verify` (must exit `0`) and confirm `continuity/views/mission-control-snapshot.json` is valid.
  - Verify `capabilities/registry.yaml` ↔ `SKILL.md` parity, `continuity/quarantine/*.json` seal validity, and `continuity/receipts/RECEIPT_*.md` compliance.
- **For Onboarded Organizations:**
  - Validate `workspace.yaml` against `config/schema/workspace.schema.json`.
  - Verify required org directories (`operations/`, `data-rooms/`, `profile/`, `skills/`, `workbench/`, `continuity/`) and `governance/harvest-protocol.md` alignment.
