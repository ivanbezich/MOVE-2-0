---
corestream_state:
  item_id: "OI-compounding-ranker-wave2"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  builder_session_id: "d9e2a3c6-6158-4a13-b6ee-4b692655a7b0"
  reviewer_session_id: "422feee5-53c7-42e5-888d-f7ba6add49ce"
  privacy_tier: "tier-0-public"
  active_agent: "unassigned"
  research_ref: "workbench/active/parallel-teamwork/run-s077-intake-ranking-routing/result_B_compounding_ranker.md"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-compounding-ranker-wave2.md"
---

# Gate-2 Execution Blueprint — Lean Compounding Ranker (Wave 2)

- **Source:** Parallel Teamwork Council (`workbench/active/parallel-teamwork/run-s077-intake-ranking-routing/SUMMARY.md`, Critic Verdict `PASS_WITH_REVISIONS` / Decision D6)
- **Target Repo & Mode:** `C:\src\move` (`public-engine`)
- **Privacy Tier & Plane:** `tier-0-public` | `engine`
- **Prerequisite:** Execute Wave 1a (backlog hygiene) first so post-build dry-run validates against clean open items (`OI-documentation-system` reconciled, `OI-future-repos` parked at `P3-low`).
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + Independent Implementation Review / `DEC-06`) — abstract scopes from `config/delegation-scopes.yaml` declared per slice below.
- **Fresh Phase-4 Reviewer (`DEC-06`):** Separate fresh reviewer session (`reviewer_session_id != builder_session_id`); never the Phase-3 builder context.
- **MVP Cutline:**
  - **In (Wave 2 MVP):**
    - Add optional, nullable `impact_scope` (`"local" | "cluster" | "system_wide" | null`, default `"local"`) and `accelerates` (`array[string] | null`) to `config/schema/work-item.schema.json`.
    - Add capped, additive compounding leverage inside strict `B0`–`B4` bands in `scripts/mission_control_ranker.py` (`IMPACT_SCOPE_BONUS` + 1-hop `accelerates_pts`, combined cap `24` pts), cross-field dedup (`depends_on` > `accelerates`), non-blocking ref/self-loop guard in `dependency_health`, and tie-breaker `-compounding_pts`.
    - Emit `impact_scope`, `accelerates`, `compounding_pts` (and non-default `reasons` entries) on `ranked_queue` items, backed by unit tests in `scripts/test_mission_control_ranker.py`.
  - **Out (Deferred until backlog scale warrants):**
    - `supersedes` schema field, `supersedes_pts` bonus, and `-4` `superseded_penalty`.
    - Backlog-wide `system_wide` inflation thresholds (`>30%` advisory warning and `>40%` rollback trigger).
    - Bulk backfill of existing work-item YAMLs (fields are optional with safe defaults).
    - Edits to `scripts/mc_ranker.py`, `scripts/compile_mission_control.py`, or `scripts/session_banner.py`.
- **Live Callers / Operationalization (No Shelfware):**
  - `scripts/compile_mission_control.py` — live caller of `evaluate_pending_ranker()` (line 301), `build_dashboard_payload()` (line 561), and `render_dashboard_md()` (line 570).
  - `scripts/mc_ranker.py` — pass-through compatibility shim forwarding directly to `scripts/mission_control_ranker.py`.
  - `scripts/test_mission_control_quarantine.py` — downstream consumer of `build_dashboard_payload()` and `render_dashboard_md()`.
  - `scripts/test_mission_control_ranker.py` — deterministic unit test suite validating ranker behavior.
  - No new standalone script, CLI entrypoint, or runtime service is introduced; `compile_mission_control.py --dashboard --top 5` exercises the change end-to-end immediately after merge.

## Exact File Touchlist

- `[EDIT]` `config/schema/work-item.schema.json` — Add optional nullable `impact_scope` and `accelerates` properties (backward-compatible; zero changes to `required`).
- `[EDIT]` `scripts/mission_control_ranker.py` — Add `IMPACT_SCOPE_BONUS`, `compounding_pts` calculation (capped at `24`), `depends_on` > `accelerates` dedup, non-blocking `accelerates` missing-ref/self-loop guard in `dependency_health`, updated tie-breaker, and `ranked_queue` output fields.
- `[EDIT]` `scripts/test_mission_control_ranker.py` — Add unit tests covering backward-compatible defaults, `impact_scope` scoring, 1-hop `accelerates` weighting and caps, `depends_on` dedup & missing-ref guard, zero band inversion, and `-compounding_pts` tie-breaking.

## Per-Slice Delegation Scopes (`config/delegation-scopes.yaml`, `009`-compliant)

| Slice | Target File | Abstract Scope | `inline_allowed` | `execution_hints` | Parallelism |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S1 — Schema Delta | `config/schema/work-item.schema.json` | `coding` | `true` | `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: draft_patch`, `required_capabilities: [shell]` | Contract first (blocks S2/S3 merge) |
| S2 — Ranker Math | `scripts/mission_control_ranker.py` | `coding` | `true` | `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: draft_patch`, `required_capabilities: [shell]` | Disjoint from S3 |
| S3 — Unit Tests | `scripts/test_mission_control_ranker.py` | `drafting` (skeleton) / `coding` (assertions) | `false` (`drafting`) / `true` (`coding`) | `strength: light`, `locality: local_only`, `scheduling: interactive`, `autonomy: draft_patch`, `required_capabilities: [shell]` | Disjoint from S2 (`cap-parallel-teamwork` eligible) |
| S4 — Gate-3 Diff Summary | _(read-only handoff)_ | `compression` | `false` | `strength: light`, `locality: local_only`, `scheduling: deferrable`, `autonomy: report_only` | Post-build only |

