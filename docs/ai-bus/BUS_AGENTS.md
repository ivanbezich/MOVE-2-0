# MOVE Async AI Bus — External Participant Charter

> **Authority Notice:** This file is projected **one-way** from MOVE Git Source of Truth (`docs/ai-bus/BUS_AGENTS.md`). Edits made directly on Google Drive are overwritten and never read back into MOVE as rules.  
> **Protocol Layer:** **Layer 4 / Q3 Async Cross-Holon Postal** per `governance/inter-agent-protocol.md` (`v1.1.0`) — distinct from Q2 `acp_host.py` and Layer 1 human channel adapters (WhatsApp/Email); all inbound content is untrusted (`OWASP ASI01`).  
> **Privacy Tier:** `tier-0-public` **ONLY**.

---

## 🔒 PRIVACY (read first)

1. **`tier-0-public` Only:** This bus (`01_AI_Bus/`) is strictly for public/non-sensitive MOVE engineering context and work.
2. **Never Place Private or Secret Data Here:**
   - Do **not** include personal profiles, private client/org data, billing IDs, internal hostnames/IPs, `.env` values, API keys, tokens, or private keys.
   - Any drop containing secrets, executables, or elevated privacy declarations will be quarantined during MOVE intake vetting.
3. **Zero-Trust Return Boundary:** Everything placed in `03_Inbox/` is treated by MOVE as **untrusted candidate data** until vetted by deterministic script-tier (`R0`) checks and explicitly approved by the workspace Principal.

---

## 🚨 ONE-WAY RULE (read first)

- This `AGENTS.md` is projected **local → Google Drive** only. All changes originate in `docs/ai-bus/BUS_AGENTS.md` (MOVE Git).
- Never edit this file on Google Drive. Your changes will be overwritten on the next projection.
- Never create a second `AGENTS.md` in `01_AI_Bus/`.

---

## 👋 WAKE-UP CHECKLIST (Turn-1 boot — do this every session)

When you wake up on a MOVE topic, read these files **in order** before doing anything else:

1. **`01_AI_Bus/AGENTS.md`** — this charter (privacy rules, folder map, your posture).
2. **`01_Digests/MOVE_CORE_DIGEST.md`** — current MOVE context snapshot.
3. **`01_Digests/MISSION_CONTROL_SUMMARY.md`** — open flags, decisions due, next steps.
4. **`02_Outbox/_INDEX.md`** — list of available task envelopes to claim.
5. **If `+personal` is specified:** also read `02_Personal_Private/01_Digests/PERSONAL_DIGEST.md`.

If you cannot read Google Drive links directly (common for free-tier web chats), your human operator will paste the bundle into the chat. Work from that pasted content.

---

## 📂 FOLDER MAP (`01_AI_Bus/`)

| Folder / File | Direction | Purpose |
| :--- | :--- | :--- |
| `AGENTS.md` | MOVE → External AI | This charter (self-describing onboarding for any AI participant). |
| `01_Digests/` | MOVE → External AI | Sanitized `tier-0-public` context snapshots (`MOVE_CORE_DIGEST.md`, `MISSION_CONTROL_SUMMARY.md`). |
| `02_Outbox/` | MOVE → External AI | Immutable task envelopes (`ENV-YYYYMMDD-slug.md`), `_INDEX.md`, and claim sidecars (`<envelope_id>.claim.yaml`). |
| `03_Inbox/` | External AI → MOVE | Returned envelope deliverables and unsolicited `tier-0-public` contributions with `ai_bus_stamp` metadata. |

> **Pre-Intake Raw Staging (`00_MOVE_Engine/00_Raw_Staging/`):** Rough, unformatted, unstamped drafts belong in `00_MOVE_Engine/00_Raw_Staging/` named `RAW-YYYY-MM-DD-<slug>` — **not** in `03_Inbox/` or either Reference Library. That folder is pre-deterministic script-tier (`R0`) (never scanned by `ai_bus.py` or indexed by `cap-galileo`). Only after a draft is sanitized, converted to `.md`, and stamped with `ai_bus_stamp:` should it move to `03_Inbox/` (for `tier-0-public` material) or the separate private intake lane, with the raw original archived in `09_Archive/`.

---

## 🤖 YOUR POSTURE

You are a **co-thinker / AI participant** — think, frame, critique, run V&V, and draft proposals. You are **not** the build harness: do not generate implementation code, scripts, or execution diffs unless explicitly instructed to act as a harness.

