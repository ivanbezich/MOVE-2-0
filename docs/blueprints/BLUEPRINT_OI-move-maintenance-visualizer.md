---
corestream_state:
  item_id: "OI-move-maintenance-visualizer"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-move-maintenance-visualizer.md"
  builder_session_id: "1ebec4cb-6248-434d-a808-a6e27a63afc2"
  reviewer_session_id: "fd97e797-346a-46c1-9cde-4bd3ded717b0"
---

# Gate-2 Execution Blueprint — MOVE Maintenance Visualizer (`apps/visualizer`)
- **Source:** Commander-scoped `OI-move-maintenance-visualizer` (COREpulse Station 1 & Station 2 locked decisions)
- **Target Repo & Mode:** `C:\src\move\` (`standard` — isolated `.worktrees/` worktree during `COREpump`, `core.longpaths true`)
- **Privacy Tier & Plane:** `tier-0-public` | `personal` (stateless governance/continuity UI; zero `personal-intelligence` dependency; zero Tier-2 secrets)
- **Compute Route:** `R0` (deterministic Python/TypeScript tooling & FastAPI/React implementation; `009`-compliant, no `config/routing.yaml`)
- **Phase-3 Builder Agent (`COREpump`):** `1ebec4cb-6248-434d-a808-a6e27a63afc2`
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`):** `fd97e797-346a-46c1-9cde-4bd3ded717b0`
- **MVP Cutline (In / Out):**
  - **IN:**
    1. **6-Lane Scrumban Board + Sprints Grouping/Filter:** Renders `continuity/views/mission-control-snapshot.json`, `continuity/sprints/*.yaml`, and optional `sprint_id` on `continuity/items/*.yaml` (100% backwards-compatible with `work-item.schema.json` and `mission-control-snapshot.schema.json`).
    2. **Trigger Actions & Talk to DAVINCI (Harness-Agnostic):** Executes LAW-01 gate approvals and lane transitions via `scripts/mc_transition.py` (`--harness human-ivan`, CAS `--expected-version`, `--idempotency-key`) followed by `scripts/compile_mission_control.py` recompile; dispatches conversational prompts via an Outbox + Harness Adapter (`AntigravityAdapter`, `HermesAdapter`, `CliAdapter`) writing to a gitignored runtime outbox (no `config/routing.yaml`, `009`-compliant).
    3. **In-Session Draft Review (Read-Only):** Markdown + `git diff` viewer strictly sandboxed to `workbench/`, `docs/blueprints/`, and `continuity/receipts/` (path-canonicalized against traversal).
    4. **Live Session & Collaboration View over SSE:** Merges `continuity/leases/*.lease.json`, recent `continuity/events.jsonl`, optional Antigravity ConversationService (when `${ANTIGRAVITY_CONVERSATION_SERVICE_URL}` is set), and local/Hermes heartbeat files (`workbench/active/sessions/*.json`).
    5. **"Subagents Only" Filter & Drawer:** One-click button/drawer filtering live sessions where `is_subagent == true || parent_session_id != null`.
  - **OUT (Deferred Phase 2):**
    1. Cloudflare Tunnel (`cloudflared`) + Cloudflare Access remote exposure (MVP binds strictly to `127.0.0.1`).
    2. Direct in-UI editing of `profile/` or `workbench/`, multi-user auth, and full bidirectional streaming chat.

---

## Architectural Guardrails & Boundaries
1. **Localhost-Only Binding:** FastAPI backend binds strictly to `127.0.0.1` (default port `8787`, configurable via `${VISUALIZER_PORT}`). No `0.0.0.0` binding in MVP.
2. **Git SoT Authority:** The visualizer never mutates `continuity/items/*.yaml` or `continuity/events.jsonl` directly. All state transitions shell out to `scripts/mc_transition.py` and recompile via `scripts/compile_mission_control.py`.
3. **009 Compliance:** No `config/routing.yaml` and no hardcoded model/provider selection. Harness adapters (`AntigravityAdapter`, `HermesAdapter`, `CliAdapter`) only format and enqueue outbox payloads for the active harness.
4. **Path Sandboxing:** Draft & diff endpoints canonicalize paths with `Path.resolve()` and reject any path outside `workbench/`, `docs/blueprints/`, or `continuity/receipts/` with HTTP `403`.
5. **Secret Hygiene:** Zero secrets in Git or frontend bundles. External endpoints use `${VAR_NAME}` environment variables only.

