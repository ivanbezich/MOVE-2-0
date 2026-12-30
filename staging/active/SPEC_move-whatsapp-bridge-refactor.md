# SPEC: MOVE WhatsApp Bridge Refactor (Locked Baseline for Mode 3 `DAVINCI Takeover`)

> **Status:** Locked Candidate Spec — ready for clean cold-boot Mode 3 (`DAVINCI Takeover`) run  
> **Privacy Tier:** `tier-0-public` (zero raw phone numbers, real emails, real JIDs, private domains, or secrets)  
> **Parent EPIC:** `C:\src\organizations\move-infra\staging\active\EPIC_move-comms-hub.md`  
> **Baseline Snapshot:** `C:\src\move\tools\whatsapp-bridge\` (untracked working copy, `npm test` 10/10 pass, privacy scan 0 hits as of `2026-12-27`)  
> **Live Deployment (Read-Only Reference):** `https://comms.opusmorph.com` (`oracle-ollama-arm-01`, behind Cloudflare Access — `200 OK` with CF Service Auth, `connected`, 28 chats / 311 msgs / 43 media)

---

## 1. Objective
Validate the **candidate refactor** of `tools/whatsapp-bridge/` and complete the full **Mode 3 (`DAVINCI Takeover`, commit `a84c753`)** contract inside an isolated sandbox/branch — including **mandatory Pre-Flight Check-In**, branding alignment, live browser/a11y QA, `SCRIBA L2` truth-check, durable `parallel-teamwork` ledger, and short Session Report + 3-line Method Trace — stopping at the **Sign-Off Gate** before any Oracle deployment, `move-infra` edit, or Git push.

## 1.1 Pre-Flight Check-In & Branding Decision (Locked)
- **Pre-Flight Check-In Gate:** On cold-boot resume, run the Universal Pre-Flight Check-In (spec check, open-ended dry-run, quick rundown, `Go`/`Adjust`/`Discuss First`) before creating/modifying a worktree or editing code.
- **Branding Source:** Principal's **personal branding from the user profile repo** (`tier-1-*` source) applied via a **local ignored override hook** (`WHATSAPP_BRIDGE_BRAND_CONFIG` / `${WHATSAPP_BRIDGE_DATA_DIR}/brand.json`) for the **outer frame** (header, monogram, drawer, tokens), with MOVE v2.1 Charcoal/Stone/Copper/Cyan as the tracked default. **Inner chatbox stays WhatsApp-style** (subtle green outgoing bubbles, clean timeline). Never hardcode Tier-1 personal strings into `tier-0-public` `C:\src\move\`.

## 1.2 v2 AI-Channel Enhancements (Approved 2026-12-27, GALILEO-Backed)
- **Per-group / per-chat policy fields (`groupRoutes`):** optional `domain`, optional `projectFolder` hint (metadata only — zero auto-write grant), `autoMarkRead` boolean, `checkInOnStart` boolean, and **group-scoped `trustedSenders`** (so a sender trusted in Group A cannot trigger commands in Group B or DM). Group-level `domain` + `projectFolder` overrides sender defaults for multi-domain owner numbers.
- **Lifecycle check-ins:** Debounced subtle **startup check-in** (`connection === "open"`, cooldown-throttled, opted-in chats only — never broadcast to unlisted groups) and best-effort **graceful shutdown check-in** (`stop()` on `SIGTERM`/`SIGINT` with short timeout).
- **Deferred read receipts & presence:** `markMessageRead(chatJid, waKey)` (called when agent processes/reads, never blindly on ingest) and `setTypingPresence(chatJid, state)` (`composing` / `paused`).
- **Message-ID dedup cache:** Sliding-window dedup cache preventing duplicate agent processing on WebSocket reconnect replay.

## 2. Scope (In)
1. **Sandbox / Isolation:** Run verification & any follow-up UI/backend fixes in an isolated Git branch/worktree (outside `C:\src\move` or cleanly branched without mutating `main`).
2. **Backend & Security Parity (`src/router.mjs`, `src/bridge.mjs`):**
   - `validateAndSanitizeGroupRoutes` (including `dropTarget` null-byte and `..` traversal rejection)
   - `validateAndSanitizeContactPolicies` (strict `PRIVILEGE_PRESETS` role check, normalized IDs, optional boolean overrides)
   - `ALLOWED_ORIGINS` exact-match env allowlist for remote browser `POST` behind Cloudflare Access (no hardcoded private domains)
   - `POST /api/settings` key allowlist (routing/policy mutations restricted to `/api/routing`)
   - `GET /api/routing` returns `hermesGatewayConfigured` boolean
   - Non-Windows `POST /api/open-vault` guard
   - Outbound command regex covers `@agy`, `/agy`, `@hermes`, `/hermes`, `@davinci`, `/davinci`
3. **UX/UI Operate-Mode Review & Live Browser QA (`DESIGN.md`, `src/ui.mjs`):**
   - Serve the local bridge UI against a **mock/temp `WHATSAPP_BRIDGE_DATA_DIR`** (never the live session)
   - Run `chrome-devtools` MCP (`take_snapshot`, `get_css_styles`, `list_console_messages`, `list_network_requests`, `emulate`) at **`375px`**, **`768px`**, and **`1280px+`**
   - Verify Chat Viewer (masked JID + `Show ID` toggle, date separators, inline offline/error alert, `@hermes`/`@davinci` passthrough) and Routing & Privileges (Silent-by-Default banner, group quick-pick, enabled toggle, capability matrix with boolean overrides, unsaved-changes pill, live Dispatch Queue)
   - Fix any visual/a11y defect found (e.g., Settings Drawer Tab/Shift+Tab focus trap noted by S-101 Critic)
4. **Docs, `SCRIBA L2` & Session Report:**
   - Verify `README.md` and `DESIGN.md` match live code (`cap-scriba` **L2** truth-check)
   - Emit short Session Report + 3-line **Planned-vs-Actual Method Trace** under `staging/outputs/`
   - Record `parallel-teamwork` run ledger under `staging/active/parallel-teamwork/<run_id>/`

## 3. Non-Goals (Out — Require Separate Principal Sign-Off)
- Deploying to `oracle-ollama-arm-01` or restarting `move-comms-hub.service`
- Wiring Hermes `platforms.webhook` / `api_server` on Oracle
- Editing `C:\src\organizations\move-infra\profile\memory\official-channels.md` (`6218` vs `6217`)
- Pushing to any remote or modifying `profile/`
- Authoring a standalone Socratic-mode skill (deferred under Rule of Three)

## 4. Acceptance Criteria & Stop Gate
- [ ] Executed in an isolated branch/worktree (not mutating `main` working tree directly)
- [ ] `npm test` passes (10/10+)
- [ ] Privacy hygiene scan returns 0 hits (no raw phone numbers, emails, private domains, stale `C:\Workspace\` paths)
- [ ] Live browser/DevTools QA completed at `375px`, `768px`, `1280px+` with zero console errors or overflow
- [ ] `cap-scriba` L2 truth-check passed
- [ ] Durable `parallel-teamwork` ledger + short Session Report + 3-line Method Trace saved
- [ ] **HALT at Sign-Off Gate** (no Oracle deploy, no push, no `profile/` edit)
