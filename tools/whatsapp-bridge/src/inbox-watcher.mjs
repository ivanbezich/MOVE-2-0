/**
 * MOVE WhatsApp Bridge — Closed-Loop Execution Engine, Context Bundler & Multi-AI @AGY Router
 * SPDX-License-Identifier: MIT
 *
 * Credits & Attribution:
 * - Processes live multi-device events from @whiskeysockets/baileys (MIT, WhiskeySockets & contributors).
 * - Independently implemented for Google Antigravity (`agentapi`) & MOVE S.E.E.D. (`seed.py`);
 *   decoupled bridge concept inspired by Nous Research's hermes-agent (MIT).
 * - Disclaimer: Not affiliated with or endorsed by WhatsApp LLC or Meta Platforms, Inc. See ../NOTICE.md.
 */
import { spawn } from "node:child_process";
import { appendFileSync, existsSync, readFileSync } from "node:fs";
import { homedir } from "node:os";
import { join } from "node:path";
import { isAgyFormattedMessage } from "./config.mjs";

function resolveAgentApiCommand() {
  if (process.platform === "win32") {
    // Prefer language_server.exe directly (shell: false) because agentapi.bat / cmd.exe
    // truncates multi-line prompts and mangles quotes.
    const lsExe = join(
      homedir(),
      "AppData",
      "Local",
      "Programs",
      "antigravity",
      "resources",
      "bin",
      "language_server.exe"
    );
    if (existsSync(lsExe)) return lsExe;
    const bat = join(homedir(), ".gemini", "antigravity", "bin", "agentapi.bat");
    if (existsSync(bat)) return bat;
  } else {
    const bin = join(homedir(), ".gemini", "antigravity", "bin", "agentapi");
    if (existsSync(bin)) return bin;
  }
  return "agentapi";
}

function defaultSpawnAgentConversation({ model = "flash", title, prompt }) {
  return new Promise((resolve) => {
    const cmd = resolveAgentApiCommand();
    const isDirectLs = cmd.toLowerCase().endsWith("language_server.exe");
    const baseArgs = isDirectLs ? ["agentapi"] : [];
    const args = [
      ...baseArgs,
      "new-conversation",
      `--model=${model || "flash"}`,
      `--title=${title}`,
      prompt,
    ];

    const useShell = process.platform === "win32" && cmd.toLowerCase().endsWith(".bat");
    const child = spawn(cmd, args, {
      shell: useShell,
      windowsHide: true,
      stdio: ["ignore", "pipe", "pipe"],
    });

    let stdout = "";
    let stderr = "";
    child.stdout?.on("data", (d) => {
      stdout += d.toString();
    });
    child.stderr?.on("data", (d) => {
      stderr += d.toString();
    });
    child.on("error", (err) => {
      resolve({ ok: false, error: err.message });
    });
    child.on("close", (code) => {
      resolve({
        ok: code === 0,
        exitCode: code,
        stdout: stdout.trim(),
        stderr: stderr.trim(),
      });
    });
  });
}

export function classifyIncomingInstruction(instruction) {
  const text = String(instruction || "");
  const routes = [];

  const isSeedIdea =
    /\b(?:save\s+(?:this|it)\s+(?:as\s+)?(?:an?\s+)?idea|save\s+(?:an?\s+)?idea|seed\s+register|seed\s+vault|seed\s+pipeline|new\s+seed|add\s+(?:to\s+)?seed|log\s+(?:this\s+)?idea|capture\s+(?:this\s+)?idea)\b/i.test(
      text
    );
  if (isSeedIdea) {
    routes.push("seed_register");
  }

  const isReminder = /\b(?:remind\s+me|set\s+(?:a\s+)?reminder|schedule\s+(?:a\s+)?reminder|follow[\s-]?up\s+later)\b/i.test(
    text
  );
  if (isReminder) {
    routes.push("reminder");
  }

  if (routes.length === 0) {
    routes.push("general");
  }
  return routes;
}

function normalizeDigits(jidOrNumber) {
  return String(jidOrNumber || "").split("@")[0].split(":")[0].replace(/[^\d]/g, "");
}

/**
 * Verifies strict sender authorization (self account OR trusted E.164 allowlist)
 * and strict leading @AGY / /AGY token isolation (passing @hermes, @claude untouched).
 */