---

## Exact File Touchlist

### Root & Continuity Contracts (`C:\src\move\`)
- `[EDIT]` `.gitignore` — Ignore `workbench/active/outbox/`, `workbench/active/sessions/`, `apps/visualizer/backend/.venv/`, `apps/visualizer/backend/__pycache__/`, `apps/visualizer/backend/.pytest_cache/`, `apps/visualizer/frontend/node_modules/`, and `apps/visualizer/frontend/dist/`.
- `[EDIT]` `config/schema/work-item.schema.json` — Add optional `sprint_id` property (`{"type": ["string", "null"], "pattern": "^[A-Za-z0-9][A-Za-z0-9._-]*$"}`) without adding it to `required`.
- `[EDIT]` `config/schema/mission-control-snapshot.schema.json` — Add optional `sprints` property (array of sprint objects) without adding it to `required`.
- `[CREATE]` `config/schema/sprint.schema.json` — JSON Schema (Draft 2020-12) defining `continuity/sprints/*.yaml`.
- `[CREATE]` `continuity/sprints/README.md` — Directory anchor & concise Sprint YAML usage note so `continuity/sprints/` is tracked in Git.
- `[EDIT]` `scripts/compile_mission_control.py` — Load `continuity/sprints/*.yaml`, validate against `config/schema/sprint.schema.json`, emit `sprints` array in `mission-control-snapshot.json` (and include in `compute_projection_hash` when non-empty, preserving exact hash backwards-compatibility when `continuity/sprints/` has no `.yaml` files).
- `[EDIT]` `scripts/test_mission_control.py` — Add unit tests covering optional `sprint_id` on work items, `continuity/sprints/*.yaml` validation/compilation, and unchanged hash when no sprints exist.

