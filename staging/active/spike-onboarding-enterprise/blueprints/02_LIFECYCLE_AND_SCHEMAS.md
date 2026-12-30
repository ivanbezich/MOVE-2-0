# Enterprise Blueprint 02 (v2.0) — Lifecycle, Data Contracts & Fail-Closed Day-2 Operations

**Module:** Universal Enterprise Onboarding Module (`UEOM`) · **Version:** `2.0.0` (Design Blueprint — **No Code Built**)  
**Aligned Spec:** Canonical `A1–A10` taxonomy, 6 overlays (`O-GOV`..`O-DOC`), and 7 phases defined in Blueprint 01 v2.0.

---

## 1. Canonical 7-Phase Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> DISCOVER
    DISCOVER --> CLASSIFY
    CLASSIFY --> STAGE
    STAGE --> ATTEST
    ATTEST --> ACTIVATE
    ACTIVATE --> GOVERN_DRIFT
    GOVERN_DRIFT --> CLASSIFY : Upgrade-In-Place (A1→A4, etc.)
    GOVERN_DRIFT --> SUNSET_ARCHIVE : Circuit Breaker / End-of-Life
    SUNSET_ARCHIVE --> [*]
```

*Every transition emits an immutable audit event and requires deterministic schema validation before advancing.*

---

## 2. Phase-by-Phase Contract Matrix

| Phase | Entry Criteria | Core Actions | Exit Criteria | Failure / Rollback |
| :--- | :--- | :--- | :--- | :--- |
| **0 · DISCOVER** | Read-only access; zero LLM tokens required | Stack/CI/lockfile/dirty-state scan; for brownfield/M&A (`A7`): due-diligence inventory (repos, DBs/PII, cloud/IAM, licenses, hardcoded secrets, bus factor). | `discover-report.json` (`<= 150` lines for local recon) | Zero state mutated; abort safely. |
| **1 · CLASSIFY** | `discover-report.json` ready | Assign `archetype` (`A1–A10`), `risk_tier` (`T1–T4`), `ai_role` (`none|component|actor`), `value_chain_role` (`provider|deployer`), active overlays, FinOps cost center. **LLM-assisted intake MUST pass JSON Schema + OPA/Rego validation.** | Schema-valid `onboarding-descriptor.yaml` + `.onboarding.lock.yaml` | Reject invalid intake; no downstream writes. |
| **2 · STAGE** | Verified Cosign/Sigstore signature + SLSA L3 provenance on upstream template | Stage all generated/updated files inside an **isolated OS temp dir outside target root**. Verify patch size `<= 10 MiB`, `retcode == 0`, checksums, and zero `.rej`/`.orig`/conflict markers. | Atomic swap (`stage → verify → move`) + `stage-receipt.json` | Delete temp dir; target untouched (zero partial writes). |
| **3 · ATTEST** | Valid `stage-receipt.json` | `A2+`: CycloneDX/SPDX SBOM + SLSA L3 provenance + OpenSSF Scorecard (`>= 7.0` prod) + secret scan. `A6`: **HBOM** + vendor/export certs. `O-AI`: **AgBOM** + prompt-injection red-team eval. `T2`: DPIA + ISO 42001 SoA/AISIA. | Signed attestation bundle in `attestations/` | Block `ACTIVATE`; log remediation items. |
| **4 · ACTIVATE** | Attestations pass (or valid signed waiver) | Register read-only descriptor in portfolio index; bind FinOps tags; assign **named human DRI & SRE pod** (`A2+`); execute runtime **smoke test (`exit 0`)**. | `smoke-receipt.json` (`exit_code: 0`) + status `ACTIVE` | Deregister descriptor; revoke newly issued tokens. |
| **5 · GOVERN & DRIFT** | Status `ACTIVE` | Continuous OPA/Rego evaluation; non-blocking **Remediation PRs** (**never auto-merge** template PRs); **Shape Up Circuit Breaker** on missed appetite/validation; ISO 21503 benefits tracking (`A5/A10`); Strangler Fig cutover milestones (`A7`). | Ongoing compliance; drift MTTR within SLO | Revert bad PR; trigger exception/waiver or circuit breaker. |
| **6 · SUNSET & ARCHIVE** | End-of-life, circuit-breaker kill, or M&A consolidation | Export/delete data per retention policy; revoke all IAM/SPIFFE/OAuth/API secrets; terminate vendor contracts; extract `LESSONS_LEARNED.md`; flip descriptor to `ARCHIVED`; detach from CI polling & drift alerts. | Signed `archive-manifest.yaml` + zero active credentials | Restore from immutable archive snapshot if reopened. |

---

## 3. Illustrative Contract Schemas *(Design Examples — Not Deployed)*

### 3.1 `onboarding-descriptor.yaml` (Universal Entity Manifest)
```yaml
# ILLUSTRATIVE ONLY — NOT A DEPLOYED SCHEMA
apiVersion: ueom/v2
kind: OnboardingDescriptor
metadata:
  id: "ent-billing-svc-042"
  name: "billing-service"
  owner_dri: "alice.smith"
  sre_pod: "platform-payments-sre"
  cost_center: "CC-4410-CLOUD"
