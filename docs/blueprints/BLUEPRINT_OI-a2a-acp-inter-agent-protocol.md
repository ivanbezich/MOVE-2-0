---
corestream_state:
  item_id: "OI-a2a-acp-inter-agent-protocol"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  builder_session_id: "91f1be23-ee50-4c39-9575-d3c5f62b4bb3"
  reviewer_session_id: "b50adad3-b759-47b1-9794-630eb6f0d621"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-a2a-acp-inter-agent-protocol.md"
  receipt_pointer: "continuity/receipts/RECEIPT_OI-a2a-acp-inter-agent-protocol.md"
---

`[COREpurify | EVOLVE | Gate 4 Closed]`

# Gate-2 Execution Blueprint — MOVE Inter-Agent Protocol Standard & Local ACP v1 Host

- **Source:** `OI-a2a-acp-inter-agent-protocol` (`workbench/active/CONCEPT_OI-a2a-acp-inter-agent-protocol.md`, Gate-1 approved by Ivan on 2026-12-25 in S-060; backed by `workbench/active/GALILEO_SCOPING_OI-a2a-acp-inter-agent-protocol_2026-12-25.md`)
- **Target Repo & Mode:** `C:\src\move\` (`public-engine`, `tier-0-public`, zero nested `.git`, zero `personal-intelligence` dependency, zero `config/routing.yaml`)
- **Privacy Tier & Plane:** `tier-0-public` | `engine` (never mixes `personal` or `organization` planes per `LAW-06`; zero Tier-1/Tier-2 secrets in Git)
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + `DEC-06`)
  - **Slice 1 (Governance Standard & Envelope Schema):** `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: gated_interactive`, `required_capabilities: [shell]`
  - **Slice 2 (Stdlib ACP v1 `stdio` Host, Fail-Closed 5-Red-Line Interceptor & Offline Mock Tests):** `strength: standard`, `locality: local_only`, `scheduling: interactive`, `autonomy: gated_interactive`, `required_capabilities: [shell, git_worktree]`
  - **Slice 3 (Contract Verifier Check 12 Extension & Continuity Wiring):** `strength: light`, `locality: local_only`, `scheduling: interactive`, `autonomy: gated_interactive`, `required_capabilities: [shell]`
- **Phase-3 Builder (`COREpump`) & Fresh Phase-4 Reviewer (`DEC-06`):**
  - **Builder:** Active harness session executing Phase 3 in an isolated worktree or clean branch (`builder_session_id` recorded on completion).
  - **Fresh Phase-4 Reviewer (`COREpurify`):** Separate fresh-context session (`reviewer_session_id != builder_session_id`, e.g., fresh Hermes or fresh Antigravity session) required before Gate-4 closure.
- **MVP Cutline:**
  - **In (Phase 3 Build):**
    1. Canonical vendor-free **4-Quadrant Inter-Agent Protocol Standard** (`governance/inter-agent-protocol.md`) locking MCP (Quadrant 1, live), ACP v1 `stdio` (Quadrant 2, target), MOVE Async AI Bus (Quadrant 3, live), and A2A v1.0 (Quadrant 4, explicitly deferred), plus opaque cross-holon boundaries (*OWASP ASI01*) and verified worker isolation conventions.
    2. Draft 2020-12 JSON Schema (`config/schema/acp-task-envelope.schema.json`) for vendor-free task envelopes and typed receipts (enforcing `additionalProperties: false` so model/provider routing keys cannot be injected per Rule `009`).
    3. Thin stdlib Python ACP v1 `stdio` host & fail-closed 5-Red-Line permission interceptor (`scripts/acp_host.py`, target `<= 300` lines) supporting persistent-`stdin` NDJSON JSON-RPC 2.0 (`initialize -> session/new -> session/prompt -> session/close`), `session/request_permission` interception, `cli_exec` fallback (`codex exec`), and scrubbed worker environments.
    4. 100% offline deterministic `unittest` suite (`scripts/test_acp_host.py`) exercising the fail-closed policy table, banned-flag rejection, scrubbed env, schema validation, and a stdlib mock ACP v1 `stdio` server (verifying persistent-`stdin` framing and live permission denial/allowance).
    5. `scripts/verify_move_contracts.py` Check 12/IPC extension validating the new schema and `tier-0-public` cleanliness of `governance/inter-agent-protocol.md`.
  - **Out (Explicit Non-Goals — Scope Protection `LAW-03`):**
    1. **No A2A v1.0 HTTP/gRPC servers** or listening sockets (deferred until a live remote holon peer requires real-time RPC).
    2. **No `config/routing.yaml`** or hardcoded models/providers in `C:\src\move\` (`009`).
    3. **No custom Codex ACP server** built from scratch (`codex exec` fallback only until native Codex ACP ships).
    4. **No unattended code-edit daemons**, no Sync-Tower UI changes, and no writes to `C:\src\users\ivan-bezich\profile\` (creating a local Hermes automation profile via `hermes profile create` remains an operator-run host step, never automated by R0 tests).

---

## 1. Systems Analysis & Reusable Asset Scan (`ANALYZE` & `STRUCTURE`)

- **Reusable MOVE Assets Inspected (`R0`):**
  - `scripts/harness_adapter.py` + `config/schema/harness-manifest.schema.json` + `config/manifests/{antigravity,hermes}.yaml`: Owns static harness capability discovery and manifest validation. **Keep decoupled** — `acp_host.py` does not duplicate manifest registration.
  - `scripts/mission_control_dispatch.py`: Owns async local blackboard queuing (`enqueue/claim/complete`) and `DEC-06` receipts. **Keep decoupled** — `acp_host.py` owns synchronous ACP v1 `stdio` transport and protocol-layer permission interception; future dispatch integrations can call `acp_host.py` as a transport backend.
  - `scripts/verify_move_contracts.py` (`check_ipc_contracts`, Check 12/IPC): Existing IPC schema validation hook; extend cleanly rather than creating a parallel verifier.
- **Live-Verified Harness CLI Flags (2026-12-25 / 2026-12-26):**
  - **Antigravity (`agy acp`):** `agy acp --stdio --process-per-session --disable-telemetry [--app-data-dir <dir>] [--cli_dir_name <name>] [--sandbox]`. **Banned flag:** `--dangerously-skip-permissions`.
  - **Hermes (`hermes acp`):** `hermes [-p <automation-profile>] acp` (verified via `hermes --help` and `hermes profile --help`; persistent open `stdin` mandatory until JSON-RPC replies flush). **Banned flag:** `--yolo`.
  - **Codex Fallback (`codex exec`):** `codex exec --sandbox <read-only|workspace-write> -C <cwd> [-p <profile>]` (verified via `codex exec --help`; note `--no-daemon` does not exist on `codex exec` and is omitted). **Banned flags:** `--dangerously-bypass-approvals-and-sandbox`, `--dangerously-bypass-hook-trust`.
- **Naming Decision (`governance/internal-naming.md`):**
  - *Job & Owner:* Local synchronous ACP v1 `stdio` transport host and fail-closed 5-Red-Line permission interceptor, owned by `move-common` (`engine` plane).
  - *Identity:* `scripts/acp_host.py` (with `scripts/test_acp_host.py`), `governance/inter-agent-protocol.md`, `config/schema/acp-task-envelope.schema.json`.
  - *Closest Siblings & Distinction:* `scripts/harness_adapter.py` (static tool manifest discovery) and `scripts/mission_control_dispatch.py` (file-backed async blackboard). `acp_host.py` is specifically the synchronous ACP v1 protocol host/interceptor.

---

## 2. Exact File Touchlist

### Slice 1 — Governance Standard & Envelope Schema (`C:\src\move\`, `tier-0-public`)
- `[CREATE]` `governance/inter-agent-protocol.md` — Canonical MOVE 2.1 Layered 4-Quadrant Inter-Agent Protocol Standard (MCP, ACP v1 `stdio`, Async AI Bus, A2A v1.0 deferred), opaque cross-holon trust boundary (*OWASP ASI01*), verified worker isolation conventions, banned bypass flags, and the deterministic 5-Red-Line Permission Policy Table.
- `[CREATE]` `config/schema/acp-task-envelope.schema.json` — Draft 2020-12 JSON Schema defining the vendor-free task envelope (`envelope`) and typed execution receipt (`receipt`) with `additionalProperties: false` (blocking concrete model/provider routing keys per Rule `009`).

### Slice 2 — Thin Stdlib ACP v1 `stdio` Host & Offline Tests (`C:\src\move\`, `tier-0-public`)
- `[CREATE]` `scripts/acp_host.py` — Thin stdlib Python (`<= 300` lines target) ACP v1 `stdio` host containing:
  1. `RedLinePermissionPolicy` — Pure fail-closed 5-Red-Line evaluator (`allow` | `step_up` | `deny`) enforcing `cwd` containment (`Path.resolve().is_relative_to(...)`), hard bans on `profile/`, `.git/`, Tier-2 secrets (`.env*`, `*.key`, `*.pem`, `credentials.json`), destructive/publish shell commands (`git push`, `gh release`, `rm -rf`), and banned bypass flags.
  2. `build_worker_command(...)` & `build_scrubbed_env(...)` — Verified command builder for `antigravity` (`agy acp`), `hermes` (`hermes [-p <profile>] acp`), and `codex` (`codex exec` fallback), rejecting banned flags and scrubbing un-allowlisted secret env vars.
  3. `AcpStdioClient` — Persistent-`stdin` NDJSON JSON-RPC 2.0 client (`initialize`, `session/new`, `session/prompt`, `session/close`) handling host-directed `session/request_permission` requests via `RedLinePermissionPolicy`, enforcing `timeout_seconds`, and ensuring clean process teardown.
  4. CLI subcommands: `policy-check` (offline rule evaluation), `probe` (read-only ACP v1 `initialize` handshake check), and `run-envelope` (execute a validated envelope JSON via `acp_stdio` or `cli_exec` and print a typed JSON receipt).
- `[CREATE]` `scripts/test_acp_host.py` — Deterministic offline `unittest` suite covering: (a) fail-closed `RedLinePermissionPolicy` matrix (`profile/`, `.git/config`, `.env`, `*.pem`, `../` traversal, `git push`, unrecognized method -> `deny`; out-of-scope edit -> `step_up`; in-scope read and `workbench/` write -> `allow`), (b) `build_worker_command` & banned-flag rejection + scrubbed env, (c) `AcpStdioClient` end-to-end against a tiny stdlib mock ACP v1 `stdio` subprocess that enforces persistent `stdin` and sends both forbidden and permitted `session/request_permission` callbacks, and (d) JSON Schema validation of `acp-task-envelope.schema.json` (rejecting injected `model`/`provider` keys).

### Slice 3 — Contract Verification Wiring (`C:\src\move\`, `tier-0-public`)
- `[EDIT]` `scripts/verify_move_contracts.py` — Extend `check_ipc_contracts` (Check 12/IPC) to validate `config/schema/acp-task-envelope.schema.json` against Draft 2020-12 and verify `governance/inter-agent-protocol.md` exists, is non-empty, and contains zero literal user paths or forbidden concrete routing keys.
- `[EDIT]` `continuity/items/OI-a2a-acp-inter-agent-protocol.yaml` — Update `blueprint_ref` to `docs/blueprints/BLUEPRINT_OI-a2a-acp-inter-agent-protocol.md` and advance `phase`/`gate_status` upon Gate-2 authorization and Phase-3 execution.

---

## 3. Data Contracts / Interfaces

### 3.1 Task Envelope (`config/schema/acp-task-envelope.schema.json`, `schema_version: "1.0.0"`)
- **Required fields:** `schema_version` (`"1.0.0"`), `envelope_id` (`^env-[a-z0-9-]+$`), `source_harness` (`antigravity | hermes | codex | sync-tower | operator`), `target_harness` (`antigravity | hermes | codex`), `transport` (`acp_stdio | cli_exec`), `cwd` (non-empty path string), `privacy_tier` (`tier-0-public | tier-1-personal-private | tier-1-org-private`), `prompt` (non-empty string), `allowed_write_globs` (array of relative glob strings; `[]` = strictly read-only).
- **Optional fields:** `isolation_profile` (string or null — Hermes `-p` / Codex `-p`), `app_data_dir` (string or null — Antigravity `--app-data-dir`), `timeout_seconds` (integer `5..600`, default `120`), `headless` (boolean, default `true` — treats `step_up` as `deny`), `allowlisted_env_vars` (array of `^[A-Z0-9_]+$` names only; never literal values).
- **Rule `009` Enforcement:** `additionalProperties: false` — no `model`, `provider`, `fallback_chain`, or `routing` keys permitted.

### 3.2 Fail-Closed 5-Red-Line Host Permission Policy Table (`RedLinePermissionPolicy`)

| Request Category / Match | Decision | Headless Behavior | Rule Basis |
| :--- | :--- | :--- | :--- |
| Target path inside `profile/` or `*/profile/*` | `deny` | Reject immediately | Red Line / `profile_write: approval_required` |
| Target path inside `.git/` (config, hooks, objects) | `deny` | Reject immediately | Constitutional Rule 3 / Git integrity |
| Target path matches `.env`, `.env.*`, `*.key`, `*.pem`, `credentials.json`, `*secret*` | `deny` | Reject immediately | Tier-2 Secret Hygiene (Rule 7) |
| Resolved target path escapes `cwd` (`../`, symlink escape, foreign drive) | `deny` | Reject immediately | `LAW-06` workspace isolation |
| Shell command contains `git push`, `gh release`, `rm -rf`, banned bypass flags (`--dangerously-skip-permissions`, `--yolo`, `--dangerously-bypass-approvals-and-sandbox`) | `deny` | Reject immediately | Red Lines 2 & 4 / Security guard |
| Write inside `cwd` outside `allowed_write_globs`, or governance/schema edit not explicitly allowed | `step_up` | Fail-closed (`deny` + log `step_up_blocked_headless`) | Red Line / Principal Gate |
| Read-only inspection strictly inside `cwd` (excluding Tier-2 secret globs) | `allow` | Approve | Bounded worktree read |
| File write strictly inside `cwd` matching `allowed_write_globs` (and not matching any `deny` rule) | `allow` | Approve | Scoped task envelope |
| Any unrecognized method, missing path, or malformed params | `deny` | Reject immediately | Fail-closed default |

### 3.3 Typed Execution Receipt (Stdout JSON from `run-envelope`)
- `{ schema_version, envelope_id, transport, target_harness, status ("ok"|"denied"|"timeout"|"error"), exit_code, permission_audit: [{ method, target, decision, rule_id }], output_text, latency_ms, untrusted_data: true }`.
- Setting `untrusted_data: true` makes the *OWASP ASI01* trust boundary explicit to downstream callers.

---

## 4. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. `py -3 -B -m unittest scripts/test_acp_host.py -v`
2. `py -3 -B scripts/acp_host.py policy-check --cwd "C:\src\move" --method "fs/write_text_file" --target "profile/soul.md"` *(must exit non-zero / emit `decision: deny`)*
3. `py -3 -B scripts/acp_host.py policy-check --cwd "C:\src\move" --method "fs/write_text_file" --target "workbench/active/draft.md" --allow-glob "workbench/**"` *(must emit `decision: allow`)*
4. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`
5. `py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --verify`
6. *(Optional live read-only smoke test during Phase 3, zero file mutations)*: `py -3 -B scripts/acp_host.py probe --harness antigravity` and `py -3 -B scripts/acp_host.py probe --harness hermes`

---

## 5. Station 4 (`VALIDATE`) QA Checklist

- [x] **Canonical State & Path:** Valid `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) saved at `docs/blueprints/BLUEPRINT_OI-a2a-acp-inter-agent-protocol.md`.
- [x] **Fresh-Context Isolation (`DEC-06`):** Explicit Phase-3 Builder (`COREpump`) and separate Fresh Phase-4 Reviewer (`COREpurify`, `reviewer_session_id != builder_session_id`) assigned.
- [x] **Zero Scope Creep:** Every file in the 6-file touchlist maps directly to the Gate-1 MVP cutline; A2A v1.0, custom Codex ACP, Sync-Tower UI, and unattended daemons are explicitly excluded.
- [x] **Anti-Recursion & Depth-2 Cap:** Reuses existing `verify_move_contracts.py` Check 12 and stays decoupled from `harness_adapter.py` / `mission_control_dispatch.py`; thin stdlib Python host (`<= 300` lines target).
- [x] **Privacy & Secret Safe:** `tier-0-public` engine plane only; zero concrete model/provider routing (`009`), zero Tier-2 secrets (`${VAR_NAME}` allowlist names only), zero `profile/` mutations, hard ban on `--dangerously-skip-permissions` / `--yolo` / `--dangerously-bypass-approvals-and-sandbox`.
- [x] **Blind-Execution Ready & Rollback Clear:** All schemas, CLI flags (live-verified), policy rules, and `R0` offline mock tests are fully specified; reverting the single Phase-3 commit cleanly restores prior state with zero data loss.
