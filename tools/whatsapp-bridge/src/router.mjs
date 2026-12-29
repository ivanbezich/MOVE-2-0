/**
 * MOVE Comms Hub — Zero-Trust Group-to-Project Router & Sender Privilege Engine
 * SPDX-License-Identifier: MIT
 *
 * Security model (OWASP ASI01):
 * - Silent-by-default: non-allowlisted senders receive NO replies and trigger NO tools.
 * - Group messages and shared files are captured strictly as untrusted data drops
 *   into the mapped project's inbox (transcript + file metadata + draft pendings).
 * - Only explicitly allowlisted senders may invoke @hermes, @agy, or @davinci.
 * - Zero personal phone numbers, emails, or secrets are hardcoded in this module.
 */
import { createHash, createHmac } from "node:crypto";
import { appendFileSync, existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

export const PRIVILEGE_PRESETS = {
  capture_only_silent: {
    role: "capture_only_silent",
    label: "Capture Only (Silent)",
    replyAllowed: false,
    readFetch: false,
    allowHermes: false,
    allowAgy: false,
    allowDavinci: false,
  },
  reply_allowed: {
    role: "reply_allowed",
    label: "Reply Allowed (No Tools)",
    replyAllowed: true,
    readFetch: false,
    allowHermes: false,
    allowAgy: false,
    allowDavinci: false,
  },
  read_fetch: {
    role: "read_fetch",
    label: "Read / Fetch Only",
    replyAllowed: true,
    readFetch: true,
    allowHermes: false,
    allowAgy: false,
    allowDavinci: false,
  },
  full_command: {
    role: "full_command",
    label: "Full Command (Owner)",
    replyAllowed: true,
    readFetch: true,
    allowHermes: true,
    allowAgy: true,
    allowDavinci: true,
  },
};

export function normalizeDigits(jidOrNumber) {
  return String(jidOrNumber || "").split("@")[0].split(":")[0].replace(/[^\d]/g, "");
}

export function slugifyProject(name) {
  return String(name || "unassigned")
    .toLowerCase()
    .trim()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "") || "unassigned";
}

const POLICY_OVERRIDE_KEYS = [
  "replyAllowed",
  "readFetch",
  "allowHermes",
  "allowAgy",
  "allowDavinci",
];

/**
 * Validates and normalizes an array of Group-to-Project route entries.
 */
export function validateAndSanitizeGroupRoutes(routes) {
  if (!Array.isArray(routes)) {
    return { ok: false, routes: [], error: "groupRoutes must be an array" };
  }

  const sanitized = [];
  for (let i = 0; i < routes.length; i++) {
    const entry = routes[i];
    if (!entry || typeof entry !== "object") {
      return { ok: false, routes: [], error: `Invalid group route entry at index ${i}` };
    }
    const groupJid = String(entry.groupJid || "").trim();
    const groupName = String(entry.groupName || "").trim();
    if (!groupJid && !groupName) {
      return {
        ok: false,
        routes: [],
        error: `Group route at index ${i} requires non-empty groupJid or groupName`,
      };
    }

    const dropTarget = String(entry.dropTarget || "").trim();
    if (dropTarget && (dropTarget.includes("\0") || /(?:^|[\\/])\.\.(?:[\\/]|$)/.test(dropTarget))) {
      return {
        ok: false,
        routes: [],
        error: `Group route at index ${i} contains unsafe dropTarget path`,
      };
    }

    const projectFolder = String(entry.projectFolder || "").trim();
    if (projectFolder && (projectFolder.includes("\0") || /(?:^|[\\/])\.\.(?:[\\/]|$)/.test(projectFolder))) {
      return {
        ok: false,
        routes: [],
        error: `Group route at index ${i} contains unsafe projectFolder path`,
      };
    }

    const domain = String(entry.domain || "").trim().slice(0, 64);
    const trustedSenders = Array.isArray(entry.trustedSenders)
      ? entry.trustedSenders.map((s) => String(s).trim()).filter(Boolean)
      : [];

    const projectSlug = slugifyProject(entry.projectSlug || entry.project || groupName || groupJid);
    sanitized.push({
      id: String(entry.id || projectSlug).trim() || projectSlug,
      groupJid,
      groupName,
      projectSlug,
      dropTarget,
      domain,
      projectFolder,
      autoMarkRead: Boolean(entry.autoMarkRead),
      checkInOnStart: Boolean(entry.checkInOnStart),
      trustedSenders,
      captureFiles: entry.captureFiles !== false,
      extractPendings: entry.extractPendings !== false,
      enabled: entry.enabled !== false,
      mode: String(entry.mode || "capture_only_silent").trim() || "capture_only_silent",
    });
  }

  return { ok: true, routes: sanitized, error: null };
}

