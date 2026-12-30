---
receipt_id: "galileo-wa-ai-channel-2026-12-27"
capability_id: "cap-galileo"
permission_executed: "return_report"
active_workspace: "move"
privacy_tier: "tier-0-public"
status: "completed"
sources_checked:
  - "https://github.com/WhiskeySockets/Baileys"
  - "https://baileys.wiki"
  - "https://openclaw.ai"
  - "https://openclawplaybook.ai"
  - "https://lumadock.com"
---

# GALILEO Research Report — WhatsApp Bridge as an AI Agent Channel

## Key Findings (Source-Backed)

1. **Read Receipts (`sock.readMessages([msg.key])`)** — Avoid instant read receipts on raw ingest (causes confusing blue-tick silence during LLM processing). Best practice is **deferred read receipts**: mark read only when the agent actually reads/processes the message (or right before replying), batched for high-volume chats. *(Baileys Wiki)*
2. **Presence Lifecycle (`composing` → `paused`)** — Pair `sock.presenceSubscribe(jid)` and `sock.sendPresenceUpdate('composing', jid)` during active agent execution, and **always** clear with `'paused'` on completion or error to avoid "ghost typing". Avoid pinning `'available'` 24/7. *(Baileys Wiki, Lumadock)*
3. **Startup & Shutdown Check-Ins** — Send startup notices exclusively to explicitly opted-in operator DMs or configured active groups (never broadcast to unlisted groups), with **reconnect-loop debounce/cooldown** to prevent spam. Graceful shutdown notices work best-effort on `SIGTERM`/`SIGINT` with a short timeout; hard crashes/power loss cannot send a closing message. *(OpenClaw Playbook)*
4. **Two-Layer Per-Group & Sender Policies** — Split access control into:
   - **Per-group / per-chat policy** (allowlist, `requireMention`/prefixes, `autoMarkRead`, `checkInOnStart`, optional `domain` & `projectFolder` context hint)
   - **Group-scoped sender allowlist** (`groupAllowFrom` / per-group `trustedSenders`) so a sender trusted in one group cannot automatically trigger commands in another group or DM. *(OpenClaw docs)*
5. **Group Triggering & Context Continuity** — Combine strict prefix/mention matching with optional **reply-to-bot** continuity (`contextInfo.stanzaId` matching a bot-sent message ID). Pass `msg.key.participant` so the agent knows *who* spoke in a group. Cache `groupMetadata(jid)` with a TTL (10–15 min) and keep a sliding-window message-ID dedup cache across reconnects. *(Baileys Wiki, OpenClaw docs)*

## Open Items / Proposed Deltas for `tools/whatsapp-bridge/`
- Replace global-only `trustedSenders` with per-group `trustedSenders` (keeping silent-by-default fallback).
- Add per-group / per-chat optional `domain`, `projectFolder` hint, `autoMarkRead`, and `checkInOnStart`.
- Add debounced startup check-in (`connection === "open"`) and best-effort graceful shutdown check-in (`stop()`).
- Add deferred `readMessages` + `composing`/`paused` presence helpers and message-ID dedup cache.
- Add local `brand.json` / `WHATSAPP_BRIDGE_BRAND_CONFIG` override hook for outer chrome while keeping inner chatbox WhatsApp-styled.
