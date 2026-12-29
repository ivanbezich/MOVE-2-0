/**
 * MOVE WhatsApp Bridge — Concurrent WAL-Mode SQLite Store & Transcript Formatter
 * SPDX-License-Identifier: MIT
 *
 * Credits & Attribution:
 * - Uses BufferJSON media-key serialization from @whiskeysockets/baileys (MIT, WhiskeySockets & contributors).
 * - Built on Node.js native node:sqlite (MIT, OpenJS Foundation).
 * - Independently implemented for Google Antigravity; architecture inspired by Nous Research's hermes-agent (MIT).
 * - Disclaimer: Not affiliated with or endorsed by WhatsApp LLC or Meta Platforms, Inc. See ../NOTICE.md.
 */
import { DatabaseSync } from "node:sqlite";
import { BufferJSON } from "@whiskeysockets/baileys";

export function reviveWaMessage(rawJson) {
  if (!rawJson) return null;
  return JSON.parse(rawJson, BufferJSON.reviver);
}

/**
 * Normalizes WhatsApp timestamps (seconds, ms, or Long-like { low, high }) to epoch seconds.
 */
export function normalizeTimestamp(raw) {
  if (raw == null) return Math.floor(Date.now() / 1000);
  let num = raw;
  if (typeof raw === "object") {
    if (typeof raw.toNumber === "function") {
      num = raw.toNumber();
    } else if (typeof raw.low === "number") {
      num = raw.low >>> 0;
    } else {
      num = Number(raw);
    }
  } else {
    num = Number(raw);
  }
  if (!Number.isFinite(num) || num <= 0) return Math.floor(Date.now() / 1000);
  // Convert ms to seconds if needed
  if (num > 1e11) return Math.floor(num / 1000);
  return Math.floor(num);
}

/**
 * Unwraps ephemeral / viewOnce / edited / documentWithCaption wrappers in Baileys WAMessage.message.
 */
export function unwrapMessageContent(msgContent) {
  let m = msgContent;
  for (let depth = 0; depth < 6 && m; depth++) {
    if (m.ephemeralMessage?.message) {
      m = m.ephemeralMessage.message;
    } else if (m.viewOnceMessage?.message) {
      m = m.viewOnceMessage.message;
    } else if (m.viewOnceMessageV2?.message) {
      m = m.viewOnceMessageV2.message;
    } else if (m.viewOnceMessageV2Extension?.message) {
      m = m.viewOnceMessageV2Extension.message;
    } else if (m.documentWithCaptionMessage?.message) {
      m = m.documentWithCaptionMessage.message;
    } else if (m.editedMessage?.message?.protocolMessage?.editedMessage) {
      m = m.editedMessage.message.protocolMessage.editedMessage;
    } else if (m.protocolMessage?.editedMessage) {
      m = m.protocolMessage.editedMessage;
    } else {
      break;
    }
  }
  return m || null;
}

/**
 * Extracts text, media details, and quoted message context from a Baileys WAMessage.
 */
