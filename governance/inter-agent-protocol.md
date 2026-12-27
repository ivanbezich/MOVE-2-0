# MOVE 2.1 Inter-Agent Protocol Standard — Layered 4-Quadrant Model

**Version:** `1.0.0`  
**Privacy Tier:** `tier-0-public` (stateless MOVE Common engine governance; zero `personal-intelligence` dependency, zero `config/routing.yaml`, zero concrete model or provider names per Harness-Owned Model Routing (`009`))  
**Source:** `OI-a2a-acp-inter-agent-protocol` (`docs/blueprints/BLUEPRINT_OI-a2a-acp-inter-agent-protocol.md`)

---

## 1. Layered 4-Quadrant Communication Standard

MOVE 2.1 separates inter-agent communication by **locality** and **synchrony** rather than forcing one protocol across every boundary:

| Quadrant | Communication Need | MOVE Standard | Status |
| :--- | :--- | :--- | :--- |
| **1. Local, Single-Turn LLM/Tool Offload** | Bounded compression, triage, drafting, or deep reasoning (`<= 90s`) | **MCP** (`mcp-delegation-router`, `config/delegation-scopes.yaml`) | **Active** |
| **2. Local, Multi-Turn Harness-to-Harness** | Host (DAVINCI, Sync-Tower, or verifier) driving a peer harness on local files with structured progress, cancellation, and protocol-layer permission gates | **ACP v1 (`stdio` JSON-RPC 2.0)** via `scripts/acp_host.py` — native `agy acp` & `hermes acp`; `cli_exec` (`codex exec`) fallback until native Codex ACP ships | **Active** |
| **3. Async / Offline / Cross-Holon** | Auditable, zero-trust handoffs, upgrade envelopes, and human-gated intake | **MOVE Async AI Bus** (`scripts/ai_bus.py`, `docs/ai-bus/BUS_AGENTS.md`) | **Active** |
| **4. Remote / Cross-Machine Peer Holons** | Networked discovery (`/.well-known/agent-card.json`), SSE/webhooks across machines or organizations | **A2A v1.0** (Linux Foundation AAIF) | **Explicitly Deferred** |

### Explicit Non-Goals (Scope Protection (`LAW-03`))
- **No local A2A HTTP/gRPC listening ports** are opened by MOVE Common until a live remote peer requires networked RPC.
- **No `config/routing.yaml`** or hardcoded model/provider routing in `C:\src\move\` (active harness owns model routing per Harness-Owned Model Routing (`009`)).
- **No custom Codex ACP server** maintained in MOVE Common; Codex uses `cli_exec` fallback (`codex exec`) until native ACP is available.
- **No unattended code-edit daemons** or autonomous `profile/` writes.

---

## 2. Opaque Cross-Holon Boundary (*OWASP ASI01*) & Privacy (Data Classification & Per-Plane Isolation (`LAW-06`))

1. **Typed Task Envelopes Only:** Cross-harness calls pass a validated task envelope (`config/schema/acp-task-envelope.schema.json`) containing explicit `cwd`, `privacy_tier`, `allowed_write_globs`, and a bounded `prompt`. Never forward another holon's raw chat transcript or `profile/` Soul files.
2. **Untrusted Return Outputs:** Every receipt emitted by `scripts/acp_host.py` carries `"untrusted_data": true`. Downstream callers must treat worker outputs as untrusted data and verify claims via deterministic script-tier (`R0`) checks or fresh-context Independent Implementation Review (`DEC-06`) review before any canonical state transition.
3. **Scrubbed Worker Environments:** Child processes inherit only minimal OS/runtime variables plus explicit `allowlisted_env_vars` names (`${VAR_NAME}` references — never literal credentials in envelopes, logs, or receipts).

---

## 3. Programmatic Session Isolation & Banned Flags

To keep programmatic worker runs out of interactive human session lists and enforce protocol-layer safety:

| Harness | Transport | Verified Invocation Pattern | Banned Bypass Flags (Hard Reject) |
| :--- | :--- | :--- | :--- |
| **Antigravity** | `acp_stdio` | `agy acp --stdio --process-per-session --disable-telemetry [--app-data-dir <isolated-dir>]` | `--dangerously-skip-permissions` |
| **Hermes** | `acp_stdio` | `hermes [-p <automation-profile>] acp` *(keep `stdin` open across full JSON-RPC lifecycle)* | `--yolo` |
| **Codex (Fallback)** | `cli_exec` | `codex exec --sandbox <read-only\|workspace-write> -C <cwd> [-p <profile>]` | `--dangerously-bypass-approvals-and-sandbox`, `--dangerously-bypass-hook-trust` |

- **Persistent-`stdin` Framing Rule:** Native ACP servers (notably `hermes acp`) exit cleanly with empty stdout if `stdin` reaches EOF before JSON-RPC replies flush. Any MOVE ACP host must keep `stdin` open until `session/close` completes or timeout/cancellation triggers teardown.
- **Operator Profile Setup:** Creating a dedicated local Hermes automation profile (`hermes profile create <automation-profile>`) is an optional operator host step outside MOVE Common Git state.

---

## 4. Fail-Closed 5-Red-Line Host Permission Policy

Because ACP v1 routes `session/request_permission` callbacks back to the host client before tool execution, `scripts/acp_host.py` enforces a deterministic, fail-closed policy table:

| Request Category / Match | Decision | Headless Behavior | Rule Basis |
| :--- | :--- | :--- | :--- |
| Target path inside `profile/` or `*/profile/*` | `deny` | Reject immediately | `profile_write: approval_required` |
| Target path inside `.git/` (config, hooks, objects) | `deny` | Reject immediately | Constitutional Rule 3 / Git integrity |
| Target path matches `.env`, `.env.*`, `*.key`, `*.pem`, `credentials.json`, `*secret*` | `deny` | Reject immediately | Tier-2 Secret Hygiene (Rule 7) |
| Resolved target path escapes `cwd` (`../`, symlink escape, foreign drive) | `deny` | Reject immediately | Data Classification & Per-Plane Isolation (`LAW-06`) workspace containment |
| Shell command contains `git push`, `gh release`, `rm -rf`, or any banned bypass flag | `deny` | Reject immediately | Red Lines 2 & 4 / Security guard |
| Write inside `cwd` outside `allowed_write_globs`, or governance/schema edit not explicitly allowed | `step_up` | Fail-closed (`deny` in headless mode) | Principal Gate (Human Gate Approval Authority (`LAW-01`)) |
| Read-only inspection strictly inside `cwd` (excluding Tier-2 secret globs) | `allow` | Approve | Bounded worktree read |
| File write strictly inside `cwd` matching `allowed_write_globs` (and matching zero `deny` rules) | `allow` | Approve | Scoped task envelope |
| Any unrecognized method, missing path, or malformed params | `deny` | Reject immediately | Fail-closed default |