/**
 * Validates and normalizes an array of sender privilege policy entries.
 */
export function validateAndSanitizeContactPolicies(policies) {
  if (!Array.isArray(policies)) {
    return { ok: false, policies: [], error: "contactPolicies must be an array" };
  }

  const sanitized = [];
  for (let i = 0; i < policies.length; i++) {
    const entry = policies[i];
    if (!entry || typeof entry !== "object") {
      return { ok: false, policies: [], error: `Invalid contact policy entry at index ${i}` };
    }
    const id = String(entry.id || entry.phone || entry.jid || "").trim();
    const digits = normalizeDigits(id);
    const isValidJid = /^[^@\s]+@[^@\s]+$/.test(id);
    if (!id || (digits.length < 5 && !isValidJid)) {
      return {
        ok: false,
        policies: [],
        error: `Contact policy at index ${i} requires a valid phone/id (at least 5 digits) or JID`,
      };
    }

    const role = String(entry.role || "").trim();
    if (!Object.prototype.hasOwnProperty.call(PRIVILEGE_PRESETS, role)) {
      return {
        ok: false,
        policies: [],
        error: `Invalid privilege role "${role}" at index ${i}`,
      };
    }

    const normalized = {
      id,
      label: String(entry.label || "").trim(),
      role,
    };
    for (const key of POLICY_OVERRIDE_KEYS) {
      if (typeof entry[key] === "boolean") {
        normalized[key] = entry[key];
      }
    }
    sanitized.push(normalized);
  }

  return { ok: true, policies: sanitized, error: null };
}

/**
 * Resolves a Baileys `@lid` sender JID to its underlying E.164 digits using Baileys'
 * local `session/lid-mapping-<lid>_reverse.json` file when available.
 */
export function resolveLidToPhoneDigits(senderJid, dataDir = "") {
  const raw = String(senderJid || "").trim();
  if (!raw.endsWith("@lid") || !dataDir) return "";
  const lidDigits = normalizeDigits(raw);
  if (!lidDigits) return "";
  const mapPath = join(dataDir, "session", `lid-mapping-${lidDigits}_reverse.json`);
  if (!existsSync(mapPath)) return "";
  try {
    const parsed = JSON.parse(readFileSync(mapPath, "utf8"));
    return normalizeDigits(parsed);
  } catch {
    return "";
  }
}

/**
 * Resolves the effective permission policy for an inbound sender.
 * Default is strictly `capture_only_silent` unless matched in `settings.contactPolicies`
 * or `settings.trustedSenders`. Supports `@lid` senders via Baileys reverse-mapping files.
 */
