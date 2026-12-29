# MOVE WhatsApp Bridge — Design System (`DESIGN.md`)

**Surface Mode:** Operate (dense, scannable sidecar & desktop command center)  
**Privacy Tier:** `tier-0-public` (zero raw phone numbers, emails, JIDs, or credentials in docs or defaults)  
**Accessibility Target:** WCAG 2.2 AA

## 1. Design Principles

1. **Branded outer frame, WhatsApp-style inner chatbox** — outer chrome (3px Copper top bar, monogram, header, drawer, controls) defaults to MOVE v2.1 Charcoal/Stone/Copper/Cyan (`apps/sync-tower-mvp/tokens.json`) and supports local runtime overrides via `${WHATSAPP_BRIDGE_DATA_DIR}/brand.json` or `WHATSAPP_BRIDGE_BRAND_CONFIG` (zero Tier-1 personal strings hardcoded in `tier-0-public` Git). Inside the frame, the message stream keeps a clean WhatsApp-style canvas and subtle green outgoing bubbles.
2. **Operate-first density** — maximize live chat & execution stream height (~80%+ viewport), keep status/errors inline and compact.
3. **Privacy by default** — mask raw WhatsApp phone JIDs by default with an explicit reveal toggle; never hardcode local host paths or credentials.
4. **Zero-trust visibility** — make silent-by-default routing policies, per-group domain/folder hints, group-scoped trusted senders, read-receipt & check-in toggles, and unsaved state immediately legible.

## 2. Color Tokens

All UI components consume CSS custom properties defined in `:root` (dark default) and overridden in `@media (prefers-color-scheme: light)`.

| Token | Dark Value | Light Value | Usage |
| :--- | :--- | :--- | :--- |
| `--app-bg` | `#0b141a` | `#f0f2f5` | Root viewport background |
| `--panel-bg` | `#111b21` | `#ffffff` | Drawer, banners, footer, cards |
| `--wa-header` | `#202c33` | `#008069` | Top app bar |
| `--wa-subheader` | `#182229` | `#f8fafc` | Chat switcher bar |
| `--wa-canvas` | `#0b141a` | `#efeae2` | Message stream backdrop |
| `--bubble-out` | `#005c4b` | `#d9fdd3` | Outgoing user bubble |
| `--bubble-in` | `#202c33` | `#ffffff` | Incoming contact bubble |
| `--bubble-agy` | `#182635` | `#eff6ff` | `AGY Agent` reply bubble |
| `--exec-bg` | `#16212c` | `#ffffff` | Inline execution card |
| `--compose-bg` | `#202c33` | `#f0f2f5` | Composer & quick-chips bar |
| `--input-bg` | `#2a3942` | `#ffffff` | Inputs, selects, chips |
| `--border` | `rgba(134,150,160,0.22)` | `rgba(17,27,33,0.14)` | Standard hairlines |
| `--border-strong` | `rgba(134,150,160,0.42)` | `rgba(17,27,33,0.28)` | Active/hover borders |
| `--text` | `#e9edef` | `#111b21` | Primary text |
| `--muted` | `#94a3ad` | `#526069` | Secondary labels & metadata |
| `--accent` | `#00a884` | `#008069` | Primary actions, active tabs |
| `--agy-accent` | `#93c5fd` | `#1d4ed8` | AGY agent headers & links |
| `--warn` | `#f59e0b` | `#b45309` | Stale queue, unsaved changes |
| `--danger` | `#ef4444` | `#b91c1c` | Offline errors, unlink, validation |
| `--status-ok` | `#22c55e` | `#15803d` | Connected & completed states |
| `--focus-ring` | `#5eead4` | `#0f766e` | `:focus-visible` outline |

## 3. Typography & Spacing

- **Font stack:** `Segoe UI, system-ui, -apple-system, Roboto, sans-serif`
- **Mono stack:** `ui-monospace, SFMono-Regular, Menlo, Consolas, monospace`
- **Base scale:** `13px` body / `12px` controls / `11px` badges & metadata / `10.5px` timestamps & footer
- **Numeric alignment:** `font-variant-numeric: tabular-nums` on diagnostics counts and timestamps.
- **Spacing rhythm:** `4px` micro gaps, `8px` control padding/gaps, `12px`–`16px` drawer/panel padding.

## 4. Layout & Responsiveness

- **Narrow sidecar / mobile (`<= 640px`, tested down to `375px`):** Settings Drawer opens as a full-width slide-over covering the pane below the top bar.
- **Desktop (`> 640px`, tested at `1280px+`):** Settings Drawer docks on the right (`width: 100%; max-width: 640px`) so routing tables, capability badges, and the live dispatch queue have room to breathe.

## 5. Key Components

- **Compact Header (`>=32px` targets):** Connection status dot, title, Settings, Reconnect, and Expand icon buttons with `aria-label`.
- **Chat Switcher Subbar:** Human-readable chat dropdown, masked type label (`Self / Notes`, `Direct`, `Group`), and `Show ID` / `Hide ID` toggle.
- **Conditional Banners:** Offline/API error banner (`role="alert"`), QR pairing card, and stale offline command banner.
- **Timeline Stream (`#waStream`):** Chronological date separators (`Today`, `Yesterday`, formatted date), origin pills (`IDE`, `Mobile`, `AGY`), `AGY Agent` reply header, and inline execution status cards.
- **Compose Area:** Trigger pill, quick-action chips bar (`#chipsBar`), inline autocomplete popover (`#acPopover`), non-blocking toast (`#composeToast`) instead of `alert()`, and send button.
- **Settings Drawer (`role="dialog"`):** Three ARIA tabs (`Command Triggers`, `Routing & Privileges`, `About / Diagnostics`):
  - **Routing & Privileges:** Silent-by-default banner, Group -> Project routes (with quick-pick `<select>` from `/api/chats?onlyGroups=true` + manual input fallback + enabled toggle), People & Privileges with compact Capability Matrix badges (`Reply`, `Read`, `@hermes`, `@agy`, `@davinci`), unsaved-changes indicator pill, inline validation, and Live Dispatch Queue view with Hermes Gateway status indicator.

## 6. Accessibility Checklist (WCAG 2.2 AA)

- `:focus-visible` ring on all interactive controls (`button`, `input`, `select`, tabs).
- `@media (prefers-reduced-motion: reduce)` disables transitions/animations.
- `aria-label` on icon buttons; `role="dialog"`, `aria-modal="true"`, `aria-label` on Settings Drawer.
- `role="tablist"`, `role="tab"`, `aria-selected`, `aria-controls`, and `role="tabpanel"` on drawer tabs.
- `Escape` closes autocomplete popover first, then Settings Drawer.
- Touch/click targets `>=32px` in the header bar; clean row spacing inside drawers.
