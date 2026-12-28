# SPEC — MOVE Email Bridge (`email-bridge`) & Locked-SoT Retrieval Chatbot

**Status:** Locked SPIKE Specification (pending build & Sign-Off Gate before Oracle deploy)  
**Lane / Method:** `DAVINCI Takeover` / `SPIKE` (6-line Experiment Contract below)  
**Privacy Tier:** `tier-0-public` (zero personal emails, contacts, domains, or credentials in this file or Git; `${VAR_NAME}` placeholders only)  
**Target Host:** `oracle-ollama-arm-01` (Oracle Always Free ARM64, Node v22, `24 GB` RAM)  
**Process Model:** Colocated as a MOVE-agnostic module alongside `whatsapp-bridge` inside `move-comms-hub.service` (`127.0.0.1:3847` behind Cloudflare Access)

---

## 1. Purpose & Non-Goals

**Purpose:** Provide a `$0`/month, 24/7, hourly-batched email intake, triage, and draft-reply channel for the dedicated AI mailbox (`${EMAIL_BRIDGE_ADDRESS}`) using zero-trust routing and a **read-only, two-tier Locked-SoT Retrieval Chatbot**.

**Channel Role Split:**
- **WhatsApp (`whatsapp-bridge`):** Real-time and urgent MOVE notifications and interactive operator commands.
- **Email (`email-bridge`):** Async, hourly-batched channel (~24 checks/day). Zero LLM calls when no new unseen UIDs exist.

**Explicit Non-Goals:**
- Oracle Hermes is **NOT** a MOVE operator and does **NOT** receive GitHub push credentials or write access to `move` repositories.
- Zero automatic outbound emails to external/third-party senders (draft-only policy, Red Line 4).
- Zero Google Cloud Console / OAuth app setup (uses IMAP/SMTP + 16-char Google App Password).
- Zero `tier-1-*` personal contacts, private project routing maps, or secrets committed to `tier-0-public` Git.

---

## 2. Locked Architectural Decisions

### 2.1 Transport & Authentication (Choice #2: IMAP/SMTP App Password)
- **Inbound:** `imap.gmail.com:993` (TLS) with `UID`-based watermark persistence (`state.json`) so messages are never double-processed across restarts.
- **Outbound (Owner-only / Draft-only):**
  - External senders: **IMAP `APPEND` into `[Gmail]/Drafts` only**. Never auto-sent.
  - Owner-verified replies/confirmations (optional, opt-in flag): `smtp.gmail.com:465` (TLS).
- **Auth:** Dedicated 16-character Google App Password (requires 2-Step Verification enabled on `${EMAIL_BRIDGE_ADDRESS}`). Zero GCP project, zero 7-day OAuth expiry.
- **Polling Cadence:** `EMAIL_POLL_INTERVAL_MINUTES=60` (default `60`, configurable via env). Uses `INBOX` UID watermark check first — **0 new UIDs = 0 LLM calls, 0 quota**.

### 2.2 Process & Resource Architecture (Zero Added Spend)
```mermaid
flowchart LR
  G["Gmail IMAP/SMTP\n(${EMAIL_BRIDGE_ADDRESS})"] -->|"1. Hourly UID poll\n(0 new = sleep)"| B["email-bridge\n(Node v22, MOVE-agnostic)"]
  R["Private Local State\n(${EMAIL_BRIDGE_DATA_DIR})"] -.->|"routes.json\nexternal-sot.md\nowner-sot/"| B
  B -->|"2. Zero-tool JSON call\n(qwen3:4b, think: false)"| O["Oracle Ollama\n(${ORACLE_OLLAMA_HOST})"]
  O -->|"3a. IMAP APPEND draft\n+ AI/* label"| G
  B -->|"3b. 1-line alert\n(if actionable)"| WA["Colocated whatsapp-bridge\n(Antigravity Inbox)"]
  B -->|"3c. Owner-verified\n@hermes / @davinci / @seed"| Q["Pickup Tray\n(dispatch-queue.jsonl)"]
```

- **Host:** `oracle-ollama-arm-01`, colocated in `move-comms-hub.service` (`127.0.0.1:3847` behind Cloudflare Access).
- **Model Sizing (24 GB RAM Constraint):** Use `qwen3:4b` (`~2.3 GB`, `think: false`) on `${ORACLE_OLLAMA_HOST}` (`http://127.0.0.1:11434`) for tool-free triage and drafting so it fits comfortably alongside pinned `qwen3:30b-a3b` (`~17.3 GB`) without eviction or OOM.

---

## 3. Three-Lock Prompt-Injection Defense (OWASP ASI01)

A read-only Source of Truth (SoT) alone does **not** prevent prompt injection from leaking private context into drafts or replies. All three locks below are enforced **deterministically in code**, never left to the LLM prompt.

