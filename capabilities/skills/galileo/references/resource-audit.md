# GALILEO Resource Audit Reference (Research Authority Boundary `return_report`)

Use this sub-module when `cap-galileo` is invoked on a **bi-weekly `/schedule`** or **on-demand** to audit live free-tier `/models` endpoints, quota limits, and ZDR terms.

## Bounded Procedure (`return_report` Only)

1. **Scope & Privacy:** Operate strictly in `tier-0-public` using synthetic or metadata-only checks (`/models` listings and official pricing/terms docs). Never send `tier-1-*` payloads or Tier-2 secrets.
2. **Discover & Verify:** Inspect authorized endpoints and official documentation for:
   - Deprecated or rotated model slugs (`404` risk).
   - Updated RPM/RPD/TPM limits (`429` risk).
   - Changes to Zero Data Retention (`zdr_status`) or free-tier training terms.
3. **Stage Findings (`scripts/resource_register.py`):**
   - Stage new or updated resource facts into `<active_workspace>/resources.json` under `return_report` with `${VAR_NAME}` credential placeholders only (never auto-promote `staged -> active` or edit `profile/resource-registry.yaml`).
4. **Handoff to `cap-routing-maintenance`:**
   - Run `py -3 -B scripts/routing_maintenance.py spike-test --register <active_workspace>/resources.json --resource-id <id> --expect-json` to verify readiness.
   - Run `py -3 -B scripts/routing_maintenance.py sync-diff --register <active_workspace>/resources.json --registry <active_workspace>/profile/resource-registry.yaml` and present the diff for explicit HITL `profile_write` approval.