export function matchInboxTrigger({ parsedMsg, chatName = "", selfJids = [], settings }) {
  if (!settings?.inboxEnabled) return null;
  if (!parsedMsg) return null;

  // 1. Strict Sender Verification (self account OR explicit trustedSenders allowlist)
  const normalizedSender = (parsedMsg.senderJid || "").split(":")[0];
  const senderDigits = normalizeDigits(parsedMsg.senderJid);
  const trustedList = (settings.trustedSenders || []).map(normalizeDigits).filter(Boolean);

  const isAuthorizedSender =
    Boolean(parsedMsg.fromMe) ||
    selfJids.some((j) => j && j.split(":")[0] === normalizedSender) ||
    (senderDigits && trustedList.includes(senderDigits));

  if (!isAuthorizedSender) {
    return null;
  }

  const rawBody = (parsedMsg.text || parsedMsg.mediaCaption || "").trim();
  const isVoiceOrMedia = Boolean(parsedMsg.mediaType);
  if (!rawBody && !isVoiceOrMedia) {
    return null;
  }

  // 2. Never trigger on AGY's own formatted replies ("from AGY:")
  if (isAgyFormattedMessage(rawBody)) {
    return null;
  }

  // 3. Allowed Chats filter (empty = all chats & self-messages)
  const allowedGroups = (settings.allowedGroupNames || [])
    .map((g) => g.toLowerCase().trim())
    .filter(Boolean);
  if (parsedMsg.chatJid?.endsWith("@g.us") && allowedGroups.length > 0) {
    const normalizedChatName = String(chatName || "").toLowerCase().trim();
    if (!allowedGroups.includes(normalizedChatName)) {
      return null;
    }
  }

  // 4. Voice note sent directly in dedicated self-chat without text caption (Module B)
  const isSelfChat = selfJids.some((j) => j && j.split(":")[0] === parsedMsg.chatJid.split(":")[0]);
  if (
    isSelfChat &&
    (parsedMsg.mediaType === "voice" || parsedMsg.mediaType === "audio") &&
    (!rawBody || rawBody.startsWith("[Voice note") || rawBody.startsWith("[Audio"))
  ) {
    return {
      prefixUsed: "@AGY (Voice)",
      reason: "@AGY (Voice) -> general",
      routes: ["general"],
      instruction: "Transcribe this WhatsApp voice note and execute or capture the note appropriately.",
      isVoiceAuto: true,
    };
  }

  // 5. STRICT LEADING PREFIX MATCH (@AGY or /AGY at position 0; ignores @hermes, @claude, etc.)
  const prefixes = (settings.inboxPrefixes || ["@AGY", "/AGY"]).filter(Boolean);
  for (const prefix of prefixes) {
    const lowerPrefix = prefix.toLowerCase();
    if (rawBody.toLowerCase().startsWith(lowerPrefix)) {
      const rest = rawBody.slice(prefix.length);
      if (rest.length > 0 && !/^[\s:,\-]/.test(rest)) {
        continue;
      }
      const instruction = rest.replace(/^[\s:,\-]+/, "").trim();
      if (!instruction && !isVoiceOrMedia) return null;

      const finalInstruction =
        instruction ||
        (parsedMsg.mediaType === "voice" || parsedMsg.mediaType === "audio"
          ? "Transcribe this WhatsApp voice note and execute its instruction."
          : "Inspect the attached WhatsApp media.");
      const routes = classifyIncomingInstruction(finalInstruction);
      return {
        prefixUsed: prefix.toUpperCase(),
        reason: `${prefix.toUpperCase()} -> ${routes.join("+")}`,
        routes,
        instruction: finalInstruction,
      };
    }
  }

  return null;
}

