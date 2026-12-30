# Task Contract: Backend & Security Parity Audit (`backend_audit`)

- **run_id:** `wa-bridge-takeover-s102`
- **trace_id:** `trace-s102-wa-bridge-takeover`
- **task_id:** `backend_audit`
- **privacy_tier:** `tier-0-public`
- **depth:** `2 (atomic)`
- **mode:** `read_only`
- **max_attempts:** `2`
- **allow_paid_escalation:** `false`

## Target Files (Read-Only)
- `C:/src/move/.worktrees/wa-bridge-takeover/tools/whatsapp-bridge/src/router.mjs`
- `C:/src/move/.worktrees/wa-bridge-takeover/tools/whatsapp-bridge/src/bridge.mjs`
- `C:/src/move/.worktrees/wa-bridge-takeover/tools/whatsapp-bridge/src/config.mjs`
- `C:/src/move/.worktrees/wa-bridge-takeover/tools/whatsapp-bridge/src/store.mjs`
- `C:/src/move/.worktrees/wa-bridge-takeover/tools/whatsapp-bridge/src/inbox-watcher.mjs`
- `C:/src/move/.worktrees/wa-bridge-takeover/tools/whatsapp-bridge/src/reply.mjs`
- `C:/src/move/.worktrees/wa-bridge-takeover/tools/whatsapp-bridge/test/router.test.mjs`
- `C:/src/move/.worktrees/wa-bridge-takeover/tools/whatsapp-bridge/test/bridge-and-mcp.test.mjs`

## Acceptance Criteria
Verify every item in Section 2.2 of `SPEC_move-whatsapp-bridge-refactor.md`:
1. `validateAndSanitizeGroupRoutes` (including `dropTarget` null-byte and `..` traversal rejection)
2. `validateAndSanitizeContactPolicies` (strict `PRIVILEGE_PRESETS` role check, normalized IDs, optional boolean overrides)
3. `ALLOWED_ORIGINS` exact-match env allowlist for remote browser `POST` behind Cloudflare Access (no hardcoded private domains)
4. `POST /api/settings` key allowlist (routing/policy mutations restricted to `/api/routing`)
5. `GET /api/routing` returns `hermesGatewayConfigured` boolean
6. Non-Windows `POST /api/open-vault` guard
7. Outbound command regex covers `@agy`, `/agy`, `@hermes`, `/hermes`, `@davinci`, `/davinci`

Also flag any security, traversal, auth bypass, hardcoded personal/private value, or test coverage gap with exact file paths and line numbers.
