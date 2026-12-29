/**
 * MOVE Email Bridge — Hourly IMAP Poller, RFC 5322 Draft Builder & Cycle Orchestrator
 * SPDX-License-Identifier: MIT
 *
 * Implements the full 3-lock hourly polling loop:
 *   0 unseen UIDs -> 0 Ollama calls, state.json untouched.
 *   External/unverified -> external-sot.md only, draft APPEND to [Gmail]/Drafts,
 *     AI/* labels, optional 1-line WhatsApp alert. Zero SMTP sends, zero commands.
 *   Owner-verified (allowlist + spf=pass + dkim=pass) -> owner-sot/ unlocked,
 *     optional @hermes/@davinci/@seed enqueue to dispatch-queue.jsonl.
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { ImapFlow } from "imapflow";
import { simpleParser } from "mailparser";
import { verifyOwnerSender } from "./auth-check.mjs";
import { loadSotForTier, matchRoute } from "./sot-loader.mjs";
import { triageEmail } from "./triage.mjs";
import {
  appendRedactedTriageSummary,
  detectOwnerCommand,
  enqueueOwnerCommand,
  sendWhatsAppAlert,
} from "./dispatcher.mjs";

const STATE_FILE = "state.json";
const DRAFTS_MAILBOX = "[Gmail]/Drafts";

export function sanitizeHeaderValue(raw) {
  return String(raw || "").replace(/[\r\n\0]+/g, " ").trim();
}

export function normalizeReplySubject(subject) {
  const clean = sanitizeHeaderValue(subject);
  if (!clean) return "Re: (no subject)";
  return /^re:/i.test(clean) ? clean : `Re: ${clean}`;
}

export function buildDraftRfc822({
  fromAddress,
  toAddress,
  subject,
  body,
  inReplyTo = "",
  references = "",
  date = new Date(),
} = {}) {
  const lines = [
    `From: ${sanitizeHeaderValue(fromAddress)}`,
    `To: ${sanitizeHeaderValue(toAddress)}`,
    `Subject: ${normalizeReplySubject(subject)}`,
    `Date: ${(date instanceof Date ? date : new Date(date)).toUTCString()}`,
    "MIME-Version: 1.0",
    'Content-Type: text/plain; charset="utf-8"',
    "Content-Transfer-Encoding: 8bit",
  ];

  const cleanInReplyTo = sanitizeHeaderValue(inReplyTo);
  if (cleanInReplyTo) {
    lines.push(`In-Reply-To: ${cleanInReplyTo}`);
  }
  const cleanRefs = sanitizeHeaderValue(references || inReplyTo);
  if (cleanRefs) {
    lines.push(`References: ${cleanRefs}`);
  }

  return `${lines.join("\r\n")}\r\n\r\n${String(body || "").replace(/\r?\n/g, "\r\n")}\r\n`;
}

export function loadWatermark(dataDir) {
  const statePath = join(dataDir, STATE_FILE);
  if (!existsSync(statePath)) {
    return { lastSeenUid: 0, draftsThisHour: 0, draftWindowStart: "" };
  }
  try {
    const parsed = JSON.parse(readFileSync(statePath, "utf8"));
    return {
      lastSeenUid: Number.isInteger(parsed?.lastSeenUid) ? parsed.lastSeenUid : 0,
      draftsThisHour: Number.isInteger(parsed?.draftsThisHour) ? parsed.draftsThisHour : 0,
      draftWindowStart: String(parsed?.draftWindowStart || ""),
    };
  } catch {
    return { lastSeenUid: 0, draftsThisHour: 0, draftWindowStart: "" };
  }
}

export function saveWatermark(dataDir, state) {
  const statePath = join(dataDir, STATE_FILE);
  const parent = dirname(statePath);
  if (!existsSync(parent)) {
    mkdirSync(parent, { recursive: true });
  }
  writeFileSync(statePath, `${JSON.stringify(state, null, 2)}\n`, "utf8");
}

function getActiveDraftBudget(state, maxDraftsPerHour, now) {
  const currentHourKey = now.toISOString().slice(0, 13); // YYYY-MM-DDTHH
  if (state.draftWindowStart !== currentHourKey) {
    return { draftsThisHour: 0, draftWindowStart: currentHourKey, remaining: maxDraftsPerHour };
  }
  const used = Math.max(0, state.draftsThisHour || 0);
  return {
    draftsThisHour: used,
    draftWindowStart: currentHourKey,
    remaining: Math.max(0, maxDraftsPerHour - used),
  };
}

function selectLabelsForCategory(category) {
  if (category === "urgent" || category === "actionable") {
    return ["AI/Triaged", "AI/Actionable"];
  }
  return ["AI/Triaged", "AI/FYI"];
}

/**
 * Creates a real TLS IMAP transport backed by ImapFlow + mailparser.
 */