> Zero concrete model names, provider names, or endpoints are prescribed here; the active harness binds supply at runtime.

## Data Contracts / Interfaces

### 1. Schema Addition (`config/schema/work-item.schema.json`)

Add inside `properties` (neither field is added to `required`):

```json
"impact_scope": {
  "type": ["string", "null"],
  "enum": ["local", "cluster", "system_wide", null],
  "description": "Optional compounding reach within priority bands: local (default, +0), cluster (+3), or system_wide (+6)."
},
"accelerates": {
  "type": ["array", "null"],
  "items": {
    "type": "string",
    "minLength": 1
  },
  "uniqueItems": true,
  "description": "Optional soft 1-hop item IDs sped up by completing this item without blocking them."
}
```

### 2. Scoring & Normalization (`scripts/mission_control_ranker.py`)

- **Constants:**
  - `IMPACT_SCOPE_BONUS: dict[str, int] = {"local": 0, "cluster": 3, "system_wide": 6}`
  - `DEFAULT_IMPACT_SCOPE = "local"`
  - `ACCELERATES_CAP = 16`
  - `COMPOUNDING_CAP = 24`
- **Normalization:**
  - `_normalize_impact_scope(raw)`: returns `raw` if in `IMPACT_SCOPE_BONUS`, else `"local"`.
  - `_normalize_accelerates(raw)`: deduplicated list of non-empty stripped strings preserving order; returns `[]` for `None` or non-list.
- **Cross-field dedup & guards (non-blocking — never removes item from `ranked_queue`):**
  - Precedence: `depends_on` > `accelerates`. Drop any target ID already present in the item's `depends_on` set.
  - Self-loop (`target == iid`) and missing target (`target not in item_by_id`) are ignored for scoring and appended to `dependency_health["accelerates_warnings"]` (list of `{"item_id": iid, "target_id": tid, "issue": "self_loop" | "missing_ref"}`).
- **Compounding score (additive, capped, strictly inside `B0`–`B4` band walls):**
  - `scope_pts = IMPACT_SCOPE_BONUS[impact_scope]`
  - For each valid 1-hop target `t` where `not _is_done(item_by_id[t])` and `not _is_on_hold(item_by_id[t])`:
    - `raw_accel_pts += PRIORITY_WEIGHT[_normalize_priority(item_by_id[t].get("priority"))] * 2`
  - `accelerates_pts = min(raw_accel_pts, ACCELERATES_CAP)`
  - `compounding_pts = min(scope_pts + accelerates_pts, COMPOUNDING_CAP)`
  - `leverage_score = downstream_pts + appetite_pts + readiness_pts + consequence_pts + due_pts + compounding_pts`
  - Note: Hard `depends_on` unblockers (`<= 65` pts) always outweigh soft compounding (`<= 24` pts). Band assignment (`B0`–`B4`) is unchanged; zero band inversion is possible.
- **Tie-breaker:**
  - `(band, pinned_rank if pinned_rank is not None else 10**9, -leverage_score, -dinfo["unblocks_transitive"], -compounding_pts, updated_at, iid)`
- **Output additions per `ranked_queue` entry:**
  - `"impact_scope": impact_scope`
  - `"accelerates": valid_accelerates` (sorted deduplicated targets after self-loop/missing/`depends_on` filtering)
  - `"compounding_pts": compounding_pts`
  - Append `f"scope={impact_scope}"` to `reasons` when `impact_scope != "local"`, and `f"accelerates={len(valid_accelerates)} (+{accelerates_pts})"` when `accelerates_pts > 0`.
- **Dashboard backward compatibility:**
  - `build_dashboard_payload()` and `render_dashboard_md()` remain unchanged; existing columns continue to render cleanly with the updated `leverage_score` and `reasons`.

## Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. `py -3 -B -m unittest scripts.test_mission_control_ranker scripts.test_mission_control_quarantine -v`
2. `py -3 -B scripts/compile_mission_control.py --root . --dashboard --top 5`
3. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`

## Station 4 QA Checklist (`VALIDATE`)

- [x] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) at `docs/blueprints/BLUEPRINT_OI-compounding-ranker-wave2.md`.
- [x] **Fresh-Context Isolation (`DEC-06`):** Separate Builder and Fresh Phase-4 Reviewer explicitly assigned.
- [x] **Zero Scope Creep:** Only 3 touchlist files; `supersedes` and `>30%`/`>40%` inflation triggers explicitly deferred.
- [x] **Anti-Recursion & Depth-2 Cap:** Reuses existing schema, ranker, shim, and test suite; no new abstraction layer.
- [x] **Privacy & Secret Safe:** `tier-0-public`; zero secrets; zero `seed-vault` content.
- [x] **Blind-Execution Ready:** Exact schema snippet, constants, dedup rules, tie-breaker, output keys, and `R0` verification commands locked.
- [x] **Delegation Pre-Flight (`config/delegation-scopes.yaml`):** Every slice tagged with abstract scope and zero hardcoded model/provider names; S2/S3 marked disjoint.
- [x] **Operationalization & Deployment Wiring (No Shelfware):** Live callers verified (`compile_mission_control.py`, `mc_ranker.py`, tests).
- [x] **Rule 12 Pre-Design Research:** `research_ref` points to existing council design report `workbench/active/parallel-teamwork/run-s077-intake-ranking-routing/result_B_compounding_ranker.md`.
