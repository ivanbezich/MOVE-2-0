---
blueprint_id: "BP-sync-tower-unified-inbox"
commission_id: "SA-COMM-sync-tower-inbox-001"
status: "decisions_locked_ready_for_gate2"
version: "0.2.0"
author_role: "cap-solution-architect"
accountable_approver: "Principal (Ivan) via DAVINCI"
active_workspace: "move"
privacy_tier: "tier-0-public"
execution_mode: "governed"
approval_state: "principal_decisions_locked"
created_at: "2026-12-28"
---

# Blueprint — Sync-Tower Unified Inbox / Intake Page

> **Design-Only Artifact:** Contracts, schemas, and endpoint specifications below are **proposed designs** for DAVINCI / Principal review—not deployed runtime evidence. Planned acceptance checks are **not yet executed**.

---

## 1. Decision Record & Commission Scope

### 1.1 Outcome & Open Decision
Determine whether and how **Sync-Tower** (`apps/sync-tower-mvp/`, `http://127.0.0.1:8787`) should introduce a unified **Inbox** surface aggregating MOVE's four active intake channels—**MOVE Async AI Bus**, **Workbench Inbox**, **Email Bridge** (`ollama-arm-01`), and **WhatsApp Bridge** (`ollama-arm-01`)—plus the **Pickup Tray** (`dispatch-queue.jsonl`) command queue, without turning Sync-Tower into a chat/mail client or leaking `tier-1-personal-private` data into `C:\src\move` (`tier-0-public`).

### 1.2 Scope & Non-Goals
- **In Scope:**
  - Architectural comparison of Options A, B, and C.
  - Local BFF (`127.0.0.1:8787`) ↔ Oracle (`move-comms-hub.service` / `move-email-bridge.service`) interface specification, auth boundary, timeouts, and offline fallback.
  - Unified Pickup Tray (`dispatch-queue.jsonl`) single-writer lifecycle and idempotent state transitions.
  - Strict `tier-0-public` vs. `tier-1-personal-private` storage/scrubbing boundary (`LAW-06` / Red Line 3).
  - UX/naming handoff (`cap-ux-ui-engineer` + `governance/internal-naming.md`) and builder verification plan.
- **Explicit Non-Goals:**
  - No code implementation, config edits, deployment, or gate approval in this commission.
  - **Not a Full Chat/Mail Client:** Native Gmail and WhatsApp apps remain the sole surfaces for full message reading and composing/replying.
  - **Zero Auto-Send (Red Line 4):** Sync-Tower never sends outbound emails or WhatsApp messages autonomously.
  - **Zero New Public Ports:** Reuse existing Cloudflare Access tunnel (`https://comms.opusmorph.com`) or SSH loopback forwarding.

### 1.3 Evidence Ledger (Facts vs. Hypotheses vs. Unknowns)

