---
corestream_state:
  item_id: "OI-seed-module-review"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  builder_session_id: "243a1233-717b-4ff5-a63f-62c2a669a459"
  reviewer_session_id: "f1518065-8df5-4041-9f80-815b3dfa6249"
  research_ref: "workbench/active/RESEARCH_OI-seed-module-review.md"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-seed-module-review.md"
---

# Gate-2 Execution Blueprint — `OI-seed-module-review` (S.E.E.D. Module Review & MOVE 2.1 Alignment)

- **Source:** `continuity/items/OI-seed-module-review.yaml` (Gate 1 approved by Principal Ivan on 2026-12-27 after GALILEO `return_report` + Socratic critique + `DP-2` red-team `del_4530f1bf`)
- **Target Repos & Modes:**
  - `C:\src\seed-pipeline` (`mode: public-engine`, `tier-0-public`) — Slice 1A (zero MOVE dependency)
  - `C:\src\move` (`standard`, `tier-0-public`) — Slice 1B (MOVE Intake Router & `promote -> OI-*` adapter) + Slice 2 (Sync-Tower read-only local overlay)
  - `C:\src\seed-vault` (`mode: private-vault`, `tier-1-personal-private`) — **NEVER modified by MOVE Common scripts, NEVER pushed, NEVER copied into `C:\src\move`**
- **Privacy Tier & Plane:** `tier-0-public` | `engine` (runtime overlay reads local `$SEED_VAULT` frontmatter metadata in-memory only on `127.0.0.1`)
- **Execution Mode & Delegation Pre-Flight (`009` & `P-02`):** `governed` (5 Red Lines + Independent Review)
  - **Slice 1A (`seed-pipeline` portable fields + tests):** `scope: coding` (`strength: standard`, `locality: local_only`, `autonomy: gated_interactive`); draft unit tests via `local_owned` (`code` tier) before harness integration.
  - **Slice 1B (MOVE Intake Router + `cap-seed` adapter + `seed_to_move_item.py`):** `scope: coding` + `drafting` (`strength: standard`, `locality: local_only`); disjoint from Slice 1A (eligible for parallel execution).
  - **Slice 2 (Sync-Tower read-only `$SEED_VAULT` overlay + UI tab/lane):** `scope: coding` (`strength: standard`, `locality: local_only`); post-build UI/launcher/health verification handed off to `cap-devops-pod` (`cap-ux-ui-engineer` + `cap-deployment-operations`).
- **Fresh Phase-4 Reviewer (Independent Review):** Fresh reviewer session (`reviewer_session_id != builder_session_id`), zero self-certification.
- **MVP Cutline:**
  - **In:**
    1. Optional portable frontmatter fields in `seed-pipeline` (`work_mode: project | continuous`, `horizon`, `roadmap_ref`, `appetite`) with backwards-compatible `lint` + `index` + `promote` support and removal of legacy `pi:ADR-012` comment in `docs/architecture.md:56`.
    2. Default-Safe MOVE Intake Router specification & wiring (`cap-seed` v0.2.0, `cap-davinci`, `cap-concept-ideation`, `cap-harvest`) + deterministic adapter CLI (`scripts/seed_to_move_item.py`) that converts a promoted S.E.E.D. brief into a schema-valid draft `continuity/items/OI-*.yaml` (mapping `work_mode` -> Dual-Deck `track`, `roadmap_ref` -> `milestone_id` / `glidepath_ref`, `appetite` -> `xs|s|m|l|xl`).
    3. Read-only Sync-Tower local endpoint (`GET /api/seed-overlay`) reading strictly frontmatter metadata (never markdown bodies) from `$SEED_VAULT` with mtime cache-busting, plus a dedicated **`S.E.E.D.` submenu** (sibling to Roadmap & Sprint) with a read-only **"Copy Promote Prompt"** helper (enforcing promotion strictly from a MOVE session) and an optional muted candidate count badge on matching Roadmap milestones (gracefully hidden/empty when `$SEED_VAULT` is unset).
  - **Out (Non-Goals):**
    - Zero MOVE runtime dependency inside `C:\src\seed-pipeline`.
    - Zero writes from Sync-Tower or MOVE Common into `C:\src\seed-vault` or from `seed-vault` into `C:\src\move` Git files / `mission-control-snapshot.json` / logs / telemetry.
    - No code-level Phase-2B blueprints parked inside `seed-vault`.
    - No auto-committing unshaped sparks directly into `continuity/items/` or `docs/ROADMAP.md`.
