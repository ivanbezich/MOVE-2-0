---
type: lesson-candidate
status: unconfirmed
session_id: S-169
stream: onboarding-ueom-v2
date: "2026-12-30"
privacy_tier: tier-0-public
scope_tags: [methodology, gate-4, stakeholder-handoff, independent-review, checkpoint]
source: "/aside Mode B capture requested by Principal"
---

# Candidate Pattern — S-169 Reconcile -> Review -> Commit -> Close -> Stakeholder Pivot

## What Worked in S-169 (Observed Sequence)
1. **Scoped Resume & SoT Check:** Loaded handoff (`S-167`), checked actual disk state vs. tracker claims before proposing next steps.
2. **Independent Review *Before* Commit:** Dispatched a fresh-context read-only subagent (`be043f63-6782-4ce3-a2e6-e21f57d34335`) with a compact `S1_FACTS_LOCKED` capsule (`builder S-167 != reviewer`). Caught P1 gate/prose drift (`AWAITING_GATE_2` vs. already-drafted Phase-3 docs) and P2 stale baseline SHA before committing.
3. **Scoped `cap-scriba` Commit + Trailers:** Committed *only* the 4 onboarding files (`43ed5bc`), leaving 260+ unrelated working-tree files untouched; recompiled Mission Control snapshot after editing YAML.
4. **Plain-Language Scope Clarity ("Are we deploying? / Ends in blueprint?"):** Answered directly with zero fluff — clearly separating what shipped (docs/blueprints/Notion Hub) from what is held (`git push`) and deferred (`S-153` CLI slice, Tier B Run #3).
5. **Gate-4 Closure Receipt (`12e77e5`):** Recorded exact evidence, honest `[Manual Today]` vs. `[Enforced by Script]` tags, and `ACCEPT_WITH_NOTES` verdict.
6. **Clean Checkpoint -> Stakeholder Pivot:** Sealed `S-169` (`HANDOFF_S-169` + quarantine seal, `--no-sweep`) and immediately switched to a concise Project Owner briefing with anti-shelfware pushback (don't build speculative automation before Run #3).

## What Failed / Friction Hit
- **PowerShell 5.1 JSON quoting:** `--method-trace '{...}'` broke JSON parsing in PS 5.1; omitted the flag so `mission_control_handoff.py` succeeded cleanly.
- **Uncompiled snapshot after YAML edit:** Editing `OI-project-and-business-onboarding.yaml` invalidated `mission-control-snapshot.json`, requiring an explicit `compile_mission_control.py --format all` before `--verify` passed.

## Proposed Minimal Harvest Action (Update-First — Do NOT Create New Framework Doc)
- Evaluate during `cap-harvest`: fold the 2-line **"verify disk state before Gate-4 / recompile snapshot after YAML edit"** reminder into `session-closeout-sync` or `docs/operational/workflow-menu.md`, and keep this note as evidence rather than creating a new standalone methodology doc.
- Only promote a dedicated "Project Owner Check-In" template if the same stakeholder pivot repeats across 2+ more real sessions (Rule of Three).
