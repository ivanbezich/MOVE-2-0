---
receipt_id: "GALILEO-SCOPING-OI-a2a-acp-20261225"
task_id: "OI-a2a-acp-inter-agent-protocol"
capability_id: "cap-galileo"
permission_executed: "return_report"
active_workspace: "move-common"
privacy_tier: "tier-0-public"
harness: "antigravity"
status: "scoping_complete"
created_at: "2026-12-26T01:22:00Z"
sources_checked:
  - "docs/knowledge/galileo-index.json (gal-delegation-*)"
  - "docs/architecture/MOVE_2_1_HOLONIC_ARCHITECTURE.md"
  - "continuity/items/OI-a2a-acp-inter-agent-protocol.yaml"
  - "Local CLI probes: agy --help, agy acp --help, hermes --help, hermes acp --help, hermes chat --help, codex --help, codex app-server --help"
  - "Web references: A2A v1.0 (Linux Foundation AAIF), ACP (Zed/JetBrains), Hermes Agent A2A/ACP"
---

# GALILEO CONCEIVE Scoping Report — `OI-a2a-acp-inter-agent-protocol`

> **Permission:** `return_report` (zero canonical `continuity/`, `governance/`, or `profile/` mutations).  
> **Scope:** Phase 2 evaluation of real A2A / ACP inter-agent protocols vs. local CLI subprocess invocation, MCP wrappers, and MOVE Async AI Bus.

---

## 1. True Seeker Verification: Local Harness Reality (2026-12-25)

Probing the three installed harnesses directly on this host reveals a clear asymmetry between **A2A** and **ACP**:

| Harness | Native A2A v1.0 | Native ACP (`stdio` JSON-RPC) | Non-Interactive CLI / Other IPC | Session Isolation Hooks |
| :--- | :--- | :--- | :--- | :--- |
| **Antigravity (`agy`)** | None | **Yes (`agy acp`)** — `--stdio`, `--process-per-session`, `--sandbox`, `--app-data-dir` | `agy -p` (`--input-format`/`--output-format stream-json`), `--no-server` | `--process-per-session` + isolated `--app-data-dir` / `--cli_dir_name` |
| **Hermes (`hermes`)** | None in local CLI (has `hermes peer` for Hermes-to-Hermes DMs & `hermes webhook`) | **Yes (`hermes acp`)** — `--check`, `--accept-hooks` (VS Code/Zed/JetBrains compatible) | `hermes chat -q --oneshot --format stream-json --source tool`, `hermes proxy` | `--source tool` tag (note: S-045 observed Desktop list leakage) or isolated profile `-p <profile>` |
| **Codex (`codex`)** | None | None natively (community `codex-acp` adapter exists) | `codex exec`, `codex app-server` (experimental `stdio://` / `ws://` JSON-RPC + `--ws-auth`) | `--no-daemon`, `-p <profile>`, `--sandbox read-only|workspace-write` |

**Key Correction / Finding:**
- **ACP (Zed/JetBrains)** is *not* IBM's deprecated ACP (which was absorbed into A2A under the Linux Foundation's Agentic AI Foundation).
- **2 of 3 MOVE harnesses (`agy` and `hermes`) already ship native ACP `stdio` servers today**, whereas **0 of 3 ship a native A2A v1.0 server/client** in our installed binaries.

---

## 2. Protocol Comparison Against MOVE 2.1 Architecture

| Layer / Protocol | Transport & Lifecycle | Best Fit in MOVE 2.1 | Tradeoffs / Risks |
| :--- | :--- | :--- | :--- |
| **MCP Wrapper** (`mcp-delegation-router`, live in Phase 1) | `stdio` / Streamable HTTP; synchronous tool call (`<= 90s`) | Bounded single-turn LLM offloading (`compression`, `triage`, `drafting`, `deep_reasoning`) | Not suited for multi-turn agent-to-agent negotiation or long interactive runs |
| **ACP (Agent Client Protocol)** | Local `stdio` JSON-RPC 2.0 (`initialize`, `session/new`, `session/prompt`, host-gated tool approvals) | **Local synchronous cross-harness orchestration** (e.g., Sync-Tower or DAVINCI driving `agy acp` / `hermes acp` in a worktree) | No native `codex acp` yet (needs `codex-acp` or `codex exec` fallback); local-machine only |
| **A2A v1.0** (Linux Foundation AAIF) | HTTP/JSON-RPC or gRPC; `/.well-known/agent-card.json` (RFC 8785), stateful `Task`, SSE/webhooks | **Cross-machine / cross-org peer holons** (e.g., `move-cloud-node` / `bus.opusmorph.com`, external orgs) | Requires running HTTP servers, auth/TLS, and custom wrappers for all 3 harnesses; overkill for local IPC |
| **Local CLI Subprocess** (`agy -p`, `hermes chat --oneshot`, `codex exec`) | One-shot process spawn (`stream-json` / `text`) | Simple stateless one-shot delegation & CI/smoke tests | Fragile output parsing, no mid-turn permission interception, session-list clutter |
| **MOVE Async AI Bus** (`scripts/ai_bus.py`) | Git/Drive envelopes + zero-trust R0 stamps | **Asynchronous, offline, auditable cross-holon handoffs** & human-gated intake | High latency; not for interactive turn-by-turn delegation |