| Category | Verified / Stated Item |
| :--- | :--- |
| **Fact** | `apps/sync-tower-mvp/backend/app/server.py` runs a loopback-only (`127.0.0.1:8787`) stdlib Python `ThreadingHTTPServer`. `GET /api/ai-bus/inbox` already exists via `OutboxService.get_ai_bus_inbox_state()`, reading `continuity/views/ai-bus-intake-status.json` + staged `INTAKE_RECEIPT.yaml` and redacting `tier1` drops (`tier1-redacted` / `[redacted-tier1]`). |
| **Fact** | `apps/sync-tower-mvp/backend/app/artifact_service.py` already permits read-only listing/reading under `workbench` (including `workbench/inbox/`). |
| **Fact** | `apps/sync-tower-mvp/frontend/src/App.tsx` defines 9 `NAV_ITEMS` (`brief`, `operations`, `mission`, `roadmap`, `approvals`, `sessions`, `artifacts`, `seed`, `night-crew`), an `OutboxDrawer` with an AI Bus count badge, and numeric keyboard shortcuts currently bound to `1`–`8`. |
| **Fact** | `tools/whatsapp-bridge/src/bridge.mjs` (`move-comms-hub.service`) binds `127.0.0.1:3847` behind Cloudflare Access (`https://comms.opusmorph.com`), authenticates via `Authorization: Bearer ${COMMS_HUB_API_TOKEN}` (or `x-bridge-token`), and exposes `GET /api/health`, `GET /api/status` (returns raw Tier-1 chats/JIDs/logs), `GET /api/routing` (returns `readJsonlTail` of `${WHATSAPP_BRIDGE_DATA_DIR}/dispatch-queue.jsonl` where items have `id: "dsp-..."`), and `POST /api/internal/alert` (direct loopback only). |
| **Fact** | `tools/email-bridge/src/index.mjs` (`move-email-bridge.service`) has **no HTTP server**. It runs an hourly IMAP poll (`imap-client.mjs`), stores watermarks in `${EMAIL_BRIDGE_DATA_DIR}/state.json`, appends owner-verified `@hermes`/`@davinci`/`@seed` commands to `${EMAIL_BRIDGE_DATA_DIR}/dispatch-queue.jsonl` (`dispatcher.mjs`) **without an `id` field**, and does not yet persist a triage summary log. |
| **Fact** | Two separate `dispatch-queue.jsonl` files exist with different schemas (`email-bridge` snake_case without `id` vs. `whatsapp-bridge` camelCase with `id: "dsp-..."`), and neither currently has a `claimed` / `handled` / `archived` consumer state machine. |
| **Fact** | `C:\src\move\resources.json` does not exist (`Test-Path resources.json` = `False`); `docs/operational/ollama-fallback.md` documents `oracle-ollama-arm-01` and Cloudflare Access Service Auth conventions. |
| **Hypothesis** | A rolling 50-entry redacted `triage-summary.jsonl` written by `email-bridge` on Oracle provides sufficient hourly triage visibility without requiring Sync-Tower to open IMAP connections. |
| **Hypothesis** | A `3000 ms` Oracle HTTP timeout (`SYNC_TOWER_ORACLE_TIMEOUT_MS=3000`) plus a `15 s` RAM-only TTL cache in Sync-Tower keeps UI navigation responsive on degraded or offline links. |
| **Unknown** | Exact filesystem path and systemd user/group permissions shared between `move-email-bridge.service` and `move-comms-hub.service` on `ollama-arm-01` (must be verified on host before Slice 2 deployment). |

---

## 2. Measurable Drivers & Quality Targets

| Driver | Target | Basis |
| :--- | :--- | :--- |
| **Local Inbox Latency** | `<= 250 ms` for local Tier-0 channels (`AI Bus` + `Workbench Inbox`) | *Assumption / UX target* |
| **Oracle Timeout & Isolation** | Hard `3000 ms` timeout (`SYNC_TOWER_ORACLE_TIMEOUT_MS`); `/api/overview` and `/api/stream` never block on Oracle | *Requirement* (offline resilience) |
| **Privacy Isolation (`LAW-06`)** | `0` bytes of raw Tier-1 email bodies, email addresses, phone numbers, JIDs, or transcripts written to `C:\src\move` or browser `localStorage` | *Requirement* (Red Line 3 / `LAW-06`) |
| **Outbound Safety** | `0` autonomous email or WhatsApp sends from Sync-Tower | *Requirement* (Red Line 4) |
| **Network Surface** | `0` new public ports or tunnels on `ollama-arm-01` | *Requirement* (reuse `comms.opusmorph.com`) |

---

## 3. Alternatives Comparison (Options A, B, C)

