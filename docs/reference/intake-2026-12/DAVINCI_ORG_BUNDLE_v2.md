# **DAVINCI\_ORG\_BUNDLE.md (v2.0 — GALILEO Hardened & Verified Repo Roster)**

`---`  
`artifact_id: "DAVINCI-ORG-BUNDLE-v2.0"`  
`title: "DaVinci & Hermes Agentic Organigram Bundle (Dual-Model Blueprint + Verified Repo Roster)"`  
`author: "Ivan Bezich"`  
`date: "2026-12-14"`  
`status: "DRAFT_FOR_HITL_APPROVAL"`  
`governance_layer: "Layer 1 (DaVinci Mastermind) -> Layer 2 (Hermes Execution Machinist)"`  
`postal_routing:`  
  `route_tag: "[POSTAL-DISPATCH]"`  
  `inbox_target: "/MOVE/Inbox/"`  
  `queue_target: "/Agent_Queue/01_Intake_Blueprints/"`  
  `canonical_dest: "/MOVE/Governance/DAVINCI_ORG_BUNDLE.md"`  
  `requires_hitl_approval: true`  
  `approval_gate: "Flag-for-Ivan"`  
`---`

## **1\. Executive Alignment: Organigram to MOVE / DaVinci \+ Hermes**

This blueprint maps the 5-Division Agentic Organigram onto your two-layer topology using modular .skills/\*.md files and vetted open-source repositories—avoiding custom agent development from scratch while enforcing strict workspace isolation.

| Organigram Division | MOVE / Stack Layer | Role & Skill Mapping | Compute & Cost Routing |
| :---- | :---- | :---- | :---- |
| **0\. Executive Orchestrator** | Human \+ DaVinci (S0-S5) | Ivan (HITL) \+ DaVinci Layer 1 Mastermind (governance, workspace spawning) | Frontier Reasoning (Gemini / Codex OAuth) |
| **1\. Workflow, PM & UX** | Layer 1 (S0-S1a) | DaVinci Triage & Spec Skills (pm.md, ux-spec.md, process-scout.md) | Frontier / Mid-tier Reasoning |
| **2\. Architecture & Isolation** | Layer 1 (S1b) | On-Demand solution-architect Skill (schemas, MCP connectors, isolation) | Frontier Reasoning |
| **3\. Internal Ops & FinOps** | Layer 1 (S5) \+ Hermes Cron | ops-librarian.md & finops-auditor.md (SOP runbooks, token cost audit) | Local Ollama (qwen3-hermes:8b / qwen3:8b) |
| **4\. Build & QA Pod** | Layer 2 (Hermes Machinist) | Hermes Subagents in isolated directories \+ verified CLI/Docker runners | Codex OAuth / OpenRouter \+ Local QA |
| **5\. DevOps & Meta-Ops** | Layer 2 (Hermes) \-\> Layer 1 (S5) | Hermes SRE, Secret Guardrails, Nightly Backups & Skill Curation | Local Ollama (qwen3:4b / 8b) \+ NVIDIA NIM |

## **2\. Dual-Model Organigram Diagrams**

### **Model B: Internal Operations Factory (Primary Engine)**

                        `┌───────────────────────────────────────┐`  
                        `│        EXECUTIVE ORCHESTRATOR         │`  
                        `│    (Ivan HITL / DaVinci Layer 1)      │`  
                        `└───────────────────┬───────────────────┘`  
                                            `│`  
        `┌───────────────────────────────────┼───────────────────────────────────┐`  
        `▼                                   ▼                                   ▼`  
