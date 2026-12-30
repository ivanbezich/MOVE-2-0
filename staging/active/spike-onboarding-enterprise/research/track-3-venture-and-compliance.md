# Research Track 3 — Venture, Regulated Compliance, Operating Model & Offboarding Lifecycle

> **Run:** Clean-slate spike (`spike-onboarding-enterprise`) · **Date:** 2026-12-30 · **Privacy Tier:** `tier-0-public`

---

## 1. Venture Intake & Risk-Tiering Matrix (Cross-Framework)
Modern enterprises unify **SOC 2**, **ISO 27001**, **GDPR**, **ISO/IEC 42001**, and the **EU AI Act** under a single **4-Tier Risk Classification** triggered at intake:

| Risk Tier | Criteria | Mandatory Onboarding Controls |
| :--- | :--- | :--- |
| **Tier 1 — Prohibited / Extreme** | Fundamental-rights violations (e.g., social scoring, prohibited biometrics) or Annex III high-risk AI lacking conformity path | **Hard Stop / Blocked**; escalate to Legal + CCO |
| **Tier 2 — High Risk** | Regulated PII/PHI/financial data, critical infra, HR/credit algorithms, EU AI Act High-Risk | Full ISO/IEC 42001 + NIST AI RMF, DPIA, Article 12 audit logging, bias testing, HITL override, SOC 2 CC6 / ISO 27001 A.9 |
| **Tier 3 — Moderate Risk** | Customer-facing AI/chatbots, internal SaaS with operational data / low-risk PII, GPAI integrations | Vendor Risk Management (VRM), SOC 2 Type II + ISO 27001 certs, Art. 50 transparency notices, encryption (AES-256 / TLS 1.3), subprocessor map |
| **Tier 4 — Low Risk** | Zero-PII internal utilities, developer plugins, ephemeral prototypes | Automated lightweight clearance + standard ToS check |

## 2. Value-Chain Role Determination (Liability Boundary)
- Under the **EU AI Act** and **ISO/IEC 42001**, onboarding **must explicitly classify the organization's role** per initiative: **Developing / Providing** vs. **Deploying / Using**. Obligations, conformity documentation, and legal liability differ fundamentally between the two.

## 3. Venture Operating Model & Pre-Revenue Discipline
- **Operating Model Canvas (OMC — Campbell, Gutierrez, Lancelott):** Translates strategy into concrete operational choices across 6 dimensions: **Processes, Organization, Locations, Information, Suppliers, and Management Systems**.
- **Shape Up Appetite & Circuit Breaker:** Replaces open-ended estimates with a **fixed time/budget appetite**. If an initiative fails to hit its validation milestone or ship within appetite, the **Circuit Breaker** defaults to **kill/pause/re-shape** — preventing sunk-cost spirals.
- **Pre-Revenue Validation Cutline:** Physical+digital ventures validate demand (interviews, LOIs, pre-orders, manual concierge delivery) *before* authorizing custom software, SaaS buildouts, or heavy capital expenditure.

## 4. ISO/IEC 42001 Continuous Lifecycle Evidence
Auditors reject static policy binders; they trace **one system end-to-end** across:
1. **Master Inventory Register** (version, owner, sponsor, technical lead, risk tier, value-chain role, lifecycle status).
2. **Statement of Applicability (SoA)** (justifying included vs. excluded Annex A controls).
3. **AI System Impact Assessment (AISIA)** & dynamic **Risk Register**.
4. **Stage-Gate Approvals** & **Data Provenance Records**.
5. **Runtime Logging, Monitoring, Incident Post-Mortems & Internal Audits**.

## 5. Day-N Offboarding, Sunset & Archival (Often Forgotten!)
Every enterprise onboarding contract must define its **exit path on Day 0**:
- Data export, migration, or cryptographically verifiable deletion (retention compliance).
- Immediate revocation of IAM, API keys, OAuth grants, webhooks, and machine identities.
- Vendor/supplier contract termination and final financial reconciliation.
- Archival of code, artifacts, ADRs, and a structured `LESSONS_LEARNED.md` / post-mortem into institutional memory.
- Transition catalog status to `archived` and detach from CI polling, drift checks, and cost allocation.

## 6. Sources Consulted
- EU AI Act, SOC 2, ISO 27001, ISO/IEC 42001 — `vanta.com`, `raptoric.com`, `regulation-ai.eu`, `cyberbase.ai`, `rsisecurity.com`, `iso42001toolkit.com`
- Operating Model Canvas — `umbrex.com`
- Shape Up (Appetite & Circuit Breaker) — `basecamp.com`
- Pre-revenue validation — `ashmaurya.com`, `crv.com`
