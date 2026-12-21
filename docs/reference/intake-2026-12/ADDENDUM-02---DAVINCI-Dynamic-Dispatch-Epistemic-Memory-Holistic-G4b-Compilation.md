# **ADDENDUM 02: Dynamic Specialist Dispatch, Epistemic Memory Loop & Holistic G4b Compilation**

**Parent Document:** DAVINCI Architecture Change Proposal & Reference Bundle (S0–S5)  
**Companion Document:** ADDENDUM 01 (Conceptual Context, Mission, Layered Topology & Harness Agnosticism)  
**Model Context:** move Architecture (CORE State Engine \+ Layer 1 Mastermind \+ Layer 2 Machinist)  
**Scope:** Dynamic Specialist Routing (S2/S2b), Holistic G4b Blueprint Schema, CORE State Contract, Compounding Memory (S5) & Hermes Layer 2 Development Guide

## ---

**1\. Purpose & Alignment with Addendum 01**

**Addendum 01** establishes the canonical move separation of concerns: **Foundation (CORE)** governs state and gates; **Layer 1 (DAVINCI)** acts as the AI- and harness-agnostic **Mastermind** (S0–S5); and **Layer 2 (The Machinist / Mission Control, e.g., Hermes)** executes and deploys the resulting **G4b Execution Blueprint**.  
**Addendum 02** operationalizes how Layer 1 compiles complex, multi-disciplinary project systems (such as high-stakes transactions, operational turnarounds, or domain-heavy initiatives) without violating Addendum 01’s guardrails:

> 1. **Overcoming Static Model Ceilings:** Coupling root-cause discovery (S1) with targeted deep research (S2) and dynamically spawned **Domain Specialists (S2b)**.  
> 2. **Holistic Assembly vs. Technical Topology:** Distinguishing DAVINCI's **Holistic System Assembly** (socio-technical governance, human-AI RACI, domain rules, and operational workflows) from the conditional **solution-architect (S1b)** technical/workflow lens.  
> 3. **Preserving "Mastermind Designs, Machinist Builds":** Defining the exact logical specification inside G4b while leaving physical folder creation, queue wiring, and deployment mechanics strictly to the Layer 2 Machinist.

## **2\. Layer 1 Dynamic Dispatch & Specialist Topology (S1 → S2 / S2b / S1b)**

During S0–S1, DAVINCI remains domain-agnostic and tool-neutral. Upon locking ground-truth context in S1\_FACTS\_LOCKED.md (and confirming the request requires full compilation rather than Fast-Track triage), DAVINCI routes specialized sub-tasks through the active Layer 2 Machinist (e.g., Hermes) or isolated sub-sessions:

### **2.1 Epistemic Research & Dynamic Domain Specialist (S2 → S2b)**

> * **Targeted Deep Research (S2):** Grounded strictly in S1 variables (jurisdiction, asset class, regulatory rules, industry benchmarks) to retrieve verified external playbooks rather than relying on frozen parametric model weights.  
> * **Dynamic Domain Specialist (S2b):** When domain expertise is required (e.g., *Regional Rural Real Estate Expert*, *Tax & Regulatory Specialist*), DAVINCI spawns a scoped specialist persona injected with S1\_FACTS\_LOCKED.md and S2 findings.  
> * **Specialist Output (DOMAIN\_RULES.md):** Delivers verified regional/domain constraints, due diligence requirements, benchmark frameworks, and domain-specific failure modes.

### **2.2 Holistic Mastermind Synthesis vs. solution-architect (S1b)**

> * **solution-architect (S1b — Conditional Technical Lens):** Invoked only when project scope requires data schemas, automation pipelines, tool integration, or hybrid human-AI system topology.  
> * **DAVINCI (Layer 1 Mastermind — Holistic Integrator):** Synthesizes S1 ground truth, S2b (DOMAIN\_RULES.md), and S1b technical topology into a unified **Holistic System Blueprint (G4b)** covering people, process, governance, and technology—without dictating Layer 2 Machinist implementation details.

## **3\. CORE State Machine Contract (state.md Extension)**