### Backend (`C:\src\move\apps\visualizer\backend\`)
- `[CREATE]` `apps/visualizer/backend/requirements.txt` — Pinned runtime & test dependencies (`fastapi`, `uvicorn[standard]`, `pydantic`, `pyyaml`, `jsonschema`, `httpx`, `pytest`).
- `[CREATE]` `apps/visualizer/backend/app/__init__.py` — Package marker.
- `[CREATE]` `apps/visualizer/backend/app/config.py` — `VisualizerSettings` resolving `MOVE_ROOT`, `VISUALIZER_HOST=127.0.0.1`, `VISUALIZER_PORT=8787`, `VISUALIZER_OUTBOX_DIR`, `VISUALIZER_SESSIONS_DIR`, and optional `${ANTIGRAVITY_CONVERSATION_SERVICE_URL}` / `${ANTIGRAVITY_CONVERSATION_TOKEN}`.
- `[CREATE]` `apps/visualizer/backend/app/models.py` — Pydantic v2 models for `TransitionRequest`, `TransitionResponse`, `OutboxDispatchRequest`, `OutboxMessage`, `LiveSession`, `DraftEntry`, `DraftContentResponse`, `DraftDiffResponse`, and `SprintSummary`.
- `[CREATE]` `apps/visualizer/backend/app/services/snapshot_service.py` — Reads `continuity/views/mission-control-snapshot.json` (auto-compiling if missing) and `continuity/sprints/*.yaml`, exposes snapshot + sprint-filtered views.
- `[CREATE]` `apps/visualizer/backend/app/services/transition_service.py` — Invokes `scripts/mc_transition.py transition` with `--harness human-ivan`, CAS `--expected-version`, `--idempotency-key`, and runs `scripts/compile_mission_control.py --root <MOVE_ROOT> --format all` on success.
- `[CREATE]` `apps/visualizer/backend/app/services/outbox_service.py` — Harness adapter registry (`AntigravityAdapter`, `HermesAdapter`, `CliAdapter`) writing validated `OutboxMessage` JSON files to gitignored `workbench/active/outbox/`.
- `[CREATE]` `apps/visualizer/backend/app/services/draft_service.py` — Sandboxed lister, Markdown reader, and `git diff` runner strictly restricted to `workbench/`, `docs/blueprints/`, and `continuity/receipts/`.
- `[CREATE]` `apps/visualizer/backend/app/services/session_service.py` — Merges `continuity/leases/*.lease.json`, recent `continuity/events.jsonl`, `workbench/active/sessions/*.json`, and optional Antigravity ConversationService into unified `LiveSession` records (preserving `is_subagent` and `parent_session_id`).
- `[CREATE]` `apps/visualizer/backend/app/services/sse_service.py` — Async SSE broadcaster polling/watching `mission-control-snapshot.json`, `events.jsonl`, `leases/`, `sessions/`, and `outbox/` and emitting typed events (`snapshot_updated`, `sessions_updated`, `outbox_updated`, `heartbeat`).
- `[CREATE]` `apps/visualizer/backend/app/main.py` — FastAPI app factory, CORS (`http://127.0.0.1:5173`, `http://localhost:5173`), REST + SSE routes, and `uvicorn` `127.0.0.1` entrypoint.
- `[CREATE]` `apps/visualizer/backend/tests/conftest.py` — Temp MOVE workspace fixture with schemas, sample item, sprint YAML, lease, heartbeat session, and allowed/disallowed draft files.
- `[CREATE]` `apps/visualizer/backend/tests/test_api_board_and_transitions.py` — Tests `/api/health`, `/api/snapshot`, `/api/sprints`, `/api/items/{item_id}/transition` (CAS success, CAS `409` conflict, `mc_transition.py` error handling).
- `[CREATE]` `apps/visualizer/backend/tests/test_api_outbox_and_drafts.py` — Tests `/api/outbox/dispatch` across `antigravity`, `hermes`, `cli` adapters, and `/api/drafts/*` path-traversal rejection (`403`) vs allowed roots (`workbench/`, `docs/blueprints/`, `continuity/receipts/`).
- `[CREATE]` `apps/visualizer/backend/tests/test_api_sessions_and_sse.py` — Tests `/api/sessions` merge logic, `?subagents_only=true` filtering (`is_subagent == true || parent_session_id != null`), and `/api/events/stream` SSE handshake/payload.

### Frontend (`C:\src\move\apps\visualizer\frontend\`)
- `[CREATE]` `apps/visualizer/frontend/package.json` — React 18, Vite, TypeScript, Tailwind CSS, `lucide-react`, `react-markdown`, and scripts (`dev`, `build`, `typecheck`).
- `[CREATE]` `apps/visualizer/frontend/tsconfig.json` — Strict TypeScript config (`noEmit: true` for `typecheck`).
- `[CREATE]` `apps/visualizer/frontend/vite.config.ts` — Vite config proxying `/api` to `http://127.0.0.1:8787`.
- `[CREATE]` `apps/visualizer/frontend/tailwind.config.js` & `apps/visualizer/frontend/postcss.config.js` — Tailwind setup.
- `[CREATE]` `apps/visualizer/frontend/index.html` — SPA HTML shell.
- `[CREATE]` `apps/visualizer/frontend/src/main.tsx` & `apps/visualizer/frontend/src/index.css` — React mount + Tailwind directives.
- `[CREATE]` `apps/visualizer/frontend/src/types/visualizer.ts` — TypeScript interfaces mirroring backend REST & SSE contracts.
- `[CREATE]` `apps/visualizer/frontend/src/api/client.ts` — Typed fetch wrappers and `EventSource` SSE subscriber for `/api/*`.
- `[CREATE]` `apps/visualizer/frontend/src/components/ScrumbanBoard.tsx` — 6-lane Scrumban board (`backlog`, `ready`, `in-progress`, `review`, `blocked`, `done`), WIP limit badges, Sprint filter/grouping bar, and item cards.
- `[CREATE]` `apps/visualizer/frontend/src/components/TransitionModal.tsx` — LAW-01 gate approval & lane transition modal (displays current `version`, `gate_status`, `needs_ivan`, and submits CAS transition).
- `[CREATE]` `apps/visualizer/frontend/src/components/OutboxDrawer.tsx` — "Talk to DAVINCI" prompt composer with harness selector (`antigravity`, `hermes`, `cli`), optional `item_id` context, and outbox queue status.
- `[CREATE]` `apps/visualizer/frontend/src/components/DraftReviewPanel.tsx` — Sandboxed file browser (`workbench/`, `docs/blueprints/`, `continuity/receipts/`), Markdown renderer, and `git diff` viewer.
- `[CREATE]` `apps/visualizer/frontend/src/components/LiveSessionsDrawer.tsx` — Live session & collaboration feed with **"Subagents Only"** toggle button/drawer (`is_subagent === true || parent_session_id !== null`).
- `[CREATE]` `apps/visualizer/frontend/src/App.tsx` — Top-level shell integrating SSE live updates, Scrumban board, Outbox drawer, Draft Review panel, and Live Sessions / Subagents Only drawer.