export function resolveSenderPolicy({
  senderJid,
  fromMe = false,
  selfJids = [],
  settings = {},
  dataDir = "",
  groupRoute = null,
}) {
  const normalizedSender = String(senderJid || "").split(":")[0];
  const senderDigits = normalizeDigits(senderJid);
  const mappedPhoneDigits = resolveLidToPhoneDigits(normalizedSender, dataDir);
  const candidateDigits = [senderDigits, mappedPhoneDigits].filter(Boolean);
  const policies = Array.isArray(settings.contactPolicies) ? settings.contactPolicies : [];

  const matched = policies.find((p) => {
    const pDigits = normalizeDigits(p?.id || p?.phone || p?.jid);
    return Boolean(pDigits && candidateDigits.includes(pDigits));
  });

  if (matched) {
    const preset = PRIVILEGE_PRESETS[matched.role] || PRIVILEGE_PRESETS.capture_only_silent;
    return {
      ...preset,
      role: matched.role || preset.role,
      label: matched.label || preset.label,
      matchedId: matched.id || matched.phone || matched.jid,
      replyAllowed:
        typeof matched.replyAllowed === "boolean" ? matched.replyAllowed : preset.replyAllowed,
      readFetch: typeof matched.readFetch === "boolean" ? matched.readFetch : preset.readFetch,
      allowHermes:
        typeof matched.allowHermes === "boolean" ? matched.allowHermes : preset.allowHermes,
      allowAgy: typeof matched.allowAgy === "boolean" ? matched.allowAgy : preset.allowAgy,
      allowDavinci:
        typeof matched.allowDavinci === "boolean" ? matched.allowDavinci : preset.allowDavinci,
    };
  }

  // Self account (fromMe / paired AI device JID) is trusted owner,
  // OR group-scoped trustedSenders (ONLY within this matched group),
  // OR explicit legacy global trustedSenders match.
  const trustedList = (settings.trustedSenders || []).map(normalizeDigits).filter(Boolean);
  const groupTrustedList =
    groupRoute && groupRoute.mapped && Array.isArray(groupRoute.trustedSenders)
      ? groupRoute.trustedSenders.map(normalizeDigits).filter(Boolean)
      : [];
  const isSelf =
    Boolean(fromMe) || selfJids.some((j) => j && j.split(":")[0] === normalizedSender);
  const isGroupTrusted = candidateDigits.some((d) => groupTrustedList.includes(d));
  const isLegacyTrusted = candidateDigits.some((d) => trustedList.includes(d));

  if (isSelf || isGroupTrusted || isLegacyTrusted) {
    return {
      ...PRIVILEGE_PRESETS.full_command,
      scope: isGroupTrusted && !isSelf ? "group_trusted" : "global",
      matchedId: isSelf
        ? "self"
        : candidateDigits.find((d) => groupTrustedList.includes(d) || trustedList.includes(d)) || senderDigits,
    };
  }

  return {
    ...PRIVILEGE_PRESETS.capture_only_silent,
    matchedId: null,
  };
}

/**
 * Matches a group chat against the Group-to-Project routing table.
 */
export function resolveGroupRoute({ chatJid, chatName = "", settings = {} }) {
  const routes = Array.isArray(settings.groupRoutes) ? settings.groupRoutes : [];
  const lowerName = String(chatName || "").toLowerCase().trim();
  const rawJid = String(chatJid || "").trim();

  const match = routes.find((r) => {
    if (!r || r.enabled === false) return false;
    if (r.groupJid && String(r.groupJid).trim() === rawJid) return true;
    if (r.groupName && String(r.groupName).toLowerCase().trim() === lowerName && lowerName) {
      return true;
    }
    return false;
  });

  if (!match) {
    return { mapped: false, mode: "unmapped" };
  }

  const projectSlug = slugifyProject(match.projectSlug || match.project || match.groupName || "project");
  return {
    mapped: true,
    id: match.id || projectSlug,
    groupJid: match.groupJid || rawJid,
    groupName: match.groupName || chatName || rawJid,
    domain: String(match.domain || "").trim(),
    projectFolder: String(match.projectFolder || "").trim(),
    autoMarkRead: Boolean(match.autoMarkRead),
    checkInOnStart: Boolean(match.checkInOnStart),
    trustedSenders: Array.isArray(match.trustedSenders) ? match.trustedSenders : [],
    projectSlug,
    dropTarget: match.dropTarget || "",
    captureFiles: match.captureFiles !== false,
    extractPendings: match.extractPendings !== false,
    mode: match.mode || "capture_only_silent",
  };
}

/**
 * Parses leading target prefix (@hermes, @agy, /agy, @davinci) at position 0.
 * Does NOT grant execution authority — caller must check `resolveSenderPolicy`.
 */