| Dimension | Option A: Dedicated Inbox Page (**Recommended — Phased**) | Option B: Lightweight Inbox Drawer / Brief Widget | Option C: No UI Change (CLI-Only Pickup Consumer) |
| :--- | :--- | :--- | :--- |
| **Fit** | High. Gives 4 distinct channels + Pickup Tray triage actions dedicated breathing room without crowding `MissionBriefPanel`. | Medium-Low. A `max-w-lg` drawer (`OutboxDrawer` style) or `MissionBriefPanel` card gets cramped across 4 channels + Pickup Tray controls. | Low. Solves `dispatch-queue.jsonl` consumption only; leaves AI Bus, Workbench Inbox, and Oracle comms fragmented. |
| **Complexity / Cost** | Medium. New `inbox_service.py` + `InboxPanel.tsx` + Oracle `/api/intake/*` endpoints. Phasing into Slice 1 (local Tier-0) and Slice 2 (Oracle) bounds initial blast radius. | Low-Medium. Reuses drawer shell, still needs the same backend aggregation/privacy scrubbing for Oracle. | Lowest. Small Python/Node CLI script only. |
| **Privacy Blast Radius** | Contained if Slice 2 enforces two-layer redaction + RAM-only BFF cache + clipboard-only Tier-1 Pickup handoff in `move-common`. | Identical backend Tier-1 risk if Oracle is connected; zero Tier-1 risk if kept local-only. | Zero Sync-Tower Tier-1 exposure; operator reads Tier-1 only in native apps/CLI. |
| **Reversibility** | High. Disabling `COMMS_HUB_BASE_URL` reverts to local-only; removing `InboxPanel` + `inbox_service.py` leaves existing views untouched. | High. Isolated drawer component. | Trivial. |
| **Coupling** | Low for Slice 1; Moderate for Slice 2 (`sync-tower-mvp` ↔ `move-comms-hub` ↔ `email-bridge` file share on Oracle). | Same as Option A for backend coupling. | Lowest. |

### Recommendation & Revisit Trigger
- **Recommend Option A (Phased):**
  - **Slice 1 (Local Tier-0):** Ship the dedicated `Inbox` page aggregating **AI Bus** (`/api/ai-bus/inbox`) and **Workbench Inbox** (`workbench/inbox/`) with zero Oracle dependencies.
  - **Slice 2 (Ephemeral Oracle Read-Only + Pickup Tray):** Add `/api/intake/summary` and `/api/intake/pickup/:id/transition` on `move-comms-hub`, plus the RAM-only Oracle adapter in `inbox_service.py`.
- **Revisit Trigger:** If Ivan decides Sync-Tower should remain strictly `tier-0-public` local-only with zero Oracle comms integration, **Option B** (a lightweight drawer or Mission Brief widget for AI Bus + Workbench Inbox only) becomes the simpler recommended choice.

### Strongest Objection & Concrete Failure Modes
- **Strongest Objection:** Pulling Tier-1 email/WhatsApp summaries into a `tier-0-public` local-first app expands the PII leakage surface and introduces cross-host operational coupling (`sync-tower-mvp` ↔ `move-comms-hub` ↔ `email-bridge`) for a solo operator who already receives native Gmail drafts and WhatsApp alerts.
- **Concrete Failure Modes & Mitigations:**
  1. **Tier-1 → Tier-0 Disk Leakage via Outbox:** Clicking "Dispatch" on a Tier-1 Pickup Tray item while `move-common` is active would write a Tier-1 `out-*.json` envelope into `C:\src\move/workbench/active/dispatch/outbox/`.
     - *Mitigation:* Hard-block Outbox disk writes for `tier-1` items when active workspace is `tier-0-public`; offer **Copy-to-Clipboard** handoff only.
  2. **Split-Brain `dispatch-queue.jsonl` Corruption:** If `email-bridge`, `whatsapp-bridge`, and a consumer all rewrite `dispatch-queue.jsonl` in place, lines can be lost or corrupted.
     - *Mitigation:* Producers stay strictly append-only; `move-comms-hub` is the single writer to a separate append-only `pickup-tray-state.jsonl` event log.
  3. **Oracle / CF Access Outage Stalling Sync-Tower:** A hung HTTPS call during `/api/overview` or SSE refresh would freeze the entire dashboard.
     - *Mitigation:* Isolate Oracle calls strictly to `/api/inbox` with a `3000 ms` timeout, `15 s` RAM cache, and independent per-channel status pills.
  4. **Keyboard Shortcut Drift:** `App.tsx` currently binds keys `1`–`8` against `NAV_ITEMS` (which already has 9 items). Adding `Inbox` without updating the handler leaves views unreachable by number keys.
     - *Mitigation:* Update the shortcut upper bound dynamically to `NAV_ITEMS.length` (or `1`–`9` + `i` for Inbox) in `App.tsx`.