---

## Data Contracts / Interfaces

### 1. Sprint YAML Schema (`config/schema/sprint.schema.json` -> `continuity/sprints/*.yaml`)
```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "$id": "https://move.local/config/schema/sprint.schema.json",
  "title": "MOVE 2.0 Sprint Schema",
  "type": "object",
  "required": ["sprint_id", "title", "status", "start_date", "end_date"],
  "additionalProperties": true,
  "properties": {
    "sprint_id": { "type": "string", "pattern": "^[A-Za-z0-9][A-Za-z0-9._-]*$" },
    "title": { "type": "string", "minLength": 1 },
    "goal": { "type": "string" },
    "status": { "type": "string", "enum": ["planned", "active", "completed", "archived"] },
    "start_date": { "type": "string", "pattern": "^\\d{4}-\\d{2}-\\d{2}$" },
    "end_date": { "type": "string", "pattern": "^\\d{4}-\\d{2}-\\d{2}$" },
    "workspace_id": { "type": "string" }
  }
}
```
- `work-item.schema.json` adds optional `"sprint_id": { "type": ["string", "null"], "pattern": "^[A-Za-z0-9][A-Za-z0-9._-]*$" }`.

### 2. `LiveSession` Schema
```json
{
  "session_id": "string",
  "harness": "antigravity | hermes | cli | human-ivan | other",
  "actor_role": "string",
  "status": "active | idle | stale | closed",
  "is_subagent": true,
  "parent_session_id": "string | null",
  "active_item_id": "string | null",
  "workspace_id": "string | null",
  "source": "lease | heartbeat | event | conversation_service",
  "last_seen_at": "ISO-8601 UTC string",
  "lease_expires_at": "ISO-8601 UTC string | null"
}
```
- **Subagents Only Filter Rule:** `session.is_subagent is True or session.parent_session_id is not None`.

### 3. Outbox Command Schema (`workbench/active/outbox/<timestamp>_<message_id>.json`)
```json
{
  "message_id": "out-<12-hex>",
  "created_at": "ISO-8601 UTC string",
  "target_harness": "antigravity | hermes | cli",
  "target_role": "DAVINCI | COREpump | COREpurify | custom",
  "item_id": "string | null",
  "session_id": "string | null",
  "prompt": "string (non-empty)",
  "adapter_payload": {
    "adapter": "AntigravityAdapter | HermesAdapter | CliAdapter",
    "command_hint": "string"
  },
  "status": "queued | dispatched | failed"
}
```

