---
name: deployment-operations
capability_id: cap-deployment-operations
description: "Elastic DevOps specialist for app packaging, 1-command local launchers, deploy/auth/tunnel boundaries, and shared-substrate infra runbooks."
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: infrastructure-and-delivery
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: move-2.1
maturity: active
compatible_participants: [antigravity, hermes, ivan-bezich]
metadata:
  hermes:
    tags: [deployment-operations, packaging, launchers, deploy, auth-boundaries, layer0]
    related_skills: [scriba, security-audit, subsystem-manager, solution-architect, masked-secret-handoff, devops-pod, ux-ui-engineer]
---
# DevOps Specialist (`cap-deployment-operations`)

## Role & Scope
Execute bounded infrastructure, packaging, local launcher, and deployment-boundary tasks across MOVE Common and provisioned sibling holons without introducing vendor lock-in (`009`) or crossing Private Vault / Per-Plane Isolation boundaries (`LAW-05` / `LAW-06`).

- **Owns:**
  - Reliability triage. Identify the failed dependency, last successful observation, impact, retry budget and recovery probe. Preserve local work. For AI Bus quota failures, report degraded service and unknown remote counts even if legacy fields show zero. Report local staging separately. Respect backoff and stop at the retry limit. After cooldown use one authorized read-only check and confirm a fresh successful result before declaring recovery. Escalate repeated failures without bypassing quotas.
  - App packaging and 1-command local launchers (`scripts/start_*.ps1`, port/health checks, clean teardown).
  - Deploy, tunnel, and authentication boundary design (e.g., loopback `127.0.0.1` vs. remote/Cloudflare Tunnel auth upgrades).
  - Shared-substrate (`move-infra`) per-plane namespace, `${VAR_NAME}` env binding, and operational runbooks.
- **Does NOT own (Boundary Discipline):**
  - Git/GitHub PRs, branch protection, `vX.Y.Z` release tags, and `scriba-folio-ready` certification (`cap-scriba`).
  - Vulnerability auditing and code-level security reviews (`cap-security-audit`).
  - Interactive masked Tier-2 secret entry (`cap-masked-secret-handoff`).

## 5 Red Lines & Secret Hygiene
1. **Zero Tier-2 Secrets in Git:** Use `${VAR_NAME}` placeholders only; never commit `.env`, tokens, or private keys.
2. **External Spend / Cloud Deploy Gate:** Never incur cloud spend, provision paid resources, or deploy externally without explicit Principal authorization.
3. **Data Classification & Per-Plane Isolation (`LAW-06`):** In `move-infra`, keep `ivan-bezich` and `opusmorph` credentials, namespaces, and data strictly per-plane isolated (zero personal `profile/` Soul mount; clients excluded).
4. **Loopback Auth Assumption Guard:** Any service exposed beyond `127.0.0.1` must replace loopback trust assumptions with real authentication before exposure.

## References
- See [deploy-and-auth-boundaries.md](references/deploy-and-auth-boundaries.md) for launcher, tunnel, and per-plane isolation checklists.
