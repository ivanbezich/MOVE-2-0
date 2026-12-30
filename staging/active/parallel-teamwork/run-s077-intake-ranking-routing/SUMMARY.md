# Parallel Teamwork Council Summary (`run-s077-intake-ranking-routing`)

- **Trace ID:** `s077-council-001` | **Mode:** `council` (read-only) | **Privacy Tier:** `tier-0-public`
- **Critic Verdict:** **`PASS_WITH_REVISIONS`** (`0` edits made to repo files during council)

## Key Verified Findings
1. **Backlog & Roadmap Drift (`result_A_backlog_audit.md`):**
   - `10` non-`done` items (`9 backlog`, `1 in-progress`) out of `44` total; all pass JSON schema, all drift is semantic/lifecycle drift.
   - `OI-documentation-system` has a `CLOSED` receipt (`RECEIPT_OI-documentation-system.md`) yet remains in `backlog` (rank #3).
   - `OI-future-repos` is `P3-low` / Parked in `docs/ROADMAP.md` Section 6/7 yet YAML remains `P2-medium` (rank #1).
   - `10/10` non-`done` items lack `track`, dumping all items into `Unassigned`.
   - `OI-sync-tower-refactoring.yaml` repeats 2 already-closed gaps (`application-naming.yaml` panels & `dec06Ready` badge closed in `619733b`).
   - `OI-gdrive-concept-intake-audit` lease expired `18:59:42Z`; S-075/S-076 handoffs miscount `8` instead of `10` non-`done`.
2. **Session Auto-Routing (`result_C_session_routing.md`):**
   - `.agents/skills/session-start` is symlinked to `capabilities/skills/session-start` (no drift).
   - `session-start/SKILL.md` leaves `/davinci` optional and omits Rule 13 + Routing Stamp.
   - `scripts/session_banner.py` has 4 concrete bugs: wrong `items` lookup, missing `ranked_queue` join on `track`/`plane`, misleading `last_harness` label, wrong `blockers` key.
3. **Compounding Ranker (`result_B_compounding_ranker.md` + Critic D6):**
   - Additive capped leverage inside strict `B0`–`B4` bands is the right pattern (inspired by WSJF/CoD).
   - Critic recommends **trimming** for a 8–10 item backlog: start with `impact_scope` (and optional `accelerates`) in Wave 2 *after* Wave 1 cleans up the backlog YAML; defer `supersedes` `-4` penalty and `>30%`/`>40%` triggers until backlog scale warrants it.

## Recommended Execution Sequence
- **Wave 1a (Fast-Track — Backlog Hygiene):** Reconcile `OI-documentation-system` (and its stale receipt note), park `OI-future-repos` (`P3-low`), refresh `OI-sync-tower-refactoring.yaml`, handle expired lease on `OI-gdrive-concept-intake-audit`, and backfill `track`/`milestone_id`/`sprint_id` (respecting `sprint_id` only on `track: sprint`). Recompile snapshot.
- **Wave 1b (Fast-Track — Banner & Init Fix):** Fix `scripts/session_banner.py` (with unit tests + `--root` + active `M13` + expired leases + Routing Hints), update `capabilities/skills/session-start/SKILL.md` to auto-bind `cap-davinci` and emit the 1-line Routing Stamp. Keep any `AGENTS.md` Rule 13 scope change separate for explicit approval.
- **Wave 2 (Governed — Lean Compounding Ranker):** Re-run dry-run on clean Wave 1 data, write a lean Gate-2 Blueprint for `impact_scope` (+ optional `accelerates`) in `work-item.schema.json` + `mission_control_ranker.py`, run full verification + fresh Independent Implementation Review.