---

## 3. Open Questions Assessment

1. **Standardization Choice:** A single protocol does *not* fit all 4 quadrants. MOVE's existing stack naturally layers by **locality** and **synchrony**:
   - *Bounded single-turn LLM offload:* **MCP** (`mcp-delegation-router` — done).
   - *Async / offline / cross-holon:* **MOVE Async AI Bus** (done).
   - *Local multi-turn harness-to-harness:* **ACP (`stdio`)** (native in `agy` + `hermes`, adapter/CLI fallback for `codex`).
   - *Remote / cross-machine peer holons:* **A2A v1.0** (deferred until a live remote peer requires it).
2. **Programmatic Session Isolation:**
   - `agy acp` exposes `--process-per-session` and `--app-data-dir` / `--cli_dir_name`, allowing clean separation from interactive human conversation lists.
   - `hermes` programmatic isolation needs a bounded verification probe comparing `hermes acp` vs. `hermes -p <automation-profile>` vs. `hermes chat --source tool` (to confirm Desktop UI filtering).
3. **Privacy-Tier (`LAW-06`), Trust & 5 Red Lines:**
   - **Rule 009:** Any protocol contract in `C:\src\move\` must stay vendor- and model-neutral (zero `config/routing.yaml`).
   - **LAW-06 / OWASP ASI01:** Cross-holon calls pass typed task/upgrade envelopes and artifacts only — never raw chat logs or `profile/` Soul mounts; incoming payloads are untrusted data and cannot waive any Red Line.
   - **ACP Governance Advantage:** Because ACP delegates tool/file/shell approval requests back to the host client, a MOVE ACP host can deterministically enforce the **5 Red Lines** (blocking `profile/` writes, `git push`, Tier-2 secret reads, and out-of-workspace escapes) at the protocol layer.

---

## 4. Live ACP v1 Smoke Probe Results (2026-12-25, Verified Read-Only)

Both native ACP servers passed a live `JSON-RPC 2.0` `initialize` (`protocolVersion: 1`) handshake over persistent `stdio` (zero files mutated, zero sessions created):

| Harness | Command | Latency | `protocolVersion` | `agentInfo` | Key Advertised Capabilities | Isolation Mechanism |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Antigravity** | `agy acp --stdio --process-per-session --disable-telemetry` | **0.15s** | `1` | `Antigravity ACP Server 1.6.4` | `loadSession`, `sessionCapabilities` (`resume`, `close`, `load`, `list`, `additionalDirectories`, `fork`), `mcpCapabilities.http`, `_meta.antigravity` (`tier`, `systemPrompt.append`, `autoReview`, `turnUsage`) | `--process-per-session` + isolated `--app-data-dir` / `--cli_dir_name` |
| **Hermes** | `hermes acp` (`hermes acp --check` -> `Hermes ACP check OK`) | **2.23s** | `1` | `hermes-agent 1.1.1` | `loadSession`, `sessionCapabilities` (`close`, `fork`, `list`, `resume`), `promptCapabilities.image` | Dedicated Hermes profile (`hermes profile create <automation-profile>` + `hermes -p <profile> acp`) isolates sessions DB from interactive default Desktop list |

**Protocol Gotcha Verified:** `hermes acp` loads plugins for ~2s before serving `initialize` and shuts down cleanly if `stdin` hits EOF early; any MOVE ACP host must keep `stdin` open across the full JSON-RPC request/response lifecycle.

---

## 5. Selected CONCEIVE Direction (Option A — Layered 4-Quadrant Standard)

Ivan selected **Option A** on 2026-12-25:
1. **Bounded single-turn LLM/tool offload:** Keep **MCP** (`mcp-delegation-router`, live in Phase 1).
2. **Async / offline / cross-holon handoffs:** Keep **MOVE Async AI Bus** (`scripts/ai_bus.py`).
3. **Local synchronous multi-turn cross-harness orchestration:** Standardize on **ACP v1 (`stdio` JSON-RPC 2.0)** — natively supported by `agy acp` and `hermes acp`, with `codex exec` (or optional `codex-acp` adapter) fallback for Codex.
4. **Remote / cross-machine peer holons (A2A v1.0):** Explicitly **deferred** until a live remote peer (`move-cloud-node` / external org holon) requires HTTP/JSON-RPC discovery and streaming.

**Ready for Gate-1 Promotion:** Next step (when approved) is drafting the Gate-1 Concept Brief (`CONCEPT_OI-a2a-acp-inter-agent-protocol.md`) + Gate-2 Execution Blueprint (`BLUEPRINT_OI-a2a-acp-inter-agent-protocol.md`) specifying the vendor-free MOVE ACP host/adapter contract, Red-Line permission interceptor, and isolated worker profile/session rules.
