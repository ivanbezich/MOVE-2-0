# Data Classification Governance

## Tiers

| Tier | Label | Scope & Rules |
| :--- | :--- | :--- |
| **Tier 0** | `tier-0-public` | Non-secret MOVE Common governance, schemas, capability contracts, templates, and non-sensitive workspace descriptors. Safe for `C:\src\move\` Git history. |
| **Tier 1** | `tier-1-personal-private` | Personal or organization workspace profiles, continuity decisions, and private tasks. **Strictly barred from AutoClaw and free/logging endpoints.** Personal/org stores remain outside `C:\src\move\` Git history. |
| **Tier 2** | `tier-2-secrets` | API keys, tokens, credentials, and `.env` files. **Never stored in Git or `workspace.yaml`.** Reference via `${VAR_NAME}` placeholders only (e.g., `${MOVE_PERSONAL_ENV_PATH}`). |
