# **MOVE WhatsApp Bridge — UX Critique & Feature Specification Report**

**Target System:** Antigravity (AGY) Sidecar Plugin (  
$$MOVEWhatsAppBridge$$

 )**Prepared for:** AGY Builder / Plugin Architecture & UI Implementation**Goal:** Evolve the sidecar from a debug-heavy prototype into a high-trust, low-friction mobile-to-IDE command center.

## **1\. Executive Summary**

The current implementation proves the core technical loop: capturing WhatsApp messages via Baileys, filtering out sibling bots (  
$$@hermes$$

 ), and displaying the parsed   
$$prefix:@agy$$

 payload.

However, two primary UX gaps prevent it from functioning as a seamless daily tool inside an IDE sidecar:

> 1. **Sidecar Real Estate Squeeze:** Static configuration panels and metrics consume roughly 40% of the vertical viewport height, crowding the active chat feed.  
> 2. **Open Execution Loop:** While WhatsApp confirms message delivery (

> $$✓✓$$

> 3.  ) and the bridge displays a parsed log, **AGY provides zero execution feedback** inside the sidecar UI or back to WhatsApp.

## **2\. Sidecar UI Redesign & Layout Architecture**

To maximize chat visibility inside a narrow IDE panel, relocate administrative settings into a collapsible header drawer and dedicate **80%+ of the viewport** to the conversation and agent execution stream.

`+---------------------------------------------------------------+`  
`| [🟢] MOVE WhatsApp Bridge                      [⚙️] [🔄] [⤢] |  <- Compact Header (Settings, Refresh, Expand)`  
`+---------------------------------------------------------------+`  
`| [💬 Self / Notes (139238544773149@lid)  ▾]      ● Connected   |  <- Human-readable title first; JID secondary`  
`+---------------------------------------------------------------+`  
`|                                                               |`  
`|                                            +---------------+  |`  
`|                                            | hi            |  |`  
`|                                            | 06:33 PM ✓✓   |  |`  
`|                                            +---------------+  |`  
`|                                                               |`  
`|                       +------------------------------------+  |`  
`|                       | 📱 @agy I don't see any docs about |  |  <- Badge distinguishes Mobile vs. IDE input`  
`|                       | folio and scrubs in notion...      |  |`  
`|                       | 07:31 PM ✓✓                        |  |`  
`|                       +------------------------------------+  |`  
`|                                                               |`  
`|  +---------------------------------------------------------+  |`  
`|  | ⚙️ AGY Execution • Completed (12s)                      |  |  <- Inline AGY Status Card`  
`|  | Checked Notion & ran /Scriba. Updated 2 files in        |  |`  
`|  | C:\workspace\seed-vault.                                |  |`  
`|  +---------------------------------------------------------+  |`  
`|                                                               |`  
`+---------------------------------------------------------------+`  
`| ⚡ Last Triggered (@agy • 01:31:34): "I don't see any docs..."|  <- Dismissible 1-line status pill`  
`+---------------------------------------------------------------+`  
`| [/status]  [Sync Notion]  [Run /Scriba]                       |  <- Quick-action prompt chips`  
`+---------------------------------------------------------------+`  
`| [ Type a message or @AGY instruction...                ] [➤] |`  
`+---------------------------------------------------------------+`  
`| Linked: 12147637007@s.whatsapp.net • 1 Chat • 2 Msgs          |  <- Single-line footer bar`  
`+---------------------------------------------------------------+`

## **Layout Rules for Implementation**

> **Collapse Admin Panels (**

> **$$[⚙️]$$**

> *  **):** Move **Command Triggers** and **Session & Local Sync** into a toggleable settings drawer or modal. Keep the main view dedicated to active messaging and agent status.  
> * **Prioritize Human-Readable Chat Names:** Display the contact or group subject prominently (e.g., 

> $$Self/Notes$$

> *  ) and render the raw 

> $$@lid$$

> *  or 

> $$@g.us$$

> *  JID in smaller muted subtext.  
> * **Isolate Destructive Actions:** Relocate **Unlink Session** inside the Settings drawer and require a two-step confirmation click so it cannot be triggered accidentally next to **Reconnect**.  
> * **Condense Telemetry:** Collapse the four large counter cards (

> $$Chats$$

> *  , 

> $$Messages$$

> *  , 

> $$Media$$

> *  , 

> $$SavedFiles$$

> *  ) and library credits into a single-line footer summary, moving full diagnostics into an **About / Diagnostics** tab inside settings.

## **3\. Microcopy & Terminology Overhaul**

Replace backend engineering terminology with clear, action-oriented labels across the plugin interface:

