---
id: BLUEPRINT_OI-live-session-coordination
title: "Live Session Coordination, Atomic S-XXX Claims & Sync-Tower Live Telemetry"
status: DRAFT_FOR_GATE_2
execution_mode: governed
privacy_tier: tier-0-public
owner: ivan-bezich
leads: [cap-davinci, cap-ai-systems-engineer, cap-solution-architect]
anchored_sha: "20902ad"
created_at: "2026-12-27"
source_session: "S-104 (provisional)"
research_ref: "in-session GALILEO return_report (2026-12-27): concurrent multi-agent coordination (git worktrees, path claims, TTL leases, OCC/fencing, hybrid event log)"
spike_ref: "grounded stress-test ef41de3a + scripts/test_live_sessions.py (19/19 PASS) + apps/sync-tower-mvp/backend/tests/test_server.py (11/11 PASS)"
---

# Blueprint: Live Session Coordination & Sync-Tower Live Sessions UI

## 1. Problem & Verified Baseline

- **Reproducible failure (`S-103` collision, 2026-12-27):** Two concurrent Antigravity conversations opened `C:\src\move` and both derived `Next: S-103` from read-only `continuity/pickup.yaml` (`latest_session: S-102`). Conversation 1 (`cc340220-b902-41df-83b8-292537d85201`) mutated `continuity/quarantine/S-100.json` + `S-101.json`, pushed `2b47624..20902ad`, and launched `ollama-jobs/queue.json` (`task-83`) while `pickup.yaml` remained at `a84c753 (push held)`. Conversation 2 booted blind to Conversation 1.
- **Root causes (verified in code):**
  1. `scripts/mission_control_handoff.py` already has `init_session()` (L169) and `workspace_lock(root, writer=True)`, but `session-start` never calls `--init`.
  2. `init_session()` writes one flat `continuity/.mc-local/session-start.json` (overwriting concurrent sessions) and does **not** reserve a unique `S-XXX`.
  3. `scripts/session_banner.py` displays `continuity/leases/*.lease.json` (work-item leases only — empty during repo/queue/closeout work).
  4. `apps/sync-tower-mvp/` only renders *historical* sessions (`pickup.yaml` + `HANDOFF_S-*.md` + `continuity/quarantine/*.json`) via `GET /api/sessions` and ignores live telemetry.
  5. `scripts/delegation_telemetry.py` **already supports `session_id`** in `record_delegation_event()`, `load_telemetry_events(..., session_id=...)`, and `--session-id` CLI flags — zero breaking schema change needed.
- **External grounding (GALILEO `return_report`):** Hybrid local-first pattern — scoped blackboard with pre-execution path/resource claims + TTL leases + OCC/fencing tokens + append-only signaling log + isolated worktrees where parallel code edits occur.
- **Grounded Distributed-Systems Stress-Test (fresh read-only `research` subagent `ef41de3a` against actual code):** Caught 5 concrete bugs before coding — all folded into Sections 2–6 below: (1) `workspace_lock()` locks `common_root` but yields worktree-local `state` (`mission_control_storage.py:45-52`), (2) `create_handoff()` lacks `--session-id` and unconditionally unlinks `session-start.json` (`mission_control_handoff.py:330-338, 429-431`), (3) `replace_bytes()` lacks Windows `PermissionError` retry (`mission_control_storage.py:83-87`) and `_handle_sse()` coerces read errors to `""` (`server.py:264`), (4) `3600s` TTL vs. HITL pauses needs explicit `awaiting_human` / advisory Day-1 posture + tolerant handling of 0-byte `O_EXCL` crash files, (5) missing linked-worktree + out-of-order closeout test invariant. *(Oracle ARM64 timed out; Nemotron Ultra returned HTTP 404 on both `nvidia` and `openrouter`.)*

## 2. Target Architecture (3 Minimal Layers on Existing Primitives)

No new daemon, broker, or database. All live state stays inside local gitignored `continuity/.mc-local/` and existing `workbench/active/dispatch/routing_telemetry.jsonl`.

