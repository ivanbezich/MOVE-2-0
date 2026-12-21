# **Multi-Agent AI Orchestration & Compute Architecture Proposal**

**Date:** December 5, 2026 • **Author:** Ivan Bezich • **Status:** Locked Architecture Baseline  
This proposal defines a scalable, zero-drift multi-agent architecture with **Hermes \+ Ollama** as the sole control plane on your laptop, **Antigravity (agy CLI/IDE)** as the primary repo-native coding plane powered by Google AI Pro, a universal two-way staging bus (**ai\_bus/**) for stateless workers like **AutoClaw** and future web tools, and your **OpenAI (\$20 Plus)** subscription configured strictly as a last-resort fallback.

## **1\. End-to-End System Topology**

                       `[ PROJECT REPOSITORIES ]`  
                     `(AGENTS.md = Single Contract)`  
                                 `▲`  
                                 `│ Direct Repo Read/Write`  
                `┌────────────────┴────────────────┐`  
                `▼                                 ▼`  
   `┌─────────────────────────┐       ┌─────────────────────────┐`  
   `│  HERMES + OLLAMA (Host) │◄─A2A─►│  ANTIGRAVITY (agy CLI)  │`  
   `│  1. Ollama (Local)      │       │  • Google AI Pro Quota  │`  
   `│  2. AI Studio (Pro API) │       │  • Primary Repo Worker  │`  
   `│  3. OpenAI Plus (Last   │       │  • Reads AGENTS.md      │`  
   `│     Resort Fallback)    │       └─────────────────────────┘`  
   `└────────────┬────────────┘`  
                `│`  
                `│ File / Webhook Bus (ai_bus/)`  
                `▼`  
   `┌───────────────────────────────────────────────────────────┐`  
   `│  UNIVERSAL STAGING BUS (dispatch/ -> dropoff/ -> archive/) │`  
   `└──────┬──────────────────────┬──────────────────────┬──────┘`  
          `▼                      ▼                      ▼`  
   `[ AutoClaw Worker ]    [ Future Web AI ]     [ Galaxy A14 Nodes ]`  
   `• Z.ai Free Credits    • Copilot / Browser   • Syncthing / Drive`  
   `• Sandboxed to ai_bus/ • CDP / Playwright      • 24/7 Offload`

## **2\. Compute & Partner Priority Roster**

| Priority | Provider / Tool | Compute Source | Primary Role | Integration Layer |
| :---- | :---- | :---- | :---- | :---- |
| **1 (Local)** | Ollama (Laptop) | Local CPU/GPU (\$0) | Context compression, dropoff/ ingestion, summarization, & routine formatting | Native inside Hermes |
| **2 (Primary Code)** | Antigravity (agy CLI & IDE) | Google AI Pro (5-hr & weekly quota) | Deep repo refactoring, multi-agent coding, & architectural implementation | Direct CLI \+ A2A Bridge (AGENTS.md) |
| **3 (Orchestrator API)** | Google AI Studio | Google AI Pro monthly API credits | Hermes orchestrator reasoning, A2A routing, & complex planning | Native API key in Hermes |
| **4 (Free Scrapers)** | AutoClaw | Z.ai free daily cloud credits | Stateless external web research & browser automation | ai\_bus/dispatch/autoclaw/ \-\> dropoff/ |
| **5 (Future Free Web)** | Copilot / Web AI Tools | Free browser tiers (\$0) | Ad-hoc web synthesis when Z.ai credits run dry | ai\_bus/dispatch/\<tool\>/ (CDP/Playwright) |
| **6 (Last Resort)** | OpenAI (\$20 Plus Account) | OpenAI Plus quota (Auth / Codex CLI) | Emergency fallback only when AI Studio, agy, and free tiers hit rate/weekly caps | Last-resort fallback in Hermes (+ optional Codex CLI) |

## **3\. Bidirectional A2A Execution & Quota Protection Flow**

`[Hermes Orchestrator]`  
   `│`  
   `├─► (1) Scoped Coding Task ──► [agy CLI] (Reads AGENTS.md, edits repo)`  
   `│                                 │`  
   `│   ◄── (2) A2A Callback ─────────┘ (Requests external research / approval)`  
   `│`  
   `├─► (3) Intercepts Web Search ──► Writes Ticket to [ai_bus/dispatch/autoclaw/]`  
   `│                                        │`  
   `│                                        ▼ (15-min Cron / Webhook)`  
   `│                                 [AutoClaw Worker] (Uses Z.ai free credits)`  
   `│                                        │`  
   `│                                        ▼ Writes Stamped .md`  
   `├─◄ (4) Polls & Ingests ◄───────── [ai_bus/dropoff/]`  
   `│`  
   `└─► (5) Ollama Summarizes ──► Routes to Project Folder & Moves Raw to [archive/]`

### **A2A Guardrails**

> * **Loop Prevention:** Every A2A payload and dispatch ticket carries origin, hop\_count, and max\_hops: 2 to prevent recursive spawning between Hermes and agy.  
> * **Project Isolation:** Explicit working directory and project tags prevent state or variable drift across concurrent repositories.  
> * **Weekly Quota Shield:** Hermes intercepts broad web-browsing callbacks from agy and offloads them to AutoClaw on ai\_bus/, reserving Google AI Pro quota for repository code execution.

## **4\. Universal Staging Bus (ai\_bus/) Specification**

All asynchronous and UI-locked workers communicate exclusively through a sandboxed directory structure (C:\\Users\\\<YourUser\>\\ai\_bus\\ on Windows, later mirrorable via Syncthing or Google Drive to Galaxy A14 nodes):

> * **dispatch/\<worker\>/:** Hermes writes self-contained Markdown task bundles (TASK\_YYYYMMDD\_HHMM\_\<slug\>.md) containing a scoped slice of AGENTS.md and task instructions.  
> * **dropoff/:** Workers output completed results as timestamped Markdown artifacts (YYYY-MM-DDTHH-MM-SS\_\<slug\>.md).  
> * **archive/:** Hermes moves processed tickets and raw artifacts here after Ollama validates, compresses, and routes the deliverable into the target repository.

### **Standardized YAML Frontmatter Contract**

`---`  
`task_id: TASK_20261205_0800`  
`project: <project_tag>`  
`source_worker: autoclaw`  
`origin: hermes`  
`hop_count: 1`  
`max_hops: 2`  
`completed_at: 2026-12-05T08:15:00-06:00`  
`status: complete`  
`---`

`# Artifact Summary`  
`[Structured findings, citations, or extracted data]`

## **5\. Worker Lockdown & Hardware Scaling Roadmap**

> * **AutoClaw Sandbox & Privacy:** Enable *Restrict File Access* locked solely to ai\_bus/ so AutoClaw cannot alter live repos or Hermes configs, and disable the *Optimization Plan* toggle.  
> * **OpenAI (\$20 Plus) Cold Standby:** Configured at the bottom of Hermes's fallback chain (Ollama \-\> Google AI Studio \-\> OpenAI Plus), with Codex CLI optionally available on disk reading the same AGENTS.md if agy hits a weekly cap mid-sprint.  
> * **Future Galaxy A14 Cluster Expansion:** Carrier-locked Samsung Galaxy A14 units can later join as 24/7 plugged-in worker nodes (with Battery Protection capped at 80%, RAM Plus disabled, and Termux/AutoClaw whitelisted from Samsung background sleep) simply by syncing ai\_bus/ over Syncthing or Google Drive—requiring zero changes to Hermes's orchestration logic.