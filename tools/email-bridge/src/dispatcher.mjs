/**
 * MOVE Email Bridge — Alert & Owner Pickup Tray Dispatcher
 * SPDX-License-Identifier: MIT
 *
 * OWASP ASI01 Lock 3:
 * - External emails never enqueue commands to dispatch-queue.jsonl.
 * - Owner-verified commands (@hermes, @davinci, @seed) append strictly as typed JSONL.
 * - WhatsApp alerts are compact, non-fatal heads-up notifications.
 */
import { appendFileSync, existsSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";

const OWNER_COMMAND_RE = /(?:^|\s)(@(?:hermes|davinci|seed))\b/i;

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

  const record = {
    source: "email-bridge",
    created_at: now instanceof Date ? now.toISOString() : String(now),
    uid: email?.uid ?? null,
    message_id: String(email?.messageId || ""),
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