export function createImapTransport(config) {
  async function withClient(fn) {
    const client = new ImapFlow({
      host: config.imapHost,
      port: config.imapPort,
      secure: true,
      auth: {
        user: config.emailAddress,
        pass: config.appPassword,
      },
      logger: false,
    });
    await client.connect();
    try {
      return await fn(client);
    } finally {
      await client.logout().catch(() => {});
    }
  }

  return {
    async fetchUnseenSince(lastSeenUid) {
      return withClient(async (client) => {
        const lock = await client.getMailboxLock("INBOX");
        try {
          const cap = config.maxPerPoll || 10;
          let targetRange;
          if (!lastSeenUid || lastSeenUid === 0) {
            const unseenUids = await client.search({ seen: false }, { uid: true });
            const sorted = (Array.isArray(unseenUids) ? unseenUids : [])
              .filter((u) => Number.isInteger(u) && u > 0)
              .sort((a, b) => a - b);
            const bounded = sorted.slice(-cap);
            if (bounded.length === 0) return [];
            targetRange = bounded;
          } else {
            targetRange = `${lastSeenUid + 1}:*`;
          }

          const messages = [];
          for await (const msg of client.fetch(targetRange, { uid: true, source: true }, { uid: true })) {
            if (!msg.uid || msg.uid <= lastSeenUid) continue;
            const parsed = await simpleParser(msg.source);
            const authHeader = parsed.headers?.get("authentication-results");
            messages.push({
              uid: msg.uid,
              messageId: String(parsed.messageId || ""),
              from: String(parsed.from?.text || ""),
              subject: String(parsed.subject || ""),
              date: parsed.date ? parsed.date.toISOString() : "",
              text: String(parsed.text || ""),
              authenticationResults: Array.isArray(authHeader)
                ? authHeader.map(String)
                : authHeader
                  ? [String(authHeader)]
                  : [],
              references: Array.isArray(parsed.references)
                ? parsed.references.join(" ")
                : String(parsed.references || ""),
            });
          }
          return messages.sort((a, b) => a.uid - b.uid).slice(0, cap);
        } finally {
          lock.release();
        }
      });
    },

    async appendDraft(rfc822Raw) {
      return withClient(async (client) => {
        await client.append(DRAFTS_MAILBOX, rfc822Raw, ["\\Draft", "\\Seen"]);
      });
    },

    async addLabels(uid, labels) {
      return withClient(async (client) => {
        const lock = await client.getMailboxLock("INBOX");
        try {
          await client.messageFlagsAdd({ uid }, [], { uid: true }).catch(() => {});
          if (typeof client.messageLabelsAdd === "function") {
            await client.messageLabelsAdd({ uid }, labels, { uid: true });
          } else {
            for (const label of labels) {
              await client.mailboxCreate(label).catch(() => {});
              await client.messageCopy({ uid }, label, { uid: true }).catch(() => {});
            }
          }
        } finally {
          lock.release();
        }
      });
    },
  };
}

/**
 * Executes one hourly poll cycle across all unseen messages since lastSeenUid.
 */
