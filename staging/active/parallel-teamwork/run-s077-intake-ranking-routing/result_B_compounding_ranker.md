status: completed
assigned_provider: antigravity-subagent
model_family: gemini
target_files: []

# Design Report — Compounding Leverage & Intake Ranking (`B_compounding_ranker`)

## 1. External Practice Check
- WSJF, Cost of Delay (CoD), RICE, and ICE reviewed.
- Key takeaway: keep strict `B0`–`B4` band walls and use **additive, capped** leverage inside bands (never multiplicative RICE/ICE that explodes subjective scores); hard `depends_on` unblockers (`<=65` pts) always outweigh soft `accelerates`/`supersedes` (`<=24` pts combined cap).

## 2. Minimal Backward-Compatible Schema Delta (`config/schema/work-item.schema.json`)
All optional, nullable, safe defaults:
- `impact_scope`: `"local" | "cluster" | "system_wide" | null` (default `"local"`)
- `accelerates`: `array[string] | null` (softly speeds up target items without blocking)
- `supersedes`: `array[string] | null` (open items replaced, absorbed, or shrunk)

## 3. Exact Scoring Math (`scripts/mission_control_ranker.py`)
- `IMPACT_SCOPE_BONUS`: `local: 0`, `cluster: 3`, `system_wide: 6`
- `accelerates_pts`: 1-hop non-done/non-held targets, `PRIORITY_WEIGHT * 2`, capped at `16`
- `supersedes_pts`: 1-hop non-done targets, `+3` each, capped at `12`
- `compounding_pts = min(scope_pts + accelerates_pts + supersedes_pts, 24)`
- `superseded_penalty = -4` on target only when an actionable/active item of equal or higher priority supersedes it
- Cross-field dedup precedence: `supersedes` > `depends_on` > `accelerates`
- Non-blocking cycle/missing-ref/contradiction guards logged to `dependency_health`
- Anti-inflation advisory warnings in `dependency_health["compounding_warnings"]` (unlinked `system_wide`, or `>30%` of open items claiming `system_wide`)
- Tie-breaker: `(band, pinned_rank, -leverage_score, -unblocks_transitive, -compounding_pts, updated_at, iid)`

## 4. Worked Dry-Run Highlights
- In `B3-medium`: `system_wide` / `cluster` items cleanly outrank `local` `OI-future-repos`.
- In `B4-low`: `OI-system-optimization` and `OI-overnight-worker-protocol` rise above standalone quick audits.
- Zero priority inversion: `B3-medium` stays strictly above `B4-low`.

## 5. Test Cases & Rollback
- 6 unit tests proposed in `scripts/test_mission_control_ranker.py`.
- Rollback trigger: any strict contract failure, band inversion, or `>40%` unlinked `system_wide` inflation.