`┌───────────────────┐               ┌───────────────────┐               ┌───────────────────┐`  
`│  1. WORKFLOW & UX │               │  2. ARCHITECTURE  │               │  3. INTERNAL OPS  │`  
`│  (Pain & Design)  │               │  (Systems & Data) │               │  (Enable & Govern)│`  
`└─────────┬─────────┘               └─────────┬─────────┘               └─────────┬─────────┘`  
          `│                                   │                                   │`  
  `├─ Internal PM / Ops Analyst        ├─ Systems & Integration Architect  ├─ SOP & Runbook Writer`  
  `├─ Process Mining & Bottleneck Scout├─ Data & API Schema Engineer        ├─ FinOps & Token Cost Auditor`  
  `└─ Internal UX / UI Designer        └─ Privacy & Access Guardrail       └─ Knowledge Base Librarian`  
          `│                                   │                                   ▲`  
          `└─────────────────┬─────────────────┘                                   │`  
                            `▼                                                     │`  
                `┌───────────────────────┐                                         │`  
                `│   4. BUILD & QA POD   │─────────────────────────────────────────┘`  
                `│  (Internal Factory)   │`  
                `└───────────┬───────────┘`  
                            `│`  
          `┌─────────────────┼─────────────────┐`  
          `▼                 ▼                 ▼`  
  `┌───────────────┐ ┌───────────────┐ ┌───────────────┐`  
  `│ Internal App  │ │  Automation   │ │  Data & MCP   │`  
  `│  UI Builder   │ │ & Cron Builder│ │  Connector    │`  
  `└───────┬───────┘ └───────┬───────┘ └───────┬───────┘`  
          `└─────────────────┼─────────────────┘`  
                            `▼`  
                `┌───────────────────────┐`  
                `│   Sandbox QA & Dry-   │`  
                `│   Run Validator Gate  │`  
                `└───────────┬───────────┘`  
                            `│`  
                            `▼`  
                `┌───────────────────────┐`  
                `│  5. DEVOPS & META-OPS │`  
                `│  (Runtime & Evolution)│`  
                `└───────────┬───────────┘`  
                            `│`  
          `┌─────────────────┼─────────────────┐`  
          `▼                 ▼                 ▼`  
  `┌───────────────┐ ┌───────────────┐ ┌───────────────┐`  
  `│ Local / Cloud │ │  SRE & Self-  │ │ Retrospective │`  
  `│  Deploy Ops   │ │  Healing Ops  │ │ & Skill Admin │`  
  `└───────────────┘ └───────────────┘ └───────────────┘`

### **Model A: Full Software Company (Commercial / Client Venture Spawn)**

                        `┌───────────────────────────────────────┐`  
                        `│        EXECUTIVE ORCHESTRATOR         │`  
                        `│    (Ivan HITL / DaVinci Layer 1)      │`  
                        `└───────────────────┬───────────────────┘`  
                                            `│`  
        `┌───────────────────────────────────┼───────────────────────────────────┐`  
        `▼                                   ▼                                   ▼`  
`┌───────────────────┐               ┌───────────────────┐               ┌───────────────────┐`  
`│  1. PRODUCT & UX  │               │  2. ARCHITECTURE  │               │  3. GROWTH & GTM  │`  
`│  (What & Why)     │               │  (How & Blueprint)│               │  (Market & Value) │`  
`└─────────┬─────────┘               └─────────┬─────────┘               └─────────┬─────────┘`  
          `│                                   │                                   │`  
  `├─ Product Manager (PM)             ├─ Solutions Architect              ├─ Pre-Sales / Proposal Ops`  
  `├─ Market & Client Analyst          ├─ Data & Schema Engineer           ├─ Launch & Content Writer`  
  `└─ UX / UI Systems Designer         └─ Security & Compliance Lead       └─ Tier-1 Support Triage`  
          `│                                   │                                   ▲`  
          `└─────────────────┬─────────────────┘                                   │`  
                            `▼                                                     │`  
                `┌───────────────────────┐                                         │`  
                `│   4. BUILD & QA POD   │─────────────────────────────────────────┘`  
                `│   (Execution Factory) │`  
                `└───────────┬───────────┘`  
                            `│`  
          `┌─────────────────┼─────────────────┐`  
          `▼                 ▼                 ▼`  
  `┌───────────────┐ ┌───────────────┐ ┌───────────────┐`  
  `│ Frontend / UI │ │ Backend / API │ │  Automation   │`  
  `│    Builder    │ │    Builder    │ │   Engineer    │`  
  `└───────┬───────┘ └───────┬───────┘ └───────┬───────┘`  
          `└─────────────────┼─────────────────┘`  
                            `▼`  
                `┌───────────────────────┐`  
                `│   Adversarial QA &    │`  
                `│   Code Reviewer Gate  │`  
                `└───────────┬───────────┘`  
                            `│`  
                            `▼`  
                `┌───────────────────────┐`  
                `│  5. DEVOPS & META-OPS │`  
                `│  (Infra & Evolution)  │`  
                `└───────────┬───────────┘`  
                            `│`  
          `┌─────────────────┼─────────────────┐`  
          `▼                 ▼                 ▼`  
  `┌───────────────┐ ┌───────────────┐ ┌───────────────┐`  
  `│  DevOps / CI  │ │  SRE & Self-  │ │ Retrospective │`  
  `│   Pipeline    │ │  Healing Ops  │ │ & Skill Admin │`  
  `└───────────────┘ └───────────────┘ └───────────────┘`

## **3\. GALILEO Verified Open-Source Repository Roster**