---

## 4. System Architecture & Data Flow

```mermaid
flowchart LR
  subgraph Local["Local Host (C:\\src\\move — tier-0-public)"]
    AIBUS["continuity/views/ai-bus-intake-status.json"] --> BFF["Sync-Tower BFF (127.0.0.1:8787)\ninbox_service.py (RAM-only cache)"]
    WBIN["workbench/inbox/*.md"] --> BFF
    BFF --> UI["InboxPanel.tsx\n(No localStorage / no-store)"]
  end

  subgraph Oracle["oracle-ollama-arm-01 (tier-1-personal-private, outside Git)"]
    EB["email-bridge\ntriage-summary.jsonl + dispatch-queue.jsonl"] --> HUB["move-comms-hub (127.0.0.1:3847)\n/api/intake/summary\n/api/intake/pickup/:id/transition"]
    WB["whatsapp-bridge\nsqlite + dispatch-queue.jsonl"] --> HUB
    HUB --> PTSTATE["pickup-tray-state.jsonl\n(Single-writer state log)"]
  end

  HUB -- "CF Access Service Auth / SSH Tunnel\n(Redacted summaries, 3s timeout)" --> BFF
```

### Source of Truth Matrix

| Channel | Accountable Owner | Canonical Storage | Privacy Tier | Sync-Tower Persistence |
| :--- | :--- | :--- | :--- | :--- |
| **MOVE Async AI Bus** | `cap-ai-bus-intake` | `continuity/views/ai-bus-intake-status.json` + staged `INTAKE_RECEIPT.yaml` | `tier-0-public` (redacts `tier1`) | Read-only from local disk |
| **Workbench Inbox** | Active Session / Principal | `C:\src\move\workbench\inbox\**` | `tier-0-public` | Read-only from local disk |
| **Email Bridge Summary & Pickup** | `move-email-bridge.service` | `${EMAIL_BRIDGE_DATA_DIR}/triage-summary.jsonl` & `dispatch-queue.jsonl` (Oracle) | `tier-1-personal-private` | **Ephemeral RAM only** (`15 s` TTL) |
| **WhatsApp Bridge Summary & Pickup** | `move-comms-hub.service` | `${WHATSAPP_BRIDGE_DATA_DIR}/whatsapp.db` & `dispatch-queue.jsonl` (Oracle) | `tier-1-personal-private` | **Ephemeral RAM only** (`15 s` TTL) |
| **Pickup Tray Lifecycle State** | `move-comms-hub.service` | `${COMMS_HUB_DATA_DIR}/pickup-tray-state.jsonl` (Oracle) | `tier-1-personal-private` | **Ephemeral RAM only** |

---

## 5. Interface Contracts (Proposed Design — Not Runtime Evidence)

### 5.1 Local BFF (`127.0.0.1:8787`) ↔ Oracle (`move-comms-hub.service`)

- **Transport & Auth Boundary (Zero Secrets in Git):**
  - Configured via local environment variables only (using `${VAR_NAME}` placeholders in docs):
    - `COMMS_HUB_BASE_URL` (e.g., `https://comms.opusmorph.com` or SSH loopback `http://127.0.0.1:13847`; unset = `unconfigured`)
    - `COMMS_HUB_CF_CLIENT_ID` / `COMMS_HUB_CF_CLIENT_SECRET` (sent as `CF-Access-Client-Id` / `CF-Access-Client-Secret` when `https://`)
    - `COMMS_HUB_API_TOKEN` (sent as `Authorization: Bearer ${COMMS_HUB_API_TOKEN}`)
    - `SYNC_TOWER_ORACLE_TIMEOUT_MS` (default `3000`)
  - **Why new `/api/intake/*` endpoints instead of `/api/status`:** Existing `GET /api/status` on `move-comms-hub` returns raw `recentChats`, JIDs, phone numbers, and full `inboxLogs`. Sync-Tower must **never** pull raw `GET /api/status` payloads; `move-comms-hub` must redact at source via `GET /api/intake/summary`.

