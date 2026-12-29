/**
 * MOVE WhatsApp Bridge — Local CLI Reply Helper (Fallback when MCP send tool is disabled)
 * SPDX-License-Identifier: MIT
 */
import { readRuntimeInfo } from "./config.mjs";

const args = process.argv.slice(2);
let to = "self";
let executionId = "";
const textParts = [];

for (let i = 0; i < args.length; i++) {
  if (args[i] === "--to" && args[i + 1]) {
    to = args[++i];
  } else if (args[i] === "--exec" && args[i + 1]) {
    executionId = args[++i];
  } else {
    textParts.push(args[i]);
  }
}

const text = textParts.join(" ").trim();
if (!text) {
  console.error("Usage: node reply.mjs --to <chatJid> [--exec <executionId>] <message>");
  process.exit(1);
}

const runtime = readRuntimeInfo();
if (!runtime?.url || !runtime?.token) {
  console.error("MOVE WhatsApp Bridge is not running (bridge-runtime.json missing).");
  process.exit(1);
}

const res = await fetch(`${runtime.url}/api/send`, {
  method: "POST",
  headers: {
    Authorization: `Bearer ${runtime.token}`,
    "Content-Type": "application/json",
  },
  body: JSON.stringify({
    recipient: to,
    text,
    executionId,
    fromAgy: true,
  }),
});

const data = await res.json().catch(() => ({}));
if (!res.ok || !data.ok) {
  console.error("Failed to send reply:", data.error || `HTTP ${res.status}`);
  process.exit(1);
}

console.log(JSON.stringify(data, null, 2));
