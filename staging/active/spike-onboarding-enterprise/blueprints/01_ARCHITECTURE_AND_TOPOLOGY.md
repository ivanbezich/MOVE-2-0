# Enterprise Blueprint 01 (v2.0) — Architecture & Topology

**Module:** Universal Enterprise Onboarding Module (`UEOM`) · **Version:** `2.0.0` (Design Blueprint — **No Code Built**)  
**Scope:** Onboards *any* initiative — atomic CLI scripts, software products, autonomous multi-agent AI systems, physical+digital ventures, M&A brownfield acquisitions, research programs, and multi-year regulated enterprise transformations.

---

## 1. Executive Architectural Thesis

UEOM resolves the false dichotomy between **lightweight developer scaffolding** (fast, zero governance) and **heavy PMO/GRC portals** (governed, slow, bypassed as shadow IT). It enforces **three non-negotiable invariants**:

| Invariant | Rule | Evidence Base |
| :--- | :--- | :--- |
| **I1 · Minimal Immutable Kernel** | One tiny, domain-agnostic kernel supplies only the descriptor contract, two-step tailoring engine, 7-phase state machine, and atomic stage/rollback primitives. Zero hardcoded languages, cloud providers, or regulatory checklists. | ISO 21502:2020, PMBOK 7/8 two-step tailoring |
| **I2 · Composable Risk-Proportional Overlays** | Governance, security, finance, AI safety, SRE, and context docs are injected strictly as **6 composable overlays** triggered by objective classification flags — never dumped wholesale on small initiatives. | ETH Zurich (Gloaguen et al., 2026) context-bloat findings |
| **I3 · File-Based Federation (Zero Heavy Portal)** | Every initiative owns a version-controlled `onboarding-descriptor.yaml` in its own repository or folder. Portfolio views federate read-only descriptors; cross-initiative coordination uses **immutable async envelopes** — zero shared mutable database, zero central portal server required on Day 1. | Backstage/IDP lessons, ISO 21503/21504 federation |

---

## 2. Canonical 6-Plane System Topology

```mermaid
flowchart LR
    subgraph P1["Plane 1: Governance & Lifecycle"]
        G1["ISO 21502/21503/21504 Contracts"] --> G2["7-Phase State Machine & Gates"]
    end
    subgraph P2["Plane 2: Kernel & Tailoring"]
        K1["UEOM Kernel (ueom.core)"] --> K2["Deterministic Schema + OPA Gate"]
    end
    subgraph P3["Plane 3: Composable Overlays"]
        O1["O-GOV | O-SEC | O-FIN"] --> O2["O-AI | O-OPS | O-DOC"]
    end
    subgraph P4["Plane 4: Federated Descriptors"]
        D1["onboarding-descriptor.yaml"] --> D2["Read-Only Portfolio Index"]
    end
    subgraph P5["Plane 5: Execution & Isolation"]
        E1["Signed Template Registry (Sigstore)"] --> E2["Atomic Temp Stage & Worktree"]
        E2 --> E3["Per-Initiative CI/CD & microVM/Account"]
    end
    subgraph P6["Plane 6: Observability & Audit"]
        OBS1["SLIs/SLOs & FinOps Tags"] --> OBS2["Immutable Audit Trail (ISO 42001 Cl. 9)"]
    end

    G2 --> K1
    K2 --> O1
    K2 --> D1
    D2 --> G1
    O2 --> E1
    E3 --> OBS1
    OBS2 --> G1
```

*Note:* Every **LLM-assisted natural-language intake** sits *strictly outside* Plane 2 and must pass **JSON Schema / Pydantic validation + deterministic OPA/Rego policy checks** before reaching Plane 5 execution (defending against intake prompt injection).

---

## 3. Canonical Thin Kernel + 6 Composable Overlays

| Overlay ID | Name | Trigger Condition | Key Artifacts Added | Gates Activated |
| :--- | :--- | :--- | :--- | :--- |
| **`O-GOV`** | Governance & PMO | `A4+`, regulated risk (`T1–T2`), or multi-team dependency | Charter, RACI/DACI, Business-Case Gate Pack, ISO 21503 benefits map | PRINCE2-style Stage-Gates, Funding Tranche Gate |
| **`O-SEC`** | Security, Supply Chain & Compliance | `A2+` or any non-public data / PII / external exposure | Secret scan rules (`${VAR_NAME}` only), CycloneDX/SPDX SBOM, SLSA L3 build, OpenSSF Scorecard, DPIA/SoA | Pre-commit secret gate, Attestation Gate, Admission Control |
| **`O-FIN`** | FinOps, Capital & Venture | `A4+`, `A6` venture, cloud spend > threshold, or M&A | FinOps cost-center/chargeback tags, Shape Up appetite & burn-rate circuit breaker, Operating Model Canvas | Funding Gate, Pre-Revenue Validation Cutline |
| **`O-AI`** | Agentic AI & Safety | `ai_role != none` (`component` or `actor`) | `agbom.yaml` (Agent BOM), NIST AI RMF mapping, EU AI Act role & risk record, prompt-injection eval suite | Actor-vs-Component Gate, OWASP LLM/ASI Red-Team Gate |
| **`O-OPS`** | SRE, CI/CD & Day-2 Drift | Any deployed runtime (`A2+`, `A6`, `A7`, `A9`) | CI/CD template, control-plane SLOs (99.9%), runbook, named SRE pod, OPA drift checks | Runtime Smoke Receipt (`exit 0`), SRE Handover Gate |
| **`O-DOC`** | Minimal Context & Knowledge | **Always on** (sized by archetype) | Negative-constraints-first `AGENTS.md` (capped), ADRs, `README` | Line-cap lint (`60–80` / `120–150` / max `200` lines) |

