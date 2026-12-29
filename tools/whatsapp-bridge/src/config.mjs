/**
 * MOVE WhatsApp Bridge — Configuration & Runtime Paths
 * SPDX-License-Identifier: MIT
 *
 * Credits & Attribution:
 * - WhatsApp multi-device protocol powered by @whiskeysockets/baileys (MIT, WhiskeySockets & contributors).
 * - MCP integration powered by @modelcontextprotocol/sdk (MIT, Model Context Protocol contributors).
 * - Decoupled local loopback bridge pattern inspired by Nous Research's hermes-agent (MIT);
 *   independently implemented from scratch for Google Antigravity within the MOVE Ecosystem.
 * - Disclaimer: Not affiliated with, endorsed by, or sponsored by WhatsApp LLC or Meta Platforms, Inc.
 *   See ../NOTICE.md for full third-party license notices.
 */
import { randomBytes } from "node:crypto";
import { chmodSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { join, resolve } from "node:path";

export const DEFAULT_BRIDGE_PORT = 3847;
export const AGY_ICON = "\uD83E\uDE90"; // 🪐 Antigravity emblem for plain-text WhatsApp thread replies
export const AGY_REPLY_TAG = "AGY Agent";
export const AGY_HEADER_DIVIDER = "--------------------------";

export function formatAgyReply(text) {
  const trimmed = String(text || "").trim();
  const header = `${AGY_ICON} ${AGY_REPLY_TAG}\n${AGY_HEADER_DIVIDER}`;
  if (!trimmed) return header;
  // Strip any existing AGY Agent (+ divider) or legacy "from AGY:" prefix to prevent double-prefixing
  const stripped = trimmed
    .replace(
      /^(?:[\u{1F300}-\u{1FAFF}\u2600-\u27BF]\s*)?(?:\*?AGY\s+Agent\*?(?:\r?\n-{3,})?|\*?from\s+agy:\*?)\s*/iu,
      ""
    )
    .trim();
  return `${header}\n${stripped}`;
}

export function isAgyFormattedMessage(text) {
  return /^(?:[\u{1F300}-\u{1FAFF}\u2600-\u27BF]\s*)?(?:\*?AGY\s+Agent\*?|\*?from\s+agy:\*?)/iu.test(
    String(text || "").trim()
  );
}

export function getDataDir(customDir = process.env.WHATSAPP_BRIDGE_DATA_DIR) {
  const dir = customDir
    ? resolve(customDir)
    : join(homedir(), ".gemini", "config", "whatsapp-bridge-data");
  mkdirSync(dir, { recursive: true });
  mkdirSync(join(dir, "session"), { recursive: true });
  mkdirSync(join(dir, "media"), { recursive: true });
  return dir;
}

export function getPaths(customDir) {
  const dataDir = getDataDir(customDir);
  return {
    dataDir,
    sessionDir: join(dataDir, "session"),
    mediaDir: join(dataDir, "media"),
    dbPath: join(dataDir, "whatsapp.db"),
    runtimePath: join(dataDir, "bridge-runtime.json"),
    settingsPath: join(dataDir, "settings.json"),
    inboxLogPath: join(dataDir, "inbox-log.jsonl"),
  };
}

export const DEFAULT_SETTINGS = {
  inboxEnabled: true,
  inboxPrefixes: ["@AGY", "/AGY"],
  allowedGroupNames: [],
  trustedSenders: [],
  groupRoutes: [],
  contactPolicies: [],
  replyInWhatsappThread: true,
  autoDownloadInboxMedia: true,
  ackReceivedEmoji: "\u23F3", // ⏳
  ackCompletedEmoji: "\u2705", // ✅
  ackErrorEmoji: "\u274C", // ❌
  staleThresholdSeconds: 900, // 15 minutes
  startupCheckInCooldownSeconds: 600, // 10 minutes reconnect debounce
  sendShutdownCheckIn: true,
  quickChips: ["@AGY /status", "@AGY Sync Notion", "@AGY Run /Scriba", "@davinci triage"],
  agentModel: "flash",
  moveRepoPath: "C:\\src\\move",
  seedScriptPath: "C:\\src\\seed-pipeline\\scripts\\seed.py",
  seedVaultPath: "C:\\src\\seed-vault",
};

export function loadSettings(customDir) {
  const paths = getPaths(customDir);
  let saved = {};
  if (existsSync(paths.settingsPath)) {
    try {
      saved = JSON.parse(readFileSync(paths.settingsPath, "utf8"));
    } catch {
      saved = {};
    }
  }
  const merged = {
    ...DEFAULT_SETTINGS,
    ...saved,
  };
  if (!Array.isArray(merged.inboxPrefixes) || merged.inboxPrefixes.length === 0) {
    merged.inboxPrefixes = ["@AGY", "/AGY"];
  }
  if (!Array.isArray(merged.quickChips) || merged.quickChips.length === 0) {
    merged.quickChips = [...DEFAULT_SETTINGS.quickChips];
  }
  if (!Array.isArray(merged.groupRoutes)) {
    merged.groupRoutes = [];
  }
  if (!Array.isArray(merged.contactPolicies)) {
    merged.contactPolicies = [];
  }
  return merged;
}

export function saveSettings(patch, customDir) {
  const paths = getPaths(customDir);
  const current = loadSettings(customDir);
  const next = {
    ...current,
    ...patch,
  };
  for (const listKey of ["inboxPrefixes", "allowedGroupNames", "trustedSenders", "quickChips"]) {
    if (Array.isArray(patch[listKey])) {
      next[listKey] = patch[listKey].map((s) => String(s).trim()).filter(Boolean);
    }
  }
  if (Array.isArray(patch.groupRoutes)) {
    next.groupRoutes = patch.groupRoutes.filter((r) => r && typeof r === "object");
  }
  if (Array.isArray(patch.contactPolicies)) {
    next.contactPolicies = patch.contactPolicies.filter((p) => p && typeof p === "object");
  }
  writeFileSync(paths.settingsPath, JSON.stringify(next, null, 2), "utf8");
  return next;
}

export function writeRuntimeInfo(info, customDir) {
  const { runtimePath } = getPaths(customDir);
  const token = info.token || randomBytes(24).toString("hex");
  const payload = {
    ...info,
    token,
    pid: process.pid,
    updatedAt: new Date().toISOString(),
  };
  writeFileSync(runtimePath, JSON.stringify(payload, null, 2), { mode: 0o600 });
  try {
    chmodSync(runtimePath, 0o600);
  } catch {
    // Windows ACLs ignore POSIX chmod; safe to skip.
  }
  return payload;
}

export function readRuntimeInfo(customDir) {
  const { runtimePath } = getPaths(customDir);
  if (!existsSync(runtimePath)) return null;
  try {
    return JSON.parse(readFileSync(runtimePath, "utf8"));
  } catch {
    return null;
  }
}

export const DEFAULT_BRAND_CONFIG = {
  appTitle: "MOVE WhatsApp Bridge",
  monogram: "M",
  headerBg: "#16181A",
  headerText: "#F4F1EA",
  topBarColor: "#A85D28",
  accent: "#C4753E",
  accentSoft: "rgba(196, 117, 62, 0.16)",
  systemAccent: "#22D3EE",
  fontDisplay: '"Cormorant Garamond Variable", Georgia, serif',
  fontSans: '"Inter Variable", "Segoe UI", system-ui, -apple-system, sans-serif',
  fontMono: '"JetBrains Mono Variable", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace',
};

const BRAND_STRING_KEYS = [
  "appTitle",
  "monogram",
  "headerBg",
  "headerText",
  "topBarColor",
  "accent",
  "accentSoft",
  "systemAccent",
  "fontDisplay",
  "fontSans",
  "fontMono",
];

/**
 * Loads optional local branding overrides from `WHATSAPP_BRIDGE_BRAND_CONFIG`
 * or `${dataDir}/brand.json` (kept strictly outside Git for tier-0-public hygiene).
 */
export function loadBrandConfig(customDir) {
  const paths = getPaths(customDir);
  const envPath = process.env.WHATSAPP_BRIDGE_BRAND_CONFIG
    ? resolve(process.env.WHATSAPP_BRIDGE_BRAND_CONFIG)
    : null;
  const candidatePath = envPath && existsSync(envPath)
    ? envPath
    : join(paths.dataDir, "brand.json");
  if (!existsSync(candidatePath)) {
    return { ...DEFAULT_BRAND_CONFIG, source: "default" };
  }
  try {
    const raw = JSON.parse(readFileSync(candidatePath, "utf8"));
    const merged = { ...DEFAULT_BRAND_CONFIG, source: "local-override" };
    if (raw && typeof raw === "object") {
      for (const key of BRAND_STRING_KEYS) {
        if (typeof raw[key] === "string" && raw[key].trim()) {
          merged[key] = raw[key].trim().slice(0, 140);
        }
      }
      if (merged.monogram.length > 3) {
        merged.monogram = merged.monogram.slice(0, 3);
      }
    }
    return merged;
  } catch {
    return { ...DEFAULT_BRAND_CONFIG, source: "default" };
  }
}
