# Enterprise Review Round 1 — Red-Team Audit & v1.0 → v2.0 Hardening Ledger

> **Date:** 2026-12-30 · **Reviewers:** Manual cross-document audit (`antigravity` parent) + Free-tier Red-Team Review Board (`del_dad6109b`, `gemini-ai-studio-free` / `gemini-3.5-flash-lite`)
> **Scope:** Blueprints 01–03 (`groq-free` / `openai/gpt-oss-120b`) + White Paper v1.0 (`gemini-ai-studio-free` / `gemini-3.5-flash-lite`)
> **Verdict on v1.0:** **`REJECTED FOR PILOT — REMEDIATE TO v2.0`** (multiple P0 regulatory, schema, truncation, and cross-document consistency defects caught).

---

## 1. Consolidated P0 / P1 / P2 Findings

| ID | Severity | Source | Defect Caught in v1.0 | Remediation Applied in v2.0 |
| :--- | :--- | :--- | :--- | :--- |
| **R1-01** | **P0** | Manual + Board | **EU AI Act inversion:** Blueprint 03 labeled Annex III as *Prohibited* and Annex II as *High-Risk*. | Fixed across all docs: **Article 5** = *Prohibited AI*; **Annex III** = *High-Risk AI*; **Article 50** = *Transparency*; **Article 12** = *Record-Keeping*. |
| **R1-02** | **P0** | Manual | **Cross-document taxonomy & overlay drift:** Blueprint 01, Blueprint 02, and White Paper used conflicting definitions for `A2–A8`, conflicting overlay names (`O-F01` vs `fin`), and conflicting lifecycle phase labels (`INITIALIZE` vs `CLASSIFY/STAGE`). | Locked **one canonical spec** across all 4 docs: `A1–A10`, 6 overlays (`O-GOV`, `O-SEC`, `O-FIN`, `O-AI`, `O-OPS`, `O-DOC`), and 7 phases (`0. DISCOVER → 6. SUNSET & ARCHIVE`). |
| **R1-03** | **P0** | Manual + Board | **Incomplete / mis-modeled schemas:** Blueprint 02 truncated mid-table in §5, conflated `archetype` with `ai_role` (`Actor | Component`), and modeled `agbom.yaml` as container images instead of AI agents. | Completed §5 Offboarding Runbook; split `archetype: A1..A10`, `ai_role: none|component|actor`, `value_chain_role: provider|deployer`, `risk_tier: T1..T4`; added real **AgBOM** (model, prompt hash, tools/OAuth, memory/RAG, kill-switch) and **HBOM** reference for hardware ventures. |
| **R1-04** | **P0** | Board | **Prompt injection in natural-language intake** could tamper with risk tiering or provisioning parameters. | Added deterministic **JSON Schema validation + OPA/Rego policy gate** between any LLM-assisted intake and Phase 2 `STAGE`. |
| **R1-05** | **P0** | Board | **Compromised upstream template registry** could inject backdoors across every onboarded repo. | Mandated **Cosign/Sigstore signed templates + SLSA L3 provenance** on the UEOM template registry itself. |
| **R1-06** | **P1** | Manual + Board | **Unrestricted `eject <path>`** could strip security logging, IAM, and compliance controls. | Restricted `eject <path>` to *code/scaffold templates only*; security, audit logging, secret scanning, and IAM controls **cannot be ejected** (require time-boxed CISO waiver). |
| **R1-07** | **P1** | Board | **Missing FinOps/chargeback & SRE on-call readiness** in Day-2 operations. | Added mandatory FinOps cost-center tags (`O-FIN` / baseline) and control-plane SLOs (99.9%), named SRE pod ownership, and runbooks prior to `ACTIVATE`. |
| **R1-08** | **P1** | Manual | **Blueprint 03 truncated** at §6.2 and included fake "current" dashboard numbers (`22`, `1.4`, `36`) plus wrong `Context-Token Overhead %` definition and swapped OWASP ASI labels. | Completed §6; removed fake live metrics (marked all numbers as **Target SLOs**); corrected ETH Zurich context-file token overhead definition and OWASP ASI01–ASI06 mapping. |
| **R1-09** | **P1** | Manual + Board | **NIST AI 600-1 year & ISO 21503 note:** White Paper cited NIST GenAI Profile as 2023 (actual: July 2024) and mixed ISO 21503 editions. | Standardized references (`NIST AI 600-1`, 2024; `ISO 21503`, note 2017/2022 revision context). |
| **R1-10** | **P2** | Board | **Weak isolation & qualitative pilot exit gates:** Logical Git worktrees risked being treated as OS sandboxes; pilot lacked numeric exit criteria. | Added explicit **microVM (Firecracker/gVisor) / dedicated-account** requirement for regulated/Tier-2/A9 workloads, SPIFFE/SPIRE non-human identities, and **quantitative pilot exit gates** (`<=15 min` A1–A2 onboarding, `0` critical vulns, `0` silent patch drops under fault injection). |

---

## 2. Re-Verification Gate
After regenerating Blueprints 01–03 and upgrading the White Paper to **v2.0**, run **Review Round 2** (deterministic grep/consistency check + fresh free-tier sign-off check) before publishing to Notion.
