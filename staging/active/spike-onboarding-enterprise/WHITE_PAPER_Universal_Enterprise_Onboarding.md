# The Universal Enterprise Onboarding Module (UEOM): A Composable, Risk-Proportional Architecture for Projects, Ventures, Programs, and Agentic AI Systems

**Version:** `2.0.0` (Post-Red-Team Review Edition) · **Status:** Design Blueprint & Research Synthesis — **No Code Built Yet**  
**Date:** 2026-12-30 · **Audience:** CTOs, VPs of Platform Engineering, Enterprise Architects, CISOs, Heads of PMO/Portfolio, Venture Builders

> [!IMPORTANT]
> **Epistemic & Review Notice:** Version 1.0 of this package failed our internal Enterprise Red-Team Audit (`reviews/REVIEW_R1_enterprise_audit.md`) with 5 P0 defects (EU AI Act Article 5 vs. Annex III inversion, cross-document taxonomy drift, incomplete `agbom.yaml`/offboarding schemas, intake prompt-injection exposure, and unsigned template registry risk). Every defect has been remediated in **v2.0.0**. All SLOs and metrics below are **target criteria for pilot validation**, not live telemetry.

---

## 1. Executive Summary

### The Core Paradox
Enterprise initialization suffers from a persistent false dichotomy. Lightweight developer tools (`Cookiecutter`, `Copier`, starter templates) scaffold code quickly yet enforce zero structural governance, supply-chain security, FinOps attribution, or regulatory accountability. Heavy PMO frameworks (`PRINCE2`, `PMBOK`, `ISO 21502/21503`) and monolithic Internal Developer Portals (e.g., `Backstage`) impose upfront ceremony that stalls small teams, incentivizes bypass ("shadow projects" and "shadow AI"), and struggles to represent non-software ventures, M&A brownfield assets, or autonomous AI agents.

### The Thesis
The **Universal Enterprise Onboarding Module (`UEOM`)** resolves this paradox with **three invariants**:
1. **Minimal Immutable Kernel (`I1`):** One domain-agnostic core supplying descriptor contracts, two-step tailoring, a 7-phase state machine, and atomic stage/rollback primitives.
2. **Composable Risk-Proportional Overlays (`I2`):** Six stateless overlays (`O-GOV`, `O-SEC`, `O-FIN`, `O-AI`, `O-OPS`, `O-DOC`) injected strictly when objective classification flags demand them.
3. **File-Based Federation (`I3`):** Zero central portal server required on Day 1. Every initiative owns a version-controlled `onboarding-descriptor.yaml`; portfolio views federate read-only descriptors; cross-initiative coordination runs via immutable async envelopes.

### Four Headline Outcomes
1. **Universal Coverage Without Re-Onboarding:** Seamless upgrade-in-place from an `A1` single-file script to an `A10` multi-year enterprise transformation, including physical+digital ventures (`A6` w/ HBOM), M&A brownfield acquisitions (`A7` w/ Strangler Fig), and autonomous multi-agent AI systems (`A9` w/ AgBOM).
2. **Compliance & Supply-Chain Integrity by Design:** Automatic mapping to **EU AI Act** (Art. 5 Prohibited / Annex III High-Risk / Art. 50 Transparency / Art. 12 Logging), **SOC 2 CC6**, **ISO/IEC 27001:2022 A.9**, **ISO/IEC 42001:2023**, **GDPR Art. 22/35**, **SLSA Level 3**, **OpenSSF Scorecard**, and **CycloneDX/SPDX SBOMs** — backed by a **Cosign/Sigstore-signed** template registry.
3. **Empirically Grounded AI Context Discipline:** Replaces bloated auto-generated `AGENTS.md` files (ETH Zurich: `-3%` task success, `>20%` token cost overhead) with negative-constraints-first minimalism (`<= 60–80` / `<= 120–150` / hard max `200` root lines).
4. **Fail-Closed Day-2 Lifecycle:** Eliminates silent `git apply` corruption (`Copier #2954`) through a 3-zone ownership lock, `10 MiB` patch ceiling, dual-place `.rej`/`.orig`/conflict scans, non-auto-merged remediation PRs, non-ejectable security controls, and Day-N offboarding (`<= 24 hr` credential revocation).

---

## 2. The Crisis of Modern Onboarding

Four seemingly unrelated enterprise failures share **one root cause: context-free, one-size-fits-all initialization**.

