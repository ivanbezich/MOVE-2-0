---
corestream_state:
  item_id: "OI-backlog-intake-and-triage"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-backlog-intake-and-triage.md"
  builder_session_id: "8e5252a8-08aa-4b06-98ca-27c73679d018"
  reviewer_session_id: "3a52e1f9-6680-4f3f-8b07-8be70e361bed"
---

# Gate-2 Execution Blueprint — Hybrid Banded DAG Pending Ranker & In-Session Project Dashboard (`OI-backlog-intake-and-triage`)

- **Source:** Gate-1 Inline Concept Brief approved by Ivan on 2026-12-21 + local Ollama draft (`workbench/active/DRAFT_project_dashboard_skill.md`, reviewed and corrected for frontmatter and `R0` CLI contracts)
- **Target Repo & Mode:** `C:\src\move` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency)
- **Privacy Tier & Plane:** `tier-0-public` | `engine` (reusable via `--root <ROOT>` across MOVE Common and bootstrapped `user` / `project` / `organization` workspaces under `LAW-06` single-workspace isolation)
- **Compute Route (`009`-compliant):** Active harness owns model routing (`R0` deterministic Python engine + unit tests + contract verification; `R2` local Ollama already completed the initial `project-dashboard` skill draft; `R4` Frontier handles blueprint/build/review per active harness)
- **Phase-3 Builder Agent (`COREpump`):** Fresh or designated Phase-3 Builder session executing this blueprint in `C:\src\move` (isolated worktree optional per Commander preference)
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`):** Separate fresh reviewer session (`reviewer_session_id != builder_session_id`) running `verify_move_contracts.py --strict`, `compile_mission_control.py --verify`, and `pytest` / `unittest` before Gate-4 closure

## MVP Cutline

### In Scope
1. **Backwards-compatible schema extensions** on `work-item.schema.json` (`priority`, `appetite`, `due_at`, `pinned_rank`, `consequence_of_waiting`; `wip_weight` remains strictly capacity-only) and `mission-control-snapshot.schema.json` (optional `ranking` section).
2. **Deterministic `R0` Hybrid Banded DAG Pending Ranker** (`scripts/mc_ranker.py`) integrated into `scripts/compile_mission_control.py`:
   - Upstream eligibility gate, cycle detection, and missing-ref detection (`dependency_health`).
   - Downstream-to-upstream `effective_priority` and verified `effective_due_at` inheritance plus direct/transitive unblock leverage.
   - 5 strict priority bands (zero priority inversion), within-band leverage score, explainable `reasons[]`, `critical_holds[]`, and non-inverting `stale_alerts[]`.
   - Clock-drift-safe `--verify` / `--pickup` comparison (anchoring comparison evaluation to `existing_snapshot["compiled_at"]` while `projection_hash` remains Git SoT-only).
   - Strictly read-only `--dashboard` CLI mode (`--dashboard-format md|json`, `--top N`, `--as-of ISO`) that works on both MOVE Common and any bootstrapped workspace (gracefully handling workspaces without `continuity/pickup.yaml`).
3. **Portable `<150-line` `project-dashboard` skill** (`capabilities/skills/project-dashboard/SKILL.md` + `capabilities/registry.yaml` entry `cap-project-dashboard`), distilled and repaired from `workbench/active/DRAFT_project_dashboard_skill.md`.
4. **Full `R0` regression suite** (`scripts/test_mc_ranker.py`) and recompiled derived views (`continuity/views/`).

### Out of Scope (Explicitly Deferred)
- Cross-workspace (`workspace_id:item_id`) dependency edges (deferred to v2 to preserve clean `LAW-06` boundaries).
- `apps/sync-tower/` frontend UI rendering of `ranking.ranked_queue` (backend `models.py` already passes `snapshot: dict[str, Any]` cleanly; UI widget is a separate follow-up).
- Retroactive editing of `priority`/`appetite` across all 27 existing `continuity/items/*.yaml` files (backwards-compatible defaults handle them cleanly).
- Any lifting of unrelated holds (`OI-participant-onboarding`, `OI-topic-handoff-pilot`, no live dispatch, no spend, no unattended execution).

---

## Exact File Touchlist

- `[CREATE]` `scripts/mc_ranker.py` — Pure stdlib Hybrid Banded DAG Pending Ranker (`evaluate_pending_ranker`) and read-only on-screen dashboard formatter (`render_dashboard_md`, `build_dashboard_payload`).
- `[EDIT]` `config/schema/work-item.schema.json` — Add optional `priority`, `appetite`, `due_at`, `pinned_rank`, and `consequence_of_waiting` properties (preserving `wip_weight` as capacity-only).
- `[EDIT]` `config/schema/mission-control-snapshot.schema.json` — Add optional `ranking` property schema (`as_of`, `ranked_queue`, `waiting_on_upstream`, `critical_holds`, `stale_alerts`, `dependency_health`).
- `[EDIT]` `scripts/compile_mission_control.py` — Wire `mc_ranker.evaluate_pending_ranker()` into `_build_snapshot()`, add read-only `--dashboard` / `--dashboard-format` / `--top` / `--as-of` CLI flags, anchor `_verify_mission_control()` comparison clock to `existing_snapshot["compiled_at"]`, and add concise Ranked Next & Dependency Health sections to `render_board_md()`.
- `[EDIT]` `scripts/mc_pickup.py` — Support passing/anchoring `saved["compiled_at"]` when comparing saved vs. fresh snapshot in `report()` so `--pickup` never reports false-positive staleness solely from wall-clock rollover.
- `[CREATE]` `capabilities/skills/project-dashboard/SKILL.md` — Canonical `<150-line`, `tier-0-public`, `009`-compliant read-only skill wrapping `compile_mission_control.py --root <ROOT> --dashboard` (fixing frontmatter, CLI invocation, holds/closure-gap surfacing, and cross-platform metadata from `workbench/active/DRAFT_project_dashboard_skill.md`).
- `[EDIT]` `capabilities/registry.yaml` — Register `cap-project-dashboard` (`name: project-dashboard`, `status: active`, `privacy_tier: tier-0-public`).
- `[CREATE]` `scripts/test_mc_ranker.py` — Unit & CLI integration tests covering DAG eligibility, priority/deadline inheritance, zero priority inversion, cycle/missing-ref detection, `critical_holds`, `stale_alerts`, `pinned_rank`, `--dashboard` (`md` & `json`) read-only guarantee, `--verify`/`--pickup` clock-drift immunity, and bootstrapped project workspaces without `pickup.yaml`.
- `[EDIT]` `continuity/views/mission-control-snapshot.json`, `continuity/views/board.md`, `continuity/views/roadmap.mmd` — Recompiled cleanly by `compile_mission_control.py --root .` during Phase 3 `SMOKE-TEST`.

---

## Data Contracts & Interfaces

### 1. Work Item Schema Additions (`config/schema/work-item.schema.json`)
All fields optional (existing items remain valid without modification):
```json
"priority": {
  "type": ["string", "null"],
  "enum": ["P0-critical", "P1-high", "P2-medium", "P3-low", null]
},
"appetite": {
  "type": ["string", "null"],
  "enum": ["xs", "s", "m", "l", "xl", null],
  "description": "Optional Shape-Up effort bucket: xs (<2h), s (<1d), m (1-3d), l (1w), xl (2w+)."
},
"due_at": {
  "type": ["string", "null"],
  "description": "Optional verified external deadline (ISO-8601). Never auto-invented from age or priority."
},
"pinned_rank": {
  "type": ["integer", "null"],
  "minimum": 1,
  "description": "Optional Principal LAW-01 manual rank override (1 = top)."
},
"consequence_of_waiting": {
  "type": ["string", "null"],
  "enum": ["low", "moderate", "high", "irreversible", null],
  "description": "Optional MC5 consequence of waiting classification."
}
```

### 2. Ranking Engine Contract (`scripts/mc_ranker.py`)
- **Defaults:** missing/null `priority` -> `"P2-medium"`; missing/null `consequence_of_waiting` -> `"low"`; `imminent_days = 7`; `stale_days = 30`.
- **DAG & Integrity (`dependency_health`):**
  - `missing_refs`: sorted list of `{"item_id": str, "missing_dep": str}`.
  - `cycles`: deterministic sorted list of cycles (`list[list[str]]`); any item in a cycle or transitively depending on a cycle is excluded from `ranked_queue`.
- **Partitioning (non-`done` items):**
  - `active_wip`: `lane in ("in-progress", "review")`.
  - `on_hold`: `lane == "blocked"` or `gate_status == "HALTED"`.
  - `actionable`: `lane in ("ready", "backlog")`, not `HALTED`, not cycle-affected, and every `depends_on` target exists with `lane == "done"`.
  - `waiting_on_upstream`: `lane in ("ready", "backlog")`, not `HALTED`, not cycle-affected, and >= 1 `depends_on` target is missing or has `lane != "done"`. Emits `blocked_by[]`, `root_unblockers[]`, and `blocked_by_hold: bool`.
- **Downstream → Upstream Inheritance (across non-`done` downstream subgraph):**
  - `effective_priority`: highest of own `priority` and all transitive non-done downstream items (`P0-critical > P1-high > P2-medium > P3-low`). Records `inherited_from[]` when elevated above own `priority`.
  - `effective_due_at`: earliest valid ISO-8601 `due_at` among self and transitive non-done downstream items (nullable). Records `due_inherited_from` when inherited.
  - `unblocks_direct`, `unblocks_transitive`, and `downstream_weighted_impact` (`P0=4, P1=3, P2=2, P3=1`).
- **5 Strict Bands (Zero Priority Inversion) for `ranked_queue`:**
  - `band = 0`: `pinned_rank is not None`
  - `band = 1`: `effective_priority == "P0-critical"` OR `consequence_of_waiting == "irreversible"` OR (`effective_due_at` is set and `(effective_due_at - as_of) <= timedelta(days=7)`)
  - `band = 2`: `effective_priority == "P1-high"` OR `consequence_of_waiting == "high"`
  - `band = 3`: `effective_priority == "P2-medium"`
  - `band = 4`: `effective_priority == "P3-low"`
- **Within-Band Deterministic Leverage Score (`leverage_score`):**
  - Downstream leverage: `min(downstream_weighted_impact * 5, 50) + min(unblocks_direct * 3, 15)`
  - Quick-win appetite tie-break: `xs=+8, s=+5, m=+2, l=0, xl=-2, None=0`
  - Readiness & momentum: `ready=+6` (`backlog=0`), `AWAITING_GATE_*` `+4`
  - Consequence-of-waiting tie-break: `irreversible=+6, high=+4, moderate=+2, low=0`
  - Verified `effective_due_at` proximity tie-break: overdue `+12`, `<=3d` `+8`, `<=7d` `+5`, `<=14d` `+2`
  - Sort key: `(band, pinned_rank if pinned_rank is not None else 10**9, -leverage_score, -unblocks_transitive, updated_at, item_id)`
  - Every entry emits human-readable `reasons[]`.
- **Alerts:**
  - `critical_holds[]`: any non-done item with `pinned_rank is not None` or `effective_priority in ("P0-critical", "P1-high")` that is `on_hold` or has `blocked_by_hold == True`.
  - `stale_alerts[]`: any `actionable` or `waiting_on_upstream` item with `(as_of - updated_at).days >= stale_days` (advisory prompt to re-prioritize, shrink, or park in S.E.E.D.; never mutates band).

### 3. CLI & Dashboard Contract (`scripts/compile_mission_control.py` + `project-dashboard` skill)
- **Read-only CLI:**
  ```powershell
  py -3 -B scripts/compile_mission_control.py --root <ROOT> --dashboard [--dashboard-format md|json] [--top 5] [--as-of <ISO>]
  ```
- **Invariants:**
  - `--dashboard` never writes or mutates any file in `<ROOT>`.
  - Works on both MOVE Common (with `continuity/pickup.yaml` holds and `closure_gaps`) and bootstrapped project workspaces (where `continuity/pickup.yaml` may be absent).
  - `--verify` and `--pickup` compare saved vs. fresh snapshots using `saved["compiled_at"]` as `now` (when present and valid), preventing clock-rollover false positives while preserving strict Git SoT mismatch detection.
  - `project-dashboard/SKILL.md` stays `<150 lines`, uses valid YAML frontmatter matching `capabilities/registry.yaml`, enforces read-only / `LAW-01` / `LAW-06` / `009`, and surfaces holds, WIP warnings, closure caveats, top ranked recommendations with `reasons[]`, upstream blockers, and stale alerts.

---

## Deterministic Verification Commands (`R0` for Phase 3 `SMOKE-TEST`)

1. `py -3 -B -m unittest scripts/test_mc_ranker.py scripts/test_mission_control.py -v`
2. `py -3 -B scripts/compile_mission_control.py --root . --format all`
3. `py -3 -B scripts/compile_mission_control.py --root . --verify`
4. `py -3 -B scripts/compile_mission_control.py --root . --pickup`
5. `py -3 -B scripts/compile_mission_control.py --root . --dashboard --top 5`
6. `py -3 -B scripts/compile_mission_control.py --root . --dashboard --dashboard-format json --top 5`
7. `py -3 -B scripts/verify_move_contracts.py --root . --strict`
8. `py -3 -B -m pytest apps/sync-tower/backend/tests -q`

---

## Station 4 (`VALIDATE`) — Mandatory QA Gate Checklist

- [x] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) saved at `docs/blueprints/BLUEPRINT_OI-backlog-intake-and-triage.md`.
- [x] **Fresh-Context Isolation (`DEC-06`):** Explicit Phase-3 Builder (`COREpump`) and separate Fresh Phase-4 Reviewer (`COREpurify`) assigned.
- [x] **Zero Scope Creep:** Every touchlist file maps directly to the MVP cutline; cross-holon edges, visualizer frontend, and bulk item edits explicitly deferred.
- [x] **Anti-Recursion & Depth-2 Cap:** Reuses `compile_mission_control.py`, `work-item.schema.json`, and Ollama's draft; single modular `mc_ranker.py` + thin `<150-line` skill; max depth = 2.
- [x] **Privacy & Secret Safe:** `tier-0-public` only, zero Tier-2 secrets, zero `personal-intelligence` dependency, zero model routing (`009`), zero raw `seed-vault` drafts.
- [x] **Blind-Execution Ready & Fallback Clear:** Exact schemas, deterministic band/score formulas, clock-drift-safe verification rule, and 8 `R0` verification commands specified with zero open design decisions.