- **Oracle Endpoint 1: `GET /api/intake/summary?limit=25`**
  - Returns pre-redacted JSON:
    - `email_bridge`: `{ status, last_poll_at, drafts_this_hour, actionable_count, recent_summaries: [{ id, timestamp, category, project_slug, sender_domain, subject_redacted, summary, draft_ready, owner_verified }] }`
      - *Note:* No raw sender email addresses, no `body_excerpt`, `summary` capped at `240` chars, `subject_redacted` stripped of email addresses/phone numbers.
    - `whatsapp_bridge`: `{ status, connection_state, stale_command_count, unread_routed_count, recent_drops_summary: [{ id, timestamp, project_slug, category, summary }] }`
      - *Note:* No raw JIDs, no phone numbers, no raw chat transcripts.
    - `pickup_tray`: Normalized list of active (`queued` | `claimed`) and recent (`handled` | `archived`) items (see §5.2).

- **Oracle Endpoint 2: `POST /api/intake/pickup/{pickup_id}/transition`**
  - Request body: `{ "expected_status": "queued", "next_status": "claimed", "actor": "ivan-bezich", "session_id": "S-116", "idempotency_key": "<uuid>", "resolution_note": "..." }`
  - Responses: `200 OK` (transition applied or idempotent replay matching `idempotency_key`) or `409 Conflict` (current state `!= expected_status`).

- **Local Sync-Tower BFF Endpoints (`apps/sync-tower-mvp/backend/app/inbox_service.py`):**
  - `GET /api/inbox` (always sets `Cache-Control: no-store`):
    - Aggregates `ai_bus`, `workbench_inbox`, `email_bridge`, `whatsapp_bridge`, and `pickup_tray`.
    - Each channel carries `{ status: "ok" | "degraded" | "offline" | "auth_error" | "unconfigured", checked_at, cached, error_summary }`.
    - On Oracle timeout (`> 3000 ms`) or HTTP `5xx`, returns last `<= 15 s` RAM cache if available (`status: "degraded"`) or empty slice (`status: "offline"`), while local Tier-0 channels still return `200 OK`.
  - `POST /api/inbox/pickup/{pickup_id}/transition`:
    - Validates `next_status`, proxies to Oracle with `3000 ms` timeout; returns `503 Service Unavailable` if Oracle is offline or `unconfigured`.

### 5.2 Pickup Tray (`dispatch-queue.jsonl`) Lifecycle

1. **Unified Normalization (Producer-Safe):**
   - `email-bridge` (`dispatcher.mjs`) continues appending to `${EMAIL_BRIDGE_DATA_DIR}/dispatch-queue.jsonl`, adding a deterministic `pickup_id`: `eml-<uid>-<sha256_8(message_id|created_at)>` (fallback computed by `move-comms-hub` if legacy lines lack `id`).
   - `whatsapp-bridge` (`router.mjs`) continues appending to `${WHATSAPP_BRIDGE_DATA_DIR}/dispatch-queue.jsonl` using its existing `id: "dsp-..."`.
   - `move-comms-hub` reads both tails (via `EMAIL_BRIDGE_DATA_DIR` read-only mount/path on Oracle) and normalizes each record to:
     `{ pickup_id, source: "email-bridge" | "whatsapp-bridge", command, project_slug, title_redacted, instruction_preview, created_at, status, claimed_by, claimed_at, handled_at, resolution_note }`.
2. **Single-Writer Append-Only State Machine:**
   - `move-comms-hub` is the **sole writer** to `${COMMS_HUB_DATA_DIR}/pickup-tray-state.jsonl`.
   - Allowed transitions: `queued -> claimed -> handled`, `queued -> archived`, `claimed -> archived`, `claimed -> queued` (release).
   - Every transition appends `{ pickup_id, from_status, to_status, actor, session_id, idempotency_key, resolution_note, ts }` and updates the in-memory state fold. Concurrent claims fail fast with `409 Conflict`.