- **Rigid PMO Checklists:** Static documents and committee gates detach governance from living codebases and operational telemetry, turning compliance into lagging paperwork and pushing teams toward shadow IT.
- **Portal-First IDPs:** Heavy developer portals shine at Day-0 software scaffolding but break down on non-software ventures, hardware/supply-chain HBOMs, M&A legacy assets, and multi-year benefits-realization programs — while failing to prevent Day-2 drift without continuous Policy-as-Code (`OPA/Rego`).
- **Silent Template Upgraders:** Automated template patchers (exemplified by `Copier #2954`) can return `exit 0` from `git apply` while silently dropping local customizations when diffs exceed thresholds or touch large untracked files.
- **Bloated Auto-Generated AI Context:** *Gloaguen et al. (2026), ETH Zurich SRI Lab*, demonstrated across coding agents (`SWE-bench Lite` and `AGENTbench`) that auto-generated `/init` context files **reduce task success by ~3%** and **inflate inference cost by >20%**. Crucially, when existing repo docs were stripped *first*, LLM-generated files **helped by +2.7%** — proving the root pathology is **redundancy and attention dilution**, compounded by **over-obedience anchoring**.

---

## 3. Empirical & Standards Foundations

| Domain | Standards / Evidence Synthesized |
| :--- | :--- |
| **Project, Program & Portfolio** | `ISO 21502:2020` (projects), `ISO 21503` (programmes: benefits realization, cross-project dependencies, tranche gates), `ISO 21504:2022` (portfolios), `PRINCE2 7` (Business-Case Stage-Gates), `PMBOK 7/8` (two-step tailoring & Governance domain) |
| **Platform, Templates & Day-2** | `Backstage` Golden Paths, `OPA/Rego` drift remediation, `Copier #2954` silent `git apply` failure & Renovate conflict handling, `Strangler Fig` modernization |
| **Supply Chain Security** | `SLSA` Build Level 3+, `OpenSSF Scorecard` (`>= 7.0` prod threshold), `CycloneDX` & `SPDX` SBOMs, `Cosign/Sigstore` signed template registry |
| **Venture & Operating Model** | `Operating Model Canvas` (Campbell, Gutierrez, Lancelott), `Shape Up` (Appetite & Circuit Breaker), Pre-Revenue Validation Cutline, Hardware BOM (`HBOM`) |
| **Regulatory & Compliance** | **EU AI Act** (Art. 5 Prohibited, Annex III High-Risk, Art. 12 Record-Keeping, Art. 50 Transparency), **SOC 2 Type II (CC6)**, **ISO/IEC 27001:2022 (A.9)**, **ISO/IEC 42001:2023 (AIMS)**, **GDPR (Art. 22/35 DPIA)** |
| **Agentic AI & Context Economics** | **NIST AI RMF 1.0 (2023)** & **GenAI Profile NIST AI 600-1 (2024)**, **OWASP Top 10 for LLM & Agentic/ASI Applications**, **AgBOM** (Cloud Security Alliance), **ETH Zurich** (*Gloaguen et al., 2026*) |

---

## 4. Architecture Overview: Thin Kernel, 6 Overlays, 6 Planes & Dual-Deck Ventures

### 4.1 The 6 Composable Overlays
| Overlay ID | Purpose | Trigger |
| :--- | :--- | :--- |
| **`O-GOV`** | Governance, RACI, Business-Case Stage-Gates, ISO 21503 benefits map | `A4+`, `T2`, multi-team deps |
| **`O-SEC`** | Secrets (`${VAR_NAME}`), SBOM, SLSA L3, Scorecard, DPIA/SoA, OPA | `A2+` or non-public data |
| **`O-FIN`** | FinOps cost-center chargeback, Shape Up appetite & burn circuit breaker | `A4+`, `A6`, spend threshold, M&A |
| **`O-AI`** | `agbom.yaml`, NIST AI RMF, OWASP LLM/ASI gate, EU AI Act role | `ai_role != none` |
| **`O-OPS`** | CI/CD, control-plane SLOs (99.9%), runbook, SRE pod, drift PRs | Any deployed runtime |
| **`O-DOC`** | Negative-constraints-first `AGENTS.md` (line-capped), ADRs, README | **Always on** |

### 4.2 The 6-Plane Topology
1. **Governance & Lifecycle Plane** — ISO 21502/21503/21504 contracts & 7-phase state machine.
2. **Kernel & Tailoring Plane** — `ueom.core` + deterministic JSON Schema / OPA intake validation (defending against prompt injection in LLM-assisted intake).
3. **Composable Overlay Plane** — Stateless `O-GOV`, `O-SEC`, `O-FIN`, `O-AI`, `O-OPS`, `O-DOC` packages.
4. **Federated Descriptor Plane** — Per-initiative `onboarding-descriptor.yaml` + read-only portfolio index.
5. **Execution & Isolation Plane** — Sigstore-signed template registry, atomic OS-temp staging, per-initiative CI/CD, microVM (`Firecracker`/`gVisor`) or dedicated cloud accounts for `T2`/regulated/`A9` workloads.
6. **Observability & Audit Plane** — SLIs/SLOs, FinOps tags, immutable ISO/IEC 42001 Clause 9 audit trails.