export function buildAgentInboxPrompt({
  executionId,
  instruction,
  routes = ["general"],
  chatJid,
  chatName,
  messageId,
  timestamp,
  quotedText,
  localMediaPath,
  mediaType,
  mediaFilename,
  settings,
}) {
  const isoTime = new Date((timestamp || Math.floor(Date.now() / 1000)) * 1000).toISOString();
  const seedScript = settings?.seedScriptPath || "C:\\src\\seed-pipeline\\scripts\\seed.py";
  const seedVault = settings?.seedVaultPath || "C:\\src\\seed-vault";
  const moveRepo = settings?.moveRepoPath || "C:\\src\\move";

  // Module B: Media & Screenshot Context Injection + Quoted-Reply Context Bundling
  let enrichedInstruction = instruction;
  if (localMediaPath) {
    enrichedInstruction += `\n[Attached media: ${localMediaPath}]`;
  }

  const quotedSection = quotedText
    ? [
        "",
        "Quoted WhatsApp Message Context (User swipe-replied to this message):",
        '"""',
        quotedText,
        '"""',
      ].join("\n")
    : "";

  const voiceSection =
    localMediaPath && (mediaType === "voice" || mediaType === "audio")
      ? [
          "",
          `Voice Note Detected (${mediaFilename || "audio.ogg"}):`,
          `- First read/transcribe the audio file at \`${localMediaPath}\` (using \`read_file\` or \`gemini-api\` transcription skill), then carry out the transcribed request.`,
        ].join("\n")
      : "";

  const routeInstructions = [];

  if (routes.includes("seed_register")) {
    routeInstructions.push(
      "### Route: S.E.E.D. Idea Register (`seed-vault`)",
      "Register this idea in MOVE's S.E.E.D. Private Vault (`tier-1-personal-private`):",
      "```powershell",
      `python "${seedScript}" --vault "${seedVault}" new "<Concise Idea Title>" --author "Ivan Bezich" --source "whatsapp:@AGY" --spark sporadic --priority medium --note "<2-5 line raw spark summary>"`,
      `python "${seedScript}" --vault "${seedVault}" index`,
      `python "${seedScript}" --vault "${seedVault}" lint`,
      "```",
      "Privacy Guardrail: `seed-vault` is strictly local-only (`tier-1-personal-private`). NEVER push `seed-vault` to GitHub and NEVER mirror raw seed drafts to Notion."
    );
  }

  if (routes.includes("reminder")) {
    routeInstructions.push(
      "### Route: Reminder / Follow-Up",
      "Schedule the requested reminder via Google Calendar (`gcalendar` skill) or Antigravity's `/schedule` tools and confirm the scheduled time."
    );
  }

  if (routes.includes("general")) {
    routeInstructions.push(
      "### Route: General MOVE / Antigravity Instruction",
      `Execute the requested action within the MOVE Ecosystem (\`${moveRepo}\` and sibling repos as appropriate, respecting \`AGENTS.md\` boundaries; internal skills like \`/Scriba\` or Notion tools may be invoked freely).`
    );
  }

  return [
    "You were explicitly invoked via `@AGY` / `/AGY` through the MOVE WhatsApp Bridge.",
    "",
    `Execution ID: ${executionId}`,
    `Source Chat: ${chatName || chatJid} (${chatJid})`,
    `Message ID: ${messageId}`,
    `Sent At: ${isoTime}`,
    `Detected Route(s): ${routes.join(", ")}`,
    quotedSection,
    voiceSection,
    "",
    "User Instruction:",
    '"""',
    enrichedInstruction,
    '"""',
    "",
    ...routeInstructions,
    "",
    "### Mandatory Closed-Loop Completion Step",
    "When finished, call `whatsapp_send_message` to close the execution loop (updates the sidecar inline AGY status card + flips the mobile WhatsApp reaction from ⏳ to ✅, and replies in thread if enabled):",
    `- recipient: "${chatJid}"`,
    `- executionId: "${executionId}"`,
    "- text: Concise 1-3 line summary of what you checked, created, or updated.",
    "",
    "*(Fallback: if `whatsapp_send_message` is not enabled in MCP, run `node C:/src/move/tools/whatsapp-bridge/src/reply.mjs --to \"" +
      chatJid +
      "\" --exec \"" +
      executionId +
      "\" \"<summary>\"` via `run_command`.)*",
  ]
    .filter((line) => line !== undefined)
    .join("\n");
}

export class InboxWatcher {
  constructor({ paths, getSettings, spawner = defaultSpawnAgentConversation }) {
    this.paths = paths;
    this.getSettings = getSettings;
    this.spawner = spawner;
    this.outboundIds = new Set();
    this.processedIds = new Set();
    this.executions = new Map(); // executionId -> execution card state
    this.staleQueue = new Map(); // uniqueKey -> pending stale item (>15m old)
    this.reactUpdater = null;
  }