export async function processPollCycle({
  transport,
  config,
  fetchImpl = globalThis.fetch,
  now = new Date(),
} = {}) {
  const state = loadWatermark(config.dataDir);
  const messages = await transport.fetchUnseenSince(state.lastSeenUid);
  const cap = config.maxPerPoll || 10;
  const unseen = (Array.isArray(messages) ? messages : [])
    .filter((m) => Number.isInteger(m?.uid) && m.uid > state.lastSeenUid)
    .sort((a, b) => a.uid - b.uid)
    .slice(0, cap);

  if (unseen.length === 0) {
    return {
      processed: 0,
      ollamaCalls: 0,
      draftsAppended: 0,
      alertsSent: 0,
      commandsQueued: 0,
      lastSeenUid: state.lastSeenUid,
    };
  }

  let budget = getActiveDraftBudget(state, config.maxDraftsPerHour, now);
  let maxUid = state.lastSeenUid;
  let ollamaCalls = 0;
  let draftsAppended = 0;
  let alertsSent = 0;
  let commandsQueued = 0;

  for (const email of unseen) {
    const auth = verifyOwnerSender({
      fromAddress: email.from,
      authenticationResults: email.authenticationResults,
      ownerAllowlist: config.ownerAllowlist,
    });

    const sotContext = loadSotForTier({
      dataDir: config.dataDir,
      isOwnerVerified: auth.isOwnerVerified,
    });

    const projectSlugHint = auth.isOwnerVerified
      ? matchRoute({ from: auth.email, subject: email.subject, routes: sotContext.routes })
      : "unassigned";

    ollamaCalls += 1;
    const triage = await triageEmail({
      email: { ...email, from: auth.email || email.from },
      sotContext,
      projectSlugHint,
      ollamaHost: config.ollamaHost,
      ollamaModel: config.ollamaModel,
      timeoutMs: config.ollamaTimeoutMs,
      fetchImpl,
    });

    let draftCreatedThisEmail = false;
    if (triage.draft_reply && budget.remaining > 0) {
      const rfc822 = buildDraftRfc822({
        fromAddress: config.emailAddress,
        toAddress: auth.email || email.from,
        subject: email.subject,
        body: triage.draft_reply,
        inReplyTo: email.messageId,
        references: email.references || email.messageId,
        date: now,
      });
      await transport.appendDraft(rfc822);
      draftsAppended += 1;
      draftCreatedThisEmail = true;
      budget = {
        ...budget,
        draftsThisHour: budget.draftsThisHour + 1,
        remaining: budget.remaining - 1,
      };
    }

    appendRedactedTriageSummary({
      dataDir: config.dataDir,
      email,
      auth,
      triage,
      draftCreated: draftCreatedThisEmail,
      now,
    });

    const labels = selectLabelsForCategory(triage.category);
    await transport.addLabels(email.uid, labels);

    if (triage.needs_whatsapp_alert || triage.category === "urgent") {
      const alertResult = await sendWhatsAppAlert({
        alertUrl: config.waAlertUrl,
        fetchImpl,
        payload: {
          channel: "email-bridge",
          recipients: config.waAlertRecipients,
          category: triage.category,
          project_slug: triage.project_slug,
          from: auth.email || "unknown",
          subject: sanitizeHeaderValue(email.subject).slice(0, 120),
          summary: triage.summary,
          draft_created: Boolean(triage.draft_reply),
          owner_verified: auth.isOwnerVerified,
        },
      });
      if (alertResult.ok) alertsSent += 1;
    }

    if (auth.isOwnerVerified) {
      const commandTag = detectOwnerCommand(email.subject, email.text);
      if (commandTag) {
        const result = enqueueOwnerCommand({
          dataDir: config.dataDir,
          isOwnerVerified: true,
          email: { ...email, from: auth.email },
          commandTag,
          triage,
          now,
        });
        if (result.queued) commandsQueued += 1;
      }
    }

    if (email.uid > maxUid) maxUid = email.uid;
  }

  saveWatermark(config.dataDir, {
    lastSeenUid: maxUid,
    draftsThisHour: budget.draftsThisHour,
    draftWindowStart: budget.draftWindowStart,
    updatedAt: now.toISOString(),
  });

  return {
    processed: unseen.length,
    ollamaCalls,
    draftsAppended,
    alertsSent,
    commandsQueued,
    lastSeenUid: maxUid,
  };
}