### 4.3 The Dual-Deck Fractal Venture Model (`A6` & `A10`)
- **Upper Deck (`Operations`):** Strategy, Operating Model Canvas, legal entity, vendor/supply-chain contracts, Pre-Revenue Validation Cutline (LOIs, pre-orders, concierge proof *before* custom software), SOPs, and funding tranches.
- **Lower Deck (`Mission Control`):** Software/firmware repos, CI/CD, SBOM/HBOM, FinOps telemetry, and agentic automation. Each Lower Deck component may instantiate its own lightweight `UEOM` kernel without duplicating Upper Deck governance.

---

## 5. Canonical Universal Archetype Taxonomy (`A1–A10`)

| Code | Archetype | Default Overlays | Typical Risk Tier | Upgrade-In-Place Path |
| :--- | :--- | :--- | :--- | :--- |
| **`A1`** | Atomic Script / CLI Tool | `O-DOC` | `T4 · Low` | Deployed as service → `A2` |
| **`A2`** | Component Service | `O-SEC`, `O-OPS`, `O-DOC` | `T4–T3` | Shared customer SLA → `A3` |
| **`A3`** | Product Feature Bundle | `O-SEC`, `O-OPS`, `O-DOC` | `T3 · Moderate` | Standalone P&L/prod → `A4` |
| **`A4`** | Standalone Product | `O-GOV`, `O-SEC`, `O-FIN`, `O-OPS`, `O-DOC` | `T3–T2` | Regulatory / multi-org → `A5` |
| **`A5`** | Regulated Enterprise Program | `O-GOV`, `O-SEC`, `O-FIN`, `O-OPS`, `O-DOC` *(+`O-AI`)* | `T2 · High` | Enterprise-wide → `A10` |
| **`A6`** | Physical + Digital Venture | `O-GOV`, `O-SEC`, `O-FIN`, `O-OPS`, `O-DOC` *(+HBOM)* | `T3–T2` | Acquired / merged → `A7` |
| **`A7`** | M&A Brownfield Integration | `O-GOV`, `O-SEC`, `O-FIN`, `O-OPS`, `O-DOC` | `T2 · High` | Strangler Fig exit → `A4/A5` |
| **`A8`** | Research / Innovation Initiative | `O-DOC` *(+`O-SEC`/`O-AI`)* | `T4–T3` | Productization → `A4` |
| **`A9`** | Autonomous Multi-Agent AI System | `O-GOV`, `O-SEC`, `O-AI`, `O-OPS`, `O-DOC` | `T2 · High` | Regulated Annex III → `A5+O-AI` |
| **`A10`** | Enterprise-Wide Transformation Program | **All 6 Overlays** | `T2 · High` | Nests child `A4–A9` |

*Portfolio (`ISO 21504:2022`)* sits above `A1–A10` as a read-only federated view over descriptors — never a monolithic repo.

---

## 6. Seven-Phase Lifecycle & Fail-Closed Day-2 Operations

`0. DISCOVER → 1. CLASSIFY → 2. STAGE → 3. ATTEST → 4. ACTIVATE → 5. GOVERN & DRIFT → 6. SUNSET & ARCHIVE`

- **Phase 0 (`DISCOVER`):** Zero-token read-only recon (`<= 150` lines) or M&A technical due-diligence inventory.
- **Phase 1 (`CLASSIFY`):** Assign `archetype`, `risk_tier`, `ai_role` (`none|component|actor`), `value_chain_role` (`provider|deployer`), `cost_center`, and overlays. Any LLM-assisted intake must pass JSON Schema + OPA/Rego validation before proceeding.
- **Phase 2 (`STAGE`):** Verify Cosign/Sigstore signature + SLSA L3 provenance on upstream template; stage in isolated OS temp dir outside target root (`stage → verify → move`).
- **Phase 3 (`ATTEST`):** SBOM (`CycloneDX`/`SPDX`), SLSA L3, OpenSSF Scorecard (`>= 7.0`), **HBOM** (`A6`), **AgBOM** (`O-AI`), DPIA/SoA (`T2`).
- **Phase 4 (`ACTIVATE`):** Register descriptor, bind FinOps tags, confirm named DRI + SRE pod (`A2+`), capture runtime **smoke receipt (`exit 0`)**.
- **Phase 5 (`GOVERN & DRIFT`):** Continuous OPA/Rego drift scans → non-blocking Remediation PRs (**never auto-merge**), Shape Up circuit breakers, ISO 21503 benefits tracking, Strangler Fig milestones.
- **Phase 6 (`SUNSET & ARCHIVE`):** Encrypted export / verifiable deletion, IAM/SPIFFE/secret revocation (`<= 24 hr` SLA), vendor exit, `LESSONS_LEARNED.md`, descriptor set to `ARCHIVED`.

