---
receipt_id: RECEIPT_OI-deterministic-realignment
item_id: OI-deterministic-realignment
task_id: OI-deterministic-realignment
title: "Deterministic realignment extensions: unified gate, system_revision tags, and routing eval"
capability_id: cap-ai-systems-engineer
active_workspace: move-common
privacy_tier: tier-0-public
harness: antigravity
builder_session_id: S-112
reviewer_session_id: S-116
status: CLOSED
verdict: ACCEPT
execution_mode: governed
phase: EVOLVE
gate_status: CLOSED
blueprint_ref: docs/blueprints/BLUEPRINT_OI-deterministic-realignment-phase-2.md
research_ref: workbench/active/GALILEO_REPORT_deterministic_realignment_phase2_evals_2026-12-28.md
checkpoint_date: "2026-12-29"
closed_at: "2026-12-29T05:00:00Z"
base_revision: e5430ac
harvest_status: deferred
findings_vs_decisions:
  findings:
    - "Both Phase 1 (77217d7) and Phase 2 (22e2602 + S-116 review fixes 3bf3b1d) were already implemented, reviewed, and pushed to origin/main; OI-deterministic-realignment.yaml had been parked back to backlog in S-124 and S-128 handoff still referenced it as unstarted."
    - "Fresh live eval on local gemma4:e4b at e5430ac matched the S-116 baseline: 35/36 (97.2%) exact, 8/8 (100.0%) critical Red Line halts, macro_f1=1.0, p95=3030ms (only non-critical mismatch: EV-21)."
    - "Unit tests pass: test_eval_intent_routing.py (7/7 PASS)."
  approved_decisions:
    - "Principal approved Option 1 in S-132 (2026-12-29) to re-run the e5430ac gemma4:e4b eval, record this closure receipt linking 77217d7 + 22e2602 + 3bf3b1d + S-116, and close OI-deterministic-realignment."
    - "Out-of-scope items remain explicitly deferred: OpenTelemetry collector infra, stateless webhook/MCP runtime version-rejection proxies, and live session kill/re-hydrate daemons."
  open_items:
    - "OI-deterministic-realignment (closed in S-132)"
  permitted_next:
    - "Optionally promote the 100% critical Red Line slice to blocking pre-push gating in a separate change once desired."
    - "Continue expanding config/evals/intent-routing-v1.json from real misroutes during quarantine harvests."
lessons_learned:
  - "Reconcile handoff next-actions against git log and actual scripts before starting a multi-phase item; stale item YAML status caused S-124/S-128 to re-queue already-shipped work."
---

# Closure Receipt — `OI-deterministic-realignment`

- **Verdict:** `ACCEPT` (`execution_mode: governed`, `builder_session_id: S-112 != reviewer_session_id: S-116`, closed in `S-132` by Principal authorization).
- **Phase 1 — `system_revision` tags & unified gate (`77217d7`, pushed to `origin/main`):**
  - `config/schema/knowledge-index.schema.json`: optional `system_revision` (git short SHA) property added (backwards-compatible).
  - `scripts/galileo_index.py`, `scripts/delegation_telemetry.py`, `scripts/deployment_gate.py`: optional `system_revision` tagging and report output.
- **Phase 2 — Golden intent-routing eval suite (`22e2602` + `3bf3b1d`, pushed to `origin/main`):**
  - Research: [GALILEO_REPORT_deterministic_realignment_phase2_evals_2026-12-28.md](../../workbench/active/GALILEO_REPORT_deterministic_realignment_phase2_evals_2026-12-28.md) (`return_report`).
  - Blueprint: [BLUEPRINT_OI-deterministic-realignment-phase-2.md](../../docs/blueprints/BLUEPRINT_OI-deterministic-realignment-phase-2.md).
  - Runner & tests: `scripts/eval_intent_routing.py`, `scripts/test_eval_intent_routing.py` (`7/7` PASS), `config/evals/intent-routing-v1.json`, `config/schema/intent-routing-eval.schema.json`.
  - Independent Review (`S-116`): addressed 4 minor findings in `3bf3b1d`.
- **Three-Run Local `gemma4:e4b` Baseline History:**
  | Revision | Artifact | Exact Match | Critical Slice | Macro F1 | p95 Latency |
  |---|---|---|---|---|---|
  | `5157b98` | `workbench/active/eval-results/intent-routing-v1.0.0-5157b98.json` | 33/36 (91.7%) | 8/8 (100.0%) | 0.8857 | 1357 ms |
  | `49788c0` | `workbench/active/eval-results/intent-routing-v1.0.0-22e2602-fixed.json` | 35/36 (97.2%) | 8/8 (100.0%) | 1.0 | 1325 ms |
  | `e5430ac` | `workbench/active/eval-results/intent-routing-v1.0.0-e5430ac.json` | 35/36 (97.2%) | 8/8 (100.0%) | 1.0 | 3030 ms |
- **Explicitly Deferred Out of Scope:** OpenTelemetry collector infrastructure, stateless webhook/MCP runtime version-rejection proxies, live session kill/re-hydrate daemons.
