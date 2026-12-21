# **Master Visual Reference Map: Systems, Software & Automation Architecture (v2.0)**

**One-Page Architectural Synthesis** \| Connecting Hardware, Software, Topology, Governance, Execution & Resilience

## **1\. Full-Stack Architectural Topology & 3-Pillar Map**

\====================================================================================================  
                                      THE COMPLETE SYSTEM  
         (Integrated Environment of Hardware, Software, Data, Rules, Engines & Humans)  
\====================================================================================================  
                                               \|  
       \+---------------------------------------+---------------------------------------+  
       \|                                       \|                                       \|  
       v                                       v                                       v  
\+-----------------------------+ \+-----------------------------+ \+-----------------------------+  
\|        1\. TOPOLOGY          \| \|       2\. GOVERNANCE         \| \|        3\. EXECUTION         \|  
\| (Structure, Shape & Links)  \| \|  (Rules, Goals & Law/Truth) \| \| (Action, Runtimes & Labor)  \|  
\+-----------------------------+ \+-----------------------------+ \+-----------------------------+  
\| \* System & Subsystem        \| \| \* System Governance         \| \| \* Engine (Active Runtime /  \|  
\|   (Modular Compartments)    \| \|   (Foundational Laws/Policy)\| \|   Deterministic Control)    \|  
\| \* Framework (Structural     \| \| \* Workplace Program         \| \| \* Automations & Triggers    \|  
\|   Grid & Layer Boundaries)  \| \|   (Strategic Goals & KPIs)  \| \|   (Event, Cron, Threshold)  \|  
\| \* Environments & Sandboxes  \| \| \* Project (Bounded Effort)  \| \| \* Process (Org SOP &        \|  
\|   (Host, Container, Dev/    \| \| \* Framework (Standards) &   \| \|   Computing RAM Instance)   \|  
\|   Staging/Prod Isolation)   \| \|   Specifications / ISO      \| \| \* Workflow & Dedicated      \|  
\| \* Interfaces & Connectivity \| \| \* Lifecycle (Finite State   \| \|   Solution Workflow (DAG)   \|  
\|   \- GUI / CLI / API         \| \|   Machine & V\&V Gates)      \| \| \* Workflow Def. (YAML/JSON) \|  
\|   \- Webhooks (Push Events)  \| \| \* Policy-as-Code/Guardrails \| \|   & Config vs. Code         \|  
\|   \- Protocols (HTTP, MCP)   \| \| \* Security & Data Rules     \| \| \* Queues & Message Brokers  \|  
\|   \- Middleware & Gateways   \| \|   \- AuthN/AuthZ, Least Priv \| \| \* Memory Tiers (Cache vs.   \|  
\|   \- Connectors & Plugins    \| \|   \- Secrets & SSOT          \| \|   Persistent; Working/LTM)  \|  
\| \* State (Storage Layout)    \| \|   \- Retention & Archival    \| \| \* Workers, Tools & Outputs  \|  
\|   (Repos, Folders, DBs)     \| \| \* State (Passive Truth)     \| \|   (Apps, Scripts, AI,       \|  
\|                             \| \|   (Status, Artifacts, Logs) \| \|   Daemons, Tools, Skills)   \|  
\+-----------------------------+ \+-----------------------------+ \+-----------------------------+  
                                               \|  
       \+---------------------------------------+---------------------------------------+  
       v                                                                               v  
