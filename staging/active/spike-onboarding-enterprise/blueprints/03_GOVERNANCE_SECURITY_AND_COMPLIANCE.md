# Enterprise Blueprint 03 (v2.0) — Governance, Security, Compliance, Operating Model & Observability

**Module:** Universal Enterprise Onboarding Module (`UEOM`) · **Version:** `2.0.0` (Design Blueprint — **No Code Built**)  
**Aligned Spec:** Canonical `A1–A10` taxonomy, 6 overlays, and 7 phases defined in Blueprints 01–02 v2.0.

---

## 1. Unified 4-Tier Risk & Compliance Control Matrix

*Corrected regulatory citations (fixing v1.0 EU AI Act Article 5 vs. Annex III inversion).*

| Risk Tier | Criteria & Examples | Regulatory Mapping | Mandatory Onboarding Controls |
| :--- | :--- | :--- | :--- |
| **`T1 · Prohibited`** | Social scoring, prohibited biometric categorization, manipulative AI practices | **EU AI Act Article 5** (*Prohibited AI Practices*) | **Hard Stop / Blocked.** Automated registry rejection + escalation to Legal & Chief Compliance Officer. |
| **`T2 · High Risk`** | Regulated PII/PHI/financial data, critical infra, HR/credit/safety AI, EU Annex III systems, `A9` autonomous agents w/ write tools, `A7` M&A carve-outs | **EU AI Act Annex III** (*High-Risk AI*) & **Art. 12** (*Record-Keeping*), **GDPR Art. 22/35 (DPIA)**, **ISO/IEC 42001:2023**, **ISO/IEC 27001:2022 A.9**, **SOC 2 CC6** | Full DPIA + AISIA, SoA, immutable event logging, HITL override, AgBOM, microVM/dedicated-account isolation, Cosign/SLSA L3, dual-control gate approval. |
| **`T3 · Moderate Risk`** | Customer-facing SaaS, internal operational data, low-risk PII, GPAI integrations, conversational chatbots | **EU AI Act Art. 50** (*Transparency*), **SOC 2 Type II**, **ISO/IEC 27001:2022**, Vendor Risk Management | Verified vendor SOC 2/ISO certs, Art. 50 AI disclosure notices, AES-256 / TLS 1.3 encryption, subprocessor map, SLSA L3 & OpenSSF Scorecard `>= 7.0`. |
| **`T4 · Low Risk`** | Zero-PII internal CLI scripts (`A1`), ephemeral PoCs, non-sensitive documentation | Baseline internal hygiene | Automated lightweight clearance, secret scan (`${VAR_NAME}` only), minimalist `O-DOC`. |

**Mandatory Value-Chain Role Split:** Every AI-enabled initiative (`O-AI`) must declare whether the organization is a **`provider`** (building/distributing) or **`deployer`** (operating an external model/system), because legal conformity obligations and liability differ sharply between the two.

---

## 2. NIST AI RMF (1.0 + AI 600-1) × OWASP (LLM & Agentic/ASI Top 10) Gate

*Triggered whenever `ai_role != none`. **Actor vs. Component Test:** Passive summarization/classification (`component`) runs LLM Top 10; autonomous tool/memory/API write access (`actor`) triggers full Agentic/ASI Top 10.*

| NIST AI RMF Function | Onboarding Control | OWASP Risk Addressed | Gate Proof |
| :--- | :--- | :--- | :--- |
| **GOVERN** | Codified autonomy boundaries; mandatory HITL approvals for spend, deletion, secrets, external comms; legal sign-off | **ASI02** Excessive Autonomy · **LLM06** Excessive Agency | Signed `agbom.yaml` autonomy block + RACI |
| **MAP** | Full blast-radius inventory: tools, APIs, **SPIFFE/SPIRE** or scoped OAuth2 identities, memory/RAG stores, prompt hashes | **ASI03** Tool Misuse · **LLM08** Vector/Embedding Weaknesses | Complete `agbom.yaml` + AIMS Inventory entry |
| **MEASURE** | Adversarial red-teaming: multi-turn prompt injection, indirect injection via docs/RAG, chained-API privilege escalation, intake injection | **ASI01** Agent Goal Hijack · **LLM01** Prompt Injection · **ASI04** Improper Auth/AuthZ | Eval suite report (pass threshold met) |
| **MANAGE** | Runtime behavioral firewall, immutable tool-call audit log, turn/budget circuit breakers, microVM isolation | **ASI05** Unbounded Consumption · **ASI06** Cascading Multi-Agent Failures | Runtime smoke receipt + alert rules |

*Security Note:* Natural-language intake forms are treated as **untrusted input** (`OWASP ASI01`). Outputs must pass strict JSON Schema validation + deterministic OPA/Rego policy checks before execution.

---

## 3. Privacy-Tier & Data-Residency Routing Rules