3. **Safe Dispatch Handoff (Zero Auto-Send, Zero Tier-0 Leakage):**
   - Clicking **"Copy Command"** on a Pickup Tray item in Sync-Tower copies a ready-to-paste prompt/command to the clipboard and optionally transitions the item to `claimed`.
   - Writing an Outbox envelope (`workbench/active/dispatch/outbox/*.json`) from a Tier-1 Pickup Tray item is **blocked** while active workspace is `move-common` (`tier-0-public`). Outbox disk writes are permitted only for `tier-0-public` items or when active workspace is a `tier-1-personal-private` workspace; Q3 (`gemini-web`) remains strictly blocked for non-`tier-0-public` items.

### 5.3 Ephemeral vs. Persistent Storage & Privacy Guardrails (`LAW-06`)

| Data Element | Stored on `C:\src\move`? | Stored on Oracle Disk? | Sync-Tower BFF RAM? | Browser `localStorage`? |
| :--- | :--- | :--- | :--- | :--- |
| AI Bus status & Tier-0 receipts | **Yes** (existing) | No | Read-on-demand | No |
| `workbench/inbox/*.md` metadata | **Yes** (existing) | No | Read-on-demand | No |
| Email/WhatsApp redacted summaries | **Never** | Yes (`triage-summary.jsonl`, rolling 50, outside Git) | **Yes** (`15 s` TTL, `no-store`) | **Never** |
| Pickup Tray state events | **Never** | Yes (`pickup-tray-state.jsonl`, outside Git) | **Yes** (`15 s` TTL, `no-store`) | **Never** |
| Raw emails, JIDs, phone numbers, transcripts | **Never** | Yes (existing Oracle DB/logs, outside Git) | **Never** (scrubbed at Oracle + BFF) | **Never** |

- **Two-Layer Scrubbing:** `move-comms-hub` redacts before transit; `inbox_service.py` runs a defensive regex scrub on all Oracle strings (stripping email addresses, E.164 phone patterns, `@s.whatsapp.net` / `@lid` JIDs) and enforces a `240`-character cap on summaries before returning JSON.

---

## 6. UX & Internal Naming Handoff (`cap-ux-ui-engineer` + `governance/internal-naming.md`)

- **Logical Identities (register in `apps/sync-tower-mvp/application-naming.yaml`):**
  - Backend service: `sync-tower-mvp:service:inbox` → `apps/sync-tower-mvp/backend/app/inbox_service.py`
  - Frontend panel: `sync-tower-mvp:panel:inbox` → `apps/sync-tower-mvp/frontend/src/components/InboxPanel.tsx`