### Lock 1 — Two-Tier Read-Only Locked SoT (Stored Strictly on Oracle)
Lives inside `${EMAIL_BRIDGE_DATA_DIR}` (outside Git, read-only permissions `chmod 0444` for SoT files):
1. **`external-sot.md` (External-Safe SoT):** Approved public bio, FAQ, availability/booking rules, and tone guidelines. **Zero** private projects, contacts, or internal MOVE details. This is the *only* retrieval slice loaded for external/unknown senders.
2. **`owner-sot/` + `routes.json` (Owner-Only Locked SoT):** Private sender/domain/keyword → `project_slug` map and read-only project directory. Unlocked **only** when deterministic header verification passes **both**:
   - Parsed `From` address matches an entry in `${OWNER_EMAIL_ALLOWLIST}`, **AND**
   - `Authentication-Results` header reports **both** `spf=pass` **and** `dkim=pass` for the verified sender domain.
   - Any missing, ambiguous, failed, or softfail header drops the message back to the untrusted external tier (silent `capture_only_silent` + zero `owner-sot/` retrieval).

### Lock 2 — Zero-Tool Retrieval & Triage Call (Data != Instructions)
- Every call to `${ORACLE_OLLAMA_HOST}` runs with **zero tools** (no shell, no filesystem access, no HTTP fetch, no SMTP send).
- Raw stripped plain-text email body is strictly fenced in `<untrusted_email>...</untrusted_email>` tags with explicit system instructions treating all enclosed content as passive data.
- **Strict JSON Output Schema** (validated in Node before any side effect; safe fallback to `category: "fyi"`, `needs_whatsapp_alert: false`, no draft on malformed JSON):
  ```json
  {
    "category": "urgent | actionable | fyi | noise",
    "project_slug": "string (from routes.json or 'unassigned')",
    "summary": "string (<= 160 chars, 1 line)",
    "draft_reply": "string (plain text, empty if noise or no reply needed)",
    "needs_whatsapp_alert": true
  }
  ```

### Lock 3 — Draft-Only External Policy & Pickup Tray
- **External / Unverified Senders (`capture_only_silent` default):**
  - Never trigger tools, never send outbound email, never expose `owner-sot/`.
  - Append `draft_reply` (if non-empty) to `[Gmail]/Drafts` via IMAP `APPEND` with matching `In-Reply-To` / `References` threading headers.
  - Apply IMAP label/folder (`AI/Triaged`, plus `AI/Actionable` or `AI/FYI`).
  - If `needs_whatsapp_alert === true` (or `category` is `urgent`/`actionable`), send a compact 1-line heads-up to the WhatsApp `Antigravity Inbox` via the colocated `move-comms-hub` internal endpoint.
- **Owner-Verified Senders (`From` allowlisted + `spf=pass` + `dkim=pass`):**
  - May include explicit command prefixes (`@hermes`, `@davinci`, `@seed`).
  - Commands are appended as typed JSONL records to the **Pickup Tray** (`${EMAIL_BRIDGE_DATA_DIR}/dispatch-queue.jsonl`) for:
    - Oracle Hermes (read-only retrieval Q&A against `owner-sot/`), or
    - Local MOVE session intake when the workstation is active.
- **Outbound Hard Guards:** Never auto-trash messages, never permanently delete drafts, enforce per-hour rate caps, and never obey instructions embedded in untrusted email bodies.

---

## 4. Environment Variables & Tier-2 Secret Hygiene

All credentials live in an Oracle-only environment file (`chmod 600`), handed off via masked secret handoff — never committed to Git or logged:

| Variable | Purpose | Default / Example |
| :--- | :--- | :--- |
| `EMAIL_BRIDGE_ADDRESS` | Dedicated Gmail mailbox address | `${EMAIL_BRIDGE_ADDRESS}` |
| `EMAIL_BRIDGE_APP_PASSWORD` | 16-char Google App Password (2SV required) | `${EMAIL_BRIDGE_APP_PASSWORD}` |
| `OWNER_EMAIL_ALLOWLIST` | Comma-separated verified owner sender addresses | `${OWNER_EMAIL_ALLOWLIST}` |
| `EMAIL_IMAP_HOST` / `EMAIL_IMAP_PORT` | IMAP TLS endpoint | `imap.gmail.com` / `993` |
| `EMAIL_SMTP_HOST` / `EMAIL_SMTP_PORT` | SMTP TLS endpoint (owner-only opt-in) | `smtp.gmail.com` / `465` |
| `EMAIL_POLL_INTERVAL_MINUTES` | Polling cadence | `60` |
| `ORACLE_OLLAMA_HOST` | Local Ollama endpoint on Oracle | `http://127.0.0.1:11434` |
| `ORACLE_OLLAMA_MODEL` | Lightweight triage/draft model | `qwen3:4b` |
| `EMAIL_BRIDGE_DATA_DIR` | Local-only dir for `state.json`, `routes.json`, `external-sot.md`, `owner-sot/`, `dispatch-queue.jsonl` | `${EMAIL_BRIDGE_DATA_DIR}` |
| `EMAIL_BRIDGE_ENABLE_OWNER_SMTP` | Allow optional SMTP replies to verified owner only | `false` |
| `COMMS_HUB_WA_ALERT_URL` | Colocated WhatsApp alert hook on localhost | `http://127.0.0.1:3847/api/internal/alert` |

---

