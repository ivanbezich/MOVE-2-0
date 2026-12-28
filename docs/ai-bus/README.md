# MOVE 2.1 Async AI Bus & Universal Intake Port (`scripts/ai_bus.py`)

Vendor-neutral asynchronous postal protocol (**Layer 4 / Q3** in [`governance/inter-agent-protocol.md`](../../governance/inter-agent-protocol.md) `v1.1.0`; distinct from Q2 `acp_host.py` and Layer 1 human channel adapters) for integrating non-MCP external AI participants (Gemini, ChatGPT, Claude, Copilot, DeepSeek — paid or free tiers) with MOVE 2.1. All inbound drops are treated as untrusted data (`OWASP ASI01`).

---

## 1. Split Privacy Lanes (`AGENTS.md` Rule 6 & `LAW-06`)

| Lane | Env Var Binding (Immutable Drive ID) | Local Mount Fallback Env Var | Allowed Content |
| :--- | :--- | :--- | :--- |
| **Lane 0 (`tier0`)** | `MOVE_AI_BUS_TIER0_FOLDER_ID` | `MOVE_AI_BUS_TIER0_LOCAL_DIR` | Strictly `tier-0-public` charter (`AGENTS.md`), sanitized `01_Digests/`, `02_Outbox/`, and `03_Inbox/` drops. Safe for free-tier tools. |
| **Lane 1 (`tier1`)** | `MOVE_PERSONAL_GDRIVE_TIER1_INTAKE_FOLDER_ID` | `MOVE_PERSONAL_GDRIVE_TIER1_INTAKE_LOCAL_DIR` | Personal `tier-1-personal-private` drops (e.g., personal brand guides) destined for a user workspace's `workbench/inbox/ai-bus/`. Never shared with free tiers. |

| **Pre-Intake (`raw`)** | *(none — human-only)* | *(none — never scanned)* | `00_MOVE_Engine/00_Raw_Staging/` — rough, unstamped, pre-`R0` drafts (`RAW-YYYY-MM-DD-<slug>`). Never scanned by `ai_bus.py` or indexed by `cap-galileo`. Sanitize, convert to `.md`, add `ai_bus_stamp:`, then route to Lane 0 or Lane 1 and archive the original in `09_Archive/`. |

- **Zero Literal IDs in Git:** Workspace descriptors (`workspaces/descriptors/<user>.yaml`) store `${VAR_NAME}` placeholders only. Runtime resolution checks: CLI flag (`--tier0-ref` / `--tier1-ref`) → process environment → read-only `KEY=VALUE` lookup in `${MOVE_PERSONAL_ENV_PATH}`.
- **Native Google Docs:** `GDriveTransport` automatically exports native Google Docs (`application/vnd.google-apps.document`) to `.md`, though `text/markdown` (`.md`) with inline `ai_bus_stamp:` remains the preferred format for compatibility with local tools.
- **`tier-2-secrets` Ban:** Outbound `project` / `dispatch` and inbound `ingest` enforce deterministic secret scans. Drops matching secret patterns are quarantined metadata-only with temp payloads deleted immediately.

---

## 2. Subcommand Reference (`scripts/ai_bus.py`)

### Initialize Bus Structure & Project Charter + Digests
```powershell
python "C:\src\move\scripts\ai_bus.py" init `
  --root "C:\src\move" `
  --workspace-descriptor "C:\src\move\workspaces\descriptors\ivan-bezich.yaml"
```

### Re-Project Charter, Digests & Outbox Index (One-Way Git → Drive)
```powershell
python "C:\src\move\scripts\ai_bus.py" project `
  --root "C:\src\move" `
  --workspace-descriptor "C:\src\move\workspaces\descriptors\ivan-bezich.yaml"
```

### Dispatch an Immutable `tier-0-public` Task Envelope
```powershell
python "C:\src\move\scripts\ai_bus.py" dispatch `
  --root "C:\src\move" `
  --workspace-descriptor "C:\src\move\workspaces\descriptors\ivan-bezich.yaml" `
  --title "Vendor Architecture Comparison" `
  --objective "Compare two public caching patterns for MOVE CLI." `
  --prompt-file "C:\src\users\ivan-bezich\workbench\active\prompt.md" `
  --item-id "OI-async-ai-bus" `
  --print-paste-bundle
```

### Record a Conflict-Free Claim Sidecar (`<envelope_id>.claim.yaml`)
```powershell
python "C:\src\move\scripts\ai_bus.py" claim `
  --workspace-descriptor "C:\src\move\workspaces\descriptors\ivan-bezich.yaml" `
  --envelope-id "ENV-20261213-vendor-architecture-comparison" `
  --claimed-by "chatgpt-web" `
  --ttl-minutes 120
```

### Read-Only Mission Control Wake-Up Check (`intake-check`)
```powershell
python "C:\src\move\scripts\ai_bus.py" intake-check `
  --workspace-descriptor "C:\src\move\workspaces\descriptors\ivan-bezich.yaml" `
  --write-status "C:\src\move\continuity\views\ai-bus-intake-status.json" `
  --allow-unconfigured
```

### Vet & Stage Pending Intake Packages (`ingest` — Read-Only on Drive)
```powershell
python "C:\src\move\scripts\ai_bus.py" ingest `
  --root "C:\src\move" `
  --workspace-descriptor "C:\src\move\workspaces\descriptors\ivan-bezich.yaml"
```

---

## 3. Manual Free-Tier Copy / Paste Workflow

1. Run `dispatch ... --print-paste-bundle` (or attach `01_AI_Bus/AGENTS.md` + `01_Digests/*.md` + `02_Outbox/ENV-*.md`).
2. Paste the bundle into any web chat (ChatGPT, Claude, Copilot, DeepSeek, Gemini).
3. Save the AI's stamped Markdown response into `03_Inbox/` (`tier-0-public`) or your `tier-1-personal-private` intake folder (for personal assets).
4. Run `ingest` (or let Mission Control `intake-check` alert you on next session start) to vet and stage the package into `<workspace>/workbench/inbox/ai-bus/<lane>/<drop_id>/` with `approval_status: pending_human_review`.