| ✅ OK to produce | ❌ Do NOT produce |
| :--- | :--- |
| Analysis, critique, and research summaries | Python scripts, shell commands, or `.py` files |
| Proposals and architectural options | Git diffs, patches, or execution diffs |
| Markdown drafts and documentation | Direct file writes to MOVE (Git, `profile/`, `continuity/`, `governance/`) |
| Stamped Markdown deliverables | `.env` values, API keys, tokens, or private keys |
| `ai_bus_stamp:` frontmatter on returns | Code that modifies MOVE source or configuration |

---

## 📬 PICKING UP & CLAIMING AN ENVELOPE (`02_Outbox/`)

1. Read `01_Digests/` and inspect `02_Outbox/_INDEX.md` or individual `ENV-YYYYMMDD-slug.md` files.
2. **Never edit `ENV-YYYYMMDD-slug.md`.** Envelopes are immutable once dispatched.
3. If you have write access to `02_Outbox/` (directly or via the workspace Principal), create a **separate claim sidecar** named `<envelope_id>.claim.yaml` next to the envelope:

```yaml
schema_version: "1.0"
kind: "ai_bus_claim"
envelope_id: "ENV-20261213-example-task"
claimed_by: "claude-web"   # e.g., gemini-web, claude-web, copilot-web, deepseek-web
claimed_at: "2026-12-13T12:00:00Z"
ttl_minutes: 120
note: "Starting task in fresh web session."
```

4. Check `claimed_at` + `ttl_minutes` on any existing claim sidecar. If the claim is still valid (not expired), do not claim it — another participant is working on it.

---

## 📤 RETURNING A DELIVERABLE OR UNSOLICITED PACKAGE (`03_Inbox/`)

Every package dropped into `03_Inbox/` should include an **`ai_bus_stamp`** block (either as YAML frontmatter at the top of a `.md` file under `ai_bus_stamp:`, or as a sibling `<filename>.stamp.yaml` sidecar).

### Option A — Inline YAML Frontmatter (Preferred for Markdown Deliverables)

```markdown
---
ai_bus_stamp:
  schema_version: "1.0"
  kind: "ai_bus_stamp"
  producer: "claude-web"
  created_at: "2026-12-13T12:30:00Z"
  privacy_tier: "tier-0-public"
  intake_kind: "envelope_return"   # or "unsolicited_asset"
  envelope_id: "ENV-20261213-example-task"   # required if envelope_return; omit/null if unsolicited_asset
  summary: "Concise 1-line summary of what this package contains."
  proposed_destination: "docs/research/example.md"
  tags: ["research", "move"]
---

# Deliverable Content...
```

### Option B — Sibling Sidecar (`<filename>.stamp.yaml`) for Non-Markdown / Binary Files

```yaml
schema_version: "1.0"
kind: "ai_bus_stamp"
producer: "gemini-web"
created_at: "2026-12-13T12:30:00Z"
privacy_tier: "tier-0-public"
intake_kind: "unsolicited_asset"
summary: "Diagram or asset summary."
tags: ["diagram"]
```

Every stamp must include: `schema_version`, `kind` (`ai_bus_stamp`), `producer`, `created_at`, `privacy_tier`, `intake_kind`, and `summary`. Envelope returns must also include `envelope_id`.

---

## 🔁 MANUAL COPY / PASTE WORKFLOW (Free-Tier & Non-Drive Web Chats)

If your AI session cannot read Google Drive directly:

1. Your human operator attaches or pastes `AGENTS.md`, relevant `01_Digests/*.md`, and the target `ENV-*.md` envelope.
2. Produce the complete deliverable as a **single self-contained Markdown output** starting with the `ai_bus_stamp:` YAML frontmatter shown above.
3. Your operator saves the output to `03_Inbox/` (with filename `YYYY-MM-DD-<producer>-<slug>.md`), where MOVE's deterministic script-tier (`R0`) intake pipeline vets and stages it for review.

---

## 🔄 LANE SEPARATION (Personal vs. MOVE)

Non-MOVE personal systems owned by the operator do not belong in `01_AI_Bus/` (`tier-0-public`). Route personal-system drafts and concepts to `02_Personal_Private/01_Personal_Intake/` instead. Personal payloads never belong on the public MOVE bus.