  setReactUpdater(fn) {
    this.reactUpdater = fn;
  }

  markOutboundMessageId(id) {
    if (!id) return;
    this.outboundIds.add(id);
    if (this.outboundIds.size > 1000) {
      const oldest = this.outboundIds.values().next().value;
      this.outboundIds.delete(oldest);
    }
  }

  listExecutions({ chatJid = "", limit = 40 } = {}) {
    const all = Array.from(this.executions.values());
    const filtered = chatJid ? all.filter((e) => e.chatJid === chatJid) : all;
    return filtered.slice(-limit);
  }

  listStaleCommands() {
    return Array.from(this.staleQueue.values());
  }

  dismissStaleCommand(staleId) {
    return this.staleQueue.delete(staleId);
  }

  async completeExecution({ executionId, chatJid, summary = "", ok = true }) {
    let target = executionId ? this.executions.get(executionId) : null;
    if (!target && chatJid) {
      // Match most recent running execution in that chat
      const candidates = Array.from(this.executions.values()).filter(
        (e) => e.chatJid === chatJid && (e.status === "running" || e.status === "queued")
      );
      target = candidates[candidates.length - 1] || null;
    }
    if (!target) return null;

    const nowMs = Date.now();
    target.status = ok ? "completed" : "error";
    target.completedAt = Math.floor(nowMs / 1000);
    target.durationSec = Math.max(1, Math.round((nowMs - target.startedAtMs) / 1000));
    if (summary) {
      target.summary = summary.replace(/^(?:[\u{1F300}-\u{1FAFF}\u2600-\u27BF]\s*)?\*?from\s+agy:\*?\s*/iu, "").trim();
    }

    const settings = this.getSettings();
    const emoji = ok ? settings.ackCompletedEmoji || "\u2705" : settings.ackErrorEmoji || "\u274C";
    if (this.reactUpdater && target.waKey && emoji) {
      try {
        await this.reactUpdater(target.chatJid, target.waKey, emoji);
      } catch {
        // Non-fatal
      }
    }
    return target;
  }

