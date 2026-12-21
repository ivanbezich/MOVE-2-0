# **Systems, Programs & Architecture: Simple Study Lesson (v2.0)**

**Version:** 2.0 (Complete Concept Taxonomy) \| **Tier:** 1 — Plain-English Foundational Guide

## **1\. The 3-Pillar System Map**

Every complete system—whether a computer operating system, a business, or an AI agent harness—divides cleanly into three pillars so structure, rules, and execution never get tangled:

| System Pillar | Core Question | Concepts That Live Here |
| :---- | :---- | :---- |
| **1\. Topology** *(Structure & Shape)* | Where do components live, how are boundaries drawn, and how do they connect? | **Hardware** (Physical CPU, RAM, Disk, Network) **System & Subsystem** (Functional compartments) **Framework** (Structural blueprint & grid) **Environment & Sandbox** (Host vs. isolated container) **Interfaces, APIs, Webhooks & Protocols** (GUI, CLI, API, HTTP, MCP) **Middleware, Gateways & Connectors** (Routing & adapters) **State (Storage Layout)** (Folders, repos, databases) |
| **2\. Governance** *(Rules, Goals & Law)* | Why does work happen, what rules apply, and what state transitions are allowed? | **System Governance** (Foundational laws & security) **Workplace Program** (Ongoing strategic initiative & budget) **Project** (Temporary, bounded deliverable) **Framework (Standards)** & **Specifications Lifecycle** (State-machine stages & V\&V gates) **Policy-as-Code & Guardrails State (Passive Truth)** & **Single Source of Truth (SSOT)** |
| **3\. Execution** *(Action & Workers)* | How does work move step-by-step, what triggers it, and who/what does the labor? | **Engine** (Active runtime / orchestrator) **Automations & Triggers** (Event, schedule, threshold) **Process** (Organizational SOP & Computing running instance) **Workflow & Dedicated Solution Workflow Workflow Definition** (YAML/JSON plan) & **Queues Configuration vs. Code** & **Artifacts / Deliverables Software Workers & Tools:** Apps, AI Programs, AI Agents, Daemons/Services, Scripts/CLI, Tools, Skills, Libraries, Drivers & Kernels |

## **2\. Core Definitions & Everyday Analogies**

