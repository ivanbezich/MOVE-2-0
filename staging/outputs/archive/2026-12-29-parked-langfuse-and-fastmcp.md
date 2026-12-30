# Parked Tools: Langfuse (Self-Hosted) & FastMCP

- **Date:** 2026-12-29
- **Status:** `parked` (explicit Principal ruling — do not deploy now)
- **Origin:** DAVINCI critique of *Debrief: 4 Open-Source Tools to Upgrade MOVE 2.1*
- **Privacy Tier:** `tier-0-public`

## 1. Langfuse (Self-Hosted) — `langfuse/langfuse`
- **Why parked:** Adds a Docker Compose observability stack before a proven bottleneck exists in `C:\Users\Ivan\.move-delegation-router\runtime\routing_telemetry.jsonl` (21 KB as of 2026-12-29).
- **Re-entry trigger:** Revisit only if `routing_telemetry.jsonl` + Promptfoo eval outputs fail to diagnose multi-hop latency or KV-cache prefix misses.
- **Pre-requisite before adopting:** Measure raw prompt-cache metrics from provider/Ollama responses directly first; a trace UI does not fix prefix busting by itself.

## 2. FastMCP — `PrefectHQ/fastmcp` *(NOT `rainer85ah/mcp-server`)*
- **Correction:** The source debrief cited `rainer85ah/mcp-server`, which is a third-party Docker + Ollama + Open-WebUI + FastAPI boilerplate — **rejected**. Use the official framework [`PrefectHQ/fastmcp`](https://github.com/PrefectHQ/fastmcp).
- **Why parked:** Pattern is sound (thin read-only stdio MCP wrapper over `scripts/galileo_index.py`, `scripts/resource_register.py`, and `scripts/compile_mission_control.py`), but there is no active second sibling AI OS consumer demanding MCP access yet.
- **Re-entry trigger:** When provisioning a sibling AI OS (`OI-future-repos`) that needs typed, read-only `tier-0-public` queries against MOVE Core without duplicating scripts.