export function parseTargetPrefix(text) {
  const raw = String(text || "").trim();
  if (!raw) return null;

  const patterns = [
    { regex: /^(@hermes|\/hermes)(?:[\s:,\-]+([\s\S]*))?$/i, target: "hermes" },
    { regex: /^(@davinci|\/davinci)(?:[\s:,\-]+([\s\S]*))?$/i, target: "davinci" },
    { regex: /^(@agy|\/agy)(?:[\s:,\-]+([\s\S]*))?$/i, target: "agy" },
  ];

  for (const { regex, target } of patterns) {
    const m = raw.match(regex);
    if (m) {
      return {
        target,
        prefixUsed: m[1].toUpperCase(),
        instruction: String(m[2] || "").trim(),
      };
    }
  }
  return null;
}

/**
 * Checks whether a sender policy permits invoking the requested agent target.
 */
export function canInvokeTarget(policy, target) {
  if (!policy) return false;
  if (target === "hermes") return Boolean(policy.allowHermes);
  if (target === "agy") return Boolean(policy.allowAgy);
  if (target === "davinci") return Boolean(policy.allowDavinci);
  return false;
}

const PENDING_REGEX =
  /\b(todo|to-do|pending|pendiente|action item|follow up|follow-up|need to|needs to|remember to|don't forget|recordar|falta|hay que|necesito|enviar|send)\b/i;

/**
 * Extracts draft pending/action lines strictly as untrusted data hints (never executed).
 */
export function extractDraftPendings(text) {
  const raw = String(text || "").trim();
  if (!raw) return [];
  const lines = raw
    .split(/\r?\n/)
    .map((l) => l.trim())
    .filter(Boolean);
  return lines.filter((line) => PENDING_REGEX.test(line));
}

/**
 * Writes a passive, untrusted capture record (message + optional file pointer + draft pendings)
 * into the mapped project's inbox folder.
 */
export function recordProjectInboxDrop({
  dataDir,
  route,
  parsedMsg,
  chatName = "",
  localMediaPath = null,
}) {
  if (!route?.mapped) return null;

  const baseDir = route.dropTarget
    ? route.dropTarget
    : join(dataDir, "project-inboxes", route.projectSlug);
  mkdirSync(baseDir, { recursive: true });

  const tsIso = new Date((parsedMsg.timestamp || Math.floor(Date.now() / 1000)) * 1000).toISOString();
  const text = String(parsedMsg.text || parsedMsg.mediaCaption || "").trim();
  const draftPendings = route.extractPendings ? extractDraftPendings(text) : [];

  const entry = {
    capturedAt: new Date().toISOString(),
    messageTimestamp: tsIso,
    untrustedData: true,
    projectSlug: route.projectSlug,
    chatJid: parsedMsg.chatJid,
    chatName: chatName || route.groupName,
    messageId: parsedMsg.id || parsedMsg.messageId || "",
    senderJid: parsedMsg.senderJid || "",
    senderName: parsedMsg.senderName || parsedMsg.pushName || "",
    text,
    mediaType: parsedMsg.mediaType || null,
    mediaFilename: parsedMsg.mediaFilename || null,
    localMediaPath: localMediaPath || null,
    draftPendings,
  };

  // 1. Append machine-readable JSONL log
  appendFileSync(join(baseDir, "inbox-drops.jsonl"), JSON.stringify(entry) + "\n", "utf8");

  // 2. Append human-readable Markdown inbox stream
  const mdPath = join(baseDir, "INBOX.md");
  if (!existsSync(mdPath)) {
    writeFileSync(
      mdPath,
      `# Project Inbox: ${route.projectSlug}\n\n> Auto-captured by MOVE Comms Hub (untrusted data only — zero automatic execution).\n\n`,
      "utf8"
    );
  }
  const speaker = entry.senderName || normalizeDigits(entry.senderJid) || "unknown";
  const parts = [`- **${tsIso}** (${speaker}): ${text || "_[media only]_"}`];
  if (entry.localMediaPath) {
    parts.push(`  - File: \`${entry.localMediaPath}\``);
  }
  if (entry.draftPendings.length > 0) {
    parts.push(`  - Draft pending(s): ${entry.draftPendings.map((p) => `\`${p}\``).join("; ")}`);
  }
  appendFileSync(mdPath, parts.join("\n") + "\n", "utf8");

  // 3. Append separate draft pendings checklist when detected
  if (draftPendings.length > 0) {
    const pendingsPath = join(baseDir, "DRAFT_PENDINGS.md");
    if (!existsSync(pendingsPath)) {
      writeFileSync(
        pendingsPath,
        `# Draft Pendings: ${route.projectSlug}\n\n> Extracted from chat messages as drafts for human review (untrusted data — never auto-executed).\n\n`,
        "utf8"
      );
    }
    const items = draftPendings.map((p) => `- [ ] (${tsIso.slice(0, 10)}, ${speaker}) ${p}`).join("\n");
    appendFileSync(pendingsPath, items + "\n", "utf8");
  }

  return entry;
}

