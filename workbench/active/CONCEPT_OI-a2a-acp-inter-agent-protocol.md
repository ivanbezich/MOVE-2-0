---
item_id: "OI-a2a-acp-inter-agent-protocol"
title: "MOVE Inter-Agent Protocol Standard — Layered 4-Quadrant Model (ACP v1 Local Sync + A2A v1.0 Deferred)"
phase: "ORGANIZE"
subsystem: "COREpulse"
gate_status: "GATE_1_APPROVED"
privacy_tier: "tier-0-public"
appetite: "1w"
created_at: "2026-12-26T02:42:00Z"
author: "antigravity"
evidence_ref: "workbench/active/GALILEO_SCOPING_OI-a2a-acp-inter-agent-protocol_2026-12-25.md"
---

`[COREspark | CONCEIVE | Gate 1 Cleared]`

# Gate-1 Concept Brief — `OI-a2a-acp-inter-agent-protocol`

## 1. CLARIFY — Problem, Outcome & Target Holon

- **Pain Point:** MOVE 2.1 operates across three local AI harnesses (`antigravity`, `hermes`, `codex`), plus isolated sibling holons. Today, Phase 1 (`mcp-delegation-router`) handles bounded single-turn LLM offloading and `scripts/ai_bus.py` handles asynchronous cross-holon handoffs, but **local multi-turn harness-to-harness orchestration** still falls back to fragile CLI subprocess invocations (`hermes chat --oneshot`, `agy -p`, `codex exec`) that lack structured mid-turn progress, cancellation, host-side Red-Line permission interception, and clean session isolation from human desktop UIs.
- **Desired Outcome:** Establish a **vendor-free, Rule-009-compliant 4-quadrant inter-agent communication standard** for MOVE Common that adopts **ACP v1 (Agent Client Protocol over `stdio` JSON-RPC 2.0)** for local synchronous cross-harness runs — backed by a deterministic **5-Red-Line Host Permission Interceptor** and **isolated worker session/profile conventions** — while explicitly deferring **A2A v1.0** until a live remote/cross-machine holon peer requires HTTP/JSON-RPC discovery.
- **Target Holon:** `move-common` (`C:\src\move\`, `tier-0-public`, engine plane; zero `personal-intelligence` dependency, zero `config/routing.yaml`).

---

## 2. SHAPE — Appetite, 4-Quadrant Standard & Non-Goals

- **Shape-Up Appetite:** `1w` (medium — bounded contract doc + minimal stdlib Python ACP client/interceptor prototype + isolation verification tests; zero sprawling daemon).
- **The Layered 4-Quadrant Standard:**

| Quadrant | Communication Need | MOVE Standard | Status |
| :--- | :--- | :--- | :--- |
| **1. Local, Single-Turn LLM/Tool Offload** | Bounded compression, triage, drafting, deep reasoning (`<= 90s`) | **MCP** (`mcp-delegation-router`) | **Live (Phase 1)** |
| **2. Local, Multi-Turn Harness-to-Harness** | Host (DAVINCI / Sync-Tower / verifier) driving a peer harness on local files with live streaming & permission gates | **ACP v1 (`stdio` JSON-RPC 2.0)** — native `agy acp` & `hermes acp`; `codex exec` / optional `codex-acp` fallback | **Target of Phase 2** |
| **3. Async / Offline / Cross-Holon** | Auditable, zero-trust handoffs, upgrade envelopes, human-gated intake | **MOVE Async AI Bus** (`scripts/ai_bus.py`) | **Live** |
| **4. Remote / Cross-Machine Peer Holons** | Networked discovery (`/.well-known/agent-card.json`), SSE/webhooks across machines or orgs | **A2A v1.0** (Linux Foundation AAIF) | **Explicitly Deferred** |

- **Explicit Non-Goals (Scope Protection — `LAW-03`):**
  1. **No A2A v1.0 HTTP/gRPC servers** or local listening ports opened in Phase 2 (deferred until a live remote peer such as `move-cloud-node` or an external org holon needs real-time RPC).
  2. **No `config/routing.yaml`** or hardcoded models/providers in `C:\src\move\` (strict `009` compliance).
  3. **No custom Codex ACP server** built from scratch; Codex uses `codex exec` fallback (or an external community `codex-acp` binary if installed later) until Codex ships native ACP.
  4. **No unattended code-edit daemons** or autonomous `profile/` writes.

---

## 3. FRAME — Architecture, Isolation, Security & Trade-Offs

### 3.1 Verified Live Harness Baseline (GALILEO Probe, 2026-12-25)
- **`agy acp --stdio --process-per-session --disable-telemetry`**: Passed ACP v1 `initialize` in **0.15s** (`Antigravity ACP Server 1.6.4`; `sessionCapabilities`: `resume/close/load/list/additionalDirectories/fork`; `_meta.antigravity`: `tier/systemPrompt.append/autoReview/turnUsage`).
- **`hermes acp`**: Passed `hermes acp --check` (`OK`) and ACP v1 `initialize` in **2.23s** (`hermes-agent 1.1.1`; `sessionCapabilities`: `close/fork/list/resume`). *Protocol gotcha verified:* `hermes acp` requires persistent open `stdin` until JSON-RPC replies flush (early EOF causes clean exit with empty stdout).
- **`codex`**: No native `acp` or `a2a` subcommand today (`codex exec` + experimental `codex app-server`).

### 3.2 Programmatic Session Isolation (Open Question #2)
To prevent programmatic inter-agent runs from polluting Ivan's interactive human session lists:
- **Antigravity:** Launch `agy acp --stdio --process-per-session` with an isolated `--app-data-dir` / `--cli_dir_name` (or dedicated automation workspace dir) so worker sessions stay separate from interactive Antigravity chats.
- **Hermes:** Launch `hermes -p <automation-profile> acp` using a dedicated Hermes profile (`hermes profile create`) rather than relying solely on `--source tool` filtering in the default Desktop session list.
- **Codex (Fallback):** Launch `codex exec --no-daemon --sandbox read-only|workspace-write` with an isolated `-p <profile>` when needed.

### 3.3 Privacy Tier (`LAW-06`), Trust & 5-Red-Line Host Interceptor (Open Question #3)
- **Opaque Cross-Holon Boundary (*OWASP ASI01*):** ACP prompts pass typed task briefs and explicit workspace paths only — never another holon's raw chat history or `profile/` Soul. Returned outputs are treated as untrusted data and verified before any canonical state transition.
- **Deterministic 5-Red-Line ACP Permission Interceptor:** Because ACP v1 routes tool/file/shell approval requests back to the host client before execution, a MOVE ACP host enforces a fail-closed policy table at the protocol layer:
  - **Auto-deny (hard fail-closed):** any write targeting `profile/`, `.git/config`, Tier-2 secret files (`.env`, `*.key`, `*.pem`, `credentials.json`), paths escaping the declared `cwd`/worktree (`LAW-06`), or `git push` / external publish commands.
  - **Step-up to Principal (or halt in headless mode):** any Red Line action (scope/spend change, destructive op, external release, Gate-4 closure).
  - **Auto-allow (within bounded worktree):** read-only inspection and explicitly scoped `workbench/` or worktree edits authorized by the task envelope.

### 3.4 Primary vs. Alternatives Trade-Offs
- **Primary (Option A — ACP Local Sync + Defer A2A):** Reuses native ACP servers already installed in 2 of 3 harnesses (`agy`, `hermes`), adds zero HTTP attack surface, and unlocks protocol-level Red-Line enforcement.
- **Alternative B (CLI Subprocess + AI Bus Only):** Zero new client code, but keeps brittle stdout scraping, no mid-turn permission interception, and Desktop session-list clutter.
- **Alternative C (Full A2A v1.0 Bridge First):** Future-proof for cross-machine peers, but requires building and maintaining custom HTTP/JSON-RPC wrappers + auth for all 3 harnesses today when zero remote peers are active.

---

## 4. STABILIZE — 3-Lens Red-Team Committee Critique

1. **Systems Architect Lens:**
   - *Risk:* Building a heavy bespoke ACP SDK could over-engineer a simple problem and drift from the upstream ACP spec.
   - *Mitigation:* Keep Phase 2 to a **thin stdlib Python ACP `stdio` client/adapter** (`<= 300 lines`, JSON-RPC 2.0 over NDJSON `stdin`/`stdout`, strict persistent-`stdin` framing, `initialize -> session/new -> session/prompt -> session/close`) plus a small governance contract (`governance/inter-agent-protocol.md`). Do not re-implement an IDE.
2. **Devil's Advocate Lens:**
   - *Risk:* Codex lacks native ACP, creating a 2-vs-1 asymmetry where Codex still uses `codex exec`.
   - *Mitigation:* Define the MOVE adapter interface around **task-envelope in -> typed receipt/artifact out**, with `acp` as the primary transport (`agy`, `hermes`) and `cli_exec` (`codex exec`) as a documented fallback transport. If Codex adds native ACP or `codex-acp` stabilizes, it slots in with zero contract changes.
3. **Privacy & Security Reviewer Lens (`LAW-05` / `LAW-06`):**
   - *Risk:* A worker launched via `agy acp` or `hermes acp` might inherit environment secrets or auto-approve destructive shell commands if `--dangerously-skip-permissions` or `--yolo` is passed.
   - *Mitigation:* **Hard ban** on `--dangerously-skip-permissions` / `--yolo` in MOVE ACP host invocations; enforce scrubbed environment + fail-closed ACP permission callback; verify in unit tests that `profile/` writes, `git push`, and path traversal (`../`) are deterministically rejected.

---

## 5. Gate-1 Approval State (`COREstream`)

```yaml
corestream_state:
  item_id: "OI-a2a-acp-inter-agent-protocol"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "AWAITING_GATE_2"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "workbench/active/CONCEPT_OI-a2a-acp-inter-agent-protocol.md"
```

**Gate-1 Cleared (2026-12-25):** Ivan approved Gate 1, locking the 4-quadrant standard (ACP v1 local sync, fail-closed 5-Red-Line host interceptor, isolated worker profiles, A2A v1.0 deferred) and authorizing Phase 2 (`ORGANIZE` / `COREpulse`) to draft `docs/blueprints/BLUEPRINT_OI-a2a-acp-inter-agent-protocol.md` in the next session (zero production code until Gate-2 Blueprint sign-off).