classification:
  archetype: "A4"                  # Canonical A1..A10
  lifecycle_phase: "ACTIVATE"      # DISCOVER..SUNSET_ARCHIVE
  risk_tier: "T3-Moderate"         # T1-Prohibited | T2-High | T3-Moderate | T4-Low
  privacy_tier: "confidential"     # public | confidential | regulated-zdr | restricted-agentic
  ai_role: "none"                  # none | component | actor
  value_chain_role: "provider"     # provider | deployer | na
  overlays: ["O-GOV", "O-SEC", "O-FIN", "O-OPS", "O-DOC"]
relations:
  parent_program_id: "prog-rev-modernization"
  depends_on: ["ent-identity-core"]
attestations:
  sbom_format: "cyclonedx"
  hbom_required: false             # true for A6 hardware/physical ventures
  slsa_level_min: 3
  openssf_scorecard_min: 7.0
  agbom_ref: null                  # required when ai_role != none
```

### 3.2 `.onboarding.lock.yaml` (3-Zone Ownership & Fail-Closed Lock)
```yaml
# ILLUSTRATIVE ONLY — NOT A DEPLOYED SCHEMA
version: 2
template:
  registry_uri: "oci://registry.internal/ueom/templates"
  digest: "sha256:..."
  cosign_verified: true
  slsa_provenance_verified: true
manifest_sha256: "<sha256-of-onboarding-descriptor.yaml>"
ownership:
  managed_core:                    # Upgradable via non-auto-merged PRs
    - ".github/workflows/ueom-checks.yml"
    - ".move/policy/**"
  scaffold_once:                   # Created on Day 0; owned forever by team
    - "README.md"
    - "AGENTS.md"
    - "docs/adr/**"
  excluded_native_tools:           # NEVER template-patched
    - "pyproject.toml"
    - "uv.lock"
    - "poetry.lock"
    - "package.json"
    - "Cargo.toml"
    - "Cargo.lock"
non_ejectable_controls:            # Protected: cannot be removed by `eject`
  - "secret-scanning"
  - "audit-logging"
  - "iam-least-privilege"
  - "compliance-policy-eval"
ejected_template_paths: []         # Populated by `ueom eject <path>` (code templates only)
patch_guard:
  max_patch_bytes: 10485760        # 10 MiB hard ceiling (Copier #2954 defense)
  require_exit_code: 0
  forbid_suffixes: [".rej", ".orig"]
  conflict_marker_scan: true
```

### 3.3 `agbom.yaml` (True AI Agent Bill of Materials)
```yaml
# ILLUSTRATIVE ONLY — NOT A DEPLOYED SCHEMA
apiVersion: ueom/v2
kind: AgentBOM
metadata:
  entity_id: "ent-support-swarm-01"
  ai_role: "actor"                 # Triggers OWASP Agentic/ASI Top 10 gate
  value_chain_role: "deployer"
models:
  - id: "primary-reasoner"
    provider: "approved-enterprise-endpoint"
    model_version: "pinned-snapshot-id"
    privacy_routing: "regulated-zdr"