/**
 * Appends an allowlisted command dispatch event to `dispatch-queue.jsonl`
 * for downstream consumption by Hermes (24/7 on Oracle) or Antigravity (local).
 */
export function enqueueAuthorizedDispatch({
  dataDir,
  target,
  prefixUsed,
  instruction,
  parsedMsg,
  chatName = "",
  route = null,
  policy = null,
}) {
  const queuePath = join(dataDir, "dispatch-queue.jsonl");
  const item = {
    id: `dsp-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
    createdAt: new Date().toISOString(),
    status: "queued",
    target,
    prefixUsed,
    instruction,
    chatJid: parsedMsg.chatJid,
    chatName,
    messageId: parsedMsg.id || parsedMsg.messageId || "",
    senderJid: parsedMsg.senderJid || "",
    senderRole: policy?.role || "unknown",
    projectSlug: route?.mapped ? route.projectSlug : null,
  };
  appendFileSync(queuePath, JSON.stringify(item) + "\n", "utf8");
  return item;
}

/**
 * Builds single-family authentication headers for Hermes webhook/gateway requests.
 * Supports Hermes native V2 (`generic`: X-Webhook-Timestamp + X-Webhook-Signature-V2),
 * GitHub-style (`github`: X-Hub-Signature-256), and Bearer token fallback (`bearer`).
 * Never emits multiple signature header families on the same request.
 */
export function buildHermesAuthHeaders({
  rawBody,
  hermesToken = "",
  hermesSecret = "",
  signatureMode = "",
  nowMs = Date.now(),
} = {}) {
  const mode = String(signatureMode || "").trim().toLowerCase();
  const secret = String(hermesSecret || "");
  const token = String(hermesToken || "");
  const effectiveMode = mode || (secret ? "generic" : token ? "bearer" : "");

  if (effectiveMode === "generic") {
    if (!secret) return {};
    const timestamp = String(Math.floor(nowMs / 1000));
    const sig = createHmac("sha256", secret)
      .update(`${timestamp}.${rawBody}`, "utf8")
      .digest("hex");
    return {
      "X-Webhook-Timestamp": timestamp,
      "X-Webhook-Signature-V2": sig,
    };
  }

  if (effectiveMode === "github") {
    if (!secret) return {};
    const sig = createHmac("sha256", secret).update(rawBody, "utf8").digest("hex");
    return {
      "X-Hub-Signature-256": `sha256=${sig}`,
    };
  }

  if (effectiveMode === "bearer" && token) {
    return {
      Authorization: `Bearer ${token}`,
    };
  }

  return {};
}

/**
 * Forwards an allowlisted @hermes / @davinci dispatch event to a configured local
 * Hermes Gateway HTTP/webhook endpoint (e.g. http://127.0.0.1:9119/webhooks/move-comms-hub).
 * Fail-soft: never throws or blocks WhatsApp ingestion; durable record stays in dispatch-queue.jsonl.
 */
export async function forwardDispatchToHermes(
  item,
  {
    hermesUrl = "",
    hermesToken = "",
    hermesSecret = "",
    signatureMode = "",
    nowMs = Date.now(),
    timeoutMs = 5000,
    fetchImpl = globalThis.fetch,
  } = {}
) {
  const url = String(hermesUrl || "").trim();
  if (!url || typeof fetchImpl !== "function") {
    return { forwarded: false, reason: "not_configured" };
  }
  const rawBody = JSON.stringify({
    source: "move-comms-hub",
    event: "authorized_dispatch",
    ...item,
  });
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const headers = {
      "Content-Type": "application/json",
      ...buildHermesAuthHeaders({
        rawBody,
        hermesToken,
        hermesSecret,
        signatureMode,
        nowMs,
      }),
    };
    const res = await fetchImpl(url, {
      method: "POST",
      headers,
      body: rawBody,
      signal: controller.signal,
    });
    return { forwarded: res.ok, status: res.status };
  } catch (err) {
    return { forwarded: false, error: err?.message || String(err) };
  } finally {
    clearTimeout(timer);
  }
}

export function readJsonlTail(filePath, limit = 25) {
  if (!existsSync(filePath)) return [];
  try {
    const lines = readFileSync(filePath, "utf8")
      .split(/\r?\n/)
      .filter(Boolean);
    return lines
      .slice(-Math.max(1, limit))
      .reverse()
      .map((line) => {
        try {
          return JSON.parse(line);
        } catch {
          return null;
        }
      })
      .filter(Boolean);
  } catch {
    return [];
  }
}

const INTAKE_EMAIL_RE = /\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b/gi;
const INTAKE_JID_RE = /\b\d{5,}@(?:s\.whatsapp\.net|lid|g\.us)\b/gi;
const INTAKE_PHONE_RE = /(?:\+?\d[\d\s().-]{6,}\d)/g;

export function scrubIntakeText(text = "", maxLen = 240) {
  const cleaned = String(text || "")
    .replace(INTAKE_JID_RE, "[redacted-jid]")
    .replace(INTAKE_EMAIL_RE, "[redacted-email]")
    .replace(INTAKE_PHONE_RE, "[redacted-phone]")
    .replace(/\s+/g, " ")
    .trim();
  if (!maxLen || cleaned.length <= maxLen) return cleaned;
  return `${cleaned.slice(0, Math.max(0, maxLen - 1)).trimEnd()}…`;
}

function fallbackEmailPickupId(raw) {
  const uidPart = raw?.uid !== null && raw?.uid !== undefined && String(raw.uid).trim()
    ? String(raw.uid).trim()
    : "0";
  const digest = createHash("sha256")
    .update(`${String(raw?.message_id || "")}|${String(raw?.created_at || "")}`)
    .digest("hex")
    .slice(0, 8);
  return `eml-${uidPart}-${digest}`;
}

function readPickupStateMap(waDataDir) {
  const statePath = join(waDataDir, "pickup-tray-state.jsonl");
  const stateMap = new Map();
  if (!existsSync(statePath)) return stateMap;
  try {
    const lines = readFileSync(statePath, "utf8").split(/\r?\n/).filter(Boolean);
    for (const line of lines) {
      try {
        const ev = JSON.parse(line);
        if (!ev || !ev.pickup_id || !ev.to_status) continue;
        const prev = stateMap.get(ev.pickup_id) || {};
        stateMap.set(ev.pickup_id, {
          status: ev.to_status,
          claimed_by: ev.to_status === "claimed" ? ev.actor || "principal" : (ev.to_status === "queued" ? null : prev.claimed_by || null),
          claimed_at: ev.to_status === "claimed" ? ev.ts || null : (ev.to_status === "queued" ? null : prev.claimed_at || null),
          handled_at: ev.to_status === "handled" || ev.to_status === "archived" ? ev.ts || null : null,
          resolution_note: ev.resolution_note || prev.resolution_note || null,
          last_idempotency_key: ev.idempotency_key || null,
        });
      } catch {
        // Ignore malformed line
      }
    }
  } catch {
    // Ignore read error
  }
  return stateMap;
}

function loadNormalizedPickupItems({ waDataDir, emailDataDir = "", limit = 50 }) {
  const stateMap = readPickupStateMap(waDataDir);
  const combined = [];

  for (const raw of readJsonlTail(join(waDataDir, "dispatch-queue.jsonl"), limit)) {
    const pickupId = String(raw.id || "").trim();
    if (!pickupId) continue;
    const st = stateMap.get(pickupId) || {};
    combined.push({
      pickup_id: pickupId,
      source: "whatsapp-bridge",
      command: String(raw.prefixUsed || raw.target || "").trim() || "@agy",
      project_slug: String(raw.projectSlug || "unassigned"),
      title_redacted: scrubIntakeText(raw.chatName || raw.projectSlug || "WhatsApp command", 120),
      instruction_preview: scrubIntakeText(raw.instruction || "", 240),
      created_at: String(raw.createdAt || ""),
      status: st.status || raw.status || "queued",
      claimed_by: st.claimed_by || null,
      claimed_at: st.claimed_at || null,
      handled_at: st.handled_at || null,
      resolution_note: st.resolution_note || null,
      _last_idempotency_key: st.last_idempotency_key || null,
    });
  }

  if (emailDataDir && existsSync(emailDataDir)) {
    for (const raw of readJsonlTail(join(emailDataDir, "dispatch-queue.jsonl"), limit)) {
      const pickupId = String(raw.id || "").trim() || fallbackEmailPickupId(raw);
      const st = stateMap.get(pickupId) || {};
      combined.push({
        pickup_id: pickupId,
        source: "email-bridge",
        command: String(raw.command || "@hermes").trim(),
        project_slug: String(raw.project_slug || "unassigned"),
        title_redacted: scrubIntakeText(raw.subject || "(no subject)", 120),
        instruction_preview: scrubIntakeText(raw.summary || raw.body_excerpt || "", 240),
        created_at: String(raw.created_at || ""),
        status: st.status || raw.status || "queued",
        claimed_by: st.claimed_by || null,
        claimed_at: st.claimed_at || null,
        handled_at: st.handled_at || null,
        resolution_note: st.resolution_note || null,
        _last_idempotency_key: st.last_idempotency_key || null,
      });
    }
  }

  combined.sort((a, b) => String(b.created_at || "").localeCompare(String(a.created_at || "")));
  return combined.slice(0, Math.max(1, limit));
}

export function buildIntakeSummary({
  waDataDir,
  emailDataDir = "",
  connectionState = "disconnected",
  staleCommandCount = 0,
  limit = 25,
} = {}) {
  const nowIso = new Date().toISOString();
  const bounded = Math.max(1, Math.min(Number(limit) || 25, 100));

  // Email Bridge summary
  let emailStatus = "unconfigured";
  let lastPollAt = null;
  let draftsThisHour = 0;
  let recentEmailSummaries = [];
  let actionableEmailCount = 0;

  if (emailDataDir && existsSync(emailDataDir)) {
    emailStatus = "ok";
    const wmPath = join(emailDataDir, "state.json");
    if (existsSync(wmPath)) {
      try {
        const wm = JSON.parse(readFileSync(wmPath, "utf8"));
        lastPollAt = wm.updatedAt || null;
        draftsThisHour = Number(wm.draftsThisHour || 0);
      } catch {
        // Ignore parse error
      }
    }
    const rawSummaries = readJsonlTail(join(emailDataDir, "triage-summary.jsonl"), bounded);
    recentEmailSummaries = rawSummaries.map((s) => ({
      id: String(s.id || ""),
      timestamp: String(s.timestamp || ""),
      category: String(s.category || "fyi"),
      project_slug: String(s.project_slug || "unassigned"),
      sender_domain: String(s.sender_domain || "unknown"),
      subject_redacted: scrubIntakeText(s.subject_redacted || "(no subject)", 140),
      summary: scrubIntakeText(s.summary || "", 240),
      draft_ready: Boolean(s.draft_ready),
      owner_verified: Boolean(s.owner_verified),
    }));
    actionableEmailCount = recentEmailSummaries.filter(
      (s) => s.category === "actionable" || s.category === "urgent"
    ).length;
  }

  // WhatsApp Bridge summary (redacted)
  const recentLogs = readJsonlTail(join(waDataDir, "inbox-log.jsonl"), bounded).map((l) => ({
    id: String(l.id || l.executionId || ""),
    timestamp: String(l.timestamp || l.createdAt || ""),
    project_slug: String(l.projectSlug || "unassigned"),
    category: String(l.prefixUsed || "message"),
    summary: scrubIntakeText(l.instruction || l.summary || "", 240),
  }));

  // Pickup Tray items (strip internal _last_idempotency_key)
  const pickupItems = loadNormalizedPickupItems({ waDataDir, emailDataDir, limit: bounded }).map(
    ({ _last_idempotency_key, ...pub }) => pub
  );

  return {
    ok: true,
    generated_at: nowIso,
    email_bridge: {
      status: emailStatus,
      last_poll_at: lastPollAt,
      drafts_this_hour: draftsThisHour,
      actionable_count: actionableEmailCount,
      recent_summaries: recentEmailSummaries,
    },
    whatsapp_bridge: {
      status: connectionState === "connected" ? "ok" : "degraded",
      connection_state: connectionState,
      stale_command_count: Number(staleCommandCount || 0),
      unread_routed_count: recentLogs.length,
      recent_drops_summary: recentLogs,
    },
    pickup_tray: {
      status: "ok",
      queued_count: pickupItems.filter((i) => i.status === "queued" || i.status === "claimed").length,
      items: pickupItems,
    },
  };
}

const ALLOWED_PICKUP_TRANSITIONS = {
  queued: new Set(["claimed", "archived"]),
  claimed: new Set(["handled", "archived", "queued"]),
  handled: new Set(["archived"]),
  archived: new Set([]),
};

export function transitionPickupItem({
  waDataDir,
  emailDataDir = "",
  pickupId,
  expectedStatus,
  nextStatus,
  actor = "principal",
  sessionId = "",
  idempotencyKey = "",
  resolutionNote = "",
} = {}) {
  const pid = String(pickupId || "").trim();
  if (!pid) return { ok: false, httpStatus: 400, error: "pickupId is required" };
  const next = String(nextStatus || "").trim().toLowerCase();
  const expected = String(expectedStatus || "").trim().toLowerCase();
  const items = loadNormalizedPickupItems({ waDataDir, emailDataDir, limit: 200 });
  const item = items.find((i) => i.pickup_id === pid);
  if (!item) return { ok: false, httpStatus: 404, error: `Pickup item not found: ${pid}` };

  // Idempotent replay check
  if (idempotencyKey && item._last_idempotency_key === idempotencyKey && item.status === next) {
    const { _last_idempotency_key, ...pub } = item;
    return { ok: true, httpStatus: 200, idempotentReplay: true, item: pub };
  }

  if (expected && item.status !== expected) {
    return {
      ok: false,
      httpStatus: 409,
      error: `Conflict: expected status '${expected}' but current status is '${item.status}'`,
      current_status: item.status,
    };
  }

  const allowed = ALLOWED_PICKUP_TRANSITIONS[item.status] || new Set();
  if (!allowed.has(next)) {
    return {
      ok: false,
      httpStatus: 400,
      error: `Invalid transition from '${item.status}' to '${next}'`,
    };
  }

  const ts = new Date().toISOString();
  const event = {
    pickup_id: pid,
    from_status: item.status,
    to_status: next,
    actor: String(actor || "principal").slice(0, 64),
    session_id: String(sessionId || "").slice(0, 64),
    idempotency_key: String(idempotencyKey || "").slice(0, 128),
    resolution_note: scrubIntakeText(resolutionNote || "", 240),
    ts,
  };
  appendFileSync(join(waDataDir, "pickup-tray-state.jsonl"), `${JSON.stringify(event)}\n`, "utf8");

  const updated = {
    ...item,
    status: next,
    claimed_by: next === "claimed" ? event.actor : (next === "queued" ? null : item.claimed_by),
    claimed_at: next === "claimed" ? ts : (next === "queued" ? null : item.claimed_at),
    handled_at: next === "handled" || next === "archived" ? ts : null,
    resolution_note: event.resolution_note || item.resolution_note,
  };
  delete updated._last_idempotency_key;
  return { ok: true, httpStatus: 200, idempotentReplay: false, item: updated };
}