### Copier `#2954` Defense: 3-Zone Lock & Safe `eject`
- **`managed_core`** (upgradable via PR, never auto-merged) · **`scaffold_once`** (created Day 0, team-owned forever) · **`excluded_native_tools`** (`pyproject.toml`, `uv.lock`, `poetry.lock`, `package.json`, `Cargo.*` — never template-patched).
- **Pre-flight & dual-place guards:** `MAX_PATCH_BYTES = 10 MiB`, explicit `retcode == 0`, `.rej`/`.orig`/conflict-marker scan in **both** upgrader and CI, atomic worktree rollback.
- **Restricted `eject <path>`:** Detaches *code/scaffold templates only*. Centralized `secret-scanning`, `audit-logging`, `iam-least-privilege`, and `compliance-policy-eval` are **non-ejectable** (deviations require a time-boxed CISO waiver).

---

## 7. Governance, AI Safety & Compliance-by-Design

- **4-Tier Risk Matrix:** `T1 Prohibited` (EU AI Act **Art. 5** — hard stop) · `T2 High Risk` (EU AI Act **Annex III** & **Art. 12**, GDPR Art. 22/35 DPIA, ISO 42001, SOC 2 CC6, ISO 27001 A.9) · `T3 Moderate` (EU AI Act **Art. 50** transparency, VRM) · `T4 Low` (baseline hygiene).
- **Actor vs. Component Test:** Passive LLM calls (`component`) trigger OWASP LLM Top 10; autonomous tool/memory/API write access (`actor`) triggers **OWASP Agentic/ASI Top 10** (`ASI01` Goal Hijack, `ASI02` Excessive Autonomy, `ASI03` Tool Misuse, `ASI04` Auth/AuthZ, `ASI05` Unbounded Consumption, `ASI06` Cascading Failures) mapped across **NIST AI RMF** (`Govern`, `Map`, `Measure`, `Manage`).
- **Non-OS-Sandbox Warning:** Git worktrees and folders are **logical isolation ONLY — never OS/kernel sandboxes**. `T2`, HIPAA/PCI, M&A, and `A9` workloads require **microVMs (`Firecracker`/`gVisor`) or dedicated cloud accounts** + short-lived **SPIFFE/SPIRE** or scoped OAuth2 non-human identities.
- **Time-Boxed Waivers:** `T1`, hardcoded secrets, and unsigned templates are **non-waivable**. Temporary waivers cap at **30 days** (`14 days` for `T2`), require named owner + compensating control, **fail closed on expiry**, and cap at **2 renewals/year**.
- **Rule of Independence:** `builder_id != reviewer_id` on every Independent Review and Gate sign-off.

---

## 8. Six Worked Enterprise Walkthroughs

| Walkthrough | Archetype & Risk | Key UEOM Mechanisms Exercised |
| :--- | :--- | :--- |
| **A. 1-File Internal CLI Tool** | `A1` · `T4 Low` | `O-DOC` only (`<= 60–80` line `AGENTS.md`), zero PMO gates, `<= 15 min` from `DISCOVER` to `ACTIVATE`. |
| **B. Multi-Team SaaS Billing Service** | `A4` · `T3 Moderate` | `O-GOV`, `O-SEC`, `O-FIN`, `O-OPS`, `O-DOC`; CycloneDX SBOM, SLSA L3, OpenSSF `>= 7.0`, FinOps cost center, named SRE pod, non-auto-merged drift PRs. |
| **C. Autonomous Multi-Agent Support Swarm** | `A9` · `T2 High` (`ai_role: actor`, `deployer`) | `O-AI` triggers **AgBOM**, SPIFFE-scoped CRM write tools, HITL trigger (`refunds > $250` / deletions), indirect prompt-injection filtering, Firecracker microVM, daily budget/turn circuit breaker. |
| **D. IoT Hardware + Cloud Venture** | `A6` · `T3–T2` | **Dual-Deck Model**: Upper Deck runs Operating Model Canvas, legal/supplier exits, and Pre-Revenue Validation Cutline (LOIs before custom SaaS); Lower Deck tracks firmware/cloud repos + **HBOM** + SBOM. |
| **E. M&A Legacy Rails Acquisition** | `A7` · `T2 High` | Phase 0 runs full due-diligence inventory (PII, licenses, hardcoded secrets, bus factor); dedicated cloud account isolation; **Strangler Fig** facade gradually migrates domains; zero big-bang rewrite. |
| **F. Global Regulated Banking Program** | `A10` · `T2 High` | All 6 overlays; **ISO 21503** cross-project dependency map, tranche funding gates, and post-closure benefits realization coordinating nested `A4–A9` child initiatives. |