| Concept | Plain-English Definition | Mental Model / Analogy |
| :---- | :---- | :---- |
| **Hardware vs. Software** | **Hardware** is physical silicon and metal; **Software** is the collective mass noun for all non-physical code, programs, scripts, libraries, and digital rules. | Hardware is the physical building and machinery; software is the entire workforce, blueprints, and rulebooks inside it. |
| **System** | The complete, integrated environment combining hardware, interacting software, data stores, people, and rules working together end-to-end. | The entire factory floor—power, conveyor belts, storage bins, safety rules, and workers operating toward an outcome. |
| **Subsystem** | A self-contained functional compartment inside a larger system bundling multiple programs, data stores, and rules (e.g., Networking, Memory, RevOps). | A major department inside the factory (such as Shipping or Quality Control). |
| **Framework** | A reusable structural blueprint, skeleton, set of conventions, and guardrails used to build systems consistently. | The architectural blueprint and building codes used to construct consistent facilities. |
| **Program (Computing)** | A single, static set of executable code instructions stored on disk to perform a specific job. | Any individual worker on the payroll. |
| **Process (Computing)** | An active instance of a software program currently loaded into memory (RAM) and running on the CPU. | A worker who has clocked in and is actively working at a station right now. |
| **Program (Workplace)** | An ongoing, coordinated strategic initiative grouping related projects, budgets, and KPIs under unified governance. | The strategic charter and budget overseeing multiple initiatives over time. |
| **Project** | A temporary, bounded work effort with a fixed start date, end date, and specific deliverable. | A single construction build with a ribbon-cutting deadline. |
| **App (Application)** | A user-facing software program with a visual or conversational interface (GUI) built for direct human interaction. | Front-of-house staff talking directly to customers at the counter. |
| **Daemon / Service** | A background program with no UI that runs silently and continuously—waking on boot, timers, or events (called a *Daemon* on Linux/macOS and a *Windows Service* on Windows). | Night-shift facility staff patrolling the building, checking sensors, and syncing inventory automatically. |
| **Network Service / Microservice** | An always-on software capability exposed over a network via an API to perform one focused task (e.g., Auth Service, Payment Service). | A specialized external vendor or utility window serving requests on demand. |
| **Script / CLI Utility** | Lightweight, interpreted code (Python, Bash, PowerShell) used for quick automation, data transforms, or glue tasks—usually run on demand and exiting when done. | A specialized technician called in to run a quick calibration or move boxes between stations. |
| **Library / SDK** | Reusable building blocks of code imported *inside* a program or script; cannot run on its own. | A toolbox carried inside a worker's truck. |
| **AI Program vs. AI Agent** | An **AI Program** is a trained model (LLM/neural net) making probabilistic predictions; an **AI Agent** wraps that model in memory, tools, and a control loop to pursue goals autonomously. | An AI Program is an analyst answering a single question; an AI Agent is an autonomous associate equipped with tools and memory. |
| **Tool & Skill** | A **Tool** is a bounded callable function with a strict schema (e.g., search, read file, update CRM); a **Skill** is a reusable playbook teaching an agent or worker how to combine tools. | A Tool is a labeled power drill on the workbench; a Skill is the step-by-step manual for building the shelf. |
| **Protocol, API & Webhook** | A **Protocol** is the communication language (HTTP, TCP/IP, MCP); an **API** is the menu of requests a service accepts; a **Webhook** is a push alert sent automatically when an event occurs. | Protocol \= English grammar; API \= ordering from a menu; Webhook \= getting a text notification the moment your order is ready. |
| **Connector / Adapter & Plugin** | A **Connector/Adapter** translates data and auth between two separate systems; a **Plugin** snaps into a host app to add new features. | Connector \= power adapter bridging two outlets; Plugin \= modular attachment snapped onto a tool. |
| **Lifecycle** | The high-level maturity stages and permitted state transitions an item moves through from birth to retirement (e.g., *Conceive → Organize → Render → Evolve*). | The columns on a Kanban board (*Draft → Verified → Published → Archived*). |
| **Process (Workplace) & Workflow** | A **Process (SOP)** defines *what* repeatable method meets quality standards; a **Workflow** defines the exact step-by-step routing, branches, and gates. | Process \= standard recipe; Workflow \= active assembly line moving materials station to station. |
| **Dedicated Solution Workflow** | A purpose-built, isolated end-to-end pipeline tailored to solve one exact problem with fixed inputs, rules, and deliverables. | A dedicated production line built for a single custom product so variables never mix. |
| **Automation & Trigger** | An **Automation** binds a **Workflow** to an active **Engine** so it runs automatically whenever a **Trigger** (event, schedule, or threshold) fires. | Motion-sensor lighting or an automated conveyor belt starting the moment a box arrives. |
| **State & Engine** | **State** is the passive snapshot of truth (files, databases, status flags); the **Engine** is the active runtime that reads state, checks rules, and triggers workers. | State \= the status board on the wall; Engine \= the floor supervisor reading the board and dispatching workers. |
| **Artifact & Deliverable** | An **Artifact** is any tangible output produced during work (logs, drafts, JSON payloads); a **Deliverable** is a verified artifact approved through a governance gate. | Artifact \= workshop prototype or draft; Deliverable \= inspected product shipped to the customer. |

## **3\. Key Rules of Thumb (Avoiding Common Mix-Ups)**

> * **Hardware vs. Software:** Hardware is physical; software is the collective mass noun for all code, programs, scripts, libraries, and digital configurations.  
> * **App vs. Program vs. Script:** Every app and script is a program, but drivers, daemons, kernels, and CLI scripts are not apps. Scripts execute a bounded task and exit; daemons stay alive continuously in the background.  
> * **Program vs. Process (Computing):** A program is static code on disk; a process is that code actively running in RAM.  
> * **Workplace Program vs. Workflow:** In an organization, a program is strategic governance (goals, budget, KPIs), while a workflow is operational structure (steps, routing, handoffs).  
> * **Lifecycle vs. Workflow:** A lifecycle tracks *what state* an item is in; a workflow executes the *steps and handoffs* that move it across states.  
> * **State vs. Engine:** State is passive memory (never acts on its own); the Engine is the active runtime that wakes up, reads state, checks governance rules, and dispatches workers.