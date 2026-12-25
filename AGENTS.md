# MOVE Common — Constitutional Rules (`C:\src\move\`)

**Version:** `2.1.0`  
**Privacy Tier:** `tier-0-public` (stateless MOVE Common governance, contracts, schemas, capabilities, and continuity records)

## Constitutional Rules

1. **One Active Workspace Per Session:** Strictly one active workspace per session. Zero cross-workspace `profile/` merging or symlinks. Missing destination = stop, never fall back elsewhere.
2. **Write Boundaries:**
   - `profile_write: approval_required` — Human-approved writes only. Session output never silently becomes memory.
   - `workbench_write: autonomous` — Autonomous scratchpad and output writes under `workbench/{inbox,active,outputs}/`.
3. **Zero Nested `.git` Directories:** All MOVE 2.0 repos under `<SRC_ROOT>` (`C:\src\` on Windows; `~/src/` on Unix) are independent sibling repositories with zero nested `.git` directories.
4. **Zero `personal-intelligence` Dependency:** `C:\src\move\` has zero `personal-intelligence` dependency, path reference, or runtime import.
5. **Harness-Owned Model Routing (`009` & `P-02`):** Active harness decides model routing. **NO `config/routing.yaml`** in `C:\src\move\`. MOVE prescribes no model, provider, selection order, or fallback chain.
6. **Tier-1 Endpoint Bans:** `tier-1-personal-private` data is strictly barred from AutoClaw and free/logging endpoints.
7. **Tier-2 Secret Hygiene:** Secrets are never stored in Git or `workspace.yaml`. Use `${VAR_NAME}` placeholders only (e.g., `${MOVE_PERSONAL_ENV_PATH}`).
8. **GALILEO Research Routing (`006`):** All research and deep dives route through GALILEO under the 3-permission boundary (`return_report`, `file_approved_finding`, `adopt_as_authoritative`).
9. **MOVE Communication Standard (Interactive Options & "Help me understand"):** For **all** multiple-choice prompts, next-step recommendations, and `Yes` / `No` / `Other` decisions, always show **numbered options** in text **and** use the harness's clickable choice UI when available (e.g., `ask_question`). Do not duplicate numbering or `Other` inside the tool payload if the UI adds them. When resuming a multi-session verification, debugging, or certification stream, lead with one plain-language line separating **Core Deliverable Status** (already usable/ready to roll out vs. blocked) from **Optional Verification / Hardening** so the user can immediately choose to roll out or park secondary trials. Include **`Help me understand`** as a standard clickable option on decision widgets; when selected (or invoked manually via `capabilities/skills/help-me-understand/SKILL.md`), pause without acting, deliver a jargon-free big-picture snapshot (why we are doing this, where we stand, and what the choice decides, using a simple analogy when helpful), and re-present the same decision widget.
10. **Proactive Session Hygiene (Checkpoint vs. Close):** Do not wait for the user to ask when to checkpoint or close. Surface one short recommendation banner with clickable options (`Checkpoint` / `Close + Handoff` / `Stay`) whenever observable signals fire — never close, commit, or write `profile/` silently:
    - **Checkpoint** (stay in session; snapshot/commit first): a bounded milestone just landed before a risky/multi-file next step, migration, refactor, or subagent fan-out.
    - **Close + Handoff** (`session-closeout-sync` or `governance/everyday-continuity.md`): a milestone is committed/verified and the topic is pivoting; **2+ distinct `OI-*` topics** or heavy context (long thread, truncated tool outputs, compaction risk); switching active workspace or privacy tier (`LAW-01` / `LAW-06`); or crossing an independent implementation reviewer (`DEC-06`) boundary. When closing, **the active agent runs** the `HARVEST` missed-topic check (`MC-TOPIC-01`) and `py -3 -B scripts/verify_move_contracts.py --root . --strict` **before** running `py -3 -B scripts/mission_control_handoff.py` itself to emit the next auto-numbered `HANDOFF_S-XXX_*.md`, write the Stage 3.5 Quarantine Exit-Seal (`continuity/quarantine/<session-id>.json`), and update `continuity/pickup.yaml` so any harness (`agy`, `codex`, `hermes`) resumes cleanly — deferring full 5-question Harvest to async/on-demand `cap-harvest` runs grounded in the session diff. Never tell the user to run `.py` scripts manually or put raw `.py` commands in `Next action` / resume prompts (present a plain-language summary, Safe-to-Archive verdict, and plain-language copy-paste resume prompt inside a fenced `` ```markdown `` code block for one-click mouseover copying instead). Every closed-session reply **must end at the very bottom** (after the summary and copy-paste resume prompt) with a visual separator (`---`) and a bold closing banner: when closed and verified, `### ✅ SESSION CLOSED — SAFE TO ARCHIVE (S-XXX)` with `Status: Closed & handed off`, `Safe to Archive: YES`, and a one-line confirmation that the user can close/archive the chat now; when blocked/unverified, `### ⚠️ SESSION NOT CLOSED — DO NOT ARCHIVE YET` with the exact remaining blocker.
