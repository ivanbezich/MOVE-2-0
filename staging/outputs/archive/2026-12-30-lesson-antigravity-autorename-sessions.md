---
type: lesson_candidate
date: "2026-12-30"
session_id: "S-170"
scope_tags: [antigravity, session-hygiene, meta, ux-preference]
privacy_tier: tier-0-public
status: staged
---

# Preference: Auto-Rename Antigravity Sessions Once Scope Is Clear

- **Source:** Principal (`ivan-bezich`) explicit `/aside` request in `S-170`.
- **Rule / Behavior:** In Antigravity (`agy`), once the open session has a clear scope (and `S-XXX` session ID if claimed in MOVE), proactively rename the conversation via `ConversationService/UpdateConversation` (using the `conversations` skill) to a concise `<S-XXX> - <Short Clear Scope>` title instead of leaving generic prompts like `"call davinci"`.
- **Boundaries:** Only rename the calling conversation (`$env:ANTIGRAVITY_CONVERSATION_ID`). Do not rename on greetings/empty chats before scope is clear; re-rename only if the session pivots to a fundamentally different primary scope.
- **Target for promotion (approval required):** Antigravity user rule / `profile/` preference or `session-start` / `AGENTS.md` addendum on explicit Principal approval.