To ensure deterministic execution across any LLM or Layer 2 Machinist harness, CORE tracks Layer 1 progression via a machine-readable state.md header. Stage advancement is blocked until active gate criteria evaluate to PASS.  
`project_id: "<isolated-project-slug>"`  
`architecture_model: "move-v1"`  
`active_layer: "L1_DAVINCI_MASTERMIND"`  
`machinist_harness: "hermes"          # Pluggable L2 runtime: hermes | agy | manual | other`  
`current_stage: "S1_GROUND_TRUTH"     # S0 | S1 | S2 | S2b | S1b | S3 | S4 | S5`  
`context_anchor: "S1_FACTS_LOCKED.md" # <= 500 tokens; re-injected on every dispatch`  
`dispatches:`  
  `s2_deep_research: "PENDING"        # PENDING | IN_PROGRESS | COMPLETED | SKIPPED`  
  `s2b_domain_specialist: "PENDING"   # Dynamically typed in S1 (e.g., rural-real-estate-expert)`  
  `s1b_solution_architect: "PENDING"  # Conditional per S1 triage`  
`gates:`  
  `G1_FACTS_LOCKED: false             # Root cause, constraints, assets & raw inputs verified`  
  `G2_BENCHMARKS_AND_DOMAIN: false    # S2 research + S2b DOMAIN_RULES.md validated`  
  `G4_VV_AND_RISK_PASSED: false       # 5-point V&V Audit + Risk Register + Zero-Stub check passed`  
  `G4b_BLUEPRINT_EMITTED: false       # Self-contained G4b Holistic Execution Blueprint ready for L2`  
  `G5_MEMORY_COMMITTED: false         # Anonymized playbook committed to permanent knowledge store`

## **4\. G4b Holistic Execution Blueprint Contract (Logical Spec for Layer 2\)**

When DAVINCI compiles a complex operational system (Meta-Development / System Spawning), the self-contained plain-text **G4b Execution Blueprint** must contain seven (7) logical specifications. In strict compliance with Addendum 01 (*"Mastermind Designs, Machinist Builds"*), G4b defines **logical structures and operational rules**, leaving physical filesystem paths and runtime wiring to the Layer 2 Machinist:

> 1. **Logical Information Domains & Naming Standards:** Abstract partitioning of project knowledge (e.g., *Internal Strategy/Governance*, *Active Operations*, *External/Stakeholder Data Rooms*) and semantic naming conventions for the Layer 2 Machinist to instantiate.  
> 2. **Core Governance & Ledger Schemas:** Logical schemas and initial content for AGENTS.md (workspace agent guardrails), STATE.md (operational lifecycle tracker), RISK\_REGISTER.md, master asset/entity ledgers, and domain checklists.  
> 3. **Holistic Operating Methodology:** The domain-adapted lifecycle framework derived from S2 benchmarks (e.g., Stage-Gate \+ Data Room gating) governing the project from intake to close.  
> 4. **Hybrid Human-AI RACI & Autonomy Matrix:** Explicit authority boundaries classifying every recurring task:  
   * \[AI-AUTO\]: Autonomous execution (classification, data extraction, gap analysis, drafting).  
   * \[AI-ASSIST\]: AI prepares artifact; human reviews asynchronously.  
   * \[HITL-GATE\]: Mandatory human approval required before external action, legal/financial commitment, or confidential disclosure.  
> 5. **Three-Tier Workflow Specifications:**  
   * *Meta-Workflows:* Operational state updates, context compaction/handover triggers, and escalation paths back to Layer 1 (DAVINCI).  
   * *Technical Workflows:* Document intake, classification/indexing, version integrity, and access gating logic.  
   * *Operational Workflows:* End-to-end human \+ AI execution sequences for core domain tasks.  
> 6. **Dependency-Driven Roadmap:** Phased execution milestones defined by explicit **Entry/Exit Criteria** rather than arbitrary calendar dates.  
> 7. **Layer 2 Machinist Handoff Brief:** Initialization requirements, required capabilities/tools, and acceptance criteria enabling the active Layer 2 Machinist (Hermes or equivalent) to stand up and run the isolated project workspace.

## **5\. Layer 1 Quality Guardrails & Compounding Memory (G4 → S5)**

Before emitting G4b, DAVINCI enforces four deterministic guardrails during the S4/G4 V\&V Audit:

> * **Zero-Stub Policy:** Placeholder text (TODO, Insert regional rules here, generic advice) fails G4. All workflows, ledgers, and checklists must be populated with concrete rules from S1\_FACTS\_LOCKED.md and DOMAIN\_RULES.md.  
> * **Context Compaction Anchor:** S1\_FACTS\_LOCKED.md is capped at 500 tokens and re-injected at the top of every S2, S2b, S1b, and S4 prompt to prevent mid-session context drift.  
> * **Logical-Physical Boundary Respect:** G4b must remain 100% harness-agnostic Markdown—never hardcoding host-specific CLI commands, local OS paths, or Machinist queue internals.  
> * **Compounding Memory Commit (S5):** After emitting G4b to Layer 2, DAVINCI strips project-specific PII, generalizes the validated domain playbooks, checklists, and failure modes from DOMAIN\_RULES.md, and commits them to permanent external memory so future S2 searches retrieve validated institutional knowledge first.

## **6\. Layer 2 Development Recommendation: Implementing in Hermes (What, Why & How)**

While DAVINCI remains strictly harness-agnostic at Layer 1, **Hermes** is the active **Layer 2 Machinist** reference runtime. To operationalize Addendum 01 and Addendum 02 inside Hermes, implement the following four runtime capabilities:

### **6.1 What to Build in Hermes**

> 1. **Isolated Workspace Spawner (workspaces/\<project\_id\>/):** Automated scaffolding that provisions isolated project directories and CORE state.md files from a G4b Execution Blueprint.  
> 2. **Dynamic Worker Dispatcher (outbox/\<worker\>/ → inbox/):** Queue-based routing allowing Hermes to spawn ephemeral, context-isolated workers for S2 (Deep Research), S2b (Dynamic Domain Specialist), and S1b (solution-architect).  
> 3. **Context Anchor Injector (S1\_FACTS\_LOCKED.md):** Middleware that automatically prepends the ≤500-token S1\_FACTS\_LOCKED.md file to every outgoing worker task in outbox/.  
> 4. **Permanent Memory Sync (S5 Knowledge Committer):** A post-G4b pipeline that extracts anonymized DOMAIN\_RULES.md playbooks and checklists into your permanent knowledge store (e.g., ORBIS / MOVE-Assets repository).

### **6.2 Why Hermes Must Own These Mechanics**

> * **Preserves Layer 1 Portability:** Keeping queue mechanics, folder paths, and worker spawning inside Hermes ensures DAVINCI (S0–S5) stays pure, vendor-neutral Markdown that can run on any LLM or future harness.  
> * **Eliminates Context Drift:** By physically isolating S2, S2b, and S1b workers in separate Hermes queue executions and injecting only S1\_FACTS\_LOCKED.md, sub-agents never pollute each other's context windows.  
> * **Turns G4b into Live Operations:** DAVINCI designs logical domains; Hermes translates them into concrete folders, trackers, and human-AI approval gates (\[HITL-GATE\]).

### **6.3 How to Develop & Roll Out in Hermes (Phased Build Sequence)**

> 1. **Step 1 — Register state.md Gate Enforcement:** Update Hermes's CORE runner to parse the YAML frontmatter in Section 3 and block transitions from S1 → S2 → S4 → G4b unless the corresponding boolean gate flags evaluate to true.  
> 2. **Step 2 — Configure Transactional Worker Queues:** Map s2\_deep\_research, s2b\_domain\_specialist, and s1b\_solution\_architect to isolated Hermes worker templates (outbox/\<worker\>/), passing S1\_FACTS\_LOCKED.md as mandatory input context and collecting DOMAIN\_RULES.md / technical specs in inbox/.  
> 3. **Step 3 — Implement the G4b Materializer:** Build a Hermes deployment routine that reads the 7-part G4b Blueprint (Section 4), creates the physical Layer 2 project folders, seeds AGENTS.md, STATE.md, and RISK\_REGISTER.md, and configures \[HITL-GATE\] pause points.  
> 4. **Step 4 — Wire the S5 Memory Commit Hook:** Upon G4b\_BLUEPRINT\_EMITTED: true, trigger a sanitized export of DOMAIN\_RULES.md into permanent memory so subsequent S2 deep research queries check internal institutional memory before searching the open web.