export function extractMessageFields(waMsg) {
  const key = waMsg?.key || {};
  const chatJid = key.remoteJid || "";
  const id = key.id || "";
  const fromMe = Boolean(key.fromMe);
  const senderJid = key.participant || (fromMe ? "me" : chatJid);
  const senderName = waMsg?.pushName || null;
  const timestamp = normalizeTimestamp(waMsg?.messageTimestamp);

  const inner = unwrapMessageContent(waMsg?.message);
  if (!inner) {
    return null;
  }

  // Skip protocol-only noise (key distribution, history sync notifications, reactions without text)
  if (
    (inner.protocolMessage && !inner.protocolMessage.editedMessage) ||
    inner.senderKeyDistributionMessage &&
      Object.keys(inner).length === 1
  ) {
    return null;
  }

  let text = "";
  let mediaType = null;
  let mediaMime = null;
  let mediaFilename = null;
  let mediaCaption = null;
  let mediaSize = null;
  let contextInfo = null;

  if (typeof inner.conversation === "string") {
    text = inner.conversation;
  } else if (inner.extendedTextMessage) {
    text = inner.extendedTextMessage.text || "";
    contextInfo = inner.extendedTextMessage.contextInfo;
  } else if (inner.imageMessage) {
    mediaType = "image";
    mediaMime = inner.imageMessage.mimetype || "image/jpeg";
    mediaCaption = inner.imageMessage.caption || "";
    text = mediaCaption;
    mediaSize = Number(inner.imageMessage.fileLength || 0) || null;
    contextInfo = inner.imageMessage.contextInfo;
  } else if (inner.documentMessage) {
    mediaType = "document";
    mediaMime = inner.documentMessage.mimetype || "application/octet-stream";
    mediaFilename = inner.documentMessage.fileName || inner.documentMessage.title || null;
    mediaCaption = inner.documentMessage.caption || "";
    text = mediaCaption || (mediaFilename ? `[Document: ${mediaFilename}]` : "");
    mediaSize = Number(inner.documentMessage.fileLength || 0) || null;
    contextInfo = inner.documentMessage.contextInfo;
  } else if (inner.audioMessage) {
    mediaType = inner.audioMessage.ptt ? "voice" : "audio";
    mediaMime = inner.audioMessage.mimetype || "audio/ogg";
    const secs = Number(inner.audioMessage.seconds || 0);
    text = secs ? `[${mediaType === "voice" ? "Voice note" : "Audio"}: ${secs}s]` : `[${mediaType === "voice" ? "Voice note" : "Audio"}]`;
    mediaSize = Number(inner.audioMessage.fileLength || 0) || null;
    contextInfo = inner.audioMessage.contextInfo;
  } else if (inner.videoMessage) {
    mediaType = "video";
    mediaMime = inner.videoMessage.mimetype || "video/mp4";
    mediaCaption = inner.videoMessage.caption || "";
    text = mediaCaption;
    mediaSize = Number(inner.videoMessage.fileLength || 0) || null;
    contextInfo = inner.videoMessage.contextInfo;
  } else if (inner.stickerMessage) {
    mediaType = "sticker";
    mediaMime = inner.stickerMessage.mimetype || "image/webp";
    text = "[Sticker]";
    contextInfo = inner.stickerMessage.contextInfo;
  } else if (inner.locationMessage) {
    const loc = inner.locationMessage;
    text = `[Location: ${loc.degreesLatitude}, ${loc.degreesLongitude}${loc.name ? ` (${loc.name})` : ""}]`;
    contextInfo = loc.contextInfo;
  } else if (inner.contactMessage) {
    text = `[Contact: ${inner.contactMessage.displayName || "vcard"}]`;
    contextInfo = inner.contactMessage.contextInfo;
  } else if (inner.pollCreationMessage || inner.pollCreationMessageV2 || inner.pollCreationMessageV3) {
    const poll = inner.pollCreationMessage || inner.pollCreationMessageV2 || inner.pollCreationMessageV3;
    const opts = (poll.options || []).map((o) => o.optionName).filter(Boolean).join(", ");
    text = `[Poll: ${poll.name || ""}${opts ? ` | Options: ${opts}` : ""}]`;
  } else if (inner.reactionMessage) {
    // Skip storing raw emoji reactions as standalone chat messages
    return null;
  } else {
    // Unknown subtype without text or media
    return null;
  }

  let quotedId = null;
  let quotedText = null;
  if (contextInfo?.stanzaId) {
    quotedId = contextInfo.stanzaId;
    const qm = unwrapMessageContent(contextInfo.quotedMessage);
    if (qm) {
      quotedText =
        qm.conversation ||
        qm.extendedTextMessage?.text ||
        qm.imageMessage?.caption ||
        qm.documentMessage?.fileName ||
        qm.videoMessage?.caption ||
        null;
    }
  }

  return {
    id,
    chatJid,
    senderJid,
    senderName,
    fromMe: fromMe ? 1 : 0,
    timestamp,
    text: text || "",
    mediaType,
    mediaMime,
    mediaFilename,
    mediaCaption,
    mediaSize,
    quotedId,
    quotedText,
    rawJson: JSON.stringify(waMsg, BufferJSON.replacer),
  };
}

export class WhatsAppStore {
  constructor(dbPath) {
    this.dbPath = dbPath;
    this.db = new DatabaseSync(dbPath);
    this.#init();
  }

