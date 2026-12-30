---
commission_id: "SA-COMM-sync-tower-inbox-001"
commissioned_by: "DAVINCI (Principal: Ivan)"
target_role: "cap-solution-architect"
active_workspace: "move"
privacy_tier: "tier-0-public"
execution_mode: "governed"
destination: "staging/active/BLUEPRINT_sync_tower_unified_inbox.md"
status: "ready_for_design"
created_at: "2026-12-28"
---

# Solution Architect Commission — Sync-Tower Unified Inbox / Intake Page

## 1. Outcome & Open Decision
Determine whether and how **Sync-Tower** (`apps/sync-tower-mvp/`, `http://127.0.0.1:8787`) should add a dedicated **Inbox / Intake** page (or alternative surface) that unifies MOVE's intake channels into one actionable triage view—without turning Sync-Tower into a redundant email/WhatsApp client or leaking `tier-1-personal-private` data into `tier-0-public` Git.

## 2. Current System & Intake Channels
MOVE currently has four active intake surfaces, while Sync-Tower (`apps/sync-tower-mvp/frontend/src/`) has `OutboxDrawer.tsx`, `OperationsBoardPanel.tsx`, `MissionControlBoardPanel.tsx`, `GatesQueuePanel.tsx`, `SeedPanel.tsx`, and `ArtifactInspectorPanel.tsx`, but **no unified Inbox/Intake view**:

1. **MOVE Async AI Bus (`03_Inbox/` / `scripts/ai_bus.py`):** Remote & staged postal drops (`continuity/views/ai-bus-intake-status.json`).
2. **Staging Inbox (`staging/inbox/`):** Unconfirmed lessons, candidates, and session drops.
3. **Email Bridge (`tools/email-bridge/`, `move-email-bridge.service` on `ollama-arm-01`):** Hourly IMAP triage + `[Gmail]/Drafts` + owner-verified `@hermes` / `@davinci` / `@seed` commands queued to `${EMAIL_BRIDGE_DATA_DIR}/dispatch-queue.jsonl` (Pickup Tray).
4. **WhatsApp Bridge (`tools/whatsapp-bridge/`, `move-comms-hub.service` on `ollama-arm-01`):** Live session behind Cloudflare Access (`https://comms.opusmorph.com`) + loopback `POST /api/internal/alert`.

*Note:* Check `capabilities/registry.yaml`, `apps/sync-tower-mvp/`, and `docs/operational/` before proposing new infrastructure. Also apply `governance/internal-naming.md` to distinguish the user-facing sidebar label from internal route/API identities.

## 3. Hard Constraints & Non-Goals (5 Red Lines + LAW-06)
- **Design-Only Mandate:** Produce `staging/active/BLUEPRINT_sync_tower_unified_inbox.md`. Do **not** implement code, deploy, commit, or approve gates in this commission.
- **Not a Full Chat/Mail Client:** Native Gmail and WhatsApp apps own full reading and replying. Sync-Tower only surfaces **triage summaries, draft-ready indicators, AI Bus drops, and Pickup Tray commands**.
- **Strict Privacy-Tier Isolation (`LAW-06` / Red Line 3):** Never persist raw `tier-1-personal-private` email bodies, personal email addresses, phone numbers, JIDs, or message transcripts onto `C:\src\move` (`tier-0-public`) disk or snapshots. Use `${VAR_NAME}` placeholders for all endpoints/credentials.
- **Draft-Only / Read-Only Default (Red Line 4):** Zero automatic outbound email or WhatsApp sending from Sync-Tower without explicit Principal confirmation.
- **Unattended / Offline Resilience:** Sync-Tower must stay fast and functional when `ollama-arm-01` or Cloudflare Access is offline (graceful per-channel status pill + timeout).

## 4. Alternatives to Compare (Mandatory per `cap-solution-architect` Step 4)
1. **Option A — Dedicated Inbox (Unified Intake Triage) Page:** Top-level Operations/Mission Control view in `apps/sync-tower-mvp/` aggregating AI Bus + Staging Inbox + live read-only Oracle Email/WhatsApp/Pickup-Tray summaries.
2. **Option B — Lightweight Intake Drawer / Mission Brief Widget:** Extend `MissionBriefPanel.tsx` or add an `InboxDrawer.tsx` (mirroring `OutboxDrawer.tsx`) with zero new top-level navigation.
3. **Option C — No Change:** Keep Gmail, WhatsApp, and CLI HUD separate; only add a Pickup Tray (`dispatch-queue.jsonl`) CLI consumer.

## 5. Technical Interfaces to Specify
1. **Local BFF (`127.0.0.1:8787`) ↔ `ollama-arm-01` (`move-comms-hub` / `email-bridge`):**
   - Authentication boundary (e.g., Cloudflare Access Service Auth `${CF_ACCESS_CLIENT_ID}` / `${CF_ACCESS_CLIENT_SECRET}` in env, or SSH tunnel), endpoint contract, timeout, and offline fallback.
2. **Pickup Tray (`dispatch-queue.jsonl`) Lifecycle:**
   - How queued `@hermes` / `@davinci` / `@seed` items are listed, claimed/dispatched into a local MOVE session or S.E.E.D., and marked `handled` / `archived` (single-writer / idempotent state).
3. **Ephemeral vs. Persistent Storage:**
   - Which channels are read from local `tier-0-public` files (`staging/inbox/`, `ai-bus-intake-status.json`) vs. fetched ephemerally in memory for `tier-1` summaries so zero private data hits Git.
4. **UX / Naming (`cap-ux-ui-engineer` handoff note):**
   - Sidebar label, Operations-first placement, and empty/offline/error states.

## 6. Verification & Return Package
Return to DAVINCI / Ivan with:
1. Recommended option + rationale (comparing A, B, and C).
2. Strongest objection & concrete failure modes (especially `tier-1` -> `tier-0` leakage and stale queue state).
3. Open decisions requiring Ivan's sign-off before Blueprint Gate 2 / `cap-devops-pod` build.
4. Deterministic acceptance checks for the future implementation.
