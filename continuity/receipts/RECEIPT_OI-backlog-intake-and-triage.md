---
receipt_id: "RECEIPT_OI-backlog-intake-and-triage"
task_id: "OI-backlog-intake-and-triage"
item_id: "OI-backlog-intake-and-triage"
phase: "EVOLVE"
subsystem: "COREpurify"
gate_status: "CLOSED"
status: "CLOSED"
privacy_tier: "tier-0-public"
builder_session_id: "8e5252a8-08aa-4b06-98ca-27c73679d018"
reviewer_session_id: "3a52e1f9-6680-4f3f-8b07-8be70e361bed"
anchored_sha: "96cfbc8"
harvest_status: "complete"
harvest_audit:
  skill_workflow: "Created and registered cap-project-dashboard (capabilities/skills/project-dashboard/SKILL.md, 82 lines) as a strictly read-only, 009/LAW-01/LAW-06-compliant in-session dashboard over compile_mission_control.py --dashboard."
  prompt_pattern: "Delegated the initial tier-0-public skill draft to local Ollama (qwen3:8b, profile=code, node=local) in workbench/active/DRAFT_project_dashboard_skill.md while executing COREspark/COREpulse design interactively, saving frontier credits."
  template_boilerplate: "Extended work-item.schema.json (priority with legacy alias normalization, appetite, due_at, pinned_rank, consequence_of_waiting) and mission-control-snapshot.schema.json (ranking section) with full backwards compatibility."
  decision_lesson: "Keep lease expiry evaluation strictly on the live UTC clock while anchoring only derived ranking comparisons to saved compiled_at during --verify/--pickup, preventing both clock-rollover staleness and expired-lease masking."
  identity_context: "No profile/ updates needed; MOVE Common tier-0-public engine changes only (profile_write: approval_required preserved)."
findings_vs_decisions:
  findings:
    - "Built deterministic R0 Hybrid Banded DAG Pending Ranker in scripts/mc_ranker.py: Tarjan SCC cycle detection, missing-ref detection, upstream eligibility gate, downstream-to-upstream effective_priority and verified effective_due_at inheritance, 5 strict bands (zero priority inversion), within-band leverage scoring, critical_holds, and non-inverting stale_alerts."
    - "Added read-only --dashboard (--dashboard-format md|json, --top N, --as-of ISO) to scripts/compile_mission_control.py supporting both MOVE Common and bootstrapped project workspaces without continuity/pickup.yaml."
    - "Fresh DEC-06 reviewer (3a52e1f9-6680-4f3f-8b07-8be70e361bed) initially rejected on lease-clock conflation when anchoring --verify/--pickup; fixed by separating ranking_as_of from live lease now_dt, deduplicating depends_on, escaping Markdown pipes, and adding regression test test_expired_lease_not_masked_by_saved_compiled_at."
    - "Fresh DEC-06 reviewer re-audited and returned ACCEPT: 26/26 unittest (test_mc_ranker.py + test_mission_control.py), 11/11 visualizer backend pytest, compile_mission_control --verify, --pickup, --dashboard (md+json), and verify_move_contracts --strict all PASS."
  approved_decisions:
    - "Ivan approved Macro-Gate 1 (Hybrid Banded DAG spec), Macro-Gate 2 (BLUEPRINT_OI-backlog-intake-and-triage.md), Macro-Gate 3 (RENDER handoff to fresh DEC-06 reviewer), and Macro-Gate 4 (local closeout and git commit without push) on 2026-12-21."
  open_items:
    - "Deferred follow-up: Optional apps/visualizer/ frontend panel rendering snapshot.ranking.ranked_queue (backend already passes snapshot through)."
    - "Deferred follow-up: Cross-workspace (workspace_id:item_id) dependency edges under LAW-06 privacy filtering (v2)."
    - "All pre-existing holds (OI-participant-onboarding, OI-topic-handoff-pilot, no live dispatch, no spend, no unattended work) remain unchanged."
  permitted_next:
    - "Use py -3 -B scripts/compile_mission_control.py --root <ROOT> --dashboard --top 5 (or the project-dashboard skill) read-only in MOVE Common or any bootstrapped project workspace."
    - "Push local commit via scriba only when Ivan authorizes a remote push."
lessons_learned: "Separating ranking_as_of from live lease evaluation prevents clock-rollover --verify drift without ever masking expired leases during --pickup; keeping mc_ranker import optional preserves compatibility with isolated visualizer test fixtures."
closed_at: "2026-12-21T21:13:00-06:00"
---

# Gate-4 Receipt — `OI-backlog-intake-and-triage`

## Summary
- **Blueprint:** [BLUEPRINT_OI-backlog-intake-and-triage.md](../../docs/blueprints/BLUEPRINT_OI-backlog-intake-and-triage.md) (`gate_status: CLOSED`)
- **Delivered:**
  - `scripts/mc_ranker.py` — Pure stdlib Hybrid Banded DAG Pending Ranker + read-only dashboard payload & Markdown renderer.
  - `scripts/compile_mission_control.py` & `scripts/mc_pickup.py` — Snapshot `ranking` integration, read-only `--dashboard` CLI, and clock-rollover-safe `--verify`/`--pickup` with live lease expiry checks.
  - `config/schema/work-item.schema.json` & `config/schema/mission-control-snapshot.schema.json` — Optional backwards-compatible ranking fields (`priority`, `appetite`, `due_at`, `pinned_rank`, `consequence_of_waiting`) and `ranking` snapshot schema.
  - `capabilities/skills/project-dashboard/SKILL.md` (82 lines) & `capabilities/registry.yaml` (`cap-project-dashboard`, 38 active capabilities).
  - `scripts/test_mc_ranker.py` — 7 unit & CLI integration tests (26/26 total with `test_mission_control.py`).

## Independent `DEC-06` Verification
- **Builder Session ID:** `8e5252a8-08aa-4b06-98ca-27c73679d018`
- **Fresh Reviewer Session ID:** `3a52e1f9-6680-4f3f-8b07-8be70e361bed` (independent read-only audit; caught and verified remediation of lease-clock conflation before issuing `ACCEPT`)
- **Checks:** `unittest` (26/26 OK), `pytest apps/visualizer/backend/tests` (11/11 OK), `compile_mission_control --verify` (PASS), `--pickup` (PASS), `--dashboard` md/json (PASS), `verify_move_contracts --strict` (PASS).
