# MOVE Async AI Bus — External Participant Charter (`AGENTS.md`)

> **Authority Notice:** This file is projected **one-way** from MOVE Git Source of Truth (`docs/ai-bus/BUS_AGENTS.md`). Edits made directly on Google Drive are overwritten and never read back into MOVE as rules.  
> **Privacy Tier:** `tier-0-public` **ONLY**.

---

## 1. Strict Privacy & Security Rules

1. **`tier-0-public` Only:** This bus (`01_AI_Bus/`) is strictly for public/non-sensitive MOVE engineering context and work.
2. **Never Place Private or Secret Data Here:**
   - Do **not** include personal profiles, private client/org data, billing IDs, internal hostnames/IPs, `.env` values, API keys, tokens, or private keys.
   - Any drop containing secrets, executables, or elevated privacy declarations will be quarantined during MOVE intake vetting.
3. **Zero-Trust Return Boundary:** Everything placed in `03_Inbox/` is treated by MOVE as **untrusted candidate data** until vetted by deterministic `R0` checks and explicitly approved by Ivan.

---

## 2. Folder Map (`01_AI_Bus/`)

| Folder / File | Direction | Purpose |
| :--- | :--- | :--- |
| `AGENTS.md` | MOVE → External AI | This charter (self-describing onboarding for any AI participant). |
| `01_Digests/` | MOVE → External AI | Sanitized `tier-0-public` context snapshots (`MOVE_CORE_DIGEST.md`, `MISSION_CONTROL_SUMMARY.md`). |
| `02_Outbox/` | MOVE → External AI | Immutable task envelopes (`ENV-YYYYMMDD-<slug>.md`), `_INDEX.md`, and claim sidecars (`<envelope_id>.claim.yaml`). |
| `03_Inbox/` | External AI → MOVE | Returned envelope deliverables and unsolicited `tier-0-public` contributions with `ai_bus_stamp` metadata. |

> **Pre-Intake Raw Staging (`00_MOVE_Engine/00_Raw_Staging/`):** Rough, unformatted, unstamped drafts (e.g., Google Search AI Mode saves or Drive root notes) belong in `00_MOVE_Engine/00_Raw_Staging/` named `RAW-YYYY-MM-DD-<slug>` — **not** in `03_Inbox/` or either Reference Library. That folder is pre-`R0` (never scanned by `move_ai_bus.py` or indexed by `cap-galileo`). Only after a draft is sanitized, converted to `.md`, and stamped with `ai_bus_stamp:` should it move to `03_Inbox/` (for `tier-0-public` material) or the separate private intake lane, with the raw original archived in `09_Archive/`.

---

## 3. Picking Up & Claiming an Envelope (`02_Outbox/`)

1. Read `01_Digests/` and inspect `02_Outbox/_INDEX.md` or individual `ENV-YYYYMMDD-<slug>.md` files.
2. **Never edit `ENV-YYYYMMDD-<slug>.md`.** Envelopes are immutable once dispatched.
3. If you have write access to `02_Outbox/` (directly or via Ivan), create a **separate claim sidecar** named `<envelope_id>.claim.yaml` next to the envelope:
   ```yaml
   schema_version: "1.0"
   kind: "ai_bus_claim"
   envelope_id: "ENV-20261213-example-task"
   claimed_by: "chatgpt-web"   # e.g., gemini-web, claude-web, copilot-web, deepseek-web
   claimed_at: "2026-12-13T12:00:00Z"
   ttl_minutes: 120
   note: "Starting task in fresh web session."
   ```

---

## 4. Returning a Deliverable or Unsolicited Package (`03_Inbox/`)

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

---

## 5. Manual Copy / Paste Workflow (Free-Tier & Non-Drive Web Chats)

If your AI session cannot read Google Drive directly:
1. Ivan attaches or pastes `AGENTS.md`, relevant `01_Digests/*.md`, and the target `ENV-*.md` envelope (or asks for an unsolicited package).
2. Produce the complete deliverable as a **single self-contained Markdown output** starting with the `ai_bus_stamp:` YAML frontmatter shown in Section 4.
3. Ivan saves the output to `03_Inbox/` (with filename `YYYY-MM-DD-<producer>-<slug>.md`), where MOVE's `R0` intake pipeline vets and stages it for review.