**Anti-Bloat Context Rule (ETH Zurich — Gloaguen et al., 2026):** Auto-generated `/init` context dumps reduce coding-agent success ~3% and inflate inference cost >20%. `O-DOC` enforces **negative-constraints-first minimalism** (only non-discoverable landmines and *"Do NOT"* rules): `<= 60–80` lines for `A1–A2`, `<= 120–150` lines for `A3–A4/A9`, hard root cap `200` lines.

---

## 4. Canonical Universal Archetype Taxonomy (`A1–A10`)

*Every document in the UEOM v2.0 package uses this exact, single taxonomy.*

| Code | Archetype Name | Typical Scale | Default Overlays | Typical `risk_tier` | Upgrade-In-Place Trigger |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`A1`** | Atomic Script / CLI Tool | 1 file/dev, days | `O-DOC` | `T4-Low` | Deployed as service → `A2` |
| **`A2`** | Component Service | Microservice, <= 5 devs, weeks | `O-SEC`, `O-OPS`, `O-DOC` | `T4–T3` | Shared customer SLA/API → `A3` |
| **`A3`** | Product Feature Bundle | Cross-team feature, <= 1 mo | `O-SEC`, `O-OPS`, `O-DOC` | `T3-Moderate` | Standalone P&L / prod → `A4` |
| **`A4`** | Standalone Product | Full SaaS/PaaS, 5–20 devs | `O-GOV`, `O-SEC`, `O-FIN`, `O-OPS`, `O-DOC` | `T3–T2` | Regulatory mandate / multi-org → `A5` |
| **`A5`** | Regulated Enterprise Program | Multi-year, >20 FTEs, cross-org | `O-GOV`, `O-SEC`, `O-FIN`, `O-OPS`, `O-DOC` *(+`O-AI` if AI)* | `T2-High` | Enterprise-wide change → `A10` |
| **`A6`** | Physical + Digital Venture | Hardware + software + GTM unit | `O-GOV`, `O-SEC`, `O-FIN`, `O-OPS`, `O-DOC` *(+HBOM)* | `T3–T2` | Acquired / merged → `A7` |
| **`A7`** | M&A Brownfield Integration | Acquired legacy asset, 6–18 mo | `O-GOV`, `O-SEC`, `O-FIN`, `O-OPS`, `O-DOC` | `T2-High` | Full Strangler Fig exit → `A4/A5` |
| **`A8`** | Research / Innovation Initiative | Exploratory, R&D / ethics scope | `O-DOC` *(+`O-SEC`/`O-AI` if data/AI)* | `T4–T3` | Productization intent → `A4` |
| **`A9`** | Autonomous Multi-Agent AI System | Distributed agents w/ tools & memory | `O-GOV`, `O-SEC`, `O-AI`, `O-OPS`, `O-DOC` | `T2-High` | Regulated EU Annex III → `A5+O-AI` |
| **`A10`** | Enterprise-Wide Transformation Program | Multi-year, >100 FTEs, org change | **All 6 Overlays** | `T2-High` | Decomposes into nested `A4–A9` |

### Composite Nesting Rule (Portfolio → Program → Project / Venture)
- **Portfolio** (ISO 21504:2022) is a *read-only federated view* over multiple `A1–A10` descriptors — never a monolithic mega-repo.
- **Program** (`A5` / `A10`, ISO 21503:2022) coordinates child `A1–A9` initiatives via **cross-project dependency links**, **tranche funding gates**, and **benefits-realization tracking** that persists *after* child projects close.

### Dual-Deck Fractal Venture Model (`A6` & `A10`)
- **Upper Deck (`Operations`):** Strategy, legal entity, vendor/supply-chain contracts, Operating Model Canvas, SOPs, GTM, Pre-Revenue Validation Cutline (LOIs, pre-orders, concierge delivery *before* custom code).
- **Lower Deck (`Mission Control`):** Embedded firmware/software repos, CI/CD, HBOM/SBOM, FinOps telemetry, agentic automation. Each Lower Deck component may run its own lightweight `UEOM` kernel without duplicating Upper Deck governance.

---

## 5. Multi-Initiative Isolation Boundaries (Zero Shared Mutable State)

| Boundary | Hard Enforcement | Non-Sandbox Warning |
| :--- | :--- | :--- |
| **Repo & Descriptor** | One `onboarding-descriptor.yaml` per initiative; zero nested `.git` repos; zero cross-repo mutable imports. | — |
| **Cross-Initiative Comms** | Typed, immutable async envelopes (events/PRs/tickets) only. | — |
| **Compute & Agent Isolation** | `T4–T3` dev: standard CI runner. **`T2-High` / HIPAA / PCI / M&A / `A9` Agentic Actors:** **microVMs (Firecracker/gVisor)** or dedicated cloud accounts + **SPIFFE/SPIRE** or short-lived OAuth2 non-human identities. | **Git worktrees and folders are LOGICAL separation ONLY — never OS/kernel sandboxes.** |
| **Multi-Modal Physical Assets** | `A6` hardware/supply-chain ventures attach an **HBOM (Hardware BOM)**, vendor compliance certs, and safety/export gates alongside software SBOMs. | — |

---

## 6. Explicit Non-Goals & Anti-Patterns
- **Not** a Backstage-style central portal server on Day 1 (file federation first; optional UI consumes descriptors read-only).
- **Not** a replacement for Jira/Linear/Terraform/Pulumi (emits contracts & manifests; delegates execution).
- **Not** an auto-generator of bloated `AGENTS.md` files or hardcoded model-routing tables.
- **Not** a template upgrader that blindly patches `package.json`, `pyproject.toml`, `uv.lock`, `poetry.lock`, or `Cargo.*`.
