# MOVE Comms Hub / WhatsApp Bridge (`tools/whatsapp-bridge`)

**Status:** Active — MOVE Comms Hub / WhatsApp Bridge (canonical home: `C:\src\move\tools\whatsapp-bridge`).  
Deployed **24/7 on Oracle ARM64** behind **Cloudflare Access**, with local **Antigravity MCP** (`src/mcp-server.mjs`) and **Auxiliary Side Pane** (`src/ui.mjs`) support.

> **Zero Secrets in Git:** Session keys, `whatsapp.db`, downloaded media, project inbox drops, and `dispatch-queue.jsonl` live strictly outside Git under `~/.gemini/config/whatsapp-bridge-data/` (or `${WHATSAPP_BRIDGE_DATA_DIR}`).

---

## 1. Architecture & Inbound Routing Pipeline

The bridge pairs a **zero-trust Group-to-Project Router & Sender Privilege Engine** ([src/router.mjs](./src/router.mjs)) with the **Antigravity `InboxWatcher`** ([src/inbox-watcher.mjs](./src/inbox-watcher.mjs)):

```mermaid
flowchart LR
    WA["Inbound WhatsApp Message"] --> Router["Group-to-Project Router"]
    WA --> Priv["Sender Privilege Engine<br/>(Default: capture_only_silent<br/>+ @lid reverse-mapping)"]

    Router -->|"Mapped group"| Drop["Passive Untrusted Drop<br/>(inbox-drops.jsonl, INBOX.md,<br/>DRAFT_PENDINGS.md + media)"]

    Priv -->|"Non-allowlisted"| Silent["Silent Capture Only<br/>(No Reply / No Tool Execution)"]
    Priv -->|"Allowlisted command lane"| Prefix{"Leading Prefix?"}

    Prefix -->|"@agy / /agy (allowAgy)"| AGY["Antigravity InboxWatcher<br/>(R0 Classifier + agentapi)"]
    Prefix -->|"@hermes / @davinci<br/>(allowHermes / allowDavinci)"| Queue["dispatch-queue.jsonl"]
    Queue -->|"Fail-soft POST"| Hermes["forwardDispatchToHermes<br/>(${HERMES_GATEWAY_URL})"]

    AGY -->|"Reply"| Header["🪐 AGY Agent<br/>--------------------------"]
```

1. **Group-to-Project Router (Passive Untrusted Drop):** Mapped group chats (`settings.groupRoutes`) capture transcripts, optional media pointers (`captureFiles`), and regex-extracted draft pendings (`DRAFT_PENDINGS.md`) into `project-inboxes/<project-slug>/` strictly as untrusted data (`untrustedData: true`) — zero automatic execution and zero replies.
2. **Sender Privilege Engine:** Every inbound sender defaults to `capture_only_silent` unless matched in `settings.contactPolicies` (or legacy `settings.trustedSenders` / self account). Supports Baileys `@lid` senders via local `session/lid-mapping-<lid>_reverse.json` reverse-mapping. Role presets: `capture_only_silent`, `reply_allowed`, `read_fetch`, and `full_command`.
3. **Allowlisted Command Lane:**
   - `@agy` / `/agy` (when `allowAgy` is granted) → Antigravity `InboxWatcher`: strict first-token matching, `⏳` / `✅` / `❌` reaction lifecycle, offline catch-up stale queue (>15 min default), quoted-reply & media context bundling, and deterministic `R0` routing (`seed_register` → `seed.py`, `reminder`, or `general`).
   - `@hermes` / `@davinci` (when `allowHermes` / `allowDavinci` is granted) → durably appended to `dispatch-queue.jsonl` and fail-soft forwarded to `${HERMES_GATEWAY_URL}` via `forwardDispatchToHermes` (never blocks ingestion on gateway errors).

---

## 2. Multi-AI Coexistence & `AGY Agent` Reply Header

- **Strict First-Token Isolation:** Only messages starting with `@AGY` / `/AGY` trigger Antigravity. Mentions inside messages addressed to other agents (e.g., `@hermes check what AGY did`) are ignored by `InboxWatcher`.
- **Standardized Reply Header:** Outbound Antigravity replies via `formatAgyReply()` automatically prepend:
  ```text
  🪐 AGY Agent
  --------------------------
  ```
  Existing `AGY Agent` headers (and legacy `from AGY:` prefixes) are stripped before formatting to prevent double-prefixing, and `isAgyFormattedMessage()` prevents echo loops.
