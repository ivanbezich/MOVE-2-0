/**
 * MOVE Email Bridge — Environment Configuration Loader (fail-closed)
 * SPDX-License-Identifier: MIT
 */

const PLACEHOLDER_RE = /^\$\{[A-Z0-9_]+\}$/;

function parsePositiveInt(raw, fallback, name) {
  if (raw === undefined || raw === null || String(raw).trim() === "") {
    return fallback;
  }
  const n = Number(raw);
  if (!Number.isInteger(n) || n <= 0) {
    throw new Error(`Invalid positive integer for ${name}`);
  }
  return n;
}

function parseBool(raw, fallback = false) {
  if (raw === undefined || raw === null || String(raw).trim() === "") {
    return fallback;
  }
  const normalized = String(raw).trim().toLowerCase();
  if (["1", "true", "yes", "on"].includes(normalized)) return true;
  if (["0", "false", "no", "off"].includes(normalized)) return false;
  return fallback;
}

function cleanValue(raw) {
  const value = String(raw || "").trim();
  if (!value || PLACEHOLDER_RE.test(value)) return "";
  return value;
}

export function parseAllowlist(raw) {
  const cleaned = cleanValue(raw);
  if (!cleaned) return [];
  return Array.from(
    new Set(
      cleaned
        .split(",")
        .map((entry) => entry.trim().toLowerCase())
        .filter(Boolean)
    )
  );
}

/**
 * Loads and validates configuration from environment variables.
 * Fails closed if required Tier-2 credentials or data directory are missing/unresolved
 * unless allowPartial is explicitly true (e.g. unit tests / health-only inspection).
 */
export function loadConfig(env = process.env, { allowPartial = false } = {}) {
  const config = {
    emailAddress: cleanValue(env.EMAIL_BRIDGE_ADDRESS).toLowerCase(),
    appPassword: cleanValue(env.EMAIL_BRIDGE_APP_PASSWORD),
    ownerAllowlist: parseAllowlist(env.OWNER_EMAIL_ALLOWLIST),
    imapHost: cleanValue(env.EMAIL_IMAP_HOST) || "imap.gmail.com",
    imapPort: parsePositiveInt(env.EMAIL_IMAP_PORT, 993, "EMAIL_IMAP_PORT"),
    smtpHost: cleanValue(env.EMAIL_SMTP_HOST) || "smtp.gmail.com",
    smtpPort: parsePositiveInt(env.EMAIL_SMTP_PORT, 465, "EMAIL_SMTP_PORT"),
    pollIntervalMinutes: parsePositiveInt(
      env.EMAIL_POLL_INTERVAL_MINUTES,
      60,
      "EMAIL_POLL_INTERVAL_MINUTES"
    ),
    maxDraftsPerHour: parsePositiveInt(
      env.EMAIL_BRIDGE_MAX_DRAFTS_PER_HOUR,
      20,
      "EMAIL_BRIDGE_MAX_DRAFTS_PER_HOUR"
    ),
    maxPerPoll: parsePositiveInt(
      env.EMAIL_BRIDGE_MAX_PER_POLL,
      10,
      "EMAIL_BRIDGE_MAX_PER_POLL"
    ),
    enableOwnerSmtp: parseBool(env.EMAIL_BRIDGE_ENABLE_OWNER_SMTP, false),
    ollamaHost: (cleanValue(env.ORACLE_OLLAMA_HOST) || "http://127.0.0.1:11434").replace(/\/+$/, ""),
    ollamaModel: cleanValue(env.ORACLE_OLLAMA_MODEL) || "qwen3:4b",
    ollamaTimeoutMs: parsePositiveInt(env.ORACLE_OLLAMA_TIMEOUT_MS, 60000, "ORACLE_OLLAMA_TIMEOUT_MS"),
    dataDir: cleanValue(env.EMAIL_BRIDGE_DATA_DIR),
    waAlertUrl: cleanValue(env.COMMS_HUB_WA_ALERT_URL) || "http://127.0.0.1:3847/api/internal/alert",
    waAlertRecipients: (() => {
      const list = parseAllowlist(env.COMMS_HUB_WA_ALERT_RECIPIENTS);
      return list.length > 0 ? list : ["self"];
    })(),
  };

  if (!allowPartial) {
    const missing = [];
    if (!config.emailAddress) missing.push("EMAIL_BRIDGE_ADDRESS");
    if (!config.appPassword) missing.push("EMAIL_BRIDGE_APP_PASSWORD");
    if (!config.dataDir) missing.push("EMAIL_BRIDGE_DATA_DIR");
    if (missing.length > 0) {
      throw new Error(
        `Missing required email-bridge configuration: ${missing.join(", ")}`
      );
    }
  }

  return Object.freeze(config);
}