instructions:
  system_prompt_sha256: "<sha256>"
  root_context_line_cap: 150       # ETH Zurich minimalism enforcement
tools_and_identities:
  - tool: "crm_ticket_update"
    identity: "spiffe://prod.internal/agent/support-swarm/crm-writer"
    scopes: ["tickets:write_internal"]
    hitl_required_for: ["refunds > $250", "account_deletion", "external_email"]
memory_and_rag:
  - store: "support-kb-v3"
    data_classification: "confidential"
    indirect_injection_filter: true
kill_switch:
  max_turns_per_task: 15
  daily_budget_usd_cap: 50
  circuit_breaker_owner: "platform-ai-sre"
  isolation_runtime: "firecracker-microvm"
```

---

## 4. Fail-Closed Day-2 Upgrade & Rollback Protocol (*Copier `#2954` Defense*)

**Root Risk:** Upstream template patchers using `git apply` can silently exit `0` while dropping local customizations when diffs exceed size thresholds or encounter untracked large files.

1. **Registry Verification:** Verify Cosign/Sigstore signature + SLSA L3 provenance on the target template bundle *before* unpacking.
2. **Pre-Flight Size & Zone Check:** Reject patch if `patch_bytes > 10 MiB` (`MAX_PATCH_BYTES`) OR if any touched path matches `excluded_native_tools` or `ejected_template_paths`.
3. **Atomic Worktree Staging:** Create isolated temp worktree/dir outside target working tree; apply patch with **explicit `retcode == 0` check**.
4. **Dual-Place Conflict Scan:** Scan for `*.rej`, `*.orig`, and `<<<<<<<` / `>>>>>>>` conflict markers **both** inside the upgrade script *and* as a mandatory CI PR check.
5. **Hash & Smoke Verification:** Validate post-apply file SHA-256 against manifest and run smoke check.
6. **Non-Auto-Merge Policy:** Open a Remediation PR labeled `ueom-upgrade`. **Never auto-merge.** Require human owner review.
7. **Deterministic Rollback:** On any failure at steps 1–5, delete the temp worktree and emit `rollback-receipt.json` (zero partial edits to the target branch).

### Managed `eject <path>` Boundary
- **Allowed:** `ueom eject <path>` detaches a *scaffolded workflow/template file* from future upstream `managed_core` PRs (recording reason, owner, and date in `.onboarding.lock.yaml`).
- **Forbidden:** Teams **cannot** eject `secret-scanning`, `audit-logging`, `iam-least-privilege`, or `compliance-policy-eval`. Any temporary deviation requires a **time-boxed CISO waiver** (Blueprint 03 §5).

---

## 5. Complete Day-N Offboarding & Sunset Runbook Checklist

| Domain | Mandatory Action | Owner | Evidence |
| :--- | :--- | :--- | :--- |
| **Data & Privacy** | Export required records (AES-256 encrypted) to retention vault; execute verifiable deletion of source PII/data; update GDPR/retention register. | Data Eng / Compliance | Deletion receipt & vault hash |
| **Identity & Access** | Revoke all IAM roles, SPIFFE/SPIRE IDs, OAuth tokens, webhooks, API keys, and SSO entries (`<= 24h` SLA). | IAM / Security Ops | Revocation audit log |
| **Finance & FinOps** | Terminate SaaS/cloud resources, close POs, finalize CAPEX/OPEX chargeback & cost attribution. | FinOps / Procurement | Final billing snapshot |
| **Legal & Vendors** | Issue contract termination notices; archive signed MSAs, NDAs, DPAs, and HBOM supplier exits. | Legal | Termination notices archived |
| **Knowledge & Memory** | Capture `LESSONS_LEARNED.md`, final ADRs, and post-mortem; transition repo to read-only archive. | Owner DRI | Archived repo SHA |
| **Monitoring & Catalog** | Flip `onboarding-descriptor.yaml` to `ARCHIVED`; detach from CI polling, OPA drift checks, and pager alerts. | Platform SRE | `archive-manifest.yaml` |