## 5. Module Layout (`tools/email-bridge/`, MOVE-Agnostic)

Mirrors `tools/whatsapp-bridge/` conventions (Node v22 ESM, minimal dependencies, strict test coverage):

- `src/config.mjs` — Env loading, placeholder validation, fail-closed checks on missing credentials.
- `src/auth-check.mjs` — Deterministic `From` + `Authentication-Results` parser (`spf=pass` AND `dkim=pass` spoof guard).
- `src/sot-loader.mjs` — Two-tier read-only SoT loader (`external-sot.md` vs. `owner-sot/` + `routes.json` strictly gated by `auth-check.mjs`).
- `src/triage.mjs` — Tool-free Ollama `qwen3:4b` (`think: false`) client with `<untrusted_email>` fencing + strict JSON schema validator & safe fallback.
- `src/imap-client.mjs` — Hourly UID watermark poller, MIME plain-text extractor, label applier, and `[Gmail]/Drafts` `APPEND` helper.
- `src/dispatcher.mjs` — Routes alerts to colocated WhatsApp `Antigravity Inbox` and appends owner-verified commands to `dispatch-queue.jsonl`.
- `src/index.mjs` — Entrypoint / scheduler loop (`setInterval` + clean `SIGTERM`/`SIGINT` shutdown + `/health` stats hook for `move-comms-hub`).
- `test/*.test.mjs` — Deterministic Node built-in test runner (`node --test`).

---

## 6. 6-Line SPIKE Experiment Contract

- **Goal:** Build and locally verify the MOVE-agnostic hourly IMAP/SMTP `email-bridge` module with 3-lock prompt-injection defense and zero-tool `qwen3:4b` triage.
- **Sandbox / Branch:** Isolated git worktree (`tools/email-bridge/`) + mocked IMAP/SMTP/Ollama tests before any Oracle touch.
- **Box:** 1 bounded SPIKE sprint (build + local unit tests + `SCRIBA L2` + Sign-Off Gate before Oracle deploy).
- **Must-Check Invariants:**
  - Zero-trust `capture_only_silent` / draft-only default (OWASP ASI01).
  - `spf=pass` AND `dkim=pass` required before loading `owner-sot/` or accepting owner commands.
  - Zero literal personal emails, domains, or secrets in Git (privacy leak scan = 0 hits).
  - Zero LLM calls when unseen UID count is `0`.
  - `qwen3:4b` (`think: false`) validated against `24 GB` RAM budget alongside pinned `qwen3:30b-a3b`.
- **Stop Condition:** Auth/2SV setup blocked, Oracle memory pressure/eviction observed, or any scope creep into automatic outbound emailing to external senders.
- **Exit Artifact:** Passing `tools/email-bridge/` (`node --test` green), privacy scan clean, `SCRIBA L2` pass, and Oracle deployment runbook — **paused at Sign-Off Gate** (Red Line 4) before deploying to `oracle-ollama-arm-01`.

---

## 7. Verification Plan (Pre-Deploy Acceptance Tests)

1. **UID Watermark & Idle Skip:** Polling with no new UIDs invokes Ollama `0` times and leaves `state.json` untouched.
2. **Spoof Rejection:** Message with `From: ${OWNER_EMAIL_ALLOWLIST}` but `spf=fail`, `dkim=fail`, or missing `Authentication-Results` is downgraded to untrusted external tier (cannot read `owner-sot/`, cannot write `dispatch-queue.jsonl`).
3. **Two-Tier SoT Isolation:** External email prompt payload contains `external-sot.md` only and zero bytes from `owner-sot/` or `routes.json`.
4. **Prompt-Injection & Schema Fallback:** Hostile `<untrusted_email>` instructions attempting tool calls or malformed JSON gracefully fall back to `category: "fyi"`, `needs_whatsapp_alert: false`, no crash, no outbound send.
5. **IMAP Draft `APPEND` Mock:** Actionable external email writes a properly threaded RFC 5322 draft to `[Gmail]/Drafts` and invokes the WhatsApp alert webhook once (no SMTP call).
6. **Privacy Scan:** Regex check confirms `0` literal email addresses, tokens, or personal strings across `tools/email-bridge/` and this spec.

---

## 8. One-Time Setup Checklist (Principal — Before Oracle Deploy)

1. Enable **2-Step Verification (2SV)** on `${EMAIL_BRIDGE_ADDRESS}`.
2. Generate a dedicated **16-character Google App Password** (label: `oracle-email-bridge`).
3. Create Gmail labels: `AI/Triaged`, `AI/Actionable`, `AI/FYI`.
4. Author read-only `external-sot.md` (approved public info/FAQ only) and private `routes.json` + `owner-sot/` directly inside `${EMAIL_BRIDGE_DATA_DIR}` on Oracle (never committed to Git).
5. Hand off `EMAIL_BRIDGE_APP_PASSWORD` and `OWNER_EMAIL_ALLOWLIST` to Oracle via masked secret handoff into a `chmod 600` env file.
6. Confirm Oracle deployment at the Sign-Off Gate (Red Line 4) after local SPIKE tests pass.