\+---------------------------------------------+ \+---------------------------------------------+  
\|            DIGITAL SUBSTRATE                \| \|            PHYSICAL SUBSTRATE               \|  
\|                  SOFTWARE                   \| \|                  HARDWARE                   \|  
\+---------------------------------------------+ \+---------------------------------------------+  
\| 1\. System Software: Kernel, Bootloader,     \| \| \* Compute (CPU / GPU / NPU)                 \|  
\|    Device Drivers, OS Daemons / Services    \| \| \* Memory (Volatile RAM / Cache)             \|  
\| 2\. Middleware: Engines, Network Services /  \| \| \* Storage (NVMe, Disks, NAS)                \|  
\|    Microservices, Gateways, Queues, Docker  \| \| \* Networking (NICs, Routers, Interfaces)    \|  
\| 3\. Workers: Apps (GUI), Scripts (CLI),      \| \|                                             \|  
\|    AI Programs (LLMs), AI Agents & Harness  \| \|                                             \|  
\| 4\. Building Blocks: Libraries, SDKs,        \| \|                                             \|  
\|    Connectors/Adapters, Plugins, Schemas    \| \|                                             \|  
\+---------------------------------------------+ \+---------------------------------------------+

## **2\. Closed-Loop Runtime, Automation & Resilience Cycle**

        \+-------------------------------------------------------------------+  
        \|                      GOVERNANCE & LIFECYCLE (FSM)                 \|  
        \|  (Constitutional Rules, Policy-as-Code, V\&V Gates, Least Priv)    \|  
        \+-------------------------------------------------------------------+  
                 \|                                                 ^  
     1\. Enforces Rules & Gates                         6\. Telemetry & Self-Healing  
                 v                                        (Logs, Metrics, Traces,  
\+----------------+  2\. Reads     \+-------------------+     Anti-Entropy Daemons)  
\|     STATE      \| \------------\> \|      ENGINE       \|             \|  
\| (Passive SSOT: \|               \| (Control Plane /  \| \<-----------+  
\| Files, DB, Git)\| \<------------ \| Workflow Runner)  \|             \|  
\+----------------+  5\. Atomic    \+-------------------+             \|  
                    Idempotent             \|                       \|  
                    Commit                 \| 3\. Trigger Fires      \|  
                                           v (Event/Cron/Queue)    \|  
                                 \+-------------------+             \|  
                                 \|     AUTOMATION    \|             \|  
                                 \| (Workflow DAG \+   \|             \|  
                                 \|  Trigger Binding) \|             \|  
                                 \+-------------------+             \|  
                                           \|                       \|  
                                           \| 4\. Dispatches         \|  
                                           v                       \|  
        \+-------------------------------------------------------------------+  
        \|                    EXECUTION WORKERS & CAPABILITIES               \|  
        \|                                                                   \|  
        \|  \[ AI Agent / Orchestrator \] \--reads--\> \[ Skill / Playbook \]      \|  
        \|         \|                                                         \|  
        \|         \+--calls--\> \[ Tool \] (Bounded Callable Function \+ Schema) \|  
        \|                       \|-- Sensing Tool (Read-only: Search, Fetch) \|  
        \|                       \+-- Action Tool  (Write/Mutate \-\> HITL Gate)\|  
        \|                                \|                                  \|  
        \|                                \+--via--\> \[ Script / CLI / App /   \|  
        \|                                          AI Program / Daemon /    \|  
        \|                                          Network Microservice \]   \|  
        \|                                                \|                  \|  
        \|                                     \[ On Failure: Retry / DLQ \] \--+  
        \+-------------------------------------------------------------------+

## **3\. Quick-Scan Architectural Decision Matrix**

| If You Are Designing... | Anchor It In... | Golden Architectural Rule |
| :---- | :---- | :---- |
| **Folder layout, APIs, Protocols, Containers** | **Topology** | Keep boundaries hard so projects and environments never leak variables (zero context drift). |
| **KPIs, Lifecycles, Schemas, Permissions, HITL** | **Governance** | Never trap rules inside prompts or apps; enforce Verification automatically and place Validation gates only at irreversible commits. |
| **Triggers, Workflows, Scripts, Agents, Tools** | **Execution** | Use deterministic Scripts before costly AI Programs; ensure every state write is atomic and idempotent. |
| **Files, Databases, Status Flags, Audit Logs** | **State (Passive)** | Designate one Single Source of Truth (SSOT); treat dashboards and caches as disposable derived views. |

