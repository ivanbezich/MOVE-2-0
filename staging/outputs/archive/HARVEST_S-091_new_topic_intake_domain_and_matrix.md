---
id: "HARVEST-S-091-new-topic-intake"
status: "unconfirmed"
session_id: "S-091"
created_at: "2026-12-27T14:01:36Z"
privacy_tier: "tier-0-public"
target_layer: "move-common"
domain_lead: "cap-ai-systems-engineer"
orchestrator: "cap-davinci"
related_items:
  - "OI-workflow-first-no-improvisation"
---

# Harvest Candidate (S-091) — New-Topic Intake Gate (Domain Ownership + Weighted Matrix)

## Principal Observations (2026-12-27)
1. **Failed to measure domain ownership & summon/suggest the right lead:** When the Principal introduced a new topic mid-session (multitask/multi-model Conductor routing), Antigravity patched `session-start/SKILL.md` inline as bare harness instead of checking `davinci`'s Design Dispatch table (`cap-ai-systems-engineer` for shared MOVE behavior/portability) first.
2. **Failed to score the new topic against the live backlog with a weighted matrix:** Antigravity proposed immediate options without first comparing the new topic against existing backlog items using a weighted matrix (leverage, cost of waiting, accelerates others, effort-to-value, reversibility). The Principal had to request the matrix explicitly to avoid chasing rabbits and losing the big picture.

## Proposed Update-First Delta (Requires Principal Approval — Do Not Auto-Apply)
- **Target candidates (fold into `#2 OI-workflow-first-no-improvisation` rather than a separate loop):**
  - `capabilities/skills/davinci/SKILL.md` — Add a **New-Topic Intake Gate** (2 checks before proposing action on any newly introduced topic):
    1. **Domain & Lead Check:** Match the topic to `Design dispatch` (`cap-ai-systems-engineer` / `cap-business-org-architect` / `cap-solution-architect` / `cap-devops-pod`) and load or suggest that lead *before* proposing edits.
    2. **Weighted Backlog Matrix Check:** Score the new topic vs. top live backlog items (`Leverage 30% · Cost of Waiting 25% · Accelerates Others 20% · Speed/Effort 15% · Safety/Reversibility 10%`) to recommend **Now / Pair / Park / Reject**.
  - Optionally cross-reference from `capabilities/skills/lifecycle-gate-router/SKILL.md` so any lead entering mid-session runs the same 2 checks.

## Evidence
- `S-091` transcript: user had to explicitly prompt (1) *"are you bringing ai system engineer..."* and (2) *"check backlog. do we address this now or after other items? use matrix to weight"*.
- Completed fast-track patch in working tree: 7 files (`DP-1`..`DP-5`), `verify_move_contracts.py --strict` PASS.