---

## 9. Phased Enterprise Adoption Roadmap (Quantitative Exit Gates)

| Wave | Scope & Timeline | Measurable Exit Gate |
| :--- | :--- | :--- |
| **Wave 0 · Pilot** | `A1` CLI & `A2` internal services (Months 1–3) | `<= 15 min` end-to-end onboarding on 10 pilot repos; `0` silent patch drops under fault-injected `>10 MiB` / conflict tests; `0` critical SAST/secret findings; `100%` control-mapping coverage for pilot scope. |
| **Wave 1 · Core Software** | `A3–A4` product teams (Months 4–6) | `100%` of new product repos onboarded via UEOM; `<= 2%` shadow-project rate; SLSA L3 + Scorecard `>= 7.0` + FinOps tags enforced; drift MTTR `<= 7d` (`T3`). |
| **Wave 2 · AI & Ventures** | `A6` ventures & `A9` multi-agent AI (Months 7–12) | `100%` of prod AI actors carry signed `agbom.yaml` + microVM isolation + NIST/OWASP eval pass; `100%` of `A6` ventures carry HBOM & Pre-Revenue Cutline; `0` indefinite waivers. |
| **Wave 3 · Programs & M&A** | `A5`, `A7`, `A10` (Months 13–24) | Full read-only federated portfolio view over `onboarding-descriptor.yaml`; ISO 21503 benefits tracking live; `<= 24 hr` offboarding credential revocation SLA verified by audit. |

---

## 10. Explicit Limitations, Non-Goals & Open Questions for Pilot Validation

- **Non-Goals:** UEOM is **not** a Jira/Linear replacement, **not** a cloud provisioner (emits contracts consumed by Terraform/Pulumi/Crossplane), **not** a monolithic portal server, and **not** a deployed software product yet.
- **Key Open Risks to Validate in Wave 0:**
  1. **Change-Management / Bypass Risk:** Will product teams accept Phase 1–3 gates without creating manual cloud-console shadow projects? *(Track Shadow-Project Rate weekly.)*
  2. **Template Maintenance Burden:** Who owns keeping Cosign-signed upstream overlays current without causing PR fatigue across hundreds of repos?
  3. **Optimal Context-File Density:** Exact `O-DOC` line-cap sweet spot across diverse model families (measure `Context-Token Overhead %` vs. bare-repo baseline).
  4. **Multi-Modal Hardware Verification:** Automating `HBOM` supplier attestation parity with software `SBOM` tooling.

---

## 11. References

- **ISO/TC 258:** *ISO 21502:2020* (Projects) · *ISO 21503* (Programmes — 2017/2022 revision context) · *ISO 21504:2022* (Portfolios).
- **PM Methods:** AXELOS, *PRINCE2 7* (2023) · PMI, *PMBOK Guide* 7th & 8th Editions · Basecamp, *Shape Up* (Appetite & Circuit Breaker) · Campbell, Gutierrez & Lancelott, *Operating Model Canvas*.
- **Platform, Templates & Supply Chain:** Backstage Software Templates & OPA plugins · Copier Issue `#2954` (silent `git apply` exit-0) · OpenSSF *SLSA v1.0* & *Scorecard* · OWASP *CycloneDX* & Linux Foundation *SPDX* · Sigstore/*Cosign*.
- **Regulatory & Security:** European Union, *Regulation (EU) 2024/1689 (AI Act)* (Art. 5, Annex III, Art. 12, Art. 50) · AICPA *SOC 2 Type II* · *ISO/IEC 27001:2022* · *ISO/IEC 42001:2023* · *GDPR* (Art. 22, 35) · *NIST AI RMF 1.0* (2023) & *NIST AI 600-1 GenAI Profile* (2024) · *OWASP Top 10 for LLM & Agentic/ASI Applications* · Cloud Security Alliance, *Agent Bill of Materials (AgBOM)*.
- **Empirical Context Engineering:** Gloaguen et al. (2026), ETH Zurich SRI Lab, *Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?*.
