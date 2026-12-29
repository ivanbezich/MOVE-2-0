/**
 * MOVE Email Bridge — Alert & Owner Pickup Tray Dispatcher
 * SPDX-License-Identifier: MIT
 *
 * OWASP ASI01 Lock 3:
 * - External emails never enqueue commands to dispatch-queue.jsonl.
 * - Owner-verified commands (@hermes, @davinci, @seed) append strictly as typed JSONL.
 * - WhatsApp alerts are compact, non-fatal heads-up notifications.
 */
import { createHash } from "node:crypto";
import { appendFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";

const OWNER_COMMAND_RE = /(?:^|\s)(@(?:hermes|davinci|seed))\b/i;
const EMAIL_RE = /\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b/gi;
const JID_RE = /\b\d{5,}@(?:s\.whatsapp\.net|lid|g\.us)\b/gi;
const PHONE_RE = /(?:\+?\d[\d\s().-]{6,}\d)/g;

export function scrubPii(text = "", maxLen = 240) {
  const cleaned = String(text || "")
    .replace(JID_RE, "[redacted-jid]")
    .replace(EMAIL_RE, "[redacted-email]")
    .replace(PHONE_RE, "[redacted-phone]")
    .replace(/\s+/g, " ")
    .trim();
  if (!maxLen || cleaned.length <= maxLen) return cleaned;
  return `${cleaned.slice(0, Math.max(0, maxLen - 1)).trimEnd()}…`;
}

export function extractSenderDomain(fromAddress = "") {
  const match = String(fromAddress || "").match(/@([A-Za-z0-9.-]+\.[A-Za-z]{2,})/);
  return match ? match[1].toLowerCase() : "unknown";
}

export function computePickupId({ uid = null, messageId = "", createdAt = "" } = {}) {
  const uidPart = uid !== null && uid !== undefined && String(uid).trim() ? String(uid).trim() : "0";
  const digest = createHash("sha256")
    .update(`${String(messageId || "")}|${String(createdAt || "")}`)
    .digest("hex")
    .slice(0, 8);
  return `eml-${uidPart}-${digest}`;
}

export function detectOwnerCommand(subject = "", text = "") {
  const combined = `${String(subject || "")}\n${String(text || "")}`;
  const match = combined.match(OWNER_COMMAND_RE);
  return match ? match[1].toLowerCase() : null;
}

export async function sendWhatsAppAlert({
  alertUrl,
  payload,
  fetchImpl = globalThis.fetch,
  timeoutMs = 10000,
} = {}) {
  if (!alertUrl) return { ok: false, reason: "no_alert_url" };
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const response = await fetchImpl(alertUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      signal: controller.signal,
      body: JSON.stringify(payload),
    });
    return { ok: Boolean(response?.ok), status: response?.status ?? 0 };
  } catch (err) {
    return { ok: false, reason: err?.name === "AbortError" ? "timeout" : "network_error" };
  } finally {
    clearTimeout(timer);
  }
}

export function enqueueOwnerCommand({
  dataDir,
  isOwnerVerified,
  email,
  commandTag,
  triage,
  now = new Date(),
} = {}) {
  if (isOwnerVerified !== true) {
    throw new Error("Refusing to enqueue command from unverified sender");
  }
  if (!commandTag) {
    return { queued: false, reason: "no_command_tag" };
  }
  if (!dataDir) {
    throw new Error("Missing dataDir for dispatch-queue.jsonl");
  }

  const queuePath = join(dataDir, "dispatch-queue.jsonl");
  const parentDir = dirname(queuePath);
  if (!existsSync(parentDir)) {
    mkdirSync(parentDir, { recursive: true });
  }

  const createdAt = now instanceof Date ? now.toISOString() : String(now);
  const messageId = String(email?.messageId || "");
  const record = {
    id: computePickupId({ uid: email?.uid ?? null, messageId, createdAt }),
    source: "email-bridge",
    created_at: createdAt,
    uid: email?.uid ?? null,
    message_id: messageId,
    from: String(email?.from || ""),
    subject: String(email?.subject || ""),
    command: String(commandTag).toLowerCase(),
    project_slug: String(triage?.project_slug || "unassigned"),
    category: String(triage?.category || "actionable"),
    summary: String(triage?.summary || ""),
    body_excerpt: String(email?.text || "").slice(0, 2000),
    status: "queued",
  };

  appendFileSync(queuePath, `${JSON.stringify(record)}\n`, "utf8");
  return { queued: true, queuePath, record };
}

export function appendRedactedTriageSummary({
  dataDir,
  email,
  auth,
  triage,
  draftCreated = false,
  now = new Date(),
  maxEntries = 50,
} = {}) {
  if (!dataDir) {
    throw new Error("Missing dataDir for triage-summary.jsonl");
  }
  const summaryPath = join(dataDir, "triage-summary.jsonl");
  const parentDir = dirname(summaryPath);
  if (!existsSync(parentDir)) {
    mkdirSync(parentDir, { recursive: true });
  }

  const timestamp = now instanceof Date ? now.toISOString() : String(now);
  const entry = {
    id: computePickupId({
      uid: email?.uid ?? null,
      messageId: email?.messageId || "",
      createdAt: timestamp,
    }),
    timestamp,
    category: String(triage?.category || "fyi"),
    project_slug: String(triage?.project_slug || "unassigned"),
    sender_domain: extractSenderDomain(auth?.email || email?.from || ""),
    subject_redacted: scrubPii(email?.subject || "(no subject)", 140),
    summary: scrubPii(triage?.summary || "", 240),
    draft_ready: Boolean(draftCreated),
    owner_verified: Boolean(auth?.isOwnerVerified),
  };

  let existingLines = [];
  if (existsSync(summaryPath)) {
    existingLines = readFileSync(summaryPath, "utf8")
      .split(/\r?\n/)
      .filter(Boolean);
  }
  existingLines.push(JSON.stringify(entry));
  const bounded = existingLines.slice(-Math.max(1, maxEntries));
  writeFileSync(summaryPath, `${bounded.join("\n")}\n`, "utf8");
  return { summaryPath, entry, total: bounded.length };
}
