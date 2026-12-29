/**
 * MOVE WhatsApp Bridge — Multi-Device Daemon, Media Downloader & Loopback HTTP API
 * SPDX-License-Identifier: MIT
 *
 * Credits & Attribution:
 * - Multi-device WhatsApp Web protocol powered by @whiskeysockets/baileys (MIT, WhiskeySockets & contributors).
 * - QR generation powered by node-qrcode (MIT, Ryan Day & contributors) and logging by pino (MIT).
 * - Decoupled local HTTP bridge architecture inspired by Nous Research's hermes-agent (MIT);
 *   independently implemented from scratch for Google Antigravity.
 * - Disclaimer: Not affiliated with, endorsed by, or sponsored by WhatsApp LLC or Meta Platforms, Inc. See ../NOTICE.md.
 */
import { spawn } from "node:child_process";
import { randomBytes } from "node:crypto";
import { existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { createServer } from "node:http";
import { basename, extname, join, resolve } from "node:path";
import { pathToFileURL } from "node:url";
import makeWASocket, {
  Browsers,
  DisconnectReason,
  downloadMediaMessage,
  fetchLatestBaileysVersion,
  jidNormalizedUser,
  useMultiFileAuthState,
} from "@whiskeysockets/baileys";
import pino from "pino";
import QRCode from "qrcode";
import {
  DEFAULT_BRIDGE_PORT,
  formatAgyReply,
  getPaths,
  loadBrandConfig,
  loadSettings,
  saveSettings,
  writeRuntimeInfo,
} from "./config.mjs";
import { InboxWatcher } from "./inbox-watcher.mjs";
import {
  buildIntakeSummary,
  canInvokeTarget,
  enqueueAuthorizedDispatch,
  forwardDispatchToHermes,
  parseTargetPrefix,
  PRIVILEGE_PRESETS,
  readJsonlTail,
  recordProjectInboxDrop,
  resolveGroupRoute,
  resolveSenderPolicy,
  transitionPickupItem,
  validateAndSanitizeContactPolicies,
  validateAndSanitizeGroupRoutes,
} from "./router.mjs";
import { reviveWaMessage, WhatsAppStore } from "./store.mjs";
import { renderDashboardHtml } from "./ui.mjs";

const MIME_TO_EXT = {
  "image/jpeg": ".jpg",
  "image/png": ".png",
  "image/webp": ".webp",
  "image/gif": ".gif",
  "video/mp4": ".mp4",
  "audio/ogg": ".ogg",
  "audio/mpeg": ".mp3",
  "audio/mp4": ".m4a",
  "application/pdf": ".pdf",
  "application/vnd.openxmlformats-officedocument.wordprocessingml.document": ".docx",
  "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet": ".xlsx",
  "application/vnd.openxmlformats-officedocument.presentationml.presentation": ".pptx",
  "text/plain": ".txt",
  "text/csv": ".csv",
};

export function inferExtension(mime, fallbackName = "") {
  if (fallbackName && extname(fallbackName)) {
    return extname(fallbackName);
  }
  const cleanMime = String(mime || "").split(";")[0].trim().toLowerCase();
  return MIME_TO_EXT[cleanMime] || ".bin";
}

export function sanitizeFilename(name) {
  return basename(String(name || "attachment"))
    .replace(/[^a-zA-Z0-9._-]/g, "_")
    .replace(/_+/g, "_")
    .slice(0, 120);
}

function readJsonBody(req, maxBytes = 2 * 1024 * 1024) {
  return new Promise((resolvePromise, rejectPromise) => {
    let body = "";
    req.on("data", (chunk) => {
      body += chunk.toString("utf8");
      if (body.length > maxBytes) {
        rejectPromise(new Error("Request payload too large"));
        req.destroy();
      }
    });
    req.on("end", () => {
      if (!body.trim()) return resolvePromise({});
      try {
        resolvePromise(JSON.parse(body));
      } catch {
        rejectPromise(new Error("Invalid JSON body"));
      }
    });
    req.on("error", rejectPromise);
  });
}

function jsonResponse(res, status, payload) {
  res.writeHead(status, {
    "Content-Type": "application/json; charset=utf-8",
    "Cache-Control": "no-store",
  });
  res.end(JSON.stringify(payload));
}

export class WhatsAppBaileysBridge {
  constructor({
    dataDir,
    terminalQr = false,
    autoConnect = true,
    socketFactory = null,
    mediaDownloader = null,
    spawner = undefined,
    logger = pino({ level: process.env.WA_LOG_LEVEL || "silent" }),
  } = {}) {
    this.paths = getPaths(dataDir);
    this.logger = logger;
    this.terminalQr = terminalQr;
    this.autoConnect = autoConnect;
    this.socketFactory = socketFactory;
    this.mediaDownloader = mediaDownloader || downloadMediaMessage;

    this.store = new WhatsAppStore(this.paths.dbPath);
    this.settings = loadSettings(this.paths.dataDir);
    this.apiToken = process.env.HERMES_WHATSAPP_BRIDGE_TOKEN || randomBytes(24).toString("hex");
    this.uiToken = randomBytes(24).toString("hex");

    this.inboxWatcher = new InboxWatcher({
      paths: this.paths,
      getSettings: () => this.settings,
      spawner,
    });
    this.inboxWatcher.setReactUpdater(async (cJid, key, emoji) => {
      if (this.sock?.sendMessage && key) {
        await this.sock.sendMessage(cJid, { react: { text: emoji, key } });
      }
    });

    this.sock = null;
    this.connectionState = "disconnected";
    this.qrRaw = null;
    this.qrSvg = null;
    this.selfJid = null;
    this.selfLid = null;
    this.lastDisconnectReason = null;
    this.reconnectTimer = null;
    this.stopping = false;
    this.servers = [];
    this.processedMessageIds = new Set();
    this.lastStartCheckInTs = 0;
    this.lastGroupSyncTs = 0;
  }

  async syncGroupNames({ force = false, ttlMs = 10 * 60 * 1000 } = {}) {
    if (!this.sock) return 0;
    const now = Date.now();
    if (!force && this.lastGroupSyncTs && now - this.lastGroupSyncTs < ttlMs) {
      return 0;
    }
    this.lastGroupSyncTs = now;
    let updated = 0;
    if (typeof this.sock.groupFetchAllParticipating === "function") {
      try {
        const all = await this.sock.groupFetchAllParticipating();
        for (const [jid, meta] of Object.entries(all || {})) {
          const subject = String(meta?.subject || "").trim();
          if (jid && subject) {
            this.store.upsertChat({ jid, name: subject });
            updated++;
          }
        }
        return updated;
      } catch {
        // Fall through to per-group metadata fallback
      }
    }
    if (typeof this.sock.groupMetadata === "function") {
      const groups = this.store.listChats({ onlyGroups: true, limit: 100 });
      for (const g of groups) {
        const looksRaw = !g.raw_name || String(g.raw_name).includes("@");
        if (!looksRaw) continue;
        try {
          const meta = await this.sock.groupMetadata(g.jid);
          if (meta?.subject) {
            this.store.upsertChat({ jid: g.jid, name: meta.subject });
            updated++;
          }
        } catch {
          // Non-fatal
        }
      }
    }
    return updated;
  }

  #rememberMessageId(id) {
    if (!id) return false;
    if (this.processedMessageIds.has(id)) return true;
    this.processedMessageIds.add(id);
    if (this.processedMessageIds.size > 500) {
      const oldest = this.processedMessageIds.values().next().value;
      this.processedMessageIds.delete(oldest);
    }
    return false;
  }

  async markMessageRead(chatJid, waKey) {
    if (!waKey || !this.sock || typeof this.sock.readMessages !== "function") return false;
    try {
      await this.sock.readMessages([waKey]);
      return true;
    } catch {
      return false;
    }
  }

  async setTypingPresence(chatJid, state = "composing") {
    if (!chatJid || !this.sock || typeof this.sock.sendPresenceUpdate !== "function") return false;
    try {
      if (state === "composing" && typeof this.sock.presenceSubscribe === "function") {
        await this.sock.presenceSubscribe(chatJid);
      }
      await this.sock.sendPresenceUpdate(state, chatJid);
      return true;
    } catch {
      return false;
    }
  }

  async sendStartupCheckIns({ force = false } = {}) {
    if (!this.sock?.sendMessage) return [];
    const cooldownMs = Math.max(0, Number(this.settings.startupCheckInCooldownSeconds ?? 600)) * 1000;
    const now = Date.now();
    if (!force && this.lastStartCheckInTs && now - this.lastStartCheckInTs < cooldownMs) {
      return [];
    }
    const routes = Array.isArray(this.settings.groupRoutes)
      ? this.settings.groupRoutes.filter((r) => r && r.enabled !== false && r.checkInOnStart && r.groupJid)
      : [];
    if (routes.length === 0) return [];
    this.lastStartCheckInTs = now;
    const sent = [];
    for (const r of routes) {
      const label = r.domain ? ` · ${r.domain}` : "";
      const text = `● Bridge online${label}`;
      try {
        await this.sock.sendMessage(r.groupJid, { text });
        sent.push(r.groupJid);
      } catch {
        // Non-fatal
      }
    }
    return sent;
  }

  async sendShutdownCheckIns({ timeoutMs = 1500 } = {}) {
    if (!this.sock?.sendMessage || this.settings.sendShutdownCheckIn === false) return [];
    const routes = Array.isArray(this.settings.groupRoutes)
      ? this.settings.groupRoutes.filter((r) => r && r.enabled !== false && r.checkInOnStart && r.groupJid)
      : [];
    if (routes.length === 0) return [];
    const sendAll = async () => {
      const sent = [];
      for (const r of routes) {
        const label = r.domain ? ` · ${r.domain}` : "";
        try {
          await this.sock.sendMessage(r.groupJid, { text: `○ Bridge going offline${label}` });
          sent.push(r.groupJid);
        } catch {
          // Non-fatal
        }
      }
      return sent;
    };
    const timer = new Promise((r) => setTimeout(() => r([]), timeoutMs));
    return Promise.race([sendAll(), timer]);
  }

  getSelfJids() {
    return [this.selfJid, this.selfLid].filter(Boolean);
  }

  resolveRecipientJid(recipient) {
    if (!recipient) throw new Error("Recipient is required");
    const raw = String(recipient).trim();
    if (raw === "self" || raw === "me") {
      if (!this.selfJid) {
        throw new Error("Bridge is not paired yet; cannot resolve 'self' JID");
      }
      return this.selfJid;
    }
    if (raw.includes("@")) {
      return raw;
    }
    // Check if digits-only phone number
    const digits = raw.replace(/[^\d]/g, "");
    if (/^\+?\d[\d\s().-]{6,}$/.test(raw) && digits.length >= 7) {
      return `${digits}@s.whatsapp.net`;
    }
    // Otherwise search chat/contact name in SQLite
    const chat = this.store.resolveChat(raw);
    if (chat?.jid) return chat.jid;
    throw new Error(`Could not resolve WhatsApp chat or phone number for "${recipient}"`);
  }

  async connectWhatsApp() {
    if (this.stopping) return;
    clearTimeout(this.reconnectTimer);

    this.connectionState = "connecting";
    let sock;

    if (this.socketFactory) {
      sock = await this.socketFactory(this);
    } else {
      const { state, saveCreds } = await useMultiFileAuthState(this.paths.sessionDir);
      let version;
      try {
        const latest = await fetchLatestBaileysVersion();
        version = latest.version;
      } catch {
        version = undefined;
      }

      sock = makeWASocket({
        ...(version ? { version } : {}),
        auth: state,
        logger: this.logger,
        printQRInTerminal: false,
        browser: Browsers.windows("Antigravity"),
        syncFullHistory: true,
        markOnlineOnConnect: false,
        getMessage: async (key) => {
          if (!key?.remoteJid || !key?.id) return undefined;
          const row = this.store.getMessage(key.remoteJid, key.id);
          if (!row?.raw_json) return undefined;
          return reviveWaMessage(row.raw_json)?.message || undefined;
        },
      });

      sock.ev.on("creds.update", saveCreds);
    }

    this.sock = sock;
    this.#bindSocketEvents(sock);
  }

  #bindSocketEvents(sock) {
    sock.ev.on("connection.update", async (update) => {
      const { connection, lastDisconnect, qr } = update;

      if (qr) {
        this.qrRaw = qr;
        this.connectionState = "awaiting_qr_scan";
        try {
          this.qrSvg = await QRCode.toString(qr, { type: "svg", margin: 1 });
          if (this.terminalQr) {
            const termQr = await QRCode.toString(qr, { type: "terminal", small: true });
            console.log("\nScan this QR code in WhatsApp -> Linked Devices:\n" + termQr);
          }
        } catch {
          this.qrSvg = null;
        }
      }

      if (connection === "open") {
        this.connectionState = "connected";
        this.qrRaw = null;
        this.qrSvg = null;
        this.lastDisconnectReason = null;
        if (sock.user?.id) {
          this.selfJid = jidNormalizedUser(sock.user.id);
        }
        if (sock.user?.lid) {
          this.selfLid = jidNormalizedUser(sock.user.lid);
        }
        if (this.selfJid) {
          this.store.upsertContact({
            jid: this.selfJid,
            name: sock.user?.name || "Me (Self)",
            lid: this.selfLid,
          });
        }
        this.syncGroupNames({ force: true }).catch(() => {});
        this.sendStartupCheckIns().catch(() => {});
      }

      if (connection === "close") {
        const statusCode =
          lastDisconnect?.error?.output?.statusCode ??
          lastDisconnect?.error?.data?.statusCode ??
          null;
        const loggedOut = statusCode === DisconnectReason.loggedOut;
        this.connectionState = "disconnected";
        this.lastDisconnectReason = loggedOut
          ? "Logged out from phone (scan QR to relink)"
          : `Disconnected${statusCode ? ` (code ${statusCode})` : ""}`;

        if (loggedOut) {
          // Clear stale credentials so fresh QR is generated on reconnect
          try {
            rmSync(this.paths.sessionDir, { recursive: true, force: true });
            mkdirSync(this.paths.sessionDir, { recursive: true });
          } catch {
            // Ignore cleanup errors
          }
        } else if (!this.stopping && this.autoConnect) {
          this.reconnectTimer = setTimeout(() => {
            this.connectWhatsApp().catch(() => {});
          }, 3500);
        }
      }
    });

    // Initial & on-demand history sync from WhatsApp multi-device
    sock.ev.on("messaging-history.set", ({ chats = [], contacts = [], messages = [] }) => {
      try {
        this.store.db.exec("BEGIN");
        for (const c of chats) {
          this.store.upsertChat({
            jid: c.id,
            name: c.name || c.subject || null,
            unreadCount: typeof c.unreadCount === "number" ? c.unreadCount : null,
            lastMessageTs: c.conversationTimestamp || null,
          });
        }
        for (const ct of contacts) {
          this.store.upsertContact({
            jid: ct.id,
            name: ct.name || ct.verifiedName || null,
            notifyName: ct.notify || null,
            lid: ct.lid || null,
          });
        }
        for (const m of messages) {
          this.store.upsertWaMessage(m);
        }
        this.store.db.exec("COMMIT");
      } catch {
        try {
          this.store.db.exec("ROLLBACK");
        } catch {
          // Ignore
        }
      }
    });

    sock.ev.on("chats.upsert", (chats = []) => {
      for (const c of chats) {
        this.store.upsertChat({
          jid: c.id,
          name: c.name || c.subject || null,
          unreadCount: typeof c.unreadCount === "number" ? c.unreadCount : null,
          lastMessageTs: c.conversationTimestamp || null,
        });
      }
    });

    sock.ev.on("groups.upsert", (groups = []) => {
      for (const g of groups) {
        this.store.upsertChat({
          jid: g.id,
          name: g.subject || null,
        });
      }
    });

    sock.ev.on("contacts.upsert", (contacts = []) => {
      for (const ct of contacts) {
        this.store.upsertContact({
          jid: ct.id,
          name: ct.name || ct.verifiedName || null,
          notifyName: ct.notify || null,
          lid: ct.lid || null,
        });
      }
    });

    sock.ev.on("messages.upsert", async ({ messages = [], type }) => {
      for (const m of messages) {
        const parsed = this.store.upsertWaMessage(m);
        if (!parsed || type !== "notify") continue;
        const dedupId = `${parsed.chatJid}:${parsed.id || parsed.messageId || ""}`;
        if (parsed.id && this.#rememberMessageId(dedupId)) continue;

        // Ensure group name is known so Inbox Group matching works right away
        let chatRecord = this.store.getChat(parsed.chatJid);
        if (
          parsed.chatJid.endsWith("@g.us") &&
          (!chatRecord?.raw_name) &&
          typeof sock.groupMetadata === "function"
        ) {
          try {
            const meta = await sock.groupMetadata(parsed.chatJid);
            if (meta?.subject) {
              this.store.upsertChat({ jid: parsed.chatJid, name: meta.subject });
              chatRecord = this.store.getChat(parsed.chatJid);
            }
          } catch {
            // Non-fatal
          }
        }

        // 1. Resolve Group-to-Project route & Sender Privilege policy (silent-by-default)
        const chatName = chatRecord?.display_name || "";
        const selfJids = this.getSelfJids();
        const groupRoute = parsed.chatJid.endsWith("@g.us")
          ? resolveGroupRoute({ chatJid: parsed.chatJid, chatName, settings: this.settings })
          : { mapped: false, mode: "direct" };
        const senderPolicy = resolveSenderPolicy({
          senderJid: parsed.senderJid,
          fromMe: Boolean(parsed.fromMe),
          selfJids,
          settings: this.settings,
          dataDir: this.paths.dataDir,
          groupRoute,
        });

        // 2. Passive Project Inbox Drop (untrusted data only — zero replies, zero execution)
        if (groupRoute.mapped) {
          let localMediaPath = null;
          if (groupRoute.captureFiles && parsed.mediaType) {
            try {
              const dl = await this.downloadMediaForMessage(parsed.chatJid, parsed.id || parsed.messageId);
              localMediaPath = dl?.localPath || null;
            } catch {
              // Non-fatal: still capture message metadata in project inbox
            }
          }
          try {
            recordProjectInboxDrop({
              dataDir: this.paths.dataDir,
              route: groupRoute,
              parsedMsg: parsed,
              chatName,
              localMediaPath,
            });
          } catch {
            // Non-fatal
          }
        }

        // 3. Command Lane Routing (allowlisted senders ONLY)
        const rawBody = (parsed.text || parsed.mediaCaption || "").trim();
        const targetMatch = parseTargetPrefix(rawBody);
        if (targetMatch && canInvokeTarget(senderPolicy, targetMatch.target)) {
          if (targetMatch.target === "hermes" || targetMatch.target === "davinci") {
            try {
              const queuedItem = enqueueAuthorizedDispatch({
                dataDir: this.paths.dataDir,
                target: targetMatch.target,
                prefixUsed: targetMatch.prefixUsed,
                instruction: targetMatch.instruction,
                parsedMsg: parsed,
                chatName,
                route: groupRoute,
                policy: senderPolicy,
              });
              if (groupRoute.autoMarkRead && m?.key) {
                this.markMessageRead(parsed.chatJid, m.key).catch(() => {});
              }
              const hermesUrl = process.env.HERMES_GATEWAY_URL || this.settings.hermesGatewayUrl || "";
              if (hermesUrl) {
                const hermesToken = process.env.HERMES_GATEWAY_TOKEN || "";
                const hermesSecret =
                  process.env.HERMES_WEBHOOK_SECRET || process.env.HERMES_GATEWAY_SECRET || "";
                const signatureMode = process.env.HERMES_WEBHOOK_SIGNATURE_MODE || "";
                forwardDispatchToHermes(queuedItem, {
                  hermesUrl,
                  hermesToken,
                  hermesSecret,
                  signatureMode,
                }).catch(() => {});
              }
            } catch {
              // Non-fatal
            }
          }
        }

        // Only allow Antigravity inbox watcher to fire when sender policy grants `allowAgy`
        if (!senderPolicy.allowAgy) {
          continue;
        }

        if (groupRoute.autoMarkRead && m?.key) {
          this.markMessageRead(parsed.chatJid, m.key).catch(() => {});
        }
        this.setTypingPresence(parsed.chatJid, "composing").catch(() => {});
        try {
          await this.inboxWatcher.handleLiveMessage({
            waMsg: m,
            parsedMsg: parsed,
            chatName,
            selfJids,
            downloadMediaFn: (cJid, mId) => this.downloadMediaForMessage(cJid, mId),
            reactFn: async (cJid, key, emoji) => {
              if (this.sock?.sendMessage) {
                await this.sock.sendMessage(cJid, { react: { text: emoji, key } });
              }
            },
          });
        } finally {
          this.setTypingPresence(parsed.chatJid, "paused").catch(() => {});
        }
      }
    });
  }

  async downloadMediaForMessage(chatJid, messageId) {
    const row = this.store.getMessage(chatJid, messageId);
    if (!row) {
      throw new Error(`Message ${messageId} not found in chat ${chatJid}`);
    }
    if (!row.media_type) {
      throw new Error(`Message ${messageId} does not contain downloadable media`);
    }
    if (row.local_media_path && existsSync(row.local_media_path)) {
      return {
        localPath: row.local_media_path,
        mimeType: row.media_mime,
        fileName: basename(row.local_media_path),
        cached: true,
      };
    }
    if (!row.raw_json) {
      throw new Error(`Raw message payload unavailable for media download (${messageId})`);
    }

    const waMsg = reviveWaMessage(row.raw_json);
    const buffer = await this.mediaDownloader(
      waMsg,
      "buffer",
      {},
      {
        logger: this.logger,
        reuploadRequest: this.sock?.updateMediaMessage
          ? this.sock.updateMediaMessage.bind(this.sock)
          : undefined,
      }
    );

    const ext = inferExtension(row.media_mime, row.media_filename);
    const base = row.media_filename
      ? sanitizeFilename(row.media_filename)
      : `${row.media_type}_${sanitizeFilename(messageId)}${ext}`;
    const finalName = `${row.timestamp}_${sanitizeFilename(messageId).slice(-8)}_${base}`;
    const localPath = join(this.paths.mediaDir, finalName);

    writeFileSync(localPath, buffer);
    this.store.setLocalMediaPath(chatJid, messageId, localPath);

    return {
      localPath,
      mimeType: row.media_mime,
      fileName: finalName,
      size: buffer.length,
      cached: false,
    };
  }

  decorateChatDisplay(chat) {
    if (!chat) return chat;
    const selfBases = this.getSelfJids().map((j) => j.split("@")[0].split(":")[0]);
    const chatBase = String(chat.jid || "").split("@")[0].split(":")[0];
    const isSelf =
      this.getSelfJids().includes(chat.jid) ||
      (chatBase && selfBases.includes(chatBase));

    const rawLabel = chat.display_name || chat.jid;
    const looksLikeRawJid = rawLabel.includes("@") || /^\d{8,}$/.test(rawLabel);
    const humanTitle = isSelf
      ? "Self / Notes"
      : looksLikeRawJid
      ? `+${chatBase}`
      : rawLabel;

    return {
      ...chat,
      is_self: isSelf,
      human_title: humanTitle,
    };
  }

  async sendTextMessage({
    recipient,
    text,
    quotedMessageId,
    fromAgy = false,
    origin = "mobile",
    executionId = "",
  }) {
    if (!text || !String(text).trim()) {
      throw new Error("Message text cannot be empty");
    }
    const jid = this.resolveRecipientJid(recipient);

    // Module A: Always close the AGY execution loop (updates inline card + flips ⏳ -> ✅)
    if (fromAgy) {
      await this.inboxWatcher.completeExecution({
        executionId,
        chatJid: jid,
        summary: String(text),
        ok: true,
      });
      // Respect "Reply in WhatsApp thread" toggle
      if (this.settings.replyInWhatsappThread === false) {
        return {
          ok: true,
          chatJid: jid,
          messageId: null,
          suppressedThreadReply: true,
          text: formatAgyReply(text),
        };
      }
    }

    if (!this.sock || this.connectionState !== "connected") {
      throw new Error(`WhatsApp bridge is not connected (state: ${this.connectionState})`);
    }

    const finalText = fromAgy ? formatAgyReply(text) : String(text);
    const effectiveOrigin = fromAgy ? "agy" : origin || "ide";
    let quoted;
    if (quotedMessageId) {
      const qRow = this.store.getMessage(jid, quotedMessageId);
      if (qRow?.raw_json) {
        quoted = reviveWaMessage(qRow.raw_json);
      }
    }

    const sent = await this.sock.sendMessage(jid, { text: finalText }, quoted ? { quoted } : undefined);
    if (sent?.key?.id) {
      const isUserCommand =
        !fromAgy &&
        /^\s*(?:@agy|\/agy|@hermes|\/hermes|@davinci|\/davinci)(?=$|[\s:,\-])/i.test(finalText);
      if (!isUserCommand) {
        this.inboxWatcher.markOutboundMessageId(sent.key.id);
      }
      this.store.upsertWaMessage(sent, { origin: effectiveOrigin });
    }
    return {
      ok: true,
      chatJid: jid,
      messageId: sent?.key?.id || null,
      text: finalText,
      origin: effectiveOrigin,
    };
  }

  async sendMediaMessage({ recipient, filePath, caption = "", mediaType = "auto", fileName, fromAgy = false }) {
    if (!this.sock || this.connectionState !== "connected") {
      throw new Error(`WhatsApp bridge is not connected (state: ${this.connectionState})`);
    }
    const absPath = resolve(String(filePath || ""));
    if (!existsSync(absPath)) {
      throw new Error(`File does not exist: ${absPath}`);
    }
    const jid = this.resolveRecipientJid(recipient);
    const buf = readFileSync(absPath);
    const actualName = fileName || basename(absPath);
    const ext = extname(actualName).toLowerCase();
    const finalCaption = fromAgy ? formatAgyReply(caption || `Shared file: ${actualName}`) : caption;

    let resolvedType = mediaType;
    if (!resolvedType || resolvedType === "auto") {
      if ([".jpg", ".jpeg", ".png", ".webp", ".gif"].includes(ext)) resolvedType = "image";
      else if ([".mp4", ".mov", ".mkv"].includes(ext)) resolvedType = "video";
      else if ([".ogg", ".mp3", ".m4a", ".wav"].includes(ext)) resolvedType = "audio";
      else resolvedType = "document";
    }

    let payload;
    if (resolvedType === "image") {
      payload = { image: buf, caption: finalCaption };
    } else if (resolvedType === "video") {
      payload = { video: buf, caption: finalCaption };
    } else if (resolvedType === "audio") {
      payload = { audio: buf, ptt: ext === ".ogg" };
    } else {
      payload = {
        document: buf,
        fileName: actualName,
        mimetype: "application/octet-stream",
        caption: finalCaption,
      };
    }

    const sent = await this.sock.sendMessage(jid, payload);
    if (sent?.key?.id) {
      this.inboxWatcher.markOutboundMessageId(sent.key.id);
      this.store.upsertWaMessage(sent);
    }
    return {
      ok: true,
      chatJid: jid,
      messageId: sent?.key?.id || null,
      mediaType: resolvedType,
      fileName: actualName,
    };
  }

  #isAuthorized(req) {
    // Reject unexpected cross-origin browser requests
    const origin = req.headers.origin;
    const allowedOrigins = (process.env.ALLOWED_ORIGINS || "")
      .split(",")
      .map((o) => o.trim())
      .filter(Boolean);
    if (
      origin &&
      !origin.startsWith("http://127.0.0.1:") &&
      !origin.startsWith("http://localhost:") &&
      !origin.startsWith("vscode-webview://") &&
      !allowedOrigins.includes(origin)
    ) {
      return false;
    }
    const auth = req.headers.authorization || "";
    if (auth === `Bearer ${this.apiToken}`) return true;
    const uiHeader = req.headers["x-bridge-token"];
    if (uiHeader === this.uiToken || uiHeader === this.apiToken) return true;
    return false;
  }

  createHttpHandler() {
    return async (req, res) => {
      try {
        const url = new URL(req.url || "/", "http://127.0.0.1");
        const pathname = url.pathname;

        // Public loopback UI & health check
        if (req.method === "GET" && (pathname === "/" || pathname === "/index.html")) {
          const brand = loadBrandConfig(this.paths.dataDir);
          const html = renderDashboardHtml({ uiToken: this.uiToken, brand });
          res.writeHead(200, {
            "Content-Type": "text/html; charset=utf-8",
            "Cache-Control": "no-store",
          });
          res.end(html);
          return;
        }

        if (req.method === "GET" && pathname === "/favicon.ico") {
          res.writeHead(204, { "Cache-Control": "public, max-age=86400" });
          res.end();
          return;
        }

        if (req.method === "GET" && (pathname === "/health" || pathname === "/api/health")) {
          jsonResponse(res, 200, {
            ok: true,
            status: this.connectionState,
            selfJid: this.selfJid,
            stats: this.store.getStats(),
          });
          return;
        }

        if (req.method === "POST" && pathname === "/api/internal/alert") {
          const remoteAddr = req.socket?.remoteAddress || "";
          const isDirectLoopback =
            ["127.0.0.1", "::1", "::ffff:127.0.0.1"].includes(remoteAddr) &&
            !req.headers["cf-connecting-ip"] &&
            !req.headers["x-forwarded-for"];
          if (!isDirectLoopback) {
            jsonResponse(res, 403, { ok: false, error: "Direct loopback only" });
            return;
          }
          const body = await readJsonBody(req);
          const category = String(body.category || "actionable").toUpperCase();
          const from = String(body.from || "unknown").slice(0, 120);
          const subject = String(body.subject || "(no subject)").slice(0, 120);
          const summary = String(body.summary || "").slice(0, 200);
          const draftTag = body.draft_created ? " · Draft ready in Gmail" : "";
          const text = `📧 [${category}] ${from} — ${subject}${summary ? `\n${summary}` : ""}${draftTag}`;
          try {
            const rawList = Array.isArray(body.recipients) && body.recipients.length > 0
              ? body.recipients
              : [body.recipient || "self"];
            const targets = Array.from(new Set(rawList.map((r) => String(r || "").trim()).filter(Boolean)));
            const results = [];
            for (const recipient of targets) {
              const result = await this.sendTextMessage({
                recipient,
                text,
                fromAgy: true,
                origin: "agy",
              });
              results.push(result);
            }
            jsonResponse(res, 200, { ok: true, results });
          } catch (err) {
            jsonResponse(res, 503, { ok: false, error: String(err?.message || err) });
          }
          return;
        }

        if (!this.#isAuthorized(req)) {
          jsonResponse(res, 401, { ok: false, error: "Unauthorized bridge request" });
          return;
        }

        if (req.method === "GET" && pathname === "/api/status") {
          const rawChats = this.store.listChats({ limit: 25 }).map((c) => this.decorateChatDisplay(c));
          const staleCommands = this.inboxWatcher.listStaleCommands().map((s) => ({
            staleId: s.staleId,
            chatJid: s.chatJid,
            chatName: s.chatName,
            ageMinutes: s.ageMinutes,
            prefixUsed: s.prefixUsed,
            instruction: s.instruction,
            timestamp: s.timestamp,
          }));
          jsonResponse(res, 200, {
            ok: true,
            connectionState: this.connectionState,
            selfJid: this.selfJid,
            selfLid: this.selfLid,
            qrSvg: this.qrSvg,
            hasQr: Boolean(this.qrRaw),
            lastDisconnectReason: this.lastDisconnectReason,
            mediaDir: this.paths.mediaDir,
            dbPath: this.paths.dbPath,
            stats: this.store.getStats(),
            settings: this.settings,
            recentChats: rawChats,
            inboxLogs: this.inboxWatcher.readRecentLogs(15),
            executions: this.inboxWatcher.listExecutions({ limit: 25 }).map(({ waKey, ...rest }) => rest),
            staleCommands,
          });
          return;
        }

        if (req.method === "GET" && pathname === "/api/chats") {
          const query = url.searchParams.get("query") || "";
          const limit = Number(url.searchParams.get("limit") || 30);
          const onlyGroups = url.searchParams.get("onlyGroups") === "true";
          if (onlyGroups) {
            const preview = this.store.listChats({ query, limit, onlyGroups: true });
            const hasUnnamed = preview.some(
              (c) => !c.raw_name && (!c.display_name || String(c.display_name).includes("@"))
            );
            if (hasUnnamed) {
              await this.syncGroupNames();
            }
          }
          jsonResponse(res, 200, {
            ok: true,
            chats: this.store
              .listChats({ query, limit, onlyGroups })
              .map((c) => this.decorateChatDisplay(c)),
          });
          return;
        }

        if (req.method === "GET" && (pathname === "/api/messages" || pathname === "/messages")) {
          const chatQuery = url.searchParams.get("chat") || url.searchParams.get("chatJid") || "";
          let chatJid = "";
          if (chatQuery) {
            const resolved = this.store.resolveChat(chatQuery);
            chatJid = resolved?.jid || chatQuery;
          }
          const query = url.searchParams.get("query") || "";
          const mediaOnly = url.searchParams.get("mediaOnly") === "true";
          const sinceTs = url.searchParams.get("sinceTs") ? Number(url.searchParams.get("sinceTs")) : null;
          const untilTs = url.searchParams.get("untilTs") ? Number(url.searchParams.get("untilTs")) : null;
          const limit = Number(url.searchParams.get("limit") || 50);

          jsonResponse(res, 200, {
            ok: true,
            messages: this.store.getMessages({ chatJid, query, mediaOnly, sinceTs, untilTs, limit }),
            executions: this.inboxWatcher
              .listExecutions({ chatJid, limit: 30 })
              .map(({ waKey, ...rest }) => rest),
          });
          return;
        }

        if (req.method === "GET" && pathname === "/api/transcript") {
          const chatParam = url.searchParams.get("chat") || url.searchParams.get("chatJid") || "";
          if (!chatParam) {
            jsonResponse(res, 400, { ok: false, error: "Missing 'chat' parameter" });
            return;
          }
          const resolved = this.store.resolveChat(chatParam);
          if (!resolved?.jid) {
            jsonResponse(res, 404, { ok: false, error: `Chat not found: ${chatParam}` });
            return;
          }
          const limit = Number(url.searchParams.get("limit") || 100);
          const sinceTs = url.searchParams.get("sinceTs") ? Number(url.searchParams.get("sinceTs")) : null;
          jsonResponse(res, 200, {
            ok: true,
            ...this.store.formatTranscript(resolved.jid, { limit, sinceTs }),
          });
          return;
        }

        if (req.method === "POST" && pathname === "/api/download-media") {
          const body = await readJsonBody(req);
          const chatResolved = this.store.resolveChat(body.chatJid || body.chat || "");
          const chatJid = chatResolved?.jid || body.chatJid;
          if (!chatJid || !body.messageId) {
            jsonResponse(res, 400, { ok: false, error: "Both chatJid and messageId are required" });
            return;
          }
          const result = await this.downloadMediaForMessage(chatJid, body.messageId);
          jsonResponse(res, 200, { ok: true, ...result });
          return;
        }

        if (req.method === "POST" && (pathname === "/api/send" || pathname === "/send")) {
          const body = await readJsonBody(req);
          const result = await this.sendTextMessage({
            recipient: body.recipient || body.to || body.chatJid,
            text: body.text || body.message,
            quotedMessageId: body.quotedMessageId,
            fromAgy: Boolean(body.fromAgy),
            origin: body.origin || (body.fromAgy ? "agy" : "ide"),
            executionId: body.executionId || "",
          });
          jsonResponse(res, 200, result);
          return;
        }

        if (req.method === "POST" && pathname === "/api/execution-complete") {
          const body = await readJsonBody(req);
          const updated = await this.inboxWatcher.completeExecution({
            executionId: body.executionId,
            chatJid: body.chatJid,
            summary: body.summary || "",
            ok: body.ok !== false,
          });
          jsonResponse(res, 200, { ok: true, execution: updated ? { ...updated, waKey: undefined } : null });
          return;
        }

        if (req.method === "POST" && pathname === "/api/run-stale") {
          const body = await readJsonBody(req);
          const result = await this.inboxWatcher.runStaleCommand({
            staleId: body.staleId,
            selfJids: this.getSelfJids(),
            downloadMediaFn: (cJid, mId) => this.downloadMediaForMessage(cJid, mId),
            reactFn: async (cJid, key, emoji) => {
              if (this.sock?.sendMessage && key) {
                await this.sock.sendMessage(cJid, { react: { text: emoji, key } });
              }
            },
          });
          jsonResponse(res, 200, { ok: true, ...result });
          return;
        }

        if (req.method === "POST" && pathname === "/api/dismiss-stale") {
          const body = await readJsonBody(req);
          this.inboxWatcher.dismissStaleCommand(body.staleId);
          jsonResponse(res, 200, { ok: true });
          return;
        }

        if (req.method === "POST" && pathname === "/api/open-vault") {
          const vaultDir = this.settings.seedVaultPath || "C:\\src\\seed-vault";
          if (process.platform !== "win32") {
            jsonResponse(res, 200, { ok: true, path: vaultDir, skipped: true });
            return;
          }
          if (existsSync(vaultDir)) {
            spawn("explorer.exe", [vaultDir], { detached: true, stdio: "ignore" }).unref();
          }
          jsonResponse(res, 200, { ok: true, path: vaultDir });
          return;
        }

        if (req.method === "POST" && (pathname === "/api/send-media" || pathname === "/send-media")) {
          const body = await readJsonBody(req);
          const result = await this.sendMediaMessage({
            recipient: body.recipient || body.to || body.chatJid,
            filePath: body.filePath,
            caption: body.caption || "",
            mediaType: body.mediaType || "auto",
            fileName: body.fileName,
            fromAgy: Boolean(body.fromAgy),
          });
          jsonResponse(res, 200, result);
          return;
        }

        if (req.method === "POST" && pathname === "/api/settings") {
          const rawPatch = await readJsonBody(req);
          const allowedKeys = new Set([
            "inboxEnabled",
            "replyInWhatsappThread",
            "inboxPrefixes",
            "allowedGroupNames",
            "trustedSenders",
            "quickChips",
            "autoDownloadInboxMedia",
            "staleThresholdSeconds",
            "agentModel",
          ]);
          const sanitizedPatch = {};
          if (rawPatch && typeof rawPatch === "object") {
            for (const [k, v] of Object.entries(rawPatch)) {
              if (allowedKeys.has(k)) {
                sanitizedPatch[k] = v;
              }
            }
          }
          this.settings = saveSettings(sanitizedPatch, this.paths.dataDir);
          jsonResponse(res, 200, { ok: true, settings: this.settings });
          return;
        }

        if (req.method === "GET" && pathname === "/api/routing") {
          const hermesGatewayUrl = process.env.HERMES_GATEWAY_URL || this.settings.hermesGatewayUrl || "";
          const hasHermesSecret = Boolean(
            process.env.HERMES_WEBHOOK_SECRET || process.env.HERMES_GATEWAY_SECRET
          );
          const hermesSignatureMode = (
            process.env.HERMES_WEBHOOK_SIGNATURE_MODE ||
            (hasHermesSecret ? "generic" : process.env.HERMES_GATEWAY_TOKEN ? "bearer" : "none")
          ).toLowerCase();
          jsonResponse(res, 200, {
            ok: true,
            presets: PRIVILEGE_PRESETS,
            hermesGatewayUrl,
            hermesGatewayConfigured: Boolean(hermesGatewayUrl),
            hermesWebhookSigned: hasHermesSecret,
            hermesSignatureMode,
            groupRoutes: this.settings.groupRoutes || [],
            contactPolicies: this.settings.contactPolicies || [],
            dispatchQueue: readJsonlTail(join(this.paths.dataDir, "dispatch-queue.jsonl"), 30),
          });
          return;
        }

        if (req.method === "GET" && pathname === "/api/intake/summary") {
          const limit = Number(url.searchParams.get("limit") || 25);
          const emailDataDir = process.env.EMAIL_BRIDGE_DATA_DIR || "";
          const staleCommandCount = this.inboxWatcher.listStaleCommands().length;
          jsonResponse(
            res,
            200,
            buildIntakeSummary({
              waDataDir: this.paths.dataDir,
              emailDataDir,
              connectionState: this.connectionState,
              staleCommandCount,
              limit,
            })
          );
          return;
        }

        if (req.method === "POST" && pathname.startsWith("/api/intake/pickup/") && pathname.endsWith("/transition")) {
          const pickupId = decodeURIComponent(
            pathname.slice("/api/intake/pickup/".length, -"/transition".length)
          ).replace(/^\/+|\/+$/g, "");
          const body = await readJsonBody(req);
          const result = transitionPickupItem({
            waDataDir: this.paths.dataDir,
            emailDataDir: process.env.EMAIL_BRIDGE_DATA_DIR || "",
            pickupId,
            expectedStatus: body.expected_status,
            nextStatus: body.next_status,
            actor: body.actor,
            sessionId: body.session_id,
            idempotencyKey: body.idempotency_key,
            resolutionNote: body.resolution_note,
          });
          jsonResponse(res, result.httpStatus, result);
          return;
        }

        if (req.method === "POST" && pathname === "/api/routing") {
          const body = await readJsonBody(req);
          const patch = {};
          if (body.groupRoutes !== undefined) {
            const validated = validateAndSanitizeGroupRoutes(body.groupRoutes);
            if (!validated.ok) {
              jsonResponse(res, 400, { ok: false, error: validated.error });
              return;
            }
            patch.groupRoutes = validated.routes;
          }
          if (body.contactPolicies !== undefined) {
            const validated = validateAndSanitizeContactPolicies(body.contactPolicies);
            if (!validated.ok) {
              jsonResponse(res, 400, { ok: false, error: validated.error });
              return;
            }
            patch.contactPolicies = validated.policies;
          }
          this.settings = saveSettings(patch, this.paths.dataDir);
          jsonResponse(res, 200, {
            ok: true,
            groupRoutes: this.settings.groupRoutes,
            contactPolicies: this.settings.contactPolicies,
          });
          return;
        }

        if (req.method === "POST" && pathname === "/api/reconnect") {
          try {
            this.sock?.end?.(undefined);
          } catch {
            // Ignore
          }
          await this.connectWhatsApp();
          jsonResponse(res, 200, { ok: true, state: this.connectionState });
          return;
        }

        if (req.method === "POST" && pathname === "/api/logout") {
          try {
            await this.sock?.logout?.();
          } catch {
            // Ignore
          }
          rmSync(this.paths.sessionDir, { recursive: true, force: true });
          mkdirSync(this.paths.sessionDir, { recursive: true });
          await this.connectWhatsApp();
          jsonResponse(res, 200, { ok: true, state: this.connectionState });
          return;
        }

        jsonResponse(res, 404, { ok: false, error: `Unknown route: ${req.method} ${pathname}` });
      } catch (err) {
        jsonResponse(res, 500, { ok: false, error: err?.message || String(err) });
      }
    };
  }

  async #listenOnPort(port) {
    return new Promise((resolvePromise, rejectPromise) => {
      const srv = createServer(this.createHttpHandler());
      srv.once("error", rejectPromise);
      srv.listen(port, "127.0.0.1", () => {
        srv.removeListener("error", rejectPromise);
        this.servers.push(srv);
        resolvePromise(srv.address().port);
      });
    });
  }

  async start({ apiPort = Number(process.env.WHATSAPP_BRIDGE_PORT ?? DEFAULT_BRIDGE_PORT) } = {}) {
    const sidecarPort = process.env.ANTIGRAVITY_SIDECAR_WEB_PORT
      ? Number(process.env.ANTIGRAVITY_SIDECAR_WEB_PORT)
      : null;

    let boundApiPort = null;
    if (sidecarPort) {
      boundApiPort = await this.#listenOnPort(sidecarPort);
    }

    if (!sidecarPort || (apiPort && apiPort !== sidecarPort)) {
      try {
        boundApiPort = await this.#listenOnPort(apiPort);
      } catch {
        // Fallback to OS-assigned free port if default port is already bound
        if (!boundApiPort) {
          boundApiPort = await this.#listenOnPort(0);
        }
      }
    }

    const runtime = writeRuntimeInfo(
      {
        url: `http://127.0.0.1:${boundApiPort}`,
        port: boundApiPort,
        sidecarPort: sidecarPort || null,
        token: this.apiToken,
      },
      this.paths.dataDir
    );

    if (this.autoConnect) {
      await this.connectWhatsApp();
    }

    return runtime;
  }

  async stop() {
    this.stopping = true;
    clearTimeout(this.reconnectTimer);
    try {
      await this.sendShutdownCheckIns({ timeoutMs: 1500 });
    } catch {
      // Best-effort only
    }
    try {
      this.sock?.end?.(undefined);
    } catch {
      // Ignore
    }
    for (const srv of this.servers) {
      await new Promise((r) => srv.close(() => r()));
    }
    this.servers = [];
    this.store.close();
  }
}

const isDirectRun =
  process.argv[1] && pathToFileURL(resolve(process.argv[1])).href === import.meta.url;

if (isDirectRun) {
  const terminalQr = process.argv.includes("--terminal-qr");
  const bridge = new WhatsAppBaileysBridge({ terminalQr, autoConnect: true });

  const shutdown = async () => {
    await bridge.stop();
    process.exit(0);
  };
  process.on("SIGINT", shutdown);
  process.on("SIGTERM", shutdown);

  bridge.start().then((runtime) => {
    console.error(
      `[move-whatsapp-bridge] Listening on ${runtime.url} (Aux Pane port: ${runtime.sidecarPort || "n/a"})`
    );
  });
}
