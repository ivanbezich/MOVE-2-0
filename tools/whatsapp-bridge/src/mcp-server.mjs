/**
 * MOVE WhatsApp Bridge — Stdio Model Context Protocol (MCP) Server
 * SPDX-License-Identifier: MIT
 *
 * Credits & Attribution:
 * - MCP server transport & schema powered by @modelcontextprotocol/sdk (MIT) and zod (MIT).
 * - Interfaces with MOVE WhatsApp Bridge powered by @whiskeysockets/baileys (MIT, WhiskeySockets & contributors).
 * - Independently implemented for Google Antigravity; decoupled bridge concept inspired by Nous Research's hermes-agent (MIT).
 * - Disclaimer: Not affiliated with, endorsed by, or sponsored by WhatsApp LLC or Meta Platforms, Inc. See ../NOTICE.md.
 */
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { z } from "zod";
import { getPaths, loadSettings, readRuntimeInfo } from "./config.mjs";
import { WhatsAppStore } from "./store.mjs";

function parseSinceToEpochSeconds(since) {
  if (!since) return null;
  if (typeof since === "number") return since > 1e11 ? Math.floor(since / 1000) : Math.floor(since);
  const parsed = Date.parse(String(since));
  if (!Number.isNaN(parsed)) return Math.floor(parsed / 1000);
  const asNum = Number(since);
  if (Number.isFinite(asNum) && asNum > 0) {
    return asNum > 1e11 ? Math.floor(asNum / 1000) : Math.floor(asNum);
  }
  return null;
}