- **Live Callers / Operationalization (No Shelfware):**
  - `seed.py` CLI (`new`, `index`, `lint`, `promote`) verified on `examples/` and `public-engine` mode.
  - `cap-davinci` (5-Line Task-Arrival Card + Intake Router), `cap-seed` v0.2.0, `cap-concept-ideation`, and `whatsapp` capture flow reference the Default-Safe Intake Router boundary and `scripts/seed_to_move_item.py`.
  - Sync-Tower backend (`apps/sync-tower/backend/app/main.py`) exposes `GET /api/seed-overlay`, consumed by `apps/sync-tower/frontend/src/hooks/useSyncTowerData.ts` and `App.tsx`, restarted via `scripts/sync_tower.py stop` + `ensure` and verified via `cap-devops-pod` live health probe on `http://127.0.0.1:8787`.

---

## Exact File Touchlist

### Slice 1A — Standalone `C:\src\seed-pipeline` (Zero MOVE Coupling)
- `[EDIT]` `C:\src\seed-pipeline\scripts\seed.py` — Add optional backwards-compatible frontmatter keys (`work_mode`: `project | continuous | ""`, `horizon`: `"" | now | next | later`, `roadmap_ref`: `""`, `appetite`: `"" | xs | s | m | l | xl`), validate when present, pass through to `INDEX.md`, `TRIAGE_DIGEST.md`, and `promote` brief; preserve 2-second `raw` capture (`title` only required).
- `[EDIT]` `C:\src\seed-pipeline\templates\concept.md` — Add optional portable frontmatter keys and lightweight Phase-2A boundary/fit prompt (appetite, non-goals, roadmap/continuous-flow fit).
- `[EDIT]` `C:\src\seed-pipeline\templates\promotion-brief.md` — Surface `work_mode`, `horizon`, `roadmap_ref`, and `appetite` in the promotion brief header.
- `[EDIT]` `C:\src\seed-pipeline\docs\architecture.md` — Document optional v0.2 portable shaping fields and replace legacy `pi:ADR-012` comment example at line 56.
- `[CREATE]` `C:\src\seed-pipeline\tests\test_seed_cli.py` — Stdlib `unittest` suite covering backwards-compatible v0.1 drafts, new v0.2 optional fields, 2-second `raw` capture, `lint` validation, and `promote` output.

### Slice 1B — MOVE Common Intake Router & Promotion Adapter (`C:\src\move`)
- `[CREATE]` `C:\src\move\scripts\seed_to_move_item.py` — Deterministic stdlib adapter CLI (`--brief <path> --item-id <OI-slug> [--dry-run] [--out <path>]`) that parses a `PROMOTION_BRIEF_SEED-*.md` and emits a `work-item.schema.json`-valid draft `OI-*.yaml` (maps `work_mode: project -> track: sprint`, `work_mode: continuous -> track: ops`, `roadmap_ref`, `appetite`, `priority`; refuses `tier-1-*` briefs into `tier-0-public` workspaces unless explicitly targeting a `tier-1-*` workspace).
- `[CREATE]` `C:\src\move\scripts\test_seed_to_move_item.py` — Stdlib `unittest` suite testing mapping accuracy, schema compliance, `--dry-run`, and privacy fail-closed guardrails.
- `[EDIT]` `C:\src\move\capabilities\skills\seed\SKILL.md` — Upgrade `cap-seed` to `v0.2.0`: document Default-Safe Intake Router rules (S.E.E.D. vs. MOVE Backlog vs. Roadmap/Glidepath), 1-line reversible auto-park receipt, Phase-1 + Phase-2A shaping boundary, and `scripts/seed_to_move_item.py` handoff; replace legacy rule-code jargon with plain language.
- `[EDIT]` `C:\src\move\capabilities\skills\davinci\SKILL.md` — Add concise 2-line Default-Safe Intake Router hook under the 5-Line Task-Arrival Card (rough/off-sprint sparks → `cap-seed` `raw` with reversible receipt; workspace-ready work → 5-Line Card).
- `[EDIT]` `C:\src\move\capabilities\skills\concept-ideation\SKILL.md` — Align Mode B S.E.E.D. save-points with Phase-1 + lightweight Phase-2A shaping and `seed_to_move_item.py` handoff.
- `[EDIT]` `C:\src\move\capabilities\registry.yaml` — Bump `cap-seed` version to `0.2.0`.