### 4. `mc_transition.py` Invocation Contract (Verified CLI Flags)
Backend `transition_service.py` invokes:
```text
python <MOVE_ROOT>/scripts/mc_transition.py transition \
  --root <MOVE_ROOT> \
  --item-id <item_id> \
  --session-id <session_id> \
  --to-lane <backlog|ready|in-progress|review|done|blocked> \
  [--to-phase <CONCEIVE|ORGANIZE|RENDER|EVOLVE>] \
  [--to-gate-status <gate_status>] \
  --expected-version <int> \
  --idempotency-key <uuid> \
  --harness human-ivan \
  --actor-role <actor_role> \
  --event-type <transition|gate_approved|blocked|closed|note> \
  [--receipt <receipt_path>] \
  [--reviewer-session-id <reviewer_session_id>] \
  [--needs-ivan <true|false>]
```
On exit code `0`, immediately invokes:
```text
python <MOVE_ROOT>/scripts/compile_mission_control.py --root <MOVE_ROOT> --format all
```
On `CAS_MISMATCH:` / `LEASE_CONFLICT:` / `LAW_01_GATE_AUTHORITY_REQUIRED:` / `DEC_06_SELF_REVIEW_FORBIDDEN:` in stderr, backend maps to HTTP `409 Conflict` with structured error detail.

### 5. REST & SSE Endpoints (`http://127.0.0.1:8787`)
- `GET /api/health` -> `{ "status": "ok", "move_root": "...", "anchored_sha": "..." }`
- `GET /api/snapshot?sprint_id=<optional>` -> Full `mission-control-snapshot.json` (plus filtered `items` when `sprint_id` is provided).
- `GET /api/sprints` -> `{ "sprints": SprintSummary[] }`
- `POST /api/items/{item_id}/transition` -> Body: `TransitionRequest` -> Executes `mc_transition.py` + `compile_mission_control.py` -> Returns `{ "ok": true, "stdout": "...", "snapshot": ... }`.
- `GET /api/outbox` -> Lists recent outbox messages from `${VISUALIZER_OUTBOX_DIR}` (default `workbench/active/outbox/`).
- `POST /api/outbox/dispatch` -> Body: `OutboxDispatchRequest` -> Enqueues via selected `HarnessAdapter` -> Returns `201 OutboxMessage`.
- `GET /api/drafts/list?root=<workbench|docs/blueprints|continuity/receipts>` -> Lists `.md` / `.yaml` / `.json` files under allowed sandboxed roots.
- `GET /api/drafts/content?path=<repo_relative_path>` -> Returns read-only file content (`403` if outside allowed roots).
- `GET /api/drafts/diff?path=<repo_relative_path>` -> Returns `git diff HEAD -- <path>` (`403` if outside allowed roots).
- `GET /api/sessions?subagents_only=<bool>` -> Returns `{ "sessions": LiveSession[] }`.
- `GET /api/events/stream` -> `text/event-stream` SSE emitting `snapshot_updated`, `sessions_updated`, `outbox_updated`, and `heartbeat`.

### 6. Environment Placeholders (`${VAR_NAME}`, zero Tier-2 secrets in Git)
- `${MOVE_ROOT}` (defaults to `C:\src\move`)
- `${VISUALIZER_HOST}` (defaults to `127.0.0.1`)
- `${VISUALIZER_PORT}` (defaults to `8787`)
- `${VISUALIZER_OUTBOX_DIR}` (defaults to `${MOVE_ROOT}/workbench/active/outbox`)
- `${VISUALIZER_SESSIONS_DIR}` (defaults to `${MOVE_ROOT}/workbench/active/sessions`)
- `${ANTIGRAVITY_CONVERSATION_SERVICE_URL}` (optional; skipped if unset)
- `${ANTIGRAVITY_CONVERSATION_TOKEN}` (optional; never logged or serialized to frontend)

---

## Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)
1. `python -m pytest "C:\src\move\scripts\test_mission_control.py" -v`
2. `python "C:\src\move\scripts\compile_mission_control.py" --root "C:\src\move" --verify`
3. `python -m pytest "C:\src\move\apps\visualizer\backend\tests" -v`
4. `npm --prefix "C:\src\move\apps\visualizer\frontend" run typecheck`
5. `npm --prefix "C:\src\move\apps\visualizer\frontend" run build`
6. `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict`