async function callBridgeApi(pathname, { method = "GET", body, dataDir } = {}) {
  const runtime = readRuntimeInfo(dataDir);
  if (!runtime?.url || !runtime?.token) {
    throw new Error(
      "MOVE WhatsApp Bridge daemon is not running yet. Enable the 'MOVE WhatsApp Bridge' sidecar in Antigravity (or run `npm start` in C:\\src\\move\\tools\\whatsapp-bridge) and scan the QR code."
    );
  }

  let res;
  try {
    res = await fetch(`${runtime.url}${pathname}`, {
      method,
      headers: {
        Authorization: `Bearer ${runtime.token}`,
        "Content-Type": "application/json",
      },
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch (err) {
    throw new Error(
      `Could not reach WhatsApp Baileys Bridge at ${runtime.url} (${err.message}). Make sure the WhatsApp Bridge sidecar is running.`
    );
  }

  const data = await res.json().catch(() => ({}));
  if (!res.ok || data.ok === false) {
    throw new Error(data.error || `Bridge HTTP ${res.status}`);
  }
  return data;
}

function withStore(dataDir, fn) {
  const paths = getPaths(dataDir);
  const store = new WhatsAppStore(paths.dbPath);
  try {
    return fn(store, paths);
  } finally {
    store.close();
  }
}

const __filename = fileURLToPath(import.meta.url);
const __dirname = dirname(__filename);
const ARTIFACT_SLICER_SCRIPT = resolve(__dirname, "../../../scripts/artifact_slicer.py");
export const DEFAULT_SLICE_THRESHOLD_BYTES = 16 * 1024;

export function maybeSkeletonizeOutput(
  objOrString,
  {
    dataDir,
    format = "auto",
    threshold = DEFAULT_SLICE_THRESHOLD_BYTES,
    slicerScript = ARTIFACT_SLICER_SCRIPT,
  } = {}
) {
  const text = typeof objOrString === "string" ? objOrString : JSON.stringify(objOrString, null, 2);
  if (Buffer.byteLength(text, "utf8") <= threshold) return text;
  if (!existsSync(slicerScript)) return text;

  const workspace = getPaths(dataDir).dataDir;
  const pyCmd = process.platform === "win32" ? "py" : "python3";
  const pyPrefix = process.platform === "win32" ? ["-3", "-B"] : ["-B"];
  const args = [
    ...pyPrefix,
    slicerScript,
    "skeletonize",
    "--input",
    "-",
    "--format",
    format,
    "--workspace",
    workspace,
    "--threshold",
    String(threshold),
  ];

  const res = spawnSync(pyCmd, args, {
    input: text,
    encoding: "utf8",
    timeout: 5000,
    maxBuffer: 4 * 1024 * 1024,
  });

  if (res.status === 0 && res.stdout && res.stdout.includes("[ARTIFACT_SKELETON ")) {
    return `${res.stdout.trimEnd()}\n[Private cache workspace: pass --workspace "${workspace}" to artifact_slicer.py peek]`;
  }
  return text;
}

function textResult(objOrString, sliceOpts) {
  const text = sliceOpts
    ? maybeSkeletonizeOutput(objOrString, sliceOpts)
    : typeof objOrString === "string"
    ? objOrString
    : JSON.stringify(objOrString, null, 2);
  return { content: [{ type: "text", text }] };
}

function errorResult(err) {
  return {
    isError: true,
    content: [{ type: "text", text: `Error: ${err?.message || String(err)}` }],
  };
}

export function createWhatsAppMcpServer({ dataDir = process.env.WHATSAPP_BRIDGE_DATA_DIR } = {}) {
  const server = new McpServer({
    name: "move-whatsapp-bridge-mcp",
    version: "1.0.0",
  });

  server.registerTool(
    "whatsapp_status",
    {
      description:
        "Check WhatsApp Baileys Bridge connection state, linked phone JID, QR pairing readiness, Inbox Watcher settings, and SQLite archive stats.",
      inputSchema: {},
    },
    async () => {
      try {
        const localInfo = withStore(dataDir, (store, paths) => ({
          stats: store.getStats(),
          settings: loadSettings(dataDir),
          mediaDir: paths.mediaDir,
          dbPath: paths.dbPath,
        }));

        try {
          const live = await callBridgeApi("/api/status", { dataDir });
          return textResult({
            bridgeRunning: true,
            connectionState: live.connectionState,
            selfJid: live.selfJid,
            awaitingQrScan: Boolean(live.hasQr && live.connectionState !== "connected"),
            stats: live.stats,
            mediaDir: live.mediaDir,
            inboxSettings: live.settings,
          });
        } catch (bridgeErr) {
          return textResult({
            bridgeRunning: false,
            note: bridgeErr.message,
            offlineArchiveAvailable: true,
            ...localInfo,
          });
        }
      } catch (err) {
        return errorResult(err);
      }
    }
  );

  server.registerTool(
    "whatsapp_list_chats",
    {
      description:
        "List or search synced WhatsApp chats and groups from the local archive, including message counts, shared media counts, and last message preview.",
      inputSchema: {
        query: z.string().optional().describe("Optional filter by contact name, group subject, phone number, or JID"),
        onlyGroups: z.boolean().optional().describe("Set true to return only group chats"),
        limit: z.number().int().min(1).max(200).optional().describe("Max chats to return (default 30)"),
      },
    },
    async ({ query = "", onlyGroups = false, limit = 30 }) => {
      try {
        const chats = withStore(dataDir, (store) =>
          store.listChats({ query, onlyGroups, limit })
        );
        return textResult({ count: chats.length, chats }, { dataDir, format: "json" });
      } catch (err) {
        return errorResult(err);
      }
    }
  );

  server.registerTool(
    "whatsapp_scrape_transcript",
    {
      description:
        "Scrape a chronological Markdown transcript of a WhatsApp chat or group for note-taking, summarization, or extracting action items and shared attachment references.",
      inputSchema: {
        chat: z
          .string()
          .describe("Chat JID (e.g. 12345@s.whatsapp.net or ...@g.us), contact name, or group subject"),
        limit: z
          .number()
          .int()
          .min(1)
          .max(500)
          .optional()
          .describe("Number of most recent messages to include in chronological order (default 100)"),
        since: z
          .string()
          .optional()
          .describe("Optional ISO-8601 timestamp (e.g. 2026-11-29T00:00:00Z) to only include messages after this time"),
      },
    },
    async ({ chat, limit = 100, since }) => {
      try {
        const sinceTs = parseSinceToEpochSeconds(since);
        const result = withStore(dataDir, (store) => {
          const resolved = store.resolveChat(chat);
          if (!resolved?.jid) {
            throw new Error(`No synced WhatsApp chat matched "${chat}". Call whatsapp_list_chats first to inspect available chats.`);
          }
          return store.formatTranscript(resolved.jid, { limit, sinceTs });
        });
        return textResult(result.transcript, { dataDir, format: "markdown" });
      } catch (err) {
        return errorResult(err);
      }
    }
  );

  server.registerTool(
    "whatsapp_search_messages",
    {
      description:
        "Search WhatsApp messages by keyword, sender, or filename across all chats or within a specific chat.",
      inputSchema: {
        query: z.string().optional().describe("Keyword to search in message text, captions, or attachment filenames"),
        chat: z.string().optional().describe("Optional chat name, phone number, or JID to scope the search"),
        mediaOnly: z.boolean().optional().describe("Set true to only return messages with shared files/media"),
        since: z.string().optional().describe("Optional ISO-8601 timestamp lower bound"),
        limit: z.number().int().min(1).max(200).optional().describe("Max messages to return (default 40)"),
      },
    },
    async ({ query = "", chat = "", mediaOnly = false, since, limit = 40 }) => {
      try {
        const sinceTs = parseSinceToEpochSeconds(since);
        const messages = withStore(dataDir, (store) => {
          let chatJid = "";
          if (chat) {
            const resolved = store.resolveChat(chat);
            if (!resolved?.jid) {
              throw new Error(`No synced WhatsApp chat matched "${chat}"`);
            }
            chatJid = resolved.jid;
          }
          return store.getMessages({ chatJid, query, mediaOnly, sinceTs, limit });
        });
        return textResult({ count: messages.length, messages }, { dataDir, format: "json" });
      } catch (err) {
        return errorResult(err);
      }
    }
  );

  server.registerTool(
    "whatsapp_list_shared_files",
    {
      description:
        "List documents, PDFs, images, voice notes, and videos shared in WhatsApp chats, including messageId and chatJid needed for whatsapp_download_media.",
      inputSchema: {
        chat: z.string().optional().describe("Optional chat name or JID to filter attachments"),
        query: z.string().optional().describe("Optional filename or caption filter"),
        limit: z.number().int().min(1).max(200).optional().describe("Max attachments to return (default 30)"),
      },
    },
    async ({ chat = "", query = "", limit = 30 }) => {
      try {
        const files = withStore(dataDir, (store) => {
          let chatJid = "";
          if (chat) {
            const resolved = store.resolveChat(chat);
            if (!resolved?.jid) {
              throw new Error(`No synced WhatsApp chat matched "${chat}"`);
            }
            chatJid = resolved.jid;
          }
          return store.getMessages({ chatJid, query, mediaOnly: true, limit });
        });
        return textResult({ count: files.length, files }, { dataDir, format: "json" });
      } catch (err) {
        return errorResult(err);
      }
    }
  );

  server.registerTool(
    "whatsapp_download_media",
    {
      description:
        "Download a file, document, image, audio/voice note, or video from a WhatsApp message to local disk and return its local file path.",
      inputSchema: {
        chat: z.string().describe("Chat JID or exact chat name where the file was shared"),
        messageId: z.string().describe("WhatsApp message ID (from whatsapp_list_shared_files or whatsapp_scrape_transcript)"),
      },
    },
    async ({ chat, messageId }) => {
      try {
        // Check if already downloaded on disk first
        const cached = withStore(dataDir, (store) => {
          const resolved = store.resolveChat(chat);
          const jid = resolved?.jid || chat;
          const msg = store.getMessage(jid, messageId);
          if (msg?.local_media_path && existsSync(msg.local_media_path)) {
            return {
              chatJid: jid,
              messageId,
              localPath: msg.local_media_path,
              mimeType: msg.media_mime,
              fileName: msg.media_filename,
              cached: true,
            };
          }
          return { chatJid: jid };
        });

        if (cached.localPath) {
          return textResult(cached);
        }

        const downloaded = await callBridgeApi("/api/download-media", {
          method: "POST",
          body: { chatJid: cached.chatJid, messageId },
          dataDir,
        });
        return textResult(downloaded);
      } catch (err) {
        return errorResult(err);
      }
    }
  );

  server.registerTool(
    "whatsapp_send_message",
    {
      description:
        "Send a WhatsApp text message via the Baileys bridge. Pass recipient='self' to message your own account, or a chat/group name, phone number, or JID.",
      inputSchema: {
        recipient: z
          .string()
          .describe("'self' (Message Yourself), a synced chat/group name, E.164 phone number, or JID"),
        text: z.string().min(1).describe("Message text or concise execution summary to send"),
        quotedMessageId: z.string().optional().describe("Optional message ID in the same chat to reply/quote"),
        executionId: z
          .string()
          .optional()
          .describe("Optional Execution ID from an incoming @AGY prompt to close its status card and flip ⏳ to ✅"),
      },
    },
    async ({ recipient, text, quotedMessageId, executionId }) => {
      try {
        const res = await callBridgeApi("/api/send", {
          method: "POST",
          body: { recipient, text, quotedMessageId, executionId, fromAgy: true },
          dataDir,
        });
        return textResult(res);
      } catch (err) {
        return errorResult(err);
      }
    }
  );

  server.registerTool(
    "whatsapp_send_file",
    {
      description:
        "Send a local file (document, PDF, image, audio, or video) to a WhatsApp chat via the Baileys bridge (automatically includes the '🪐 AGY Agent' divider header).",
      inputSchema: {
        recipient: z
          .string()
          .describe("'self', a synced chat/group name, E.164 phone number, or JID"),
        filePath: z.string().describe("Absolute path to the local file to send"),
        caption: z.string().optional().describe("Optional text caption"),
        mediaType: z
          .enum(["auto", "document", "image", "audio", "video"])
          .optional()
          .describe("Optional explicit media type (defaults to 'auto' based on file extension)"),
      },
    },
    async ({ recipient, filePath, caption = "", mediaType = "auto" }) => {
      try {
        const res = await callBridgeApi("/api/send-media", {
          method: "POST",
          body: { recipient, filePath, caption, mediaType, fromAgy: true },
          dataDir,
        });
        return textResult(res);
      } catch (err) {
        return errorResult(err);
      }
    }
  );

  return server;
}

const isDirectRun =
  process.argv[1] &&
  import.meta.url.endsWith(process.argv[1].replace(/\\/g, "/").split("/").pop());

if (isDirectRun) {
  const server = createWhatsAppMcpServer();
  const transport = new StdioServerTransport();
  server.connect(transport).catch((err) => {
    console.error("[whatsapp-baileys-mcp] Fatal error:", err);
    process.exit(1);
  });
}