| Privacy Tier | Allowed Data | Approved Compute / Storage | Secret & Encryption Rule |
| :--- | :--- | :--- | :--- |
| **`public`** | Open docs, public benchmarks, non-sensitive templates | Global CDN / approved public or free compute | `${VAR_NAME}` placeholders only; TLS 1.3 |
| **`confidential`** | Internal KPIs, proprietary IP, source code | Approved enterprise regions (contract-bound) | KMS envelope encryption; no public/logging endpoints |
| **`regulated-zdr`** | PII, PHI, financial, GDPR/HIPAA-scoped records | Region-locked Zero-Data-Retention / local node only | Customer-managed KMS, audit trail, microVM/dedicated account |
| **`restricted-agentic`** | Agent prompt histories, tool payloads, internal embeddings | Isolated zero-egress VPC / local ZDR | Short-lived SPIFFE/OAuth2; zero unapproved training retention |

---

## 4. RACI / Authority & Escalation Matrix

*Legend: **R** Responsible · **A** Accountable · **C** Consulted · **I** Informed*

| Initiative Class | Core Decision | Sponsor | Business / Product DRI | Platform / Onboarding Lead | Security / CISO | Legal / Compliance | Independent Reviewer |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Project (`A1–A4`)** | Archetype & tailoring sign-off | I | **R** | **A** | C | I | I |
| **Project (`A2–A4`)** | Security attestation / release gate | I | C | **R** | **A** | I | C |
| **Venture (`A6`)** | Pre-Revenue Cutline & funding tranche | **A** | **R** | C | C | C | I |
| **Program / M&A (`A5/A7/A10`)** | Benefits baseline & integration gate | **A** | **R** | C | C | **C** | C |
| **AI Agentic (`A9` / `O-AI`)** | Autonomy bounds & AgBOM approval | I | C | R | **A** | **C** | **C** |
| **Any Tier** | Independent Implementation / Gate Review | I | I | I | C | I | **A / R** |

**Rule of Independence:** The builder/authoring owner can **never** self-certify Independent Review (`builder_id != reviewer_id`).  
**Escalation Chain:** `Platform Lead → Security/CISO → Legal/Compliance → Executive Sponsor`.

---

## 5. Time-Boxed Exception / Waiver Protocol

- **Non-waivable:** `T1 Prohibited AI` (EU AI Act Art. 5), hardcoded plaintext secrets, unverified upstream template signatures.
- **Waivable (temporarily):** Specific `O-SEC` / `O-OPS` / `eject` exceptions with documented compensating controls.
- **Hard Rules:**
  1. Max waiver duration: **30 days** (`14 days` for `T2` security exceptions).
  2. Requires **named owner + compensating control + automated expiry date**.
  3. **Auto-expiry fails closed:** CI blocks deployment automatically when expiry passes without renewal or remediation.
  4. **Renewal cap:** Maximum **2 renewals** per calendar year; renewal #2 escalates automatically to Executive Sponsor + Risk Committee.

---

## 6. Enterprise SLIs / SLOs & ISO/IEC 42001 Clause 9 Audit Readiness

*All values below are **Target SLOs for Pilot & Production** — not live telemetry (no code built yet).*

| SLI / KPI | Definition | Target SLO | Cadence |
| :--- | :--- | :--- | :--- |
| **Time-to-First-Safe-Commit (`A1–A2`)** | Start of `DISCOVER` to verified `ACTIVATE` smoke receipt | **`<= 15 min`** | Per onboarding |
| **Onboarding Control-Plane Availability** | Descriptor validation & registry attestation uptime | **`99.9%`** | Continuous |
| **Shadow-Project Rate** | % of active enterprise repos missing `onboarding-descriptor.yaml` | **`<= 2%`** | Weekly |
| **Drift MTTR** | Mean time to merge/resolve non-blocking OPA remediation PR | **`<= 48 hr`** (`T2`) / `<= 7d` (`T3`) | Daily |
| **Context-File Token Overhead** | Added inference token % from `O-DOC` `AGENTS.md` vs. bare repo baseline (ETH Zurich benchmark) | **`<= 5–8%`** (vs. `>20%` industry bloat) | Per benchmark run |
| **Silent Template Patch Drops** | Dropped local edits during fault-injected `>10 MiB` / conflict tests | **`0`** | Per release |
| **Offboarding Completion SLA** | Time from `SUNSET` trigger to full secret/IAM revocation | **`<= 24 hr`** | Per sunset |
| **Audit Evidence Completeness** | % of required ISO 42001 Clause 9 / SOC 2 artefacts present & signed | **`100%`** | Monthly |

### ISO/IEC 42001 Clause 9 Audit Evidence Checklist
- [ ] Centralized Master AI System Inventory (linked to `onboarding-descriptor.yaml` + `ai_role` + `value_chain_role`)
- [ ] Statement of Applicability (SoA) justifying included/excluded Annex A controls
- [ ] Completed AI System Impact Assessments (AISIA) & dynamic Risk Register for all `T2` systems
- [ ] Signed `agbom.yaml` snapshots pinned to deployed versions
- [ ] Immutable CI/CD attestation logs (Cosign/Sigstore, SLSA L3, SBOM/HBOM, OpenSSF Scorecard)
- [ ] Runtime monitoring dashboards, incident post-mortems, and closed corrective-action logs
- [ ] Active/expired waiver log proving zero indefinite exceptions