11. **Fast-Track vs. Governed Proportionality:** Localized `<= 5`-file, reversible patches touching zero 5 Red Lines (no secrets, no cross-workspace/privacy boundary changes, no schema/contract breaks, no external spend/push, no core governance rewrites) may execute under `execution_mode: "fast-track"` without a Gate-2 Blueprint. All other production work follows `execution_mode: "governed"` (5 Red Lines + `DEC-06`).

## Operational Conventions

**Oracle Cloud Ollama fallback for remote cron tasks (`oracle-ollama-arm-01`):**
- The Oracle Cloud Always Free ARM64 Ollama endpoint (`https://oracle.opusmorph.com`, `oracle-ollama-arm-01` in `C:/src/users/ivan-bezich/profile/resource-registry.yaml`) is the designated remote fallback for Ollama cooldown/cron jobs and the primary `deep` endpoint (`qwen3:30b-a3b` sparse MoE pinned warm with `OLLAMA_KEEP_ALIVE=-1`, `OLLAMA_LOAD_TIMEOUT=15m`, `OLLAMA_FLASH_ATTENTION=1`, `OLLAMA_KV_CACHE_TYPE=q8_0`), tried **before** any paid subscription (Antigravity Pro, ChatGPT Plus, Gemini Pro, etc.).
- Local Ollama (`http://127.0.0.1:11434`) remains the primary interactive endpoint (`compress`, `fast` with `think: false`, `research`, `code`). Oracle is tried for `deep` or when local is unreachable; paid subscriptions are the harness's last resort.
- The local Ollama worker (`C:/Users/Ivan/.gemini/config/plugins/ollama-local/scripts/ollama_worker.py`) recognizes `node: "oracle"` and `--oracle-host`; the cooldown runner (`run-cooldown-jobs.ps1`) supports the `-Oracle` switch.
- Requires `OLLAMA_ORACLE_CF_CLIENT_ID` and `OLLAMA_ORACLE_CF_CLIENT_SECRET` (Cloudflare Access Service Auth) — set locally, never in Git.
- This is an operational convention for the cooldown queue; Rule 5 (harness-owned model routing, no `config/routing.yaml`) continues to govern general model selection in MOVE Common.

**Delegation Scope Policy (3-Layer Multi-Tool Hub, `009`-compliant):**
- Abstract task scopes (`compression`, `triage`, `drafting`, `bulk_synthesis`, `deep_reasoning`, `coding`) live in `config/delegation-scopes.yaml` (zero concrete model or provider names).
- At mission start, run `py -3 -B scripts/mission_control_router.py --boot-summary --register <workspace_resources_json>` when a workspace resource register is available to inspect live supply (`local_owned -> always_free -> free -> paid`).
- For delegatable scopes (`inline_allowed: false`), offload via the mounted local router MCP / `ollama-local` worker instead of burning paid parent-model credits inline; `tier-1-personal-private` data is strictly barred from non-ZDR free APIs (Rule 6).
- Harnesses that lack tool/MCP delegation operate under `inline_exemption` and tag outputs `[UNVERIFIED_INLINE]` for `DEC-06` verification.

**Internal Naming Standard (`1.0.0`):**
- Functional internal names follow `governance/internal-naming.md` and `governance/internal-naming-vocabulary.yaml` (use `capabilities/skills/internal-naming/SKILL.md` for functional names and `capabilities/skills/system-naming/SKILL.md` for branded identities).
- Independently owned apps declare `application-naming.yaml` at the app root and validate with `py -3 -B scripts/check_application_naming.py --root . --common --app <path>/application-naming.yaml` (or `naming/check_application_naming.py --root . --app application-naming.yaml` inside provisioned workspaces).
- Existing pre-Phase-2.5 workspaces can install the `1.0.0` local `naming/` baseline with `py -3 -B C:/src/move/scripts/install_naming_baseline.py --dest <workspace_root>`.

## Resuming Mission Control in MOVE Common

Run `/session-start` to initialize the session: mission-control pickup, handoff & state brief, Sync-Tower ensure, and AI Bus intake peek. This 4-step protocol is formalized as the `session-start` skill (`cap-session-start`). Reuse output if already run in-session; do not re-run mid-session.