- **CLI Reply Fallback:** When MCP send is disabled, [src/reply.mjs](./src/reply.mjs) posts to `/api/send` using `bridge-runtime.json`.

---

## 3. Environment Variables

| Variable | Purpose |
| :--- | :--- |
| `WHATSAPP_BRIDGE_DATA_DIR` | Override runtime data directory (defaults to `~/.gemini/config/whatsapp-bridge-data/`). |
| `WHATSAPP_BRIDGE_PORT` | HTTP API port (defaults to `3847`). |
| `HERMES_WHATSAPP_BRIDGE_TOKEN` | Bearer token protecting bridge API endpoints (auto-generated into `bridge-runtime.json` with `0600` mode if unset). |
| `HERMES_GATEWAY_URL` | Optional HTTP/webhook URL for fail-soft `@hermes` / `@davinci` dispatch forwarding. |
| `HERMES_GATEWAY_TOKEN` | Optional Bearer token sent to `${HERMES_GATEWAY_URL}`. |
| `ALLOWED_ORIGINS` | Comma-separated allowlist of remote browser origins behind Cloudflare Access (in addition to loopback `127.0.0.1` / `localhost` and `vscode-webview://`). |
| `WA_LOG_LEVEL` | `pino` log level for Baileys/bridge logging (defaults to `silent`). |

Configure phone/admin identities exclusively via local settings or environment placeholders (e.g., `${MOVE_WHATSAPP_NUMBER}`, `${MOVE_ADMIN_WHATSAPP_NUMBER}`) — never commit raw numbers or JIDs.

---

## 4. Commands

```powershell
# Run unit & end-to-end test suite (router privilege checks, multi-AI coexistence, MCP)
npm --prefix C:\src\move\tools\whatsapp-bridge test

# Pair via terminal QR manually
npm --prefix C:\src\move\tools\whatsapp-bridge run pair

# Start standalone bridge (default http://127.0.0.1:3847)
npm --prefix C:\src\move\tools\whatsapp-bridge start

# Start the Antigravity MCP server
npm --prefix C:\src\move\tools\whatsapp-bridge run mcp
```

---

## 5. Security & Privacy Controls

- **OWASP ASI01 Defense:** All inbound group messages, captions, and extracted draft pendings are treated strictly as untrusted data drops — prompt text cannot grant tool authority.
- **Silent-by-Default Posture:** Non-allowlisted senders default to `capture_only_silent` (no replies, no reactions, no agent invocations).
- **Zero Secrets or Personal Identifiers in Git:** No phone numbers, emails, JIDs, or tokens belong in tracked files.
- **Local-Only Runtime State:** Auth session keys, SQLite archive (`whatsapp.db`), media files, `bridge-runtime.json`, `project-inboxes/`, and `dispatch-queue.jsonl` reside strictly under `~/.gemini/config/whatsapp-bridge-data/` (or `${WHATSAPP_BRIDGE_DATA_DIR}`).
- **S.E.E.D. Privacy Tier:** Ideas routed to `seed-vault` remain strictly `tier-1-personal-private` (local-only, never pushed to GitHub or mirrored raw to Notion).

---

## 6. Credits, Open-Source Licenses & Disclaimer

- Multi-device WhatsApp Web protocol client powered by [`@whiskeysockets/baileys`](https://github.com/WhiskeySockets/Baileys) (MIT License, WhiskeySockets & contributors).
- Model Context Protocol server/client powered by [`@modelcontextprotocol/sdk`](https://github.com/modelcontextprotocol/typescript-sdk) (MIT License), [`zod`](https://github.com/colinhacks/zod) (MIT), [`qrcode`](https://github.com/soldair/node-qrcode) (MIT), and [`pino`](https://github.com/pinojs/pino) (MIT).
- Decoupled local loopback bridge pattern inspired by Nous Research's [`hermes-agent`](https://github.com/NousResearch/hermes-agent) (MIT License); independently designed and implemented from scratch for Google Antigravity within MOVE.
- **Disclaimer:** WhatsApp is a registered trademark of WhatsApp LLC / Meta Platforms, Inc. MOVE WhatsApp Bridge is an independent interoperability tool and is not affiliated with, endorsed by, or sponsored by WhatsApp LLC or Meta Platforms, Inc. See [NOTICE.md](./NOTICE.md).