Vetted open-source repositories mapped to each organigram role to avoid custom agent development:

| Role / Division | Repository | License | Audit Tag & Integration Role |
| :---- | :---- | :---- | :---- |
| **Div 0/1: State & HITL Graph** | langchain-ai/langgraph | MIT | **\[VERIFIED\]** — Stateful checkpointing, 2-retry circuit breaker, and HITL pause/resume. |
| **Div 1: PM / Architect SOPs** | FoundationAgents/MetaGPT | MIT | **\[CONTESTED\]** — Extract PRD & Architect prompt SOP templates into DaVinci skills (do not run daemon). |
| **Div 1B: UX / Design Tokens** | nexu-io/open-design | Apache-2.0 | **\[VERIFIED\]** — Local-first DESIGN.md token generator with native Ollama & Hermes PATH support. |
| **Div 1B: Mockup-to-UI** | abi/screenshot-to-code | MIT | **\[VERIFIED\]** — Converts reference screenshots/wireframes into React/Tailwind components. |
| **Div 4: Primary CLI Coder** | anomalyco/opencode | MIT | **\[VERIFIED\]** — Provider-agnostic TUI/CLI coding runner (Ollama, Gemini, Codex, OpenRouter, MCP). |
| **Div 4: Git-Diff Worker** | Aider-AI/aider | Apache-2.0 | **\[VERIFIED\]** — AST repo-map surgical edits with automatic conventional Git commits. |
| **Div 4: Workflow Glue** | n8n-io/n8n | Fair-Code (SUL) | **\[CONTESTED\]** — Self-hosted Docker cron/webhook automation. **Approved for Model B internal use only.** |
| **Div 4 Gate: UI E2E QA** | browser-use/browser-use | MIT | **\[VERIFIED\]** — Chrome CDP exploratory UI verification & screenshot capture. |
| **Div 4 Gate: Deterministic CI** | microsoft/playwright | Apache-2.0 | **\[VERIFIED\]** — Repeatable browser regression test runner. |
| **Div 5: DevOps & Secrets** | stakpak/agent | Apache-2.0 | **\[VERIFIED\]** — Secret Substitution (redacts 210+ key types) & Warden destructive-command guardrails. |
| **Div 5: SRE Triage** | HolmesGPT/holmesgpt | Apache-2.0 | **\[VERIFIED\]** — Read-only root-cause log/container analysis across Docker and GitHub PRs. |

## **4\. Three Hardening Laws (Operating Constitution)**

> 1. **Shared Workspace Bus (Zero Chat History Passing):** Divisions communicate strictly through locked state artifacts inside an isolated project directory: 01\_PRD.md \-\> 01B\_DESIGN.md \-\> 02\_ARCH.md \-\> 03\_BUILD\_LOG.md \-\> 04\_QA\_REPORT.md \-\> 05\_SOP.md.  
> 2. **2-Retry Circuit Breaker:** Any Builder \<-\> QA rejection loop is capped at **2 retries**. On the 3rd failure, QA halts execution and escalates 04\_QA\_REPORT.md to DaVinci (S1b Architect) or Ivan.  
> 3. **Risk-Tiered Action Gates:**  
   * **Tier 1 (Auto-Execute):** Read-only audits, sandbox \--dry-run tests, local formatting, log parsing.  
   * **Tier 2 (Notify & Proceed):** Isolated dev branch commits, SOP updates, scheduled local backups.  
   * **Tier 3 (Hard HITL Gate — Flag-for-Ivan):** Production deployments, live database writes, external emails/APIs, or new repo installations.

## **5\. Workspace Directory & Postal Bus Scaffold**

`/MOVE/`  
`├── Inbox/                          # Postal landing zone (drop-off target)`  
`│   └── DAVINCI_ORG_BUNDLE.md       # Pending Flag-for-Ivan review`  
`├── Governance/                     # Canonical approved blueprints`  
`└── Workspaces/`  
    `└── <project_slug>/             # Strictly isolated per venture/tool`  
        `├── .bus/`  
        `│   ├── 01_PRD.md`  
        `│   ├── 01B_DESIGN.md`  
        `│   ├── 02_ARCH.md`  
        `│   ├── 03_BUILD_LOG.md`  
        `│   ├── 04_QA_REPORT.md`  
        `│   └── 05_SOP.md`  
        `└── .skills/`  
            `├── 01_pm_ux.md`  
            `├── 02_architect.md`  
            `├── 03_ops_finops.md`  
            `├── 04_build_qa.md`  
            `└── 05_sre_retro.md`