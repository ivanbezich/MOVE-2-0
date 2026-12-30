# Conductor & AI Systems Engineer Brief — Workflow-First + Delegation Points (`DP-1`..`DP-5`)

- **Date:** 2026-12-27 · **Session:** S-091 · **Privacy Tier:** `tier-0-public`
- **Leads:** `cap-davinci` (`v0.3.4`) + `cap-ai-systems-engineer` (`v0.2.0`, inline)
- **External Research Status (Rule 12):** `UNVERIFIED — EXTERNAL RESEARCH SKIPPED` (bounded fast-track skill-block patch; run `galileo` external benchmark check in `#2 OI-workflow-first-no-improvisation` Phase 1)
- **Worker Input:** `mcp-delegation-router:delegate_task` (`del_b8aa25da`, `free` tier `gemini-3.5-flash-lite`, `3508ms`) — **audited & corrected inline below**

## Baseline (Pinned)
- `main @ 65509c4` (2 unpushed commits held: `69bbbb4`, `65509c4`)
- Prior fast-track patch in working tree: `session-start` `v0.2.0` + `docs/operational/mission-control.md`
- Empirical scan of all 52 `capabilities/skills/*/SKILL.md` confirmed only 5 skills had real routing steps; most `ollama-local` hits were frontmatter tags only.

## Design Evaluation (3 Alternatives Compared)
1. **Keep current behavior** — Rejected: models stay stuck in solo harness-native mode and burn paid credits inline; retrospective Visibility Table fires too late.
2. **Pure centralization in `session-start` only** *(worker proposal in `del_b8aa25da`)* — Rejected: startup rules suffer context dilution mid-session, reproducing the gap.
3. **Hybrid (Adopted):** One canonical policy (`docs/operational/delegation-scope.md` + `config/delegation-scopes.yaml`) + tiny 3-line **prospective Delegation Points (`DP-1`–`DP-5`)** directly inside the skills models actually load (`session-start`, `davinci`, `concept-ideation`, `galileo`, `session-closeout-sync`, `harvest`).

## Worker Output Corrections (Conductor Audit)
- **Rejected `.move/state.json` / `.move/ledger.json`:** MOVE already has `continuity/quarantine/S-XXX.json` (`mission_control_handoff.py`) and `staging/active/dispatch/routing_telemetry.jsonl`. Do **not** create a duplicate `.move/` state directory. In `#2 OI-workflow-first-no-improvisation`, extend the existing quarantine seal schema if deterministic R0 tracking is approved.
- **Rejected "do not touch individual skills":** Empirical gap showed individual lifecycle skills need the 3-line runtime trigger (`Delegate-if / Inline-if / Prospective 1-line waiver`).

## Deployment & Operationalization Check (No Shelfware)
- **Live callers wired:**
  - `DP-1`: `capabilities/skills/session-start/SKILL.md` (`v0.2.0`) — fires at session init
  - `DP-2`: `capabilities/skills/davinci/SKILL.md` (`v0.3.4`) + `capabilities/skills/concept-ideation/SKILL.md` (`v0.2.4`) — fires on discovery/dispatch/Phase 1
  - `DP-3`: `capabilities/skills/galileo/SKILL.md` (`v2.1.1`) — fires on 3+ source research
  - `DP-4`: already present in `capabilities/skills/implementation-guard/SKILL.md`
  - `DP-5`: `capabilities/skills/session-closeout-sync/SKILL.md` (`v0.4.1`) + `capabilities/skills/harvest/SKILL.md` (`v0.2.2`) — fires on closeout/seal triage
- **Compatibility:** Vendor-free (`009`-compliant), abstract cost tiers only (`local_owned -> always_free -> free -> paid`), zero hardcoded model names, zero `config/routing.yaml`, `tier-1-*` local/ZDR guardrail preserved in every block.

## Failure Modes & Mitigations (for `#2 OI-workflow-first-no-improvisation`)
1. **Checkbox theater** (empty workflow stubs / fake waivers) — mitigate via real `git diff` / `routing_telemetry.jsonl` spot checks in Harvest.
2. **Orchestration bloat** (delegating tiny 1-turn reads) — mitigated by explicit `Inline-if` thresholds in every DP block.
3. **Cross-harness drift** (Antigravity / Hermes / Codex) — mitigated by keeping triggers inside harness-agnostic `SKILL.md` contracts.

## Rollback Trigger & Recovery
- Roll back if two consecutive valid tasks stall on a DP/workflow block or median session setup overhead jumps noticeably. Recovery: revert the 5 skill-block edits (`git checkout -- capabilities/skills/.../SKILL.md`); zero schema or runtime code migration involved.

## Next Step (for `#2 OI-workflow-first-no-improvisation`)
- Phase 1–2: Audit missing canonical workflows (e.g., greenfield MVP spike, overnight autonomous branch test) and decide whether to add optional `bound_workflow_id` / `dp_evaluations` fields to the **existing** `continuity/quarantine/S-XXX.json` seal schema (governed, requires fresh Independent Implementation Review).
