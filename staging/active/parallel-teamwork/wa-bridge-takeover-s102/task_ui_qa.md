# Task Contract: UX/UI & Live Chrome DevTools QA (`ui_qa`)

- **run_id:** `wa-bridge-takeover-s102`
- **trace_id:** `trace-s102-wa-bridge-takeover`
- **task_id:** `ui_qa`
- **privacy_tier:** `tier-0-public`
- **depth:** `2 (atomic)`
- **mode:** `read_only` (defect discovery before scoped fix)
- **max_attempts:** `2`
- **allow_paid_escalation:** `false`

## Target Files & Runtime
- `C:/src/move/.worktrees/wa-bridge-takeover/tools/whatsapp-bridge/DESIGN.md`
- `C:/src/move/.worktrees/wa-bridge-takeover/tools/whatsapp-bridge/src/ui.mjs`
- Local mock bridge served with temp `WHATSAPP_BRIDGE_DATA_DIR` (never live session)

## Acceptance Criteria
1. Serve local bridge UI against mock/temp `WHATSAPP_BRIDGE_DATA_DIR` with seeded chats, messages, group routes, contact policies, and dispatch queue entries.
2. Inspect via `chrome-devtools` MCP (`take_snapshot`, `get_css_styles`, `list_console_messages`, `list_network_requests`, `emulate`) at `375px`, `768px`, and `1280px+`.
3. Verify Chat Viewer: masked JID + `Show ID` toggle, date separators, inline offline/error alert, `@hermes`/`@davinci` passthrough.
4. Verify Routing & Privileges tab: Silent-by-Default banner, group quick-pick, enabled toggle, capability matrix with boolean overrides, unsaved-changes pill, live Dispatch Queue, Hermes Gateway indicator.
5. Verify a11y: Drawer `Tab`/`Shift+Tab` focus trap (known S-101 Critic item), `Escape` handling, `:focus-visible`, ARIA roles/labels, zero console errors, zero horizontal overflow across all 3 viewports.