  readRecentLogs(limit = 25) {
    if (!existsSync(this.paths.inboxLogPath)) return [];
    try {
      const lines = readFileSync(this.paths.inboxLogPath, "utf8")
        .split(/\r?\n/)
        .filter(Boolean);
      return lines
        .slice(-limit)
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

  #appendLog(entry) {
    try {
      appendFileSync(this.paths.inboxLogPath, JSON.stringify(entry) + "\n", "utf8");
    } catch {
      // Ignore logging errors
    }
  }

  async handleLiveMessage({
    waMsg,
    parsedMsg,
    chatName,
    selfJids,
    downloadMediaFn,
    reactFn,
    bypassStaleCheck = false,
  }) {
    if (!parsedMsg?.id || !parsedMsg?.chatJid) return { triggered: false };
    const uniqueKey = `${parsedMsg.chatJid}:${parsedMsg.id}`;

    if (this.outboundIds.has(parsedMsg.id) || (!bypassStaleCheck && this.processedIds.has(uniqueKey))) {
      return { triggered: false, skipped: "duplicate_or_outbound" };
    }

    const settings = this.getSettings();
    const match = matchInboxTrigger({ parsedMsg, chatName, selfJids, settings });
    if (!match) {
      return { triggered: false };
    }

    this.processedIds.add(uniqueKey);
    if (this.processedIds.size > 2000) {
      const first = this.processedIds.values().next().value;
      this.processedIds.delete(first);
    }

    // Module C: Offline Catch-Up Queue (<15 min auto-execute, >15 min hold for confirmation)
    const nowSec = Math.floor(Date.now() / 1000);
    const ageSec = Math.max(0, nowSec - (parsedMsg.timestamp || nowSec));
    const staleThreshold = Number(settings.staleThresholdSeconds ?? 900);
    if (!bypassStaleCheck && staleThreshold > 0 && ageSec > staleThreshold) {
      const staleItem = {
        staleId: uniqueKey,
        chatJid: parsedMsg.chatJid,
        chatName: chatName || parsedMsg.chatJid,
        messageId: parsedMsg.id,
        timestamp: parsedMsg.timestamp,
        ageMinutes: Math.round(ageSec / 60),
        prefixUsed: match.prefixUsed,
        instruction: match.instruction,
        waMsg,
        parsedMsg,
      };
      this.staleQueue.set(uniqueKey, staleItem);
      return { triggered: false, queuedStale: true, staleItem };
    }

    this.staleQueue.delete(uniqueKey);

    // Module A: Immediate ⏳ reaction acknowledgment on mobile WhatsApp
    const ackEmoji = settings.ackReceivedEmoji || "\u23F3";
    if (ackEmoji && reactFn && waMsg?.key) {
      try {
        await reactFn(parsedMsg.chatJid, waMsg.key, ackEmoji);
      } catch {
        // Non-fatal
      }
    }

    let localMediaPath = null;
    if (parsedMsg.mediaType && settings.autoDownloadInboxMedia && downloadMediaFn) {
      try {
        const dl = await downloadMediaFn(parsedMsg.chatJid, parsedMsg.id);
        localMediaPath = dl?.localPath || null;
      } catch {
        // Continue
      }
    }

    const executionId = `exec_${Date.now()}_${parsedMsg.id.slice(-6)}`;
    const startedAtMs = Date.now();
    const execRecord = {
      executionId,
      chatJid: parsedMsg.chatJid,
      chatName: chatName || parsedMsg.chatJid,
      sourceMessageId: parsedMsg.id,
      waKey: waMsg?.key || null,
      prefixUsed: match.prefixUsed,
      routes: match.routes,
      instruction: match.instruction,
      quotedText: parsedMsg.quotedText || null,
      localMediaPath,
      status: "running",
      startedAtMs,
      timestamp: Math.max(parsedMsg.timestamp || 0, Math.floor(startedAtMs / 1000)),
      completedAt: null,
      durationSec: null,
      summary: "Executing in Antigravity...",
    };
    this.executions.set(executionId, execRecord);
    if (this.executions.size > 200) {
      const oldestKey = this.executions.keys().next().value;
      this.executions.delete(oldestKey);
    }

    const snippet = match.instruction.replace(/\s+/g, " ").slice(0, 48);
    const title = `@AGY: ${snippet || "WhatsApp Instruction"}`;
    const prompt = buildAgentInboxPrompt({
      executionId,
      instruction: match.instruction,
      routes: match.routes,
      chatJid: parsedMsg.chatJid,
      chatName,
      messageId: parsedMsg.id,
      timestamp: parsedMsg.timestamp,
      quotedText: parsedMsg.quotedText,
      localMediaPath,
      mediaType: parsedMsg.mediaType,
      mediaFilename: parsedMsg.mediaFilename,
      settings,
    });

    const spawnResult = await this.spawner({
      model: settings.agentModel || "flash",
      title,
      prompt,
    });

    if (!spawnResult?.ok) {
      await this.completeExecution({
        executionId,
        chatJid: parsedMsg.chatJid,
        summary: `Failed to launch AGY session: ${spawnResult?.error || spawnResult?.stderr || "unknown error"}`,
        ok: false,
      });
    }

    const logEntry = {
      executionId,
      timestamp: new Date().toISOString(),
      chatJid: parsedMsg.chatJid,
      chatName: chatName || parsedMsg.chatJid,
      messageId: parsedMsg.id,
      prefixUsed: match.prefixUsed,
      reason: match.reason,
      routes: match.routes,
      instruction: match.instruction,
      quotedText: parsedMsg.quotedText || null,
      localMediaPath,
      ok: Boolean(spawnResult?.ok),
      output: spawnResult?.stdout || spawnResult?.error || spawnResult?.stderr || "",
    };
    this.#appendLog(logEntry);

    return { triggered: true, executionId, logEntry };
  }

  async runStaleCommand({ staleId, selfJids, downloadMediaFn, reactFn }) {
    const item = this.staleQueue.get(staleId);
    if (!item) throw new Error(`Stale command not found: ${staleId}`);
    this.staleQueue.delete(staleId);
    return this.handleLiveMessage({
      waMsg: item.waMsg,
      parsedMsg: item.parsedMsg,
      chatName: item.chatName,
      selfJids,
      downloadMediaFn,
      reactFn,
      bypassStaleCheck: true,
    });
  }
}