| UI Component | Current Copy | Recommended Copy | UX Rationale |
| :---- | ----- | ----- | :---- |
| **Config Header** |  **$$INCOMINGINSTRUCTIONPIPELINE(@AGY//AGYONLY)$$**  | **Command Triggers** | Removes backend jargon ("Pipeline") and redundant parentheticals. |
| **Listener Toggle** |  **$$Listenformyleading@AGY//AGYcommands(ignores@hermes&otherbots)$$**  | **Capture AGY commands** **(Subtext: Ignores  $$@hermes$$  and other prefixes)** | Separates the primary toggle action from secondary bot-filtering details. |
| **Prefix Field** |  **$$StrictLeadingPrefixes$$**  | **Trigger Prefixes** | Removes implementation jargon; enforce leading-match rules via placeholder or tooltip. |
| **Group Filter** |  **$$OptionalAllowedGroups(blank=all)$$**  | **Allowed Chats** **(Placeholder: All chats & self-messages)** | Removes redundant "Optional" phrasing and clarifies that self-chat threads are included by default. |
| **Output Path** | \$\$Ideas route to C:\\workspace\\seed-vault\$\$ | **Output Vault:** \$\$C:\\workspace\\seed-vault\$\$ **(clickable)** | Improves scanability and lets users click to open the destination folder directly. |
| **Trigger Preview** |  **$$prefix:@agy$$**  | **Last Triggered** ( $$@agy$$  ) | Frames the card as a user confirmation rather than a raw parser dump. |
| **Storage Section** |  **$$CONNECTION&ARCHIVE$$**  | **Session & Local Sync** | Accurately describes local Baileys session state and disk media archiving. |

## **4\. Functional Specification**

To support real-world away-from-keyboard workflows alongside sibling bots (  
$$@hermes$$

 ,   
$$@scriba$$

 ), implement the following four functional modules:

## **Module A: Closed-Loop Execution & Mobile Feedback**

> * **WhatsApp Emoji Acknowledgment:** Immediately react to incoming 

> $$@agy$$

> *  WhatsApp messages with 

> $$👀$$

> *  (received) and update to 

> $$✅$$

> *  (completed) or 

> $$❌$$

> *  (error) so the user gets instant confirmation on their phone without returning to their desk.  
> * **Inline AGY Result Cards:** Emit structured status events from AGY's execution loop back into the sidecar chat feed (

> $$Queued$$

> *  → 

> $$Running$$

> *  → 

> $$Completed/Failed$$

> *  ) along with a concise summary of modified files or vault notes.  
> * **Optional Thread Reply:** Provide a toggle (**Reply in WhatsApp thread**) allowing AGY to post concise execution summaries directly back into the WhatsApp conversation.

## **Module B: Rich Mobile Input Capture**

> * **Voice Note Transcription:** Automatically transcribe incoming WhatsApp voice notes (

> $$ptt$$

> *  / 

> $$audioMessage$$

> *  ) when captioned with 

> $$@agy$$

> *  (or sent inside a dedicated AGY self-chat) and pass the transcript to AGY as a standard prompt.  
> * **Media & Screenshot Context Injection:** When an image or document is sent with an 

> $$@agy$$

> *  caption, save it to \$\$...\\whatsapp-bridge-data\\media\$\$ and automatically append 

> $$[AttachedMedia:<loca{l}_{p}ath>]$$

> *  to the AGY instruction payload.  
> * **Quoted-Reply Context Bundling:** Extract 

> $$quotedMessage$$

> *  content whenever the user swipe-replies to an earlier message with 

> $$@agy$$

> *  , bundling both the referenced message and new instruction together.

## **Module C: Multi-Agent Orchestration & Guardrails**

> * **Strict Sender Verification:** Enforce a security check verifying 

> $$senderJid===selfJid$$

> *  (or an explicit allowlist of trusted numbers) before executing any 

> $$@agy$$

> *  command, preventing other participants in shared groups from triggering local IDE actions.  
> * **Bot Isolation & Handoff Hygiene:** Maintain strict prefix isolation so 

> $$@hermes$$

> *  and 

> $$@scriba$$

> *  messages pass through untouched, while allowing AGY to invoke internal skills (such as 

> $$/Scriba$$

> *  ) without re-triggering the WhatsApp listener loop.  
> * **Offline Catch-Up Queue:** On reconnect after machine sleep, scan unread messages matching 

> $$@agy$$

> *  . Execute recent commands (\<15 minutes old) automatically, and surface older queued commands with a one-click **Run Stale Command** confirmation prompt rather than executing outdated tasks blindly.

## **Module D: IDE Sidecar Ergonomics**

> * **Origin Badging:** Tag messages captured from mobile WhatsApp with a 

> $$📱Mobile$$

> *  badge to distinguish them from prompts typed directly inside the IDE sidecar.  
> * **Slash & Mention Autocomplete:** Trigger an inline autocomplete popover when typing 

> $$/$$

> *  or 

> $$@$$

> *  in the sidecar input bar, surfacing registered skills and agents (

> $$/Scriba$$

> *  , 

> $$@agy$$

> *  ).  
> * **Quick-Action Prompt Chips:** Render 3 customizable shortcut chips directly above the input field (e.g., 

> $$/status$$

> *  , 

> $$SyncNotion$$

> *  , 

> $$Run/Scriba$$

> *  ) for one-click execution while working inside the IDE.

## **5\. Phased Implementation Roadmap**

| Phase | Scope | Key Deliverables |
| :---- | :---- | ----- |
| **Phase 1: UI & Feedback Loop** | Layout decluttering & execution visibility | Collapsible  $$[⚙️]$$  settings drawer, updated microcopy, human-readable chat names, and inline AGY execution status cards. |
| **Phase 2: Mobile Loop Closure** | Two-way awareness & rich attachments | WhatsApp reaction acknowledgments ( $$👀$$  /  $$✅$$  ), quoted-reply context bundling, and local media path injection. |
| **Phase 3: Voice & Resilience** | Hands-free capture & sleep recovery | Voice-note transcription pipeline, sender JID allowlist enforcement, and offline stale-command queue. |