### Layer 1 — Atomic `S-XXX` Claim & Live Session Registry (Scoped Blackboard)
- **File (SHARED across linked worktrees):** `resolve_common_root(root) / "continuity" / ".mc-local" / "active-sessions" / "<S-XXX>.json"` — **never** worktree-local `state` (matches `shared_leases_dir()` at `mission_control_storage.py:39-41`). Per-session file avoids single-file write contention.
- **Schema fields:**
  - `session_id` (`"S-103"`), `harness` (`"antigravity" | "hermes" | "codex"`), `conversation_id` (optional)
  - `mode` (`"read_only" | "writer" | "worktree"`), `branch`, `worktree_path` (optional)
  - `start_sha`, `handoff_ref` (e.g., `workbench/outputs/HANDOFF_S-102_...md`)
  - `active_lead` (e.g., `"davinci+ai-systems-engineer"` or `null`)
  - `active_items[]` (e.g., `["OI-sync-tower-refactoring"]`)
  - `resource_claims[]` (e.g., `["pickup.yaml", "branch:main", "ollama-queue"]`)
  - `started_at`, `heartbeat_at` (UTC ISO-8601), `ttl_seconds` (default `3600`), `status` (`"active" | "awaiting_human" | "closed"`)
- **Allocator rule (under existing `workspace_lock(root, writer=True)`):**
  - `next_num = max(pickup.session_count, max(HANDOFF_S-*), max(active-sessions/S-*)) + 1` (skip/flag 0-byte or corrupt JSON files as `stale` instead of crashing).
  - Write with `atomic_write_exclusive` (fails closed if file exists; retries allocation loop cleanly).
  - Update `replace_bytes()` in `mission_control_storage.py` with a short bounded retry (e.g., 5 attempts × 20–50ms backoff) on Windows `PermissionError` (`WinError 5/32`) and unique temp suffix (`pid` + random token).
  - Keep `continuity/.mc-local/session-start.json` updated as legacy fallback mirror only (do **not** unlink it on closeout when `--session-id` is passed and other active sessions exist).
- **CLI extensions on `scripts/mission_control_handoff.py`:**
  - `--init --harness <H> [--mode read_only|writer|worktree] [--handoff-ref <PATH>] [--lead <ROLE>] [--items <ID,...>] [--claims <RES,...>] [--conversation-id <ID>]` → reserves unique `S-XXX` in `common_root`, emits JSON to stdout.
  - `--update-session --session-id <S-XXX> [--lead ...] [--items ...] [--claims ...] [--handoff-ref ...] [--status active|awaiting_human] [--heartbeat]` → updates record & bumps `heartbeat_at`.
  - `--close-session --session-id <S-XXX>` → marks `status: "closed"`.
  - `--session-id <S-XXX>` on `create_handoff()` (normal closeout) → uses the claimed `S-XXX` instead of re-allocating, reads `start_sha` from `active-sessions/<S-XXX>.json` (preventing out-of-order closeout collisions), and closes only `<S-XXX>`.
  - `--check-fencing --session-id <S-XXX> [--expected-sha <SHA>] [--resource <RES>]` → exits non-zero on SHA drift or conflicting active `resource_claim` from another non-stale session.

### Layer 2 — Append-Only Live Signal Log (Lightweight Event Bus)
- **File (SHARED across linked worktrees):** `resolve_common_root(root) / "continuity" / ".mc-local" / "session-events.jsonl"`
- **Event record:** `{ ts, session_id, harness, event_type, sha, detail }`
  - `event_type`: `started | updated | delegation | committed | pushed | queue_run | closed`
- **Delegations joined (zero duplication):** Read directly from existing `workbench/active/dispatch/routing_telemetry.jsonl`, grouped by `session_id`.

### Layer 3 — Drift & Fencing Checks (OCC)
- **At `session-start`:**
  - Compare live `git rev-parse --short HEAD` against `pickup.yaml` `return_point` SHA; print explicit `[DRIFT]` warning if they differ.
  - Print all active & stale sessions from `active-sessions/*.json` in `scripts/session_banner.py` right above `ACTIVE LEASES`.
- **Before shared writes (`pickup.yaml`, `main` push, external queues):**
  - Run `--check-fencing` (soft warn in Phase 1, optional hard-block flag `--strict` once proven across harnesses).

## 3. Sync-Tower Live Sessions Screen & Home Alert Light (`apps/sync-tower-mvp/`)

### Backend (`apps/sync-tower-mvp/backend/app/`)
- **`session_service.py`:** Add `list_live_sessions(limit_events=40)` reading:
  - `continuity/.mc-local/active-sessions/*.json` (derive `live_status: "active" | "stale" | "closed"` using `heartbeat_at + ttl_seconds >= now`)
  - `continuity/leases/*.lease.json` (attach active item leases matching `session_id`)
  - `workbench/active/dispatch/routing_telemetry.jsonl` (attach recent delegations matching `session_id`)
  - `continuity/.mc-local/session-events.jsonl` (last `limit_events` signals)
  - Live `git HEAD` SHA so UI can badge any session where `start_sha != head_sha`
- **`server.py`:**
  - Add `GET /api/sessions/live`
  - Extend `_handle_sse()` to watch a composite signature (`snapshot projection_hash` + `active-sessions/` mtimes + `session-events.jsonl` size/mtime + `routing_telemetry.jsonl` size/mtime) and emit `{"event": "live_sessions_changed", "active_count": N, "stale_count": M}` over existing `/api/stream`. **Fix pre-existing bug (`server.py:264`):** on transient Windows read/parse error, skip the SSE tick instead of coercing `current_hash = ""` (which caused false change bursts).

### Frontend (`apps/sync-tower-mvp/frontend/src/`)
- **`types/mvp.ts`:** Add `LiveSessionEntry`, `LiveDelegationEntry`, `SessionSignalEvent`, `LiveSessionsResponse`.
- **`api/client.ts`:** Add `api.getLiveSessions()`.
- **`App.tsx`:**
  - Keep single `EventSource("/api/stream")`; parse `event.data` and refresh live sessions on `live_sessions_changed` or `snapshot_changed`.
  - Add subtle **alert light badge** on the `"Sessions"` nav item (`NAV_ITEMS`, L33–42) and top `<header>` bar (green pulsing dot + count when `active_count > 0`, amber when `stale_count > 0`).
- **`components/MissionBriefPanel.tsx` (Home):**
  - Enhance KPI card #1 (**"Active Session"**, L72–85): show live pulsing alert light + `N live` (and `S-XXX` IDs) with fallback to `latest_session` when idle. Clicking navigates to **Sessions → Live**.
- **`components/SessionHistoryPanel.tsx`:**
  - Add **`Live (N)`** sub-tab (default when `active_count > 0`!) alongside `Sessions`, `Session Seals`, and `Activity Log`.
  - Each live session card displays:
    1. **Session ID** (`S-103`) + status (`active` / `stale`) + **mode** (`writer` / `read_only` / `worktree`)
    2. **Claimed by** (`harness`, `branch`, `start_sha` + drift pill if `HEAD` moved)
    3. **Handoff** (`handoff_ref` clickable into Artifact Inspector)
    4. **Active Lead** (`active_lead`)
    5. **Working Items & Resource Claims** (`active_items[]` + joined `leases` + `resource_claims[]`)
    6. **Live Delegations** (joined from `routing_telemetry.jsonl`: `scope`, `resource_id`, `ms`, `valid`/`error`)
    7. **Recent Live Signals** strip (`session-events.jsonl`)

## 4. Exact Files to Change (Implementation Slices)

| Slice | Files | Owner |
| :--- | :--- | :--- |
| **1. Engine Primitive** | `scripts/mission_control_storage.py`, `scripts/mission_control_handoff.py`, `scripts/session_banner.py`, `scripts/test_live_sessions.py` (new) | Python / Engine Worker |
| **2. Sync-Tower Backend** | `apps/sync-tower-mvp/backend/app/session_service.py`, `apps/sync-tower-mvp/backend/app/server.py`, `apps/sync-tower-mvp/backend/tests/test_server.py` | Backend Worker |
| **3. Sync-Tower Frontend** | `apps/sync-tower-mvp/frontend/src/types/mvp.ts`, `client.ts`, `App.tsx`, `MissionBriefPanel.tsx`, `SessionHistoryPanel.tsx` | Frontend / UX Worker |
| **4. Skill Wiring** | `capabilities/skills/session-start/SKILL.md`, `capabilities/skills/davinci/SKILL.md`, `docs/operational/mission-control.md` | Lead (serialized) |

*(Zero changes to `continuity/pickup.yaml` schema, `work-item.schema.json`, or `routing_telemetry.jsonl` schema.)*

## 5. Failure Modes, Trade-offs & Residual Risks

1. **Cross-harness heartbeat limit:** `Antigravity`, `Hermes`, and `Codex` do not share a background daemon, so `heartbeat_at` updates only at **checkpoint CLI calls** (`start`, `lead-enter`, `claim`, `delegate`, `commit/push`, `close`). Default `ttl_seconds: 3600` avoids false staleness during long thinking/tool loops while surfacing abandoned sessions after 1 hour.
2. **Windows locking / crashes:** Never hold `workspace_lock` across LLM inference. File writes use temp-file replace (`replace_bytes`) or `atomic_write_exclusive`. Crashed sessions expire cleanly into `stale` (amber) instead of deadlocking new sessions.
3. **No auto-enforcement outside CLI callers:** An agent that skips `session-start` or bypasses `mission_control_handoff.py` won't appear in `active-sessions/`. Mitigation: wire `--init` directly into `session-start/SKILL.md` step 1.
4. **Rollback:** Reverting the code leaves all canonical files (`pickup.yaml`, `HANDOFF_S-*`, `quarantine/`, `routing_telemetry.jsonl`) intact; `.mc-local/active-sessions/` and `session-events.jsonl` can simply be deleted.

## 6. Gate-2 Verification & Acceptance Criteria

- [ ] **Concurrent allocation test:** 2 parallel `init_session()` calls return distinct consecutive IDs (`S-N` and `S-N+1`) with zero overwrite.
- [ ] **Linked git worktree + out-of-order closeout invariant:** Two linked git worktrees calling `init_session()` concurrently share `common_root/continuity/.mc-local/active-sessions/`, receive distinct IDs, see each other via `--check-fencing`, and closing `S-N+1` before `S-N` (`--session-id S-N+1`) mints `HANDOFF_S-N+1` without stealing `S-N` or deleting `S-N`'s `start_sha`.
- [ ] **TTL expiry + corrupt-file tolerance test:** Session with expired `heartbeat_at + ttl_seconds` reports `live_status: "stale"`, `awaiting_human` does not trigger false staleness warnings on Day 1, and a 0-byte `<S-XXX>.json` does not crash allocation.
- [ ] **Fencing test:** Conflicting `resource_claim` or `expected_sha != HEAD` fails `--check-fencing` with actionable message.
- [ ] **Backend pytest:** `GET /api/sessions/live` returns joined leases, `routing_telemetry.jsonl` delegations by `session_id`, and recent signals; SSE emits `live_sessions_changed` and skips ticks on transient read errors (no false `""` hash burst).
- [ ] **Frontend build + live QA:** `tsc --noEmit` + `npm run build` pass; Sync-Tower `:8787` restarted and verified live (Home alert light, header/nav indicator, Live tab showing `S-XXX`, harness, handoff, lead, items, delegations).
- [ ] **Contract & Review:** `verify_move_contracts.py --root . --strict` PASS + fresh Independent Implementation Review (`builder_session_id != reviewer_session_id`).

## 7. Open Decisions for Ivan (Gate 2)

1. **Approve Gate-2 blueprint** and proceed with **3 parallel disjoint build slices** (Engine + Backend + Frontend in worktrees / disjoint files)?
2. **Fencing posture on Day 1:** Start with **advisory warnings** (`warn` only) or **hard block** on conflicting `resource_claims`? *(Recommended: **warn** on Day 1, promote to `--strict` after 1 clean cycle.)*
3. **Default stale TTL:** `60 min` (`3600s`) OK, or prefer shorter (e.g., `30 min`)?
