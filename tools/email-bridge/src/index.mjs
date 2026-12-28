/**
 * MOVE Email Bridge — Entrypoint & Hourly Scheduler Loop
 * SPDX-License-Identifier: MIT
 */
import { pathToFileURL } from "node:url";
import { loadConfig } from "./config.mjs";
import { createImapTransport, processPollCycle } from "./imap-client.mjs";

const healthState = {
  startedAt: null,
  lastPollAt: null,
  lastResult: null,
  lastError: null,
  running: false,
};

export function getHealthSnapshot() {
  return { ...healthState };
}

export async function runOnce({ env = process.env, transport, fetchImpl } = {}) {
  const config = loadConfig(env);
  const activeTransport = transport || createImapTransport(config);
  const result = await processPollCycle({
    transport: activeTransport,
    config,
    fetchImpl,
    now: new Date(),
  });
  healthState.lastPollAt = new Date().toISOString();
  healthState.lastResult = result;
  healthState.lastError = null;
  return result;
}

async function main() {
  const isOnce = process.argv.includes("--once");
  const config = loadConfig(process.env);
  const transport = createImapTransport(config);

  healthState.startedAt = new Date().toISOString();
  healthState.running = true;

  const tick = async () => {
    try {
      const result = await processPollCycle({ transport, config, now: new Date() });
      healthState.lastPollAt = new Date().toISOString();
      healthState.lastResult = result;
      healthState.lastError = null;
      console.log(JSON.stringify({ event: "email_bridge_poll", at: healthState.lastPollAt, ...result }));
    } catch (err) {
      healthState.lastError = String(err?.message || err);
      console.error(JSON.stringify({ event: "email_bridge_error", error: healthState.lastError }));
    }
  };

  await tick();
  if (isOnce) {
    healthState.running = false;
    return;
  }

  const intervalMs = config.pollIntervalMinutes * 60 * 1000;
  const timer = setInterval(tick, intervalMs);

  const shutdown = (signal) => {
    clearInterval(timer);
    healthState.running = false;
    console.log(JSON.stringify({ event: "email_bridge_shutdown", signal }));
    process.exit(0);
  };
  process.once("SIGINT", () => shutdown("SIGINT"));
  process.once("SIGTERM", () => shutdown("SIGTERM"));
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  main().catch((err) => {
    console.error(String(err?.message || err));
    process.exit(1);
  });
}
