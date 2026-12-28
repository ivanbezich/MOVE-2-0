# Oracle Deployment Runbook — MOVE Email Bridge (`email-bridge`)

**Status:** Ready at Sign-Off Gate (Red Line 4 — do NOT deploy until approved).  
**Target Host:** `oracle-ollama-arm-01` (Oracle Always Free ARM64, Node v22, `24 GB` RAM)  
**Secrets:** Use `${VAR_NAME}` placeholders only — never commit credentials or personal email addresses.

---

## 1. One-Time Mailbox Setup (Principal)
1. Enable **2-Step Verification (2SV)** on `${EMAIL_BRIDGE_ADDRESS}`.
2. Generate a dedicated **16-character Google App Password** (`oracle-email-bridge`).
3. Create Gmail labels: `AI/Triaged`, `AI/Actionable`, `AI/FYI`.

## 2. Create Locked Local Data Directory on Oracle (Outside Git)
```bash
sudo mkdir -p "${EMAIL_BRIDGE_DATA_DIR}/owner-sot"
chmod 700 "${EMAIL_BRIDGE_DATA_DIR}"
```
Populate and lock read-only (`chmod 0444`):
- `${EMAIL_BRIDGE_DATA_DIR}/external-sot.md` — approved public bio/FAQ/booking rules only (zero private projects or contacts).
- `${EMAIL_BRIDGE_DATA_DIR}/routes.json` — sender/domain/keyword -> `projectSlug` map.
- `${EMAIL_BRIDGE_DATA_DIR}/owner-sot/*.md` — owner-only read-only project directory.
```bash
chmod 0444 "${EMAIL_BRIDGE_DATA_DIR}/external-sot.md" "${EMAIL_BRIDGE_DATA_DIR}/routes.json" "${EMAIL_BRIDGE_DATA_DIR}/owner-sot/"*.md
```

## 3. Environment File (Masked Handoff, `chmod 600`)
Copy `.env.example` to `${EMAIL_BRIDGE_DATA_DIR}/.env` and fill in values locally via masked secret handoff:
- `EMAIL_BRIDGE_ADDRESS`
- `EMAIL_BRIDGE_APP_PASSWORD`
- `OWNER_EMAIL_ALLOWLIST`
- `EMAIL_BRIDGE_DATA_DIR`
```bash
chmod 600 "${EMAIL_BRIDGE_DATA_DIR}/.env"
```

## 4. Install & Smoke-Test (`--once`)
```bash
cd /opt/move-comms-hub/tools/email-bridge
npm install --omit=dev
set -a && source "${EMAIL_BRIDGE_DATA_DIR}/.env" && set +a
node src/index.mjs --once
```
Verify:
- `ollama ps` / `free -h`: `qwen3:4b` (`~2.3 GB`) coexists cleanly alongside pinned `qwen3:30b-a3b` (`~17.3 GB`) without eviction or OOM.
- With no new mail, output reports `"processed": 0, "ollamaCalls": 0`.

## 5. Colocate with `move-comms-hub.service`
Run as a sibling systemd unit (or child worker of `move-comms-hub.service`) with `EnvironmentFile=${EMAIL_BRIDGE_DATA_DIR}/.env`, `Restart=on-failure`, and `ExecStart=/usr/bin/node /opt/move-comms-hub/tools/email-bridge/src/index.mjs`. Keep `COMMS_HUB_WA_ALERT_URL=http://127.0.0.1:3847/api/internal/alert` bound to loopback only.