  #init() {
    this.db.exec(`
      PRAGMA journal_mode = WAL;
      PRAGMA synchronous = NORMAL;
      PRAGMA busy_timeout = 5000;

      CREATE TABLE IF NOT EXISTS chats (
        jid TEXT PRIMARY KEY,
        name TEXT,
        is_group INTEGER NOT NULL DEFAULT 0,
        unread_count INTEGER NOT NULL DEFAULT 0,
        last_message_ts INTEGER NOT NULL DEFAULT 0,
        last_message_preview TEXT,
        updated_at INTEGER NOT NULL DEFAULT 0
      );

      CREATE TABLE IF NOT EXISTS contacts (
        jid TEXT PRIMARY KEY,
        name TEXT,
        notify_name TEXT,
        phone TEXT,
        lid TEXT,
        updated_at INTEGER NOT NULL DEFAULT 0
      );

      CREATE TABLE IF NOT EXISTS messages (
        id TEXT NOT NULL,
        chat_jid TEXT NOT NULL,
        sender_jid TEXT,
        sender_name TEXT,
        from_me INTEGER NOT NULL DEFAULT 0,
        timestamp INTEGER NOT NULL,
        text TEXT,
        media_type TEXT,
        media_mime TEXT,
        media_filename TEXT,
        media_caption TEXT,
        media_size INTEGER,
        local_media_path TEXT,
        quoted_id TEXT,
        quoted_text TEXT,
        origin TEXT NOT NULL DEFAULT 'mobile',
        raw_json TEXT,
        PRIMARY KEY (chat_jid, id)
      );

      CREATE INDEX IF NOT EXISTS idx_messages_chat_ts ON messages(chat_jid, timestamp DESC);
      CREATE INDEX IF NOT EXISTS idx_messages_ts ON messages(timestamp DESC);
      CREATE INDEX IF NOT EXISTS idx_messages_media ON messages(media_type) WHERE media_type IS NOT NULL;
    `);
    // Safe migration for existing whatsapp.db created before origin column existed
    try {
      this.db.exec("ALTER TABLE messages ADD COLUMN origin TEXT NOT NULL DEFAULT 'mobile';");
    } catch {
      // Column already exists
    }
  }

  close() {
    this.db.close();
  }

  upsertChat({ jid, name = null, unreadCount = null, lastMessageTs = null, lastMessagePreview = null }) {
    if (!jid || jid === "status@broadcast") return;
    const isGroup = jid.endsWith("@g.us") ? 1 : 0;
    const now = Math.floor(Date.now() / 1000);
    const stmt = this.db.prepare(`
      INSERT INTO chats (jid, name, is_group, unread_count, last_message_ts, last_message_preview, updated_at)
      VALUES (?, ?, ?, COALESCE(?, 0), COALESCE(?, 0), ?, ?)
      ON CONFLICT(jid) DO UPDATE SET
        name = COALESCE(excluded.name, chats.name),
        unread_count = COALESCE(?, chats.unread_count),
        last_message_ts = CASE
          WHEN COALESCE(?, 0) > chats.last_message_ts THEN ?
          ELSE chats.last_message_ts
        END,
        last_message_preview = CASE
          WHEN ? IS NOT NULL AND COALESCE(?, 0) >= chats.last_message_ts THEN ?
          ELSE chats.last_message_preview
        END,
        updated_at = excluded.updated_at
    `);
    stmt.run(
      jid,
      name || null,
      isGroup,
      unreadCount,
      lastMessageTs,
      lastMessagePreview,
      now,
      unreadCount,
      lastMessageTs,
      lastMessageTs,
      lastMessagePreview,
      lastMessageTs,
      lastMessagePreview
    );
  }

  upsertContact({ jid, name = null, notifyName = null, phone = null, lid = null }) {
    if (!jid) return;
    const now = Math.floor(Date.now() / 1000);
    const inferredPhone = phone || (jid.endsWith("@s.whatsapp.net") ? jid.split("@")[0] : null);
    const stmt = this.db.prepare(`
      INSERT INTO contacts (jid, name, notify_name, phone, lid, updated_at)
      VALUES (?, ?, ?, ?, ?, ?)
      ON CONFLICT(jid) DO UPDATE SET
        name = COALESCE(excluded.name, contacts.name),
        notify_name = COALESCE(excluded.notify_name, contacts.notify_name),
        phone = COALESCE(excluded.phone, contacts.phone),
        lid = COALESCE(excluded.lid, contacts.lid),
        updated_at = excluded.updated_at
    `);
    stmt.run(jid, name || null, notifyName || null, inferredPhone, lid || null, now);
  }

  upsertWaMessage(waMsg, { origin = "mobile" } = {}) {
    const parsed = extractMessageFields(waMsg);
    if (!parsed || !parsed.id || !parsed.chatJid || parsed.chatJid === "status@broadcast") {
      return null;
    }

    const stmt = this.db.prepare(`
      INSERT INTO messages (
        id, chat_jid, sender_jid, sender_name, from_me, timestamp, text,
        media_type, media_mime, media_filename, media_caption, media_size,
        quoted_id, quoted_text, origin, raw_json
      ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
      ON CONFLICT(chat_jid, id) DO UPDATE SET
        text = CASE WHEN excluded.text != '' THEN excluded.text ELSE messages.text END,
        sender_name = COALESCE(excluded.sender_name, messages.sender_name),
        media_type = COALESCE(excluded.media_type, messages.media_type),
        media_mime = COALESCE(excluded.media_mime, messages.media_mime),
        media_filename = COALESCE(excluded.media_filename, messages.media_filename),
        media_caption = COALESCE(excluded.media_caption, messages.media_caption),
        origin = CASE WHEN messages.origin = 'ide' OR messages.origin = 'agy' THEN messages.origin ELSE excluded.origin END,
        raw_json = COALESCE(excluded.raw_json, messages.raw_json)
    `);
    stmt.run(
      parsed.id,
      parsed.chatJid,
      parsed.senderJid,
      parsed.senderName,
      parsed.fromMe,
      parsed.timestamp,
      parsed.text,
      parsed.mediaType,
      parsed.mediaMime,
      parsed.mediaFilename,
      parsed.mediaCaption,
      parsed.mediaSize,
      parsed.quotedId,
      parsed.quotedText,
      origin,
      parsed.rawJson
    );

    const preview =
      parsed.text ||
      (parsed.mediaType ? `[${parsed.mediaType}${parsed.mediaFilename ? `: ${parsed.mediaFilename}` : ""}]` : "");

    this.upsertChat({
      jid: parsed.chatJid,
      name: !parsed.chatJid.endsWith("@g.us") && !parsed.fromMe ? parsed.senderName : null,
      lastMessageTs: parsed.timestamp,
      lastMessagePreview: preview.slice(0, 160),
    });

    if (parsed.senderName && parsed.senderJid && parsed.senderJid !== "me") {
      this.upsertContact({ jid: parsed.senderJid, notifyName: parsed.senderName });
    }

    return parsed;
  }

  setLocalMediaPath(chatJid, messageId, localPath) {
    const stmt = this.db.prepare(`
      UPDATE messages SET local_media_path = ? WHERE chat_jid = ? AND id = ?
    `);
    stmt.run(localPath, chatJid, messageId);
  }

  getChat(chatJid) {
    const stmt = this.db.prepare(`
      SELECT
        c.jid,
        COALESCE(c.name, ct.name, ct.notify_name, c.jid) AS display_name,
        c.name AS raw_name,
        c.is_group,
        c.unread_count,
        c.last_message_ts,
        c.last_message_preview
      FROM chats c
      LEFT JOIN contacts ct ON ct.jid = c.jid
      WHERE c.jid = ?
    `);
    return stmt.get(chatJid) || null;
  }

  resolveChat(queryOrJid) {
    if (!queryOrJid) return null;
    const trimmed = String(queryOrJid).trim();
    if (trimmed.includes("@")) {
      const exact = this.getChat(trimmed);
      if (exact) return exact;
      return { jid: trimmed, display_name: trimmed, is_group: trimmed.endsWith("@g.us") ? 1 : 0 };
    }
    const matches = this.listChats({ query: trimmed, limit: 5 });
    return matches[0] || null;
  }

  listChats({ query = "", limit = 30, onlyGroups = false } = {}) {
    const safeLimit = Math.max(1, Math.min(200, Number(limit) || 30));
    const params = [];
    const clauses = [];

    if (onlyGroups) {
      clauses.push("c.is_group = 1");
    }
    if (query && query.trim()) {
      const like = `%${query.trim()}%`;
      clauses.push(
        "(c.jid LIKE ? OR c.name LIKE ? OR ct.name LIKE ? OR ct.notify_name LIKE ? OR ct.phone LIKE ?)"
      );
      params.push(like, like, like, like, like);
    }

    const whereSql = clauses.length ? `WHERE ${clauses.join(" AND ")}` : "";
    const stmt = this.db.prepare(`
      SELECT
        c.jid,
        COALESCE(c.name, ct.name, ct.notify_name, c.jid) AS display_name,
        c.is_group,
        c.unread_count,
        c.last_message_ts,
        c.last_message_preview,
        (SELECT COUNT(*) FROM messages m WHERE m.chat_jid = c.jid) AS message_count,
        (SELECT COUNT(*) FROM messages m WHERE m.chat_jid = c.jid AND m.media_type IS NOT NULL) AS media_count
      FROM chats c
      LEFT JOIN contacts ct ON ct.jid = c.jid
      ${whereSql}
      ORDER BY c.last_message_ts DESC, c.updated_at DESC
      LIMIT ?
    `);
    params.push(safeLimit);
    return stmt.all(...params);
  }

  getMessage(chatJid, messageId) {
    const stmt = this.db.prepare(`
      SELECT * FROM messages WHERE chat_jid = ? AND id = ?
    `);
    return stmt.get(chatJid, messageId) || null;
  }

  getMessages({ chatJid, query = "", mediaOnly = false, sinceTs = null, untilTs = null, limit = 50 } = {}) {
    const safeLimit = Math.max(1, Math.min(500, Number(limit) || 50));
    const clauses = [];
    const params = [];

    if (chatJid) {
      clauses.push("m.chat_jid = ?");
      params.push(chatJid);
    }
    if (mediaOnly) {
      clauses.push("m.media_type IS NOT NULL");
    }
    if (sinceTs != null) {
      clauses.push("m.timestamp >= ?");
      params.push(normalizeTimestamp(sinceTs));
    }
    if (untilTs != null) {
      clauses.push("m.timestamp <= ?");
      params.push(normalizeTimestamp(untilTs));
    }
    if (query && query.trim()) {
      const like = `%${query.trim()}%`;
      clauses.push("(m.text LIKE ? OR m.media_filename LIKE ? OR m.media_caption LIKE ? OR m.sender_name LIKE ?)");
      params.push(like, like, like, like);
    }

    const whereSql = clauses.length ? `WHERE ${clauses.join(" AND ")}` : "";
    const stmt = this.db.prepare(`
      SELECT
        m.id,
        m.chat_jid,
        COALESCE(c.name, ct_chat.name, ct_chat.notify_name, m.chat_jid) AS chat_name,
        m.sender_jid,
        COALESCE(m.sender_name, ct_sender.name, ct_sender.notify_name, m.sender_jid) AS sender_display,
        m.from_me,
        m.timestamp,
        m.text,
        m.media_type,
        m.media_mime,
        m.media_filename,
        m.media_caption,
        m.media_size,
        m.local_media_path,
        m.quoted_id,
        m.quoted_text,
        m.origin
      FROM messages m
      LEFT JOIN chats c ON c.jid = m.chat_jid
      LEFT JOIN contacts ct_chat ON ct_chat.jid = m.chat_jid
      LEFT JOIN contacts ct_sender ON ct_sender.jid = m.sender_jid
      ${whereSql}
      ORDER BY m.timestamp DESC
      LIMIT ?
    `);
    params.push(safeLimit);
    return stmt.all(...params);
  }

  formatTranscript(chatJid, { limit = 100, sinceTs = null, untilTs = null } = {}) {
    const chat = this.getChat(chatJid) || { jid: chatJid, display_name: chatJid, is_group: 0 };
    const rowsDesc = this.getMessages({ chatJid, sinceTs, untilTs, limit });
    const rows = rowsDesc.reverse();

    const lines = [
      `# WhatsApp Transcript: ${chat.display_name} (${chat.jid})`,
      `Messages included: ${rows.length}`,
      "",
    ];

    for (const r of rows) {
      const iso = new Date(r.timestamp * 1000).toISOString().replace("T", " ").slice(0, 19) + "Z";
      const speaker = r.from_me ? "Me" : r.sender_display || r.sender_jid || "Unknown";
      const parts = [];
      if (r.quoted_text) {
        parts.push(`> Replying to: "${r.quoted_text.replace(/\r?\n/g, " ").slice(0, 100)}"`);
      }
      if (r.media_type) {
        const fileLabel = r.media_filename ? ` "${r.media_filename}"` : "";
        const downloaded = r.local_media_path ? ` -> saved at ${r.local_media_path}` : ` (message_id=${r.id})`;
        parts.push(`[Attachment: ${r.media_type}${fileLabel}${downloaded}]`);
      }
      if (r.text && (!r.media_type || !r.text.startsWith("["))) {
        parts.push(r.text);
      }
      lines.push(`[${iso}] **${speaker}**: ${parts.join(" ") || "(empty)"}`);
    }

    return {
      chat,
      messageCount: rows.length,
      transcript: lines.join("\n"),
      messages: rows,
    };
  }

  getStats() {
    const chats = this.db.prepare("SELECT COUNT(*) AS n FROM chats").get().n;
    const messages = this.db.prepare("SELECT COUNT(*) AS n FROM messages").get().n;
    const mediaMessages = this.db
      .prepare("SELECT COUNT(*) AS n FROM messages WHERE media_type IS NOT NULL")
      .get().n;
    const downloadedFiles = this.db
      .prepare("SELECT COUNT(*) AS n FROM messages WHERE local_media_path IS NOT NULL")
      .get().n;
    return { chats, messages, mediaMessages, downloadedFiles };
  }
}