### Slice 2 — Sync-Tower Read-Only Local S.E.E.D. Overlay (`C:\src\move\apps\sync-tower`)
- `[CREATE]` `C:\src\move\apps\sync-tower\backend\app\seed_overlay.py` — Read-only frontmatter-only parser for `${SEED_VAULT}` (uses mtime cache-busting; **never** reads markdown body text, **never** writes to disk or logs vault titles; returns `configured: false, items: []` when `${SEED_VAULT}` is unset or missing).
- `[EDIT]` `C:\src\move\apps\sync-tower\backend\app\main.py` — Wire `GET /api/seed-overlay` (localhost-only, read-only, zero snapshot mutation).
- `[CREATE]` `C:\src\move\apps\sync-tower\backend\tests\test_api_seed_overlay.py` — Pytest tests verifying unset vault graceful empty response, frontmatter-only extraction (body text excluded), mtime cache invalidation, and `closed (promoted)` tombstone badge.
- `[EDIT]` `C:\src\move\apps\sync-tower\frontend\src\types\visualizer.ts` — Add `SeedOverlayItem` & `SeedOverlayResponse` TypeScript types.
- `[EDIT]` `C:\src\move\apps\sync-tower\frontend\src\api\client.ts` — Add `fetchSeedOverlay()` client call.
- `[EDIT]` `C:\src\move\apps\sync-tower\frontend\src\hooks\useSyncTowerData.ts` — Fetch optional `seedOverlay` alongside board data without blocking render if unconfigured.
- `[EDIT]` `C:\src\move\apps\sync-tower\frontend\src\App.tsx` — Add dedicated read-only **`S.E.E.D.` submenu** (sibling to Roadmap & Sprint; grouped by `project` / `continuous` & `roadmap_ref`, includes "Copy Promote Prompt" button enforcing promotion strictly from a MOVE session, strictly labeled local-only, hidden when unconfigured) plus optional muted candidate count badge on matching Roadmap items.

---

## Data Contracts / Interfaces
1. **Portable S.E.E.D. Optional Frontmatter (`seed-pipeline` v0.2, backwards-compatible with v0.1):**
   - `work_mode`: `"" | project | continuous` *(MOVE adapter maps `project -> Mission Control (sprint)` and `continuous -> Operations (ops)`)*
   - `horizon`: `"" | now | next | later`
   - `roadmap_ref`: `""` *(optional freeform milestone or glidepath tag, e.g. `M16`, `ops-glidepath-intake`)*
   - `appetite`: `"" | xs | s | m | l | xl`
2. **Environment Placeholder (`LAW-07`):** `${SEED_VAULT}` (local path resolved at runtime only; never committed in Git).
3. **Sync-Tower Overlay Payload (`GET /api/seed-overlay`):**
   - `{ configured: boolean, vault_mode: "private-vault" | "example-vault" | null, counts: { raw, brainstormed, concept, ready, promoted }, items: [{ id, title, stage, priority, work_mode, horizon, roadmap_ref, appetite, privacy_tier, updated, promoted_to }] }` — **strictly metadata only; zero body prose.**
4. **Privacy Fail-Closed Contract:**
   - `seed_to_move_item.py` refuses writing a `tier-1-personal-private` promoted brief into a `tier-0-public` workspace (`exit 1`).
   - `seed_overlay.py` never writes to `continuity/`, never logs item titles, and never exposes body content.

---

## Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)
1. `py -3 -B -m unittest discover -s C:\src\seed-pipeline\tests -v`
2. `py -3 -B C:\src\seed-pipeline\scripts\seed.py --vault C:\src\seed-pipeline lint`
3. `py -3 -B C:\src\seed-pipeline\scripts\seed.py --vault C:\src\seed-pipeline\examples index` & `lint`
4. `py -3 -B -m unittest C:\src\move\scripts\test_seed_to_move_item.py -v`
5. `C:\src\move\apps\sync-tower\backend\.venv\Scripts\pytest.exe C:\src\move\apps\sync-tower\backend\tests -v`
6. `npm --prefix C:\src\move\apps\sync-tower\frontend run build`
7. `py -3 -B C:\src\move\scripts\sync_tower.py stop` → `ensure` + live `GET http://127.0.0.1:8787/api/seed-overlay` health check
8. `py -3 -B C:\src\move\scripts\verify_move_contracts.py --root C:\src\move --strict`
9. `py -3 -B C:\src\move\scripts\compile_mission_control.py --root C:\src\move --verify`
