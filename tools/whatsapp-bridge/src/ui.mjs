/**
 * MOVE WhatsApp Bridge — Full-Viewport Sidecar Command Center UI
 * SPDX-License-Identifier: MIT
 *
 * Operate-mode command center following DESIGN.md:
 * - Semantic CSS tokens (dark default + prefers-color-scheme: light)
 * - WCAG 2.2 AA accessibility (focus-visible, reduced motion, ARIA dialog/tabs, Escape handling)
 * - Privacy-by-default chat viewer (masked JID with reveal toggle, date separators, origin pills)
 * - Inline offline/error banners and send toast (no alert())
 * - Zero-trust Routing & Privileges drawer with group quick-pick, capability matrix,
 *   unsaved-changes indicator, inline validation, and live dispatch queue
 *
 * Credits & Attribution:
 * - QR rendering powered by node-qrcode (MIT); protocol by @whiskeysockets/baileys (MIT); MCP by @modelcontextprotocol/sdk (MIT).
 * - Bridge pattern inspired by Nous Research's hermes-agent (MIT). Not affiliated with WhatsApp LLC or Meta Platforms, Inc.
 */
export function renderDashboardHtml({ uiToken, standaloneUrl = "http://127.0.0.1:3847", brand = {} }) {
  const escHtml = (v) =>
    String(v ?? "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  const appTitle = brand.appTitle || "MOVE WhatsApp Bridge";
  const monogram = (brand.monogram || "M").slice(0, 3);
  const headerBg = brand.headerBg || "#16181A";
  const headerText = brand.headerText || "#F4F1EA";
  const topBarColor = brand.topBarColor || "#A85D28";
  const accent = brand.accent || "#C4753E";
  const accentSoft = brand.accentSoft || "rgba(196, 117, 62, 0.16)";
  const systemAccent = brand.systemAccent || "#22D3EE";
  const fontDisplay = brand.fontDisplay || '"Cormorant Garamond Variable", Georgia, serif';
  const fontSans = brand.fontSans || '"Inter Variable", "Segoe UI", system-ui, -apple-system, sans-serif';
  const fontMono = brand.fontMono || '"JetBrains Mono Variable", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
  return `<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>${escHtml(appTitle)}</title>
  <link rel="icon" type="image/svg+xml" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%2316181A'/%3E%3Ccircle cx='16' cy='16' r='10' fill='none' stroke='%23C4753E' stroke-width='3'/%3E%3C/svg%3E">
  <style>
    :root {
      color-scheme: light dark;
      --app-bg: #16181A;
      --panel-bg: #1E2022;
      --panel-elevated: #252525;
      --wa-header: ${headerBg};
      --wa-subheader: #1E2022;
      --wa-header-text: ${headerText};
      --brand-topbar: ${topBarColor};
      --brand-copper: ${accent};
      --brand-cyan: ${systemAccent};
      --wa-canvas: #0b141a;
      --bubble-out: #005c4b;
      --bubble-out-text: #e9edef;
      --bubble-in: #202c33;
      --bubble-in-text: #e9edef;
      --bubble-agy: #182635;
      --bubble-agy-border: #60a5fa;
      --agy-accent: #93c5fd;
      --sender-accent: #67e8f9;
      --tick-color: #7dd3fc;
      --exec-bg: #16212c;
      --exec-border: rgba(34, 211, 238, 0.38);
      --compose-bg: #1E2022;
      --input-bg: #252525;
      --border: #3B3834;
      --border-strong: #57524B;
      --overlay-bg: rgba(0, 0, 0, 0.56);
      --hover-surface: rgba(255, 255, 255, 0.09);
      --hover-surface-strong: rgba(255, 255, 255, 0.16);
      --subtle-tint: rgba(190, 185, 176, 0.12);
      --text: #F4F1EA;
      --text-on-accent: #ffffff;
      --muted: #BEB9B0;
      --accent: ${accent};
      --accent-soft: ${accentSoft};
      --status-ok: ${systemAccent};
      --status-ok-soft: rgba(34, 211, 238, 0.14);
      --warn: #D98A4E;
      --warn-soft: rgba(217, 138, 78, 0.14);
      --warn-border: rgba(217, 138, 78, 0.42);
      --danger: #E06C5A;
      --danger-soft: rgba(224, 108, 90, 0.14);
      --danger-border: rgba(224, 108, 90, 0.48);
      --focus-ring: ${systemAccent};
      --qr-surface: #ffffff;
      --shadow-drawer: -8px 0 28px rgba(0, 0, 0, 0.42);
      --shadow-popover: 0 -4px 16px rgba(0, 0, 0, 0.32);
      --font-display: ${fontDisplay};
      --font-sans: ${fontSans};
      --font-mono: ${fontMono};
    }
    .app-frame { border-top: 3px solid var(--brand-topbar); }
    .brand-monogram {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 24px;
      height: 24px;
      border-radius: 999px;
      border: 1.5px solid var(--brand-copper);
      background: var(--accent-soft);
      color: var(--wa-header-text);
      font-family: var(--font-display);
      font-weight: 600;
      font-size: 13px;
      line-height: 1;
      flex-shrink: 0;
    }
    .route-meta-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      margin-top: 3px;
    }
    .route-pill {
      font-size: 10px;
      padding: 1px 6px;
      border-radius: 999px;
      border: 1px solid var(--border-strong);
      color: var(--muted);
      background: var(--subtle-tint);
      font-family: var(--font-mono);
    }
    .route-pill.on {
      border-color: var(--brand-cyan);
      color: var(--brand-cyan);
      background: var(--status-ok-soft);
    }
    .route-checks {
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
      margin: 4px 0 6px;
      font-size: 11px;
      color: var(--muted);
    }
    .route-checks label {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      cursor: pointer;
    }

    @media (prefers-color-scheme: light) {
      :root {
        --app-bg: #f0f2f5;
        --panel-bg: #ffffff;
        --panel-elevated: #f8fafc;
        --wa-header: ${headerBg};
        --wa-subheader: #f8fafc;
        --wa-header-text: ${headerText};
        --wa-canvas: #efeae2;
        --bubble-out: #d9fdd3;
        --bubble-out-text: #111b21;
        --bubble-in: #ffffff;
        --bubble-in-text: #111b21;
        --bubble-agy: #eff6ff;
        --bubble-agy-border: #2563eb;
        --agy-accent: #1d4ed8;
        --sender-accent: #0e7490;
        --tick-color: #0284c7;
        --exec-bg: #ffffff;
        --exec-border: rgba(37, 99, 235, 0.4);
        --compose-bg: #f0f2f5;
        --input-bg: #ffffff;
        --border: rgba(17, 27, 33, 0.14);
        --border-strong: rgba(17, 27, 33, 0.28);
        --overlay-bg: rgba(17, 27, 33, 0.38);
        --hover-surface: rgba(0, 0, 0, 0.06);
        --hover-surface-strong: rgba(0, 0, 0, 0.12);
        --subtle-tint: rgba(17, 27, 33, 0.08);
        --text: #111b21;
        --text-on-accent: #ffffff;
        --muted: #526069;
        --accent: #008069;
        --accent-soft: rgba(0, 128, 105, 0.12);
        --status-ok: #15803d;
        --status-ok-soft: rgba(21, 128, 61, 0.1);
        --warn: #b45309;
        --warn-soft: rgba(217, 119, 6, 0.12);
        --warn-border: rgba(180, 83, 9, 0.38);
        --danger: #b91c1c;
        --danger-soft: rgba(185, 28, 28, 0.1);
        --danger-border: rgba(185, 28, 28, 0.4);
        --focus-ring: #0f766e;
        --shadow-drawer: -8px 0 24px rgba(17, 27, 33, 0.18);
        --shadow-popover: 0 -4px 14px rgba(17, 27, 33, 0.14);
      }
    }

    *, *::before, *::after { box-sizing: border-box; }

    html, body {
      margin: 0;
      padding: 0;
      height: 100vh;
      overflow: hidden;
      font-family: var(--font-sans);
      font-size: 13px;
      line-height: 1.4;
      background: var(--app-bg);
      color: var(--text);
    }

    button:focus-visible,
    input:focus-visible,
    select:focus-visible,
    [tabindex]:focus-visible {
      outline: 2px solid var(--focus-ring);
      outline-offset: 2px;
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
      }
    }

    .app-frame {
      display: flex;
      flex-direction: column;
      height: 100vh;
      width: 100%;
      position: relative;
    }

    /* 1. Compact Header */
    .topbar {
      background: var(--wa-header);
      color: var(--wa-header-text);
      padding: 6px 10px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-shrink: 0;
      border-bottom: 1px solid var(--border);
    }
    .brand {
      display: flex;
      align-items: center;
      gap: 8px;
      font-weight: 700;
      font-size: 13.5px;
      min-width: 0;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }
    .dot {
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: var(--muted);
      flex-shrink: 0;
    }
    .dot.connected { background: var(--status-ok); }
    .dot.qr { background: var(--warn); }
    .dot.disconnected { background: var(--danger); }

    .icon-actions { display: flex; align-items: center; gap: 4px; flex-shrink: 0; }
    .icon-btn {
      background: rgba(255, 255, 255, 0.12);
      color: var(--wa-header-text);
      border: 1px solid rgba(255, 255, 255, 0.18);
      border-radius: 6px;
      width: 32px;
      height: 32px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      font-size: 14px;
      padding: 0;
      transition: background 120ms ease;
    }
    .icon-btn:hover { background: rgba(255, 255, 255, 0.22); }

    /* 2. Subheader: Privacy-friendly Chat Switcher + Status */
    .subbar {
      background: var(--wa-subheader);
      border-bottom: 1px solid var(--border);
      padding: 5px 10px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-shrink: 0;
      flex-wrap: nowrap;
    }
    .chat-select-group {
      display: flex;
      align-items: center;
      gap: 6px;
      min-width: 0;
      flex: 1;
    }
    select#chatSelect {
      background: var(--input-bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 6px;
      padding: 4px 6px;
      font: inherit;
      font-weight: 600;
      font-size: 12px;
      max-width: 190px;
      min-width: 0;
    }
    select#chatSelect option { background: var(--panel-bg); color: var(--text); }
    .jid-meta {
      display: inline-flex;
      align-items: center;
      gap: 4px;
      min-width: 0;
    }
    .jid-sub {
      font-size: 11px;
      color: var(--muted);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      max-width: 180px;
    }
    .jid-sub.revealed { font-family: var(--font-mono); font-size: 10.5px; }
    .link-btn {
      background: transparent;
      border: 1px solid var(--border);
      color: var(--muted);
      border-radius: 4px;
      padding: 1px 5px;
      font-size: 10.5px;
      cursor: pointer;
      white-space: nowrap;
      flex-shrink: 0;
    }
    .link-btn:hover { color: var(--text); border-color: var(--border-strong); }
    .conn-label {
      font-size: 11px;
      font-weight: 600;
      color: var(--muted);
      white-space: nowrap;
      flex-shrink: 0;
    }
    .conn-label.ok { color: var(--status-ok); }
    .conn-label.warn { color: var(--warn); }
    .conn-label.err { color: var(--danger); }

    /* Conditional Banners */
    .offline-banner {
      background: var(--danger-soft);
      border-bottom: 1px solid var(--danger-border);
      color: var(--danger);
      padding: 6px 10px;
      font-size: 11.5px;
      font-weight: 600;
      display: none;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-shrink: 0;
    }
    .qr-banner {
      padding: 12px;
      text-align: center;
      background: var(--panel-bg);
      border-bottom: 1px solid var(--border);
      flex-shrink: 0;
    }
    .qr-box {
      background: var(--qr-surface);
      padding: 8px;
      border-radius: 8px;
      border: 1px solid var(--border);
      width: 172px;
      height: 172px;
      margin: 6px auto;
      display: flex;
      align-items: center;
      justify-content: center;
    }
    .qr-box svg { width: 100%; height: 100%; display: block; }

    .stale-bar {
      background: var(--warn-soft);
      border-bottom: 1px solid var(--warn-border);
      padding: 6px 10px;
      font-size: 11.5px;
      display: none;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-shrink: 0;
    }

    /* 3. Main Chat & Execution Stream */
    .wa-stream {
      flex: 1;
      min-height: 0;
      overflow-y: auto;
      padding: 10px;
      background-color: var(--wa-canvas);
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .date-sep {
      align-self: center;
      background: var(--panel-bg);
      color: var(--muted);
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 2px 10px;
      font-size: 10.5px;
      font-weight: 600;
      margin: 6px 0 2px;
    }
    .empty-chat {
      margin: auto;
      text-align: center;
      color: var(--muted);
      max-width: 280px;
      font-size: 12px;
      background: var(--panel-bg);
      padding: 14px 16px;
      border-radius: 8px;
      border: 1px solid var(--border);
    }
    .msg-row { display: flex; width: 100%; }
    .msg-row.out { justify-content: flex-end; }
    .msg-row.in, .msg-row.agy, .msg-row.exec { justify-content: flex-start; }

    .bubble {
      max-width: 85%;
      padding: 6px 10px 5px;
      border-radius: 8px;
      border: 1px solid var(--border);
      word-wrap: break-word;
      overflow-wrap: anywhere;
      white-space: pre-wrap;
    }
    .msg-row.out .bubble {
      background: var(--bubble-out);
      color: var(--bubble-out-text);
      border-top-right-radius: 2px;
    }
    .msg-row.in .bubble {
      background: var(--bubble-in);
      color: var(--bubble-in-text);
      border-top-left-radius: 2px;
    }
    .msg-row.agy .bubble {
      background: var(--bubble-agy);
      color: var(--bubble-in-text);
      border-color: var(--exec-border);
      border-left: 3px solid var(--bubble-agy-border);
      border-top-left-radius: 2px;
    }
    .exec-card {
      width: 92%;
      max-width: 620px;
      background: var(--exec-bg);
      border: 1px solid var(--exec-border);
      border-left: 3px solid var(--bubble-agy-border);
      border-radius: 8px;
      padding: 7px 10px;
      font-size: 12px;
    }
    .exec-card.completed { border-left-color: var(--status-ok); }
    .exec-card.error { border-left-color: var(--danger); }
    .exec-title {
      font-size: 11px;
      font-weight: 700;
      color: var(--agy-accent);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      margin-bottom: 3px;
      font-variant-numeric: tabular-nums;
    }
    .exec-card.completed .exec-title { color: var(--status-ok); }
    .exec-card.error .exec-title { color: var(--danger); }

    .agy-header {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 11px;
      font-weight: 700;
      color: var(--agy-accent);
      padding-bottom: 4px;
      margin-bottom: 5px;
      border-bottom: 1px solid var(--exec-border);
    }
    .agy-header svg { width: 13px; height: 13px; flex-shrink: 0; }
    .sender-name {
      font-size: 11px;
      font-weight: 700;
      color: var(--sender-accent);
      margin-bottom: 2px;
    }
    .origin-pill {
      display: inline-block;
      font-size: 9.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      padding: 0 5px;
      border-radius: 4px;
      border: 1px solid var(--border);
      background: var(--subtle-tint);
      color: var(--muted);
      margin-right: 4px;
      vertical-align: middle;
    }
    .origin-pill.agy { color: var(--agy-accent); border-color: var(--exec-border); }
    .origin-pill.ide { color: var(--accent); border-color: var(--accent-soft); }
    .cmd-chip {
      display: inline-block;
      padding: 0 5px;
      border-radius: 4px;
      font-weight: 700;
      font-size: 11px;
      background: var(--subtle-tint);
      border: 1px solid var(--border);
      margin-right: 4px;
    }
    .quote-box {
      border-left: 3px solid var(--accent);
      background: var(--subtle-tint);
      padding: 3px 6px;
      border-radius: 4px;
      font-size: 11px;
      color: var(--muted);
      margin-bottom: 4px;
    }
    .att-tag {
      display: inline-block;
      font-size: 11px;
      padding: 2px 6px;
      border-radius: 4px;
      background: var(--subtle-tint);
      border: 1px solid var(--border);
      margin-bottom: 4px;
    }
    .msg-meta {
      display: flex;
      justify-content: flex-end;
      align-items: center;
      gap: 4px;
      font-size: 10px;
      color: var(--muted);
      margin-top: 3px;
      font-variant-numeric: tabular-nums;
    }
    .ticks { color: var(--tick-color); font-weight: 700; letter-spacing: -2px; margin-right: 2px; }

    /* 4. Dismissible Last Triggered Pill */
    .trigger-pill {
      background: var(--panel-bg);
      border-top: 1px solid var(--border);
      padding: 4px 10px;
      font-size: 11px;
      color: var(--muted);
      display: none;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      flex-shrink: 0;
    }
    .trigger-pill b { color: var(--text); }
    .trigger-pill .txt {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
      flex: 1;
    }
    .dismiss-x {
      background: none;
      border: none;
      color: var(--muted);
      cursor: pointer;
      font-size: 15px;
      line-height: 1;
      min-width: 24px;
      min-height: 24px;
      border-radius: 4px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 0;
    }
    .dismiss-x:hover { color: var(--text); background: var(--hover-surface); }

    /* 5. Quick-Action Prompt Chips */
    .chips-bar {
      background: var(--compose-bg);
      border-top: 1px solid var(--border);
      padding: 5px 8px 3px;
      display: flex;
      align-items: center;
      gap: 5px;
      overflow-x: auto;
      flex-shrink: 0;
    }
    .prompt-chip {
      background: var(--input-bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 3px 10px;
      font-size: 11px;
      font-weight: 600;
      cursor: pointer;
      white-space: nowrap;
      transition: border-color 120ms ease;
    }
    .prompt-chip:hover { border-color: var(--accent); }

    /* Inline Compose Toast */
    .compose-toast {
      display: none;
      padding: 4px 10px;
      font-size: 11px;
      font-weight: 600;
      border-top: 1px solid var(--danger-border);
      background: var(--danger-soft);
      color: var(--danger);
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      flex-shrink: 0;
    }
    .compose-toast.ok {
      border-top-color: var(--accent);
      background: var(--accent-soft);
      color: var(--accent);
    }

    /* 6. Compose Bar + Autocomplete Popover */
    .compose-wrap {
      position: relative;
      background: var(--compose-bg);
      padding: 5px 8px 7px;
      display: flex;
      align-items: center;
      gap: 7px;
      flex-shrink: 0;
    }
    .ac-popover {
      position: absolute;
      bottom: 100%;
      left: 10px;
      right: 52px;
      background: var(--panel-bg);
      border: 1px solid var(--border-strong);
      border-radius: 8px;
      box-shadow: var(--shadow-popover);
      max-height: 170px;
      overflow-y: auto;
      z-index: 20;
      display: none;
    }
    .ac-item {
      padding: 7px 10px;
      font-size: 12px;
      cursor: pointer;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      border-bottom: 1px solid var(--border);
    }
    .ac-item:last-child { border-bottom: none; }
    .ac-item:hover, .ac-item.active { background: var(--accent-soft); }
    .compose-wrap input {
      flex: 1;
      min-width: 0;
      background: var(--input-bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 18px;
      padding: 7px 12px;
      font: inherit;
    }
    .wa-send-btn {
      width: 34px;
      height: 34px;
      border-radius: 50%;
      border: none;
      background: var(--accent);
      color: var(--text-on-accent);
      display: inline-flex;
      align-items: center;
      justify-content: center;
      cursor: pointer;
      flex-shrink: 0;
    }
    .wa-send-btn:disabled { opacity: 0.55; cursor: not-allowed; }

    /* 7. Footer Bar */
    .footer-bar {
      background: var(--panel-bg);
      border-top: 1px solid var(--border);
      padding: 4px 10px;
      font-size: 10.5px;
      color: var(--muted);
      display: flex;
      justify-content: space-between;
      align-items: center;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      flex-shrink: 0;
      font-variant-numeric: tabular-nums;
    }

    /* Responsive Settings Drawer */
    .drawer-backdrop {
      position: absolute;
      inset: 45px 0 0 0;
      background: var(--overlay-bg);
      z-index: 30;
      display: none;
      justify-content: flex-end;
    }
    .drawer-backdrop.open { display: flex; }
    .drawer {
      background: var(--panel-bg);
      width: 100%;
      height: 100%;
      overflow-y: auto;
      padding: 12px 14px 18px;
      border-left: 1px solid var(--border);
      box-shadow: var(--shadow-drawer);
    }
    @media (min-width: 641px) {
      .drawer { max-width: 640px; }
    }

    .drawer-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 8px;
      padding-bottom: 8px;
      border-bottom: 1px solid var(--border);
      margin-bottom: 12px;
    }
    .tabs {
      display: flex;
      gap: 5px;
      flex-wrap: wrap;
    }
    .tab-btn {
      background: transparent;
      border: 1px solid var(--border);
      color: var(--muted);
      border-radius: 6px;
      padding: 5px 10px;
      font: inherit;
      font-size: 11.5px;
      font-weight: 600;
      cursor: pointer;
    }
    .tab-btn:hover { color: var(--text); border-color: var(--border-strong); }
    .tab-btn.active {
      background: var(--accent);
      color: var(--text-on-accent);
      border-color: var(--accent);
    }

    .sec-title {
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--muted);
      margin: 14px 0 6px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }
    label.field-lbl { display: block; font-size: 11.5px; font-weight: 600; margin-bottom: 3px; }
    .subtext { font-size: 11px; color: var(--muted); margin-bottom: 6px; }
    .check-row {
      display: flex;
      align-items: flex-start;
      gap: 8px;
      margin-bottom: 10px;
      cursor: pointer;
    }
    .check-row input { margin-top: 2px; }
    input.cfg-input, select.cfg-input {
      width: 100%;
      padding: 6px 8px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--input-bg);
      color: var(--text);
      font: inherit;
      font-size: 12px;
      margin-bottom: 8px;
    }
    .btn {
      font: inherit;
      font-weight: 600;
      font-size: 11.5px;
      padding: 5px 11px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: transparent;
      color: var(--text);
      cursor: pointer;
      white-space: nowrap;
    }
    .btn:hover { background: var(--hover-surface); border-color: var(--border-strong); }
    .btn.primary { background: var(--accent); color: var(--text-on-accent); border-color: var(--accent); }
    .btn.primary:hover { filter: brightness(1.06); }
    .btn.primary.unsaved {
      background: var(--warn);
      border-color: var(--warn);
      color: var(--text-on-accent);
    }
    .btn.danger { color: var(--danger); border-color: var(--danger-border); }
    .btn.danger.confirming { background: var(--danger); color: var(--text-on-accent); }
    .btn.sm { padding: 3px 8px; font-size: 11px; }

    /* Routing & Privileges Components */
    .silent-banner {
      background: var(--panel-elevated);
      border: 1px solid var(--warn-border);
      border-left: 3px solid var(--warn);
      border-radius: 6px;
      padding: 8px 10px;
      font-size: 11.5px;
      margin-bottom: 10px;
    }
    .silent-banner strong { color: var(--warn); }
    .route-row, .policy-row {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      gap: 8px;
      border: 1px solid var(--border);
      background: var(--panel-elevated);
      border-radius: 6px;
      padding: 7px 9px;
      margin-bottom: 5px;
      font-size: 11.5px;
    }
    .route-row.disabled { opacity: 0.62; }
    .route-main { min-width: 0; flex: 1; }
    .route-actions { display: flex; align-items: center; gap: 6px; flex-shrink: 0; }
    .form-grid-2 {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 6px;
      margin-bottom: 6px;
    }
    @media (max-width: 480px) {
      .form-grid-2 { grid-template-columns: 1fr; }
    }
    .inline-err {
      color: var(--danger);
      font-size: 11px;
      font-weight: 600;
      margin: 2px 0 8px;
      min-height: 15px;
    }
    .cap-badges {
      display: flex;
      flex-wrap: wrap;
      gap: 4px;
      margin-top: 4px;
    }
    .cap-badge {
      font-size: 10px;
      font-weight: 700;
      padding: 1px 6px;
      border-radius: 4px;
      border: 1px solid var(--border);
      color: var(--muted);
      background: transparent;
    }
    .cap-badge.on {
      color: var(--status-ok);
      border-color: var(--status-ok);
      background: var(--status-ok-soft);
    }
    .unsaved-pill {
      display: none;
      font-size: 10.5px;
      font-weight: 700;
      color: var(--warn);
      background: var(--warn-soft);
      border: 1px solid var(--warn-border);
      border-radius: 999px;
      padding: 2px 8px;
    }
    .unsaved-pill.show { display: inline-block; }

    /* Dispatch Queue */
    .gw-pill {
      font-size: 10.5px;
      font-weight: 600;
      padding: 2px 7px;
      border-radius: 999px;
      border: 1px solid var(--border);
      color: var(--muted);
    }
    .gw-pill.ok {
      color: var(--status-ok);
      border-color: var(--status-ok);
      background: var(--status-ok-soft);
    }
    .queue-item {
      border: 1px solid var(--border);
      background: var(--panel-elevated);
      border-radius: 6px;
      padding: 7px 9px;
      margin-bottom: 5px;
      font-size: 11.5px;
    }
    .queue-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 6px;
      margin-bottom: 3px;
      flex-wrap: wrap;
    }
    .target-badge {
      font-family: var(--font-mono);
      font-size: 10.5px;
      font-weight: 700;
      padding: 1px 6px;
      border-radius: 4px;
      border: 1px solid var(--exec-border);
      background: var(--bubble-agy);
      color: var(--agy-accent);
    }
    .status-chip {
      font-size: 10px;
      font-weight: 700;
      text-transform: uppercase;
      padding: 1px 6px;
      border-radius: 4px;
      border: 1px solid var(--border);
      color: var(--muted);
    }
    .status-chip.completed, .status-chip.done { color: var(--status-ok); border-color: var(--status-ok); }
    .status-chip.failed, .status-chip.error { color: var(--danger); border-color: var(--danger-border); }
    .status-chip.pending, .status-chip.queued { color: var(--warn); border-color: var(--warn-border); }

    .vault-link {
      color: var(--agy-accent);
      text-decoration: underline;
      cursor: pointer;
      font-family: var(--font-mono);
      font-size: 11.5px;
      background: none;
      border: none;
      padding: 0;
    }
    .vault-link:disabled { color: var(--muted); text-decoration: none; cursor: default; }
    .diag-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 6px;
      margin-bottom: 10px;
    }
    .diag-box {
      border: 1px solid var(--border);
      background: var(--panel-elevated);
      border-radius: 6px;
      padding: 8px 10px;
    }
    .diag-box .n { font-size: 16px; font-weight: 700; font-variant-numeric: tabular-nums; }
    .diag-box .l { font-size: 10.5px; color: var(--muted); }
    code {
      font-family: var(--font-mono);
      font-size: 11px;
      padding: 1px 4px;
      border-radius: 4px;
      background: var(--subtle-tint);
      word-break: break-all;
    }
    .save-row {
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      margin-top: 8px;
    }
  </style>
</head>
<body>
<div class="app-frame">

  <!-- 1. Compact Header -->
  <header class="topbar">
    <div class="brand">
      <span class="brand-monogram" aria-hidden="true">${escHtml(monogram)}</span>
      <span id="headerDot" class="dot" aria-hidden="true"></span>
      <span>${escHtml(appTitle)}</span>
    </div>
    <div class="icon-actions">
      <button id="btnSettings" class="icon-btn" type="button" title="Settings &amp; Routing" aria-label="Open Settings and Routing" aria-expanded="false" aria-controls="settingsDrawer">&#9881;</button>
      <button id="btnReconnect" class="icon-btn" type="button" title="Reconnect / Refresh" aria-label="Reconnect and refresh bridge">&#x21bb;</button>
      <button id="btnExpand" class="icon-btn" type="button" title="Open in Browser Tab" aria-label="Open dashboard in new browser tab">&#x2922;</button>
    </div>
  </header>

  <!-- 2. Human-Readable Chat Picker Subheader -->
  <div class="subbar">
    <div class="chat-select-group">
      <span aria-hidden="true">&#128172;</span>
      <select id="chatSelect" aria-label="Switch conversation" title="Switch conversation">
        <option value="">Self / Notes</option>
      </select>
      <div class="jid-meta">
        <span id="selectedJidLabel" class="jid-sub">Self / Notes</span>
        <button id="btnToggleJid" class="link-btn" type="button" style="display:none;" aria-label="Toggle raw chat identifier visibility">Show ID</button>
      </div>
    </div>
    <span id="connLabel" class="conn-label" role="status" aria-live="polite">Starting...</span>
  </div>

  <!-- Conditional Offline / API Error Banner -->
  <div id="offlineBanner" class="offline-banner" role="alert">
    <span id="offlineBannerText">Bridge API unreachable. Retrying automatically...</span>
    <button id="btnRetryStatus" class="btn sm danger" type="button">Retry</button>
  </div>

  <!-- Conditional QR Pairing Banner -->
  <div id="qrBanner" class="qr-banner" style="display:none;">
    <div style="font-weight:600; font-size:12px;">Scan QR to Link WhatsApp</div>
    <div id="qrBox" class="qr-box"></div>
    <div style="font-size:11px; color:var(--muted);">WhatsApp &rarr; <b>Linked Devices</b> &rarr; <b>Link a Device</b></div>
  </div>

  <!-- Conditional Stale Offline Catch-Up Queue Banner -->
  <div id="staleBar" class="stale-bar" role="region" aria-label="Stale offline command">
    <div id="staleText" style="overflow:hidden; text-overflow:ellipsis; white-space:nowrap;"></div>
    <div style="display:flex; gap:4px; flex-shrink:0;">
      <button id="btnRunStale" class="btn sm primary" type="button">Run Stale</button>
      <button id="btnDismissStale" class="btn sm" type="button">Dismiss</button>
    </div>
  </div>

  <!-- 3. Main Chat & Inline AGY Execution Stream -->
  <div id="waStream" class="wa-stream" role="log" aria-live="polite" aria-label="Message and execution timeline">
    <div class="empty-chat">
      Your WhatsApp messages and inline <b>AGY Execution</b> status cards appear here in order.<br><br>
      Send <code>@AGY ...</code> from your phone or below.
    </div>
  </div>

  <!-- 4. Dismissible 1-Line Last Triggered Pill -->
  <div id="lastTriggerPill" class="trigger-pill">
    <div id="lastTriggerText" class="txt"></div>
    <button id="btnDismissTrigger" class="dismiss-x" type="button" title="Dismiss" aria-label="Dismiss last triggered command">&times;</button>
  </div>

  <!-- 5. Quick-Action Prompt Chips -->
  <div id="chipsBar" class="chips-bar" role="toolbar" aria-label="Quick-action prompts"></div>

  <!-- Non-blocking Compose Toast -->
  <div id="composeToast" class="compose-toast" role="status" aria-live="polite">
    <span id="composeToastText"></span>
    <button id="btnDismissToast" class="dismiss-x" type="button" aria-label="Dismiss message">&times;</button>
  </div>

  <!-- 6. Compose Bar + Autocomplete Popover -->
  <div class="compose-wrap">
    <div id="acPopover" class="ac-popover" role="listbox" aria-label="Command suggestions"></div>
    <input type="text" id="inpCompose" aria-label="Compose message or command" placeholder="Type a message or @AGY instruction..." autocomplete="off">
    <button id="btnSend" class="wa-send-btn" type="button" title="Send" aria-label="Send message">
      <svg width="15" height="15" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
        <path d="M2.01 21L23 12 2.01 3 2 10l15 2-15 2z"/>
      </svg>
    </button>
  </div>

  <!-- 7. Single-Line Footer Bar -->
  <div id="footerBar" class="footer-bar">
    <span id="footerSummary">Waiting for WhatsApp link...</span>
  </div>

  <!-- Collapsible Responsive Settings Drawer -->
  <div id="drawerBackdrop" class="drawer-backdrop">
    <div id="settingsDrawer" class="drawer" role="dialog" aria-modal="true" aria-label="Bridge Settings" onclick="event.stopPropagation()">
      <div class="drawer-head">
        <div class="tabs" role="tablist" aria-label="Settings sections">
          <button id="tabBtnTriggers" class="tab-btn active" type="button" role="tab" aria-selected="true" aria-controls="tabTriggers">Command Triggers</button>
          <button id="tabBtnRouting" class="tab-btn" type="button" role="tab" aria-selected="false" aria-controls="tabRouting">Routing &amp; Privileges</button>
          <button id="tabBtnAbout" class="tab-btn" type="button" role="tab" aria-selected="false" aria-controls="tabAbout">About / Diagnostics</button>
        </div>
        <button id="btnCloseDrawer" class="dismiss-x" type="button" aria-label="Close settings drawer" style="font-size:20px;">&times;</button>
      </div>

      <!-- Tab 1: Command Triggers & Session -->
      <div id="tabTriggers" role="tabpanel" aria-labelledby="tabBtnTriggers">
        <label class="check-row">
          <input type="checkbox" id="chkInboxEnabled">
          <div>
            <div style="font-weight:600; font-size:12px;">Capture AGY commands</div>
            <div class="subtext" style="margin-bottom:0;">Ignores unconfigured prefixes outside the trigger list</div>
          </div>
        </label>

        <label class="check-row">
          <input type="checkbox" id="chkReplyThread">
          <div>
            <div style="font-weight:600; font-size:12px;">Reply in WhatsApp thread</div>
            <div class="subtext" style="margin-bottom:0;">Post concise <code>AGY Agent</code> summary back to WhatsApp chat</div>
          </div>
        </label>

        <label class="field-lbl" for="inpPrefixes">Trigger Prefixes</label>
        <input type="text" id="inpPrefixes" class="cfg-input" placeholder="@AGY, /AGY" title="Must appear at the start of the message">

        <label class="field-lbl" for="inpGroups">Allowed Chats</label>
        <input type="text" id="inpGroups" class="cfg-input" placeholder="All chats &amp; self-messages">

        <label class="field-lbl" for="inpTrusted">Trusted Sender Numbers</label>
        <input type="text" id="inpTrusted" class="cfg-input" placeholder="Self only (optional E.164 digits, comma-separated)">

        <label class="field-lbl" for="inpChips">Quick-Action Chips</label>
        <input type="text" id="inpChips" class="cfg-input" placeholder="@AGY /status, @AGY Sync Notion, @AGY Run /Scriba">

        <div style="margin-bottom:10px; font-size:11.5px;">
          <b>Output Vault:</b>
          <button id="vaultLink" class="vault-link" type="button" title="Open output vault folder" disabled>Not configured</button>
        </div>

        <div class="save-row" style="margin-bottom:12px;">
          <button id="btnSaveSettings" class="btn primary" type="button">Save Settings</button>
          <span id="saveMsg" role="status" aria-live="polite" style="font-size:11px; color:var(--muted);"></span>
        </div>

        <div class="sec-title">Session &amp; Local Sync</div>
        <div style="display:flex; align-items:center; justify-content:space-between; gap:8px; flex-wrap:wrap;">
          <span style="font-size:11px; color:var(--muted);">Two-step confirmation protects active session</span>
          <button id="btnLogout" class="btn danger" type="button">Unlink Session</button>
        </div>
      </div>

      <!-- Tab 2: Routing & Privileges -->
      <div id="tabRouting" role="tabpanel" aria-labelledby="tabBtnRouting" style="display:none;">
        <div class="silent-banner">
          <strong>Silent by Default (Zero-Trust):</strong> Unlisted senders and groups are strictly <b>Capture Only</b> &mdash; zero auto-replies and zero tool execution.
        </div>

        <div class="sec-title">
          <span>Group &rarr; Project Routes</span>
          <span id="routingUnsavedPill" class="unsaved-pill">Unsaved changes</span>
        </div>
        <div id="groupRoutesList" style="margin-bottom:8px;"></div>

        <label class="field-lbl" for="newRouteGroupSelect">Quick-pick Group</label>
        <select id="newRouteGroupSelect" class="cfg-input" aria-label="Select a synced WhatsApp group">
          <option value="">Choose a synced group (or type below)...</option>
        </select>

        <div class="form-grid-2">
          <input type="text" id="newRouteGroup" class="cfg-input" style="margin-bottom:0;" aria-label="Group name or JID" placeholder="Group name or JID">
          <input type="text" id="newRouteProject" class="cfg-input" style="margin-bottom:0;" aria-label="Project slug" placeholder="Project slug (e.g. ops-inbox)">
        </div>
        <div class="form-grid-2" style="margin-top:6px;">
          <input type="text" id="newRouteDomain" class="cfg-input" style="margin-bottom:0;" aria-label="Optional domain" placeholder="Domain (optional, e.g. ops)">
          <input type="text" id="newRouteFolder" class="cfg-input" style="margin-bottom:0;" aria-label="Optional project folder hint" placeholder="Project folder hint (optional)">
        </div>
        <input type="text" id="newRouteTarget" class="cfg-input" style="margin-top:6px;" aria-label="Optional inbox folder" placeholder="Optional inbox folder (blank = local project-inboxes/&lt;slug&gt;)">
        <input type="text" id="newRouteSenders" class="cfg-input" aria-label="Group-scoped trusted senders" placeholder="Trusted senders in THIS group only (comma-separated E.164)">
        <div class="route-checks">
          <label><input type="checkbox" id="newRouteMarkRead"> Mark read when processed</label>
          <label><input type="checkbox" id="newRouteCheckIn"> Subtle startup/shutdown check-in</label>
        </div>
        <div id="routeError" class="inline-err" role="alert"></div>
        <button id="btnAddGroupRoute" class="btn" type="button" style="margin-bottom:6px;">+ Add Group Route</button>

        <div class="sec-title">People &amp; Privileges</div>
        <div id="contactPoliciesList" style="margin-bottom:8px;"></div>

        <div class="form-grid-2">
          <input type="text" id="newPolicyPhone" class="cfg-input" style="margin-bottom:0;" aria-label="Sender identifier or E.164 digits" placeholder="Sender ID (E.164 digits)">
          <input type="text" id="newPolicyLabel" class="cfg-input" style="margin-bottom:0;" aria-label="Person label" placeholder="Label (e.g. Teammate)">
        </div>
        <div style="display:flex; gap:6px; align-items:center; flex-wrap:wrap;">
          <select id="newPolicyRole" class="cfg-input" style="margin-bottom:0; flex:1; min-width:180px;" aria-label="Role preset">
            <option value="capture_only_silent">Capture Only (Silent)</option>
            <option value="reply_allowed">Reply Allowed (No Tools)</option>
            <option value="read_fetch">Read / Fetch Only</option>
            <option value="full_command">Full Command (Owner)</option>
          </select>
          <button id="btnAddPolicy" class="btn" type="button">+ Add Person</button>
        </div>
        <div id="policyError" class="inline-err" role="alert"></div>

        <div class="save-row">
          <button id="btnSaveRouting" class="btn primary" type="button">Save Routing &amp; Privileges</button>
          <span id="routingSaveMsg" role="status" aria-live="polite" style="font-size:11px; color:var(--muted);"></span>
        </div>

        <div class="sec-title" style="margin-top:16px;">
          <span>Live Dispatch Queue</span>
          <span id="hermesGwBadge" class="gw-pill">Hermes: checking...</span>
        </div>
        <div id="hermesGwMeta" class="subtext" style="display:none;"></div>
        <div id="dispatchQueueList"></div>
      </div>

      <!-- Tab 3: About / Diagnostics -->
      <div id="tabAbout" role="tabpanel" aria-labelledby="tabBtnAbout" style="display:none;">
        <div class="diag-grid">
          <div class="diag-box"><div id="diagChats" class="n">0</div><div class="l">Synced Chats</div></div>
          <div class="diag-box"><div id="diagMessages" class="n">0</div><div class="l">Archived Messages</div></div>
          <div class="diag-box"><div id="diagMedia" class="n">0</div><div class="l">Shared Attachments</div></div>
          <div class="diag-box"><div id="diagSaved" class="n">0</div><div class="l">Saved Files on Disk</div></div>
        </div>
        <div style="font-size:11px; color:var(--muted); margin-bottom:10px;">
          <div><b>Session Status:</b> <code id="diagJid">Not linked</code></div>
          <div style="margin-top:4px;"><b>Media Archive:</b> <code id="diagMediaDir">Not configured</code></div>
          <div style="margin-top:4px;"><b>SQLite Store:</b> <code id="diagDbPath">Not configured</code></div>
        </div>
        <div class="sec-title">Credits &amp; Licenses</div>
        <div style="font-size:11px; color:var(--muted); line-height:1.45;">
          <b>MOVE WhatsApp Bridge</b> (MIT) &bull; Built on <code>@whiskeysockets/baileys</code> (MIT, WhiskeySockets &amp; contributors), <code>@modelcontextprotocol/sdk</code> (MIT), <code>node-qrcode</code> (MIT), <code>zod</code> (MIT), and <code>pino</code> (MIT). Bridge architecture inspired by Nous Research's <code>hermes-agent</code> (MIT).<br>
          <i>Disclaimer:</i> Independent MOVE Ecosystem tool; not affiliated with WhatsApp LLC or Meta Platforms, Inc.
        </div>
      </div>
    </div>
  </div>

</div>

<script>
  const UI_TOKEN = ${JSON.stringify(uiToken).replace(/</g, "\\u003c")};
  const STANDALONE_URL = ${JSON.stringify(standaloneUrl).replace(/</g, "\\u003c")};
  const AGY_BADGE_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.1" aria-hidden="true"><circle cx="12" cy="12" r="4.2" fill="currentColor" stroke="none"/><ellipse cx="12" cy="12" rx="10" ry="4.2" transform="rotate(-24 12 12)"/><path d="M19 4l.8 2.2L22 7l-2.2.8L19 10l-.8-2.2L16 7l2.2-.8z" fill="currentColor" stroke="none"/></svg>';

  const AUTOCOMPLETE_ITEMS = [
    { token: "@AGY ", desc: "Invoke Antigravity agent" },
    { token: "/AGY ", desc: "Invoke Antigravity slash trigger" },
    { token: "@hermes ", desc: "Route to 24/7 Hermes (allowlisted only)" },
    { token: "@davinci ", desc: "Route to DAVINCI triage/dispatch (allowlisted only)" },
    { token: "@AGY save this as an idea: ", desc: "Register spark in configured vault" },
    { token: "@AGY Run /Scriba ", desc: "Run Scriba documentation workflow" },
    { token: "@AGY /status", desc: "Check MOVE & sync bus status" }
  ];

  const ROLE_CAPABILITIES = {
    capture_only_silent: { reply: false, read: false, hermes: false, agy: false, davinci: false, label: "Capture Only" },
    reply_allowed: { reply: true, read: false, hermes: false, agy: false, davinci: false, label: "Reply Allowed" },
    read_fetch: { reply: true, read: true, hermes: false, agy: false, davinci: false, label: "Read / Fetch" },
    full_command: { reply: true, read: true, hermes: true, agy: true, davinci: true, label: "Full Command" }
  };

  let settingsLoaded = false;
  let selectedChatJid = "";
  let revealRawJid = false;
  let chatMetaMap = new Map();
  let lastRenderedSig = "";
  let dismissedTriggerId = "";
  let currentStaleId = "";
  let unlinkArmed = false;
  let unlinkTimer = null;
  let toastTimer = null;
  let routingDirty = false;
  let routingGroupRoutes = [];
  let routingContactPolicies = [];
  let lastDispatchQueue = [];
  let groupPickerLoaded = false;

  async function api(path, opts = {}) {
    const headers = Object.assign({ "X-Bridge-Token": UI_TOKEN, "Content-Type": "application/json" }, opts.headers || {});
    const res = await fetch(path, Object.assign({}, opts, { headers, cache: "no-store" }));
    const data = await res.json().catch(() => ({ ok: false, error: "HTTP " + res.status }));
    if (!res.ok && data.ok === undefined) {
      return Object.assign({ ok: false, error: data.error || ("HTTP " + res.status) }, data);
    }
    return data;
  }

  function esc(s) {
    return String(s ?? "").replace(/[&<>"']/g, c => ({ "&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;" }[c]));
  }

  function showToast(text, isOk = false) {
    const el = document.getElementById("composeToast");
    const txt = document.getElementById("composeToastText");
    txt.textContent = text;
    el.className = "compose-toast" + (isOk ? " ok" : "");
    el.style.display = "flex";
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.style.display = "none"; }, isOk ? 2600 : 5000);
  }

  function parseAgyMessage(rawText) {
    const t = String(rawText || "").trim();
    const m = /^(?:[\\u{1F300}-\\u{1FAFF}\\u2600-\\u27BF]\\s*)?(?:\\*?AGY\\s+Agent\\*?(?:\\r?\\n-{3,})?|\\*?from\\s+agy:\\*?)\\s*([\\s\\S]*)$/iu.exec(t);
    return m ? (m[1] || "") : null;
  }

  function formatUserBody(rawText) {
    const safe = esc(rawText || "");
    return safe.replace(/^(\\s*(?:@(?:AGY|hermes|davinci)|\\/(?:AGY|hermes|davinci)))(?=\\s|:|,|-|$)/i, '<span class="cmd-chip">$1</span>');
  }

  function formatClock(epochSec) {
    if (!epochSec) return "";
    return new Date(epochSec * 1000).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" });
  }

  function formatDateKey(epochSec) {
    if (!epochSec) return "";
    const d = new Date(epochSec * 1000);
    return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
  }

  function formatDateLabel(epochSec) {
    if (!epochSec) return "";
    const target = new Date(epochSec * 1000);
    const now = new Date();
    const todayKey = formatDateKey(Math.floor(now.getTime() / 1000));
    const yest = new Date(now.getFullYear(), now.getMonth(), now.getDate() - 1);
    const yestKey = formatDateKey(Math.floor(yest.getTime() / 1000));
    const key = formatDateKey(epochSec);
    if (key === todayKey) return "Today";
    if (key === yestKey) return "Yesterday";
    return target.toLocaleDateString([], { month: "short", day: "numeric", year: target.getFullYear() !== now.getFullYear() ? "numeric" : undefined });
  }

  function getChatTypeLabel(jid) {
    if (!jid) return "Self / Notes";
    const meta = chatMetaMap.get(jid);
    if (meta && meta.is_self) return "Self / Notes";
    if ((meta && meta.is_group) || String(jid).endsWith("@g.us")) return "Group";
    return "Direct";
  }

  function updateJidDisplay() {
    const lbl = document.getElementById("selectedJidLabel");
    const btn = document.getElementById("btnToggleJid");
    if (!selectedChatJid) {
      lbl.textContent = "Self / Notes";
      lbl.className = "jid-sub";
      btn.style.display = "none";
      return;
    }
    btn.style.display = "inline-block";
    if (revealRawJid) {
      lbl.textContent = selectedChatJid;
      lbl.className = "jid-sub revealed";
      btn.textContent = "Hide ID";
    } else {
      lbl.textContent = getChatTypeLabel(selectedChatJid);
      lbl.className = "jid-sub";
      btn.textContent = "Show ID";
    }
  }

  function renderChips(chips) {
    const bar = document.getElementById("chipsBar");
    const list = (chips && chips.length) ? chips : ["@AGY /status", "@AGY Sync Notion", "@AGY Run /Scriba"];
    bar.innerHTML = list.map(c => {
      const shortLabel = c.replace(/^@AGY\\s+/i, "");
      return '<button class="prompt-chip" type="button" data-prompt="' + esc(c) + '">' + esc(shortLabel) + '</button>';
    }).join("");
    bar.querySelectorAll(".prompt-chip").forEach(btn => {
      btn.addEventListener("click", () => {
        const inp = document.getElementById("inpCompose");
        inp.value = btn.dataset.prompt + (btn.dataset.prompt.endsWith(":") ? " " : "");
        inp.focus();
      });
    });
  }

  async function renderChatStream(forceScroll = false) {
    const stream = document.getElementById("waStream");
    if (!selectedChatJid) return;
    const data = await api("/api/messages?chatJid=" + encodeURIComponent(selectedChatJid) + "&limit=80");
    if (data.ok === false) return;
    const msgs = (data.messages || []).slice().reverse();
    const execs = data.executions || [];

    const timeline = [];
    for (const m of msgs) {
      timeline.push({ kind: "msg", ts: m.timestamp || 0, data: m });
    }
    for (const ex of execs) {
      timeline.push({ kind: "exec", ts: (ex.timestamp || 0) + 0.1, data: ex });
    }
    timeline.sort((a, b) => a.ts - b.ts);

    const sig = selectedChatJid + ":" + JSON.stringify(timeline.map(t =>
      t.kind === "msg" ? [t.data.id, t.data.text, t.data.origin] : [t.data.executionId, t.data.status, t.data.summary]
    ));
    if (!forceScroll && sig === lastRenderedSig) return;
    const nearBottom = stream.scrollHeight - stream.scrollTop - stream.clientHeight < 70;
    lastRenderedSig = sig;

    if (!timeline.length) {
      stream.innerHTML = '<div class="empty-chat">No messages in this thread yet.<br>Send <code>@AGY ...</code> from your phone or below.</div>';
      return;
    }

    let lastDateKey = "";
    const parts = [];

    for (const item of timeline) {
      const dateKey = formatDateKey(item.ts);
      if (dateKey && dateKey !== lastDateKey) {
        lastDateKey = dateKey;
        parts.push('<div class="date-sep">' + esc(formatDateLabel(item.ts)) + '</div>');
      }

      if (item.kind === "exec") {
        const ex = item.data;
        const stLabel =
          ex.status === "completed" ? "Completed (" + (ex.durationSec || 1) + "s)" :
          ex.status === "error" ? "Error" : "Running...";
        parts.push(
          '<div class="msg-row exec">' +
            '<div class="exec-card ' + esc(ex.status) + '">' +
              '<div class="exec-title"><span>AGY Execution &bull; ' + esc(stLabel) + '</span><span>' + esc(formatClock(ex.timestamp)) + '</span></div>' +
              '<div>' + esc(ex.summary || ex.instruction) + '</div>' +
            '</div>' +
          '</div>'
        );
        continue;
      }

      const m = item.data;
      const agyBody = parseAgyMessage(m.text);
      const isAgy = agyBody !== null;
      const rowClass = isAgy ? "agy" : (m.from_me ? "out" : "in");

      const quoteHtml = m.quoted_text
        ? '<div class="quote-box">' + esc(m.quoted_text.slice(0, 120)) + '</div>'
        : "";
      const attHtml = m.media_type
        ? '<div class="att-tag">&#128206; ' + esc(m.media_type) + (m.media_filename ? ": " + esc(m.media_filename) : "") + '</div>'
        : "";

      let headerHtml = "";
      let bodyHtml = "";

      if (isAgy) {
        headerHtml = '<div class="agy-header">' + AGY_BADGE_SVG + '<span>AGY Agent</span><span class="origin-pill agy">AGY</span></div>';
        bodyHtml = '<div>' + esc(agyBody) + '</div>';
      } else if (m.from_me) {
        const originLabel = m.origin === "ide" ? "IDE" : "Mobile";
        const originCls = m.origin === "ide" ? "ide" : "mobile";
        bodyHtml = '<div><span class="origin-pill ' + originCls + '">' + originLabel + '</span>' + formatUserBody(m.text || "") + '</div>';
      } else {
        const sender = m.sender_display || "Contact";
        headerHtml = '<div class="sender-name">' + esc(sender) + '</div>';
        bodyHtml = '<div>' + esc(m.text || "") + '</div>';
      }

      const ticks = (m.from_me && !isAgy) ? '<span class="ticks" aria-label="Sent">&#10003;&#10003;</span>' : "";
      parts.push(
        '<div class="msg-row ' + rowClass + '">' +
          '<div class="bubble">' +
            headerHtml +
            quoteHtml +
            attHtml +
            bodyHtml +
            '<div class="msg-meta"><span>' + esc(formatClock(m.timestamp)) + '</span>' + ticks + '</div>' +
          '</div>' +
        '</div>'
      );
    }

    stream.innerHTML = parts.join("");
    if (forceScroll || nearBottom) {
      stream.scrollTop = stream.scrollHeight;
    }
  }

  function updateChatSelect(chats, selfJid) {
    const sel = document.getElementById("chatSelect");
    const items = [...(chats || [])];
    if (selfJid && !items.some(c => c.jid === selfJid || c.is_self)) {
      items.unshift({ jid: selfJid, human_title: "Self / Notes", is_self: true, message_count: 0 });
    }
    chatMetaMap.clear();
    items.forEach(c => chatMetaMap.set(c.jid, c));

    if (!items.length) {
      sel.innerHTML = '<option value="">Self / Notes</option>';
      updateJidDisplay();
      return;
    }
    if (!selectedChatJid) {
      const selfItem = items.find(c => c.is_self) || items[0];
      selectedChatJid = selfItem.jid;
    }
    sel.innerHTML = items.map(c => {
      const title = c.human_title || c.display_name || getChatTypeLabel(c.jid);
      const selAttr = c.jid === selectedChatJid ? " selected" : "";
      return '<option value="' + esc(c.jid) + '"' + selAttr + '>' + esc(title) + '</option>';
    }).join("");

    updateJidDisplay();
  }

  function setOfflineBanner(show, msg) {
    const b = document.getElementById("offlineBanner");
    b.style.display = show ? "flex" : "none";
    if (msg) document.getElementById("offlineBannerText").textContent = msg;
  }

  async function refresh() {
    try {
      const data = await api("/api/status");
      if (!data || data.ok === false) {
        setOfflineBanner(true, (data && data.error) ? ("Bridge API error: " + data.error) : "Bridge API unavailable.");
        const connLbl = document.getElementById("connLabel");
        connLbl.textContent = "● Offline";
        connLbl.className = "conn-label err";
        document.getElementById("headerDot").className = "dot disconnected";
        return;
      }
      setOfflineBanner(false);

      const state = data.connectionState || "disconnected";
      const dotClass = state === "connected" ? "connected" : data.qrSvg ? "qr" : "disconnected";
      document.getElementById("headerDot").className = "dot " + dotClass;

      const connLbl = document.getElementById("connLabel");
      connLbl.textContent = state === "connected" ? "● Connected" : state === "awaiting_qr_scan" ? "● Scan QR" : "● " + state;
      connLbl.className = "conn-label" + (state === "connected" ? " ok" : data.qrSvg ? " warn" : " err");

      const qrBanner = document.getElementById("qrBanner");
      if (data.qrSvg && state !== "connected") {
        qrBanner.style.display = "block";
        document.getElementById("qrBox").innerHTML = data.qrSvg;
      } else {
        qrBanner.style.display = "none";
      }

      const stales = data.staleCommands || [];
      const staleBar = document.getElementById("staleBar");
      if (stales.length > 0) {
        currentStaleId = stales[0].staleId;
        staleBar.style.display = "flex";
        document.getElementById("staleText").innerHTML =
          '<b>Stale ' + esc(stales[0].prefixUsed) + '</b> (' + esc(stales[0].ageMinutes) + 'm old): "' + esc(stales[0].instruction) + '"';
      } else {
        staleBar.style.display = "none";
        currentStaleId = "";
      }

      const logs = data.inboxLogs || [];
      const pill = document.getElementById("lastTriggerPill");
      if (logs.length > 0 && logs[0].messageId !== dismissedTriggerId) {
        const latest = logs[0];
        const tStr = (latest.timestamp || "").slice(11, 19);
        pill.style.display = "flex";
        pill.dataset.msgId = latest.messageId || "";
        document.getElementById("lastTriggerText").innerHTML =
          '<b>Last Triggered</b> (' + esc(latest.prefixUsed || "@AGY") + ' &bull; ' + esc(tStr) + '): "' + esc(latest.instruction) + '"';
      } else if (!logs.length) {
        pill.style.display = "none";
      }

      const st = data.stats || {};
      document.getElementById("footerSummary").textContent = data.selfJid
        ? "Linked \u2022 " + (st.chats ?? 0) + " Chats \u2022 " + (st.messages ?? 0) + " Msgs"
        : "Not linked yet \u2022 WhatsApp > Linked Devices to scan QR";

      document.getElementById("diagChats").textContent = st.chats ?? 0;
      document.getElementById("diagMessages").textContent = st.messages ?? 0;
      document.getElementById("diagMedia").textContent = st.mediaMessages ?? 0;
      document.getElementById("diagSaved").textContent = st.downloadedFiles ?? 0;
      document.getElementById("diagJid").textContent = data.selfJid ? "Linked (hidden for privacy)" : "Not linked";
      document.getElementById("diagMediaDir").textContent = data.mediaDir || "Not configured";
      document.getElementById("diagDbPath").textContent = data.dbPath || "Not configured";

      if (!settingsLoaded && data.settings) {
        document.getElementById("chkInboxEnabled").checked = Boolean(data.settings.inboxEnabled);
        document.getElementById("chkReplyThread").checked = data.settings.replyInWhatsappThread !== false;
        document.getElementById("inpPrefixes").value = (data.settings.inboxPrefixes || ["@AGY", "/AGY"]).join(", ");
        document.getElementById("inpGroups").value = (data.settings.allowedGroupNames || []).join(", ");
        document.getElementById("inpTrusted").value = (data.settings.trustedSenders || []).join(", ");
        document.getElementById("inpChips").value = (data.settings.quickChips || []).join(", ");
        const vaultBtn = document.getElementById("vaultLink");
        const vaultPath = data.settings.seedVaultPath || "";
        vaultBtn.textContent = vaultPath || "Not configured";
        vaultBtn.disabled = !vaultPath;
        renderChips(data.settings.quickChips);
        settingsLoaded = true;
      }

      updateChatSelect(data.recentChats || [], data.selfJid);
      if (selectedChatJid) {
        await renderChatStream(false);
      }
    } catch {
      setOfflineBanner(true, "Bridge API unreachable. Retrying automatically...");
      const connLbl = document.getElementById("connLabel");
      connLbl.textContent = "● Offline";
      connLbl.className = "conn-label err";
      document.getElementById("headerDot").className = "dot disconnected";
    }
  }

  // Settings Drawer controls
  const drawerBackdrop = document.getElementById("drawerBackdrop");
  const btnSettings = document.getElementById("btnSettings");

  function openDrawer() {
    drawerBackdrop.classList.add("open");
    btnSettings.setAttribute("aria-expanded", "true");
    document.getElementById("tabBtnTriggers").focus();
  }

  function closeDrawer() {
    drawerBackdrop.classList.remove("open");
    btnSettings.setAttribute("aria-expanded", "false");
    btnSettings.focus();
  }

  btnSettings.addEventListener("click", () => {
    if (drawerBackdrop.classList.contains("open")) closeDrawer();
    else openDrawer();
  });
  document.getElementById("btnCloseDrawer").addEventListener("click", closeDrawer);
  drawerBackdrop.addEventListener("click", closeDrawer);

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      if (acPopover.style.display === "block") {
        acPopover.style.display = "none";
        return;
      }
      if (drawerBackdrop.classList.contains("open")) {
        e.preventDefault();
        closeDrawer();
      }
      return;
    }
    if (e.key === "Tab" && drawerBackdrop.classList.contains("open")) {
      const drawer = document.getElementById("settingsDrawer");
      if (!drawer) return;
      const focusable = Array.from(
        drawer.querySelectorAll(
          'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
        )
      ).filter((el) => !el.disabled && el.offsetParent !== null);
      if (focusable.length === 0) return;
      const first = focusable[0];
      const last = focusable[focusable.length - 1];
      if (e.shiftKey) {
        if (document.activeElement === first || !drawer.contains(document.activeElement)) {
          e.preventDefault();
          last.focus();
        }
      } else if (document.activeElement === last || !drawer.contains(document.activeElement)) {
        e.preventDefault();
        first.focus();
      }
    }
  });

  function setDrawerTab(tab) {
    ["Triggers", "Routing", "About"].forEach((name) => {
      const btn = document.getElementById("tabBtn" + name);
      const panel = document.getElementById("tab" + name);
      const active = name === tab;
      btn.classList.toggle("active", active);
      btn.setAttribute("aria-selected", active ? "true" : "false");
      panel.style.display = active ? "block" : "none";
    });
    if (tab === "Routing") {
      loadRoutingPanel();
      if (!groupPickerLoaded) loadGroupPicker();
    }
  }

  function setRoutingDirty(dirty) {
    routingDirty = Boolean(dirty);
    document.getElementById("routingUnsavedPill").classList.toggle("show", routingDirty);
    document.getElementById("btnSaveRouting").classList.toggle("unsaved", routingDirty);
  }

  function renderCapabilityBadges(policy) {
    const role = typeof policy === "string" ? policy : (policy && policy.role);
    const cap = ROLE_CAPABILITIES[role] || ROLE_CAPABILITIES.capture_only_silent;
    const p = policy && typeof policy === "object" ? policy : {};
    const items = [
      ["Reply", typeof p.replyAllowed === "boolean" ? p.replyAllowed : cap.reply],
      ["Read", typeof p.readFetch === "boolean" ? p.readFetch : cap.read],
      ["@hermes", typeof p.allowHermes === "boolean" ? p.allowHermes : cap.hermes],
      ["@agy", typeof p.allowAgy === "boolean" ? p.allowAgy : cap.agy],
      ["@davinci", typeof p.allowDavinci === "boolean" ? p.allowDavinci : cap.davinci]
    ];
    return '<div class="cap-badges">' + items.map(([lbl, on]) =>
      '<span class="cap-badge' + (on ? " on" : "") + '">' + esc(lbl) + '</span>'
    ).join("") + '</div>';
  }

  function renderRoutingLists() {
    const gEl = document.getElementById("groupRoutesList");
    if (routingGroupRoutes.length === 0) {
      gEl.innerHTML = '<div class="subtext">No mapped groups yet.</div>';
    } else {
      gEl.innerHTML = routingGroupRoutes.map((r, i) => {
        const enabled = r.enabled !== false;
        const label = r.groupName || r.groupJid || "Unnamed group";
        return (
          '<div class="route-row' + (enabled ? "" : " disabled") + '">' +
            '<div class="route-main">' +
              '<div><b>' + esc(label) + '</b> &rarr; <code>' + esc(r.projectSlug) + '</code></div>' +
              (r.dropTarget ? '<div class="subtext" style="margin:2px 0 0;">Folder: <code>' + esc(r.dropTarget) + '</code></div>' : "") +
              '<div class="route-meta-pills">' +
                (r.domain ? '<span class="route-pill">domain:' + esc(r.domain) + '</span>' : "") +
                (r.projectFolder ? '<span class="route-pill">hint:' + esc(r.projectFolder) + '</span>' : "") +
                (r.autoMarkRead ? '<span class="route-pill on">Mark read</span>' : "") +
                (r.checkInOnStart ? '<span class="route-pill on">Check-in</span>' : "") +
                (Array.isArray(r.trustedSenders) && r.trustedSenders.length > 0 ? '<span class="route-pill">' + r.trustedSenders.length + ' group sender(s)</span>' : "") +
              '</div>' +
            '</div>' +
            '<div class="route-actions">' +
              '<label style="display:inline-flex; align-items:center; gap:4px; font-size:10.5px; color:var(--muted); cursor:pointer;">' +
                '<input type="checkbox" data-toggle-route="' + i + '"' + (enabled ? " checked" : "") + ' aria-label="Enable route for ' + esc(label) + '">On' +
              '</label>' +
              '<button class="dismiss-x" type="button" data-del-route="' + i + '" title="Remove route" aria-label="Remove route for ' + esc(label) + '">&times;</button>' +
            '</div>' +
          '</div>'
        );
      }).join("");
      gEl.querySelectorAll("[data-toggle-route]").forEach((chk) => {
        chk.addEventListener("change", () => {
          const idx = Number(chk.dataset.toggleRoute);
          routingGroupRoutes[idx].enabled = chk.checked;
          setRoutingDirty(true);
          renderRoutingLists();
        });
      });
      gEl.querySelectorAll("[data-del-route]").forEach((btn) => {
        btn.addEventListener("click", () => {
          routingGroupRoutes.splice(Number(btn.dataset.delRoute), 1);
          setRoutingDirty(true);
          renderRoutingLists();
        });
      });
    }

    const pEl = document.getElementById("contactPoliciesList");
    if (routingContactPolicies.length === 0) {
      pEl.innerHTML = '<div class="subtext">No explicit contacts yet (self only).</div>';
    } else {
      pEl.innerHTML = routingContactPolicies.map((p, i) => {
        const name = p.label || p.id;
        const roleInfo = ROLE_CAPABILITIES[p.role] || ROLE_CAPABILITIES.capture_only_silent;
        return (
          '<div class="policy-row">' +
            '<div class="route-main">' +
              '<div><b>' + esc(name) + '</b> <span class="subtext">&middot; ' + esc(roleInfo.label) + '</span></div>' +
              renderCapabilityBadges(p) +
            '</div>' +
            '<div class="route-actions">' +
              '<button class="dismiss-x" type="button" data-del-policy="' + i + '" title="Remove policy" aria-label="Remove policy for ' + esc(name) + '">&times;</button>' +
            '</div>' +
          '</div>'
        );
      }).join("");
      pEl.querySelectorAll("[data-del-policy]").forEach((btn) => {
        btn.addEventListener("click", () => {
          routingContactPolicies.splice(Number(btn.dataset.delPolicy), 1);
          setRoutingDirty(true);
          renderRoutingLists();
        });
      });
    }
  }

  function renderDispatchQueue(res) {
    const gwBadge = document.getElementById("hermesGwBadge");
    const gwMeta = document.getElementById("hermesGwMeta");
    const listEl = document.getElementById("dispatchQueueList");
    const configured = Boolean(res && res.hermesGatewayConfigured);
    gwBadge.textContent = configured ? "Hermes: configured" : "Hermes: not configured";
    gwBadge.className = "gw-pill" + (configured ? " ok" : "");
    if (configured && res.hermesGatewayUrl) {
      gwMeta.style.display = "block";
      gwMeta.innerHTML = "Gateway: <code>" + esc(res.hermesGatewayUrl) + "</code>";
    } else {
      gwMeta.style.display = "none";
    }

    const q = Array.isArray(lastDispatchQueue) ? lastDispatchQueue : [];
    if (!q.length) {
      listEl.innerHTML = '<div class="subtext">No queued or recent dispatches.</div>';
      return;
    }
    listEl.innerHTML = q.map((item) => {
      const target = item.target || item.agent || item.prefix || "@davinci";
      const status = String(item.status || "queued").toLowerCase();
      const preview = item.instruction || item.text || item.summary || "";
      const project = item.projectSlug || item.project || "";
      const ts = item.timestamp || item.createdAt || item.ts || "";
      const tsStr = typeof ts === "number" ? formatClock(ts > 1e12 ? Math.floor(ts / 1000) : ts) : String(ts).slice(11, 19);
      return (
        '<div class="queue-item">' +
          '<div class="queue-top">' +
            '<div style="display:flex; align-items:center; gap:5px; flex-wrap:wrap;">' +
              '<span class="target-badge">' + esc(target) + '</span>' +
              (project ? '<code>' + esc(project) + '</code>' : "") +
              '<span class="status-chip ' + esc(status) + '">' + esc(status) + '</span>' +
            '</div>' +
            '<span class="subtext" style="margin:0; font-variant-numeric:tabular-nums;">' + esc(tsStr) + '</span>' +
          '</div>' +
          '<div style="word-break:break-word;">' + esc(preview) + '</div>' +
        '</div>'
      );
    }).join("");
  }

  async function loadGroupPicker() {
    try {
      const res = await api("/api/chats?onlyGroups=true&limit=50");
      const sel = document.getElementById("newRouteGroupSelect");
      const groups = (res && res.ok && Array.isArray(res.chats)) ? res.chats : [];
      sel.innerHTML = '<option value="">Choose a synced group (or type below)...</option>' +
        groups.map((g) => {
          const title = g.human_title || g.display_name || "Group";
          return '<option value="' + esc(g.jid) + '" data-title="' + esc(title) + '">' + esc(title) + ' (' + esc(g.message_count ?? 0) + ' msgs)</option>';
        }).join("");
      groupPickerLoaded = true;
    } catch {
      // Manual text input remains available
    }
  }

  document.getElementById("newRouteGroupSelect").addEventListener("change", (e) => {
    const opt = e.target.selectedOptions[0];
    if (!opt || !opt.value) return;
    document.getElementById("newRouteGroup").value = opt.dataset.title || opt.value;
    document.getElementById("routeError").textContent = "";
  });

  document.getElementById("newRouteGroup").addEventListener("input", () => {
    const sel = document.getElementById("newRouteGroupSelect");
    if (sel.value) sel.value = "";
  });

  async function loadRoutingPanel() {
    try {
      const res = await api("/api/routing");
      if (res && res.ok) {
        routingGroupRoutes = Array.isArray(res.groupRoutes) ? res.groupRoutes : [];
        routingContactPolicies = Array.isArray(res.contactPolicies) ? res.contactPolicies : [];
        lastDispatchQueue = Array.isArray(res.dispatchQueue) ? res.dispatchQueue : [];
        setRoutingDirty(false);
        renderRoutingLists();
        renderDispatchQueue(res);
      } else {
        document.getElementById("routingSaveMsg").textContent = (res && res.error) ? res.error : "Failed to load routing.";
      }
    } catch {
      document.getElementById("routingSaveMsg").textContent = "Routing API unreachable.";
    }
  }

  document.getElementById("tabBtnTriggers").addEventListener("click", () => setDrawerTab("Triggers"));
  document.getElementById("tabBtnRouting").addEventListener("click", () => setDrawerTab("Routing"));
  document.getElementById("tabBtnAbout").addEventListener("click", () => setDrawerTab("About"));

  document.getElementById("btnAddGroupRoute").addEventListener("click", () => {
    const errEl = document.getElementById("routeError");
    const sel = document.getElementById("newRouteGroupSelect");
    const groupName = document.getElementById("newRouteGroup").value.trim();
    const projectSlug = document.getElementById("newRouteProject").value.trim();
    const dropTarget = document.getElementById("newRouteTarget").value.trim();
    const domain = document.getElementById("newRouteDomain").value.trim();
    const projectFolder = document.getElementById("newRouteFolder").value.trim();
    const trustedSendersRaw = document.getElementById("newRouteSenders").value.trim();
    const autoMarkRead = document.getElementById("newRouteMarkRead").checked;
    const checkInOnStart = document.getElementById("newRouteCheckIn").checked;
    if (!groupName || !projectSlug) {
      errEl.textContent = "Group name/JID and project slug are both required.";
      return;
    }
    errEl.textContent = "";
    const entry = {
      groupName,
      projectSlug,
      dropTarget,
      domain,
      projectFolder,
      autoMarkRead,
      checkInOnStart,
      trustedSenders: trustedSendersRaw ? trustedSendersRaw.split(",").map((s) => s.trim()).filter(Boolean) : [],
      enabled: true,
      captureFiles: true,
      extractPendings: true,
    };
    if (sel.value) entry.groupJid = sel.value;
    routingGroupRoutes.push(entry);
    document.getElementById("newRouteGroup").value = "";
    document.getElementById("newRouteProject").value = "";
    document.getElementById("newRouteTarget").value = "";
    document.getElementById("newRouteDomain").value = "";
    document.getElementById("newRouteFolder").value = "";
    document.getElementById("newRouteSenders").value = "";
    document.getElementById("newRouteMarkRead").checked = false;
    document.getElementById("newRouteCheckIn").checked = false;
    sel.value = "";
    setRoutingDirty(true);
    renderRoutingLists();
  });

  document.getElementById("btnAddPolicy").addEventListener("click", () => {
    const errEl = document.getElementById("policyError");
    const id = document.getElementById("newPolicyPhone").value.trim();
    const label = document.getElementById("newPolicyLabel").value.trim();
    const role = document.getElementById("newPolicyRole").value;
    if (!id) {
      errEl.textContent = "Sender ID (E.164 digits) is required.";
      return;
    }
    errEl.textContent = "";
    routingContactPolicies.push({ id, label: label || "Contact", role });
    document.getElementById("newPolicyPhone").value = "";
    document.getElementById("newPolicyLabel").value = "";
    setRoutingDirty(true);
    renderRoutingLists();
  });

  document.getElementById("btnSaveRouting").addEventListener("click", async () => {
    const msg = document.getElementById("routingSaveMsg");
    const res = await api("/api/routing", {
      method: "POST",
      body: JSON.stringify({ groupRoutes: routingGroupRoutes, contactPolicies: routingContactPolicies })
    });
    if (res && res.ok) {
      routingGroupRoutes = Array.isArray(res.groupRoutes) ? res.groupRoutes : routingGroupRoutes;
      routingContactPolicies = Array.isArray(res.contactPolicies) ? res.contactPolicies : routingContactPolicies;
      setRoutingDirty(false);
      renderRoutingLists();
      msg.style.color = "var(--status-ok)";
      msg.textContent = "Saved!";
    } else {
      msg.style.color = "var(--danger)";
      msg.textContent = (res && res.error) ? res.error : "Error saving routing";
    }
    setTimeout(() => { msg.textContent = ""; msg.style.color = "var(--muted)"; }, 3000);
  });

  document.getElementById("btnToggleJid").addEventListener("click", () => {
    revealRawJid = !revealRawJid;
    updateJidDisplay();
  });

  document.getElementById("btnRetryStatus").addEventListener("click", refresh);
  document.getElementById("btnDismissToast").addEventListener("click", () => {
    document.getElementById("composeToast").style.display = "none";
  });

  document.getElementById("btnExpand").addEventListener("click", () => {
    window.open(STANDALONE_URL, "_blank", "noopener,noreferrer");
  });

  document.getElementById("vaultLink").addEventListener("click", async () => {
    if (document.getElementById("vaultLink").disabled) return;
    await api("/api/open-vault", { method: "POST", body: "{}" });
  });

  document.getElementById("btnDismissTrigger").addEventListener("click", () => {
    const pill = document.getElementById("lastTriggerPill");
    dismissedTriggerId = pill.dataset.msgId || "dismissed";
    pill.style.display = "none";
  });

  document.getElementById("btnRunStale").addEventListener("click", async () => {
    if (!currentStaleId) return;
    await api("/api/run-stale", { method: "POST", body: JSON.stringify({ staleId: currentStaleId }) });
    lastRenderedSig = "";
    await refresh();
  });

  document.getElementById("btnDismissStale").addEventListener("click", async () => {
    if (!currentStaleId) return;
    await api("/api/dismiss-stale", { method: "POST", body: JSON.stringify({ staleId: currentStaleId }) });
    await refresh();
  });

  document.getElementById("chatSelect").addEventListener("change", async (e) => {
    selectedChatJid = e.target.value;
    revealRawJid = false;
    updateJidDisplay();
    lastRenderedSig = "";
    await renderChatStream(true);
  });

  // Inline / and @ Autocomplete Popover
  const inpCompose = document.getElementById("inpCompose");
  const acPopover = document.getElementById("acPopover");

  inpCompose.addEventListener("input", () => {
    const val = inpCompose.value;
    if (!val.startsWith("@") && !val.startsWith("/")) {
      acPopover.style.display = "none";
      return;
    }
    const matches = AUTOCOMPLETE_ITEMS.filter(it => it.token.toLowerCase().startsWith(val.toLowerCase()));
    if (!matches.length || (matches.length === 1 && matches[0].token.trim().toLowerCase() === val.trim().toLowerCase())) {
      acPopover.style.display = "none";
      return;
    }
    acPopover.style.display = "block";
    acPopover.innerHTML = matches.map(m =>
      '<div class="ac-item" role="option" data-token="' + esc(m.token) + '"><b>' + esc(m.token.trim()) + '</b><span style="color:var(--muted); font-size:11px;">' + esc(m.desc) + '</span></div>'
    ).join("");
    acPopover.querySelectorAll(".ac-item").forEach(el => {
      el.addEventListener("click", () => {
        inpCompose.value = el.dataset.token;
        acPopover.style.display = "none";
        inpCompose.focus();
      });
    });
  });

  async function sendFromCompose() {
    const btn = document.getElementById("btnSend");
    const text = inpCompose.value.trim();
    const target = selectedChatJid || "self";
    if (!text) return;
    acPopover.style.display = "none";
    btn.disabled = true;
    try {
      const isUserCommand = /^\\s*(?:@(?:agy|hermes|davinci)|\\/(?:agy|hermes|davinci))(?=$|[\\s:,\\-])/i.test(text);
      const res = await api("/api/send", {
        method: "POST",
        body: JSON.stringify({ recipient: target, text, fromAgy: !isUserCommand, origin: "ide" })
      });
      if (res && res.ok) {
        inpCompose.value = "";
        if (!selectedChatJid && res.chatJid) selectedChatJid = res.chatJid;
        lastRenderedSig = "";
        await renderChatStream(true);
      } else {
        showToast((res && res.error) ? res.error : "Could not send message.");
      }
    } catch {
      showToast("Send failed: bridge API unreachable.");
    } finally {
      btn.disabled = false;
      inpCompose.focus();
    }
  }

  document.getElementById("btnSend").addEventListener("click", sendFromCompose);
  inpCompose.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      acPopover.style.display = "none";
      return;
    }
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendFromCompose();
    }
  });

  document.getElementById("btnSaveSettings").addEventListener("click", async () => {
    const inboxEnabled = document.getElementById("chkInboxEnabled").checked;
    const replyInWhatsappThread = document.getElementById("chkReplyThread").checked;
    const inboxPrefixes = document.getElementById("inpPrefixes").value.split(",").map(s => s.trim()).filter(Boolean);
    const allowedGroupNames = document.getElementById("inpGroups").value.split(",").map(s => s.trim()).filter(Boolean);
    const trustedSenders = document.getElementById("inpTrusted").value.split(",").map(s => s.trim()).filter(Boolean);
    const quickChips = document.getElementById("inpChips").value.split(",").map(s => s.trim()).filter(Boolean);

    const res = await api("/api/settings", {
      method: "POST",
      body: JSON.stringify({
        inboxEnabled,
        replyInWhatsappThread,
        inboxPrefixes,
        allowedGroupNames,
        trustedSenders,
        quickChips
      })
    });
    const msg = document.getElementById("saveMsg");
    if (res && res.ok !== false) {
      renderChips(quickChips);
      msg.style.color = "var(--status-ok)";
      msg.textContent = "Saved!";
    } else {
      msg.style.color = "var(--danger)";
      msg.textContent = (res && res.error) ? res.error : "Save failed";
    }
    setTimeout(() => { msg.textContent = ""; msg.style.color = "var(--muted)"; }, 2200);
  });

  document.getElementById("btnReconnect").addEventListener("click", async () => {
    await api("/api/reconnect", { method: "POST", body: "{}" });
    setTimeout(refresh, 400);
  });

  const btnLogout = document.getElementById("btnLogout");
  btnLogout.addEventListener("click", async () => {
    if (!unlinkArmed) {
      unlinkArmed = true;
      btnLogout.textContent = "Confirm Unlink Session?";
      btnLogout.classList.add("confirming");
      clearTimeout(unlinkTimer);
      unlinkTimer = setTimeout(() => {
        unlinkArmed = false;
        btnLogout.textContent = "Unlink Session";
        btnLogout.classList.remove("confirming");
      }, 4000);
      return;
    }
    unlinkArmed = false;
    btnLogout.textContent = "Unlink Session";
    btnLogout.classList.remove("confirming");
    closeDrawer();
    await api("/api/logout", { method: "POST", body: "{}" });
    setTimeout(refresh, 400);
  });

  renderChips(null);
  refresh();
  setInterval(refresh, 2000);
</script>
</body>
</html>`;
}