- **User-Facing Labels (`ViewId`: `"inbox"`):**
  - Sidebar label: **`Inbox`** (EN) / **`Bandeja de entrada`** (ES).
  - Recommended placement: Operations-first, immediately after **`Mission Brief`** and **`Operations`** (slot #3 in `NAV_ITEMS`), with an actionable count badge (replacing or complementing the AI Bus badge on the Outbox button).
- **Required UI States & Plain-Language Copy:**
  - Zero bare governance codes (`LAW-06`, `DEC-06`, `ASI01`) in UI strings.
  - Per-channel status pills: **Connected**, **Cached (Offline)**, **Not Configured**, **Auth Required**, **Empty**.
  - Explicit banner on Oracle channels: *"Read-only triage summary — open Gmail or WhatsApp to read full threads or send replies."*

---

## 7. Builder Handoff, Migration & Verification Plan (Pending Gate-2 Approval)

- **Execution Mode:** `governed` (touches security/privacy boundary + cross-host contracts).
- **Execution Hints (Harness-Owned Model Routing-compliant):** Delegate bounded unit-test drafting or log compression via `mcp-delegation-router` (`triage` / `coding` scopes); parent/builder handles cross-file integration and verification. Zero hardcoded model or provider names.
- **Parallel Session Coordination (`Night Crew`):** `apps/sync-tower-mvp/frontend/src/App.tsx`, `api/client.ts`, `types/mvp.ts`, `backend/app/server.py`, `frontend/dist/`, and the live `:8787` process overlap with active Night Crew work. Build Slice 1 either after Night Crew's v1 fixes land on `main` or inside an isolated git worktree (`cap-git-worktree-isolation`, e.g., `.worktrees/sync-tower-inbox` on `SYNC_TOWER_PORT=8789`).
- **Phased Touchlist (Do Not Execute Until Approved):**
  - **Slice 1 (Local Tier-0 Inbox):**
    - `apps/sync-tower-mvp/backend/app/inbox_service.py` (new)
    - `apps/sync-tower-mvp/backend/app/server.py` (`GET /api/inbox`)
    - `apps/sync-tower-mvp/frontend/src/components/InboxPanel.tsx` (new)
    - `apps/sync-tower-mvp/frontend/src/App.tsx`, `api/client.ts`, `types/mvp.ts`
    - `apps/sync-tower-mvp/application-naming.yaml`
    - `apps/sync-tower-mvp/backend/tests/test_inbox_service.py` (new)
  - **Slice 2 (Oracle Redacted Intake & Pickup Tray):**
    - `tools/email-bridge/src/dispatcher.mjs` (add deterministic `pickup_id` + rolling 50-entry redacted `triage-summary.jsonl`)
    - `tools/whatsapp-bridge/src/bridge.mjs` & `router.mjs` (`GET /api/intake/summary`, `POST /api/intake/pickup/:id/transition`, `pickup-tray-state.jsonl`)
    - `apps/sync-tower-mvp/backend/app/inbox_service.py` (Oracle HTTP client + 3s timeout + 15s RAM cache + defensive PII scrub)
    - `apps/sync-tower-mvp/backend/app/server.py` (`POST /api/inbox/pickup/:id/transition`)
- **Rollback Plan:** Slice 1 is isolated to one new panel and service; Slice 2 degrades cleanly to local-only when `COMMS_HUB_BASE_URL` is unset.

### Planned Deterministic Acceptance Checks (*Planned — Not Executed*)
*(Exact CLI flags verified against `--help` in this session)*:
1. `py -3 -B -m unittest discover -s apps/sync-tower-mvp/backend/tests -p "test_*.py" -v`
2. `npm --prefix apps/sync-tower-mvp/frontend run build`
3. `node --test tools/email-bridge/test/*.test.mjs`
4. `node --test tools/whatsapp-bridge/test/*.test.mjs`
5. `py -3 -B scripts/check_application_naming.py --root . --app apps/sync-tower-mvp`
6. `py -3 -B scripts/verify_move_contracts.py --root . --strict`
7. **Planned Negative Privacy & Resilience Tests:**
   - Verify `GET /api/inbox` returns `Cache-Control: no-store` and scrubs injected email addresses, phone numbers, and `@s.whatsapp.net`/`@lid` JIDs.
   - Verify `GET /api/inbox` returns `200 OK` with local Tier-0 data and `status: "offline"` for Oracle when `COMMS_HUB_BASE_URL` times out at `3000 ms`.
   - Verify `POST /api/intake/pickup/:id/transition` returns `409 Conflict` on stale `expected_status` and `200 OK` on idempotent retry.
   - Verify Tier-1 Pickup Tray items cannot write Outbox JSON files into `C:\src\move/workbench/active/dispatch/outbox/`.

---

## 8. Locked Principal Decisions (2026-12-28)

1. **D1 — Scope & Phasing:** **Option A (Phased)** — Slice 1 (Local Tier-0 Inbox: AI Bus + Workbench Inbox), then Slice 2 (Ephemeral Oracle Read-Only + Pickup Tray).
2. **D2 — Oracle Transport:** **Cloudflare Access Service Auth** (`https://comms.opusmorph.com` + `CF-Access-Client-Id` / `CF-Access-Client-Secret` in local env).
3. **D3 — Email Bridge Summary Log:** **Approved** — add a rolling 50-entry redacted `triage-summary.jsonl` in `${EMAIL_BRIDGE_DATA_DIR}` on Oracle (outside Git).
4. **D4 — Tier-1 Pickup Tray Handoff Policy:** **Copy-to-Clipboard only** (zero Outbox JSON disk writes to `C:\src\move`) while active workspace is `move-common` (`tier-0-public`).

`0` open design decisions remain. Ready for DAVINCI Gate-2 handoff to `cap-devops-pod` (no implementation authorized under `cap-solution-architect`).
