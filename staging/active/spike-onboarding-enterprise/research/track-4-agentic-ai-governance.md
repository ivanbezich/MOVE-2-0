# Research Track 4 — Agentic AI Governance, Context Engineering & Empirical Token Economics

> **Run:** Clean-slate spike (`spike-onboarding-enterprise`) · **Date:** 2026-12-30 · **Privacy Tier:** `tier-0-public`

---

## 1. Dual-Layer AI Governance: NIST AI RMF + OWASP (LLM & Agentic/ASI)
Enterprise onboarding of AI-enabled projects splits sharply at the **"Actor vs. Component" Boundary Test**:
- **Component (passive LLM call — summarize/classify):** Standard OWASP LLM Top 10 controls.
- **Actor (autonomous agent with tools, memory, planning, API write access):** Triggers the **OWASP Top 10 for Agentic Applications (ASI)** onboarding gate!

### Mapped Onboarding Gate Matrix
| NIST Function | Onboarding Requirement | OWASP Risk Addressed |
| :--- | :--- | :--- |
| **GOVERN** | Codified autonomy boundaries; mandatory HITL approval for financial, destructive, secret, or external-publish actions | **ASI02** Excessive Autonomy · **LLM06** Excessive Agency |
| **MAP** | Full blast-radius inventory: tools, APIs, OAuth scopes, machine identities, memory stores, RAG sources | **ASI03** Tool Misuse · **LLM08** Vector/Embedding Weaknesses |
| **MEASURE** | Adversarial red-teaming: multi-turn prompt injection, indirect injection via docs/RAG, chained-API escalation | **ASI01** Agent Goal Hijack · **LLM01** Prompt Injection · **ASI04** Auth/AuthZ |
| **MANAGE** | Runtime behavioral firewalls, immutable tool-call audit trails, circuit breakers, cost caps, loop detection | **ASI05** Unbounded Consumption · **ASI06** Cascading Multi-Agent Failures |

### Required Artifact: **Agent Bill of Materials (AgBOM)**
Parallel to SBOM for software, every agentic initiative ships an **AgBOM** detailing: base model(s) + version, system prompt/contract templates, tool definitions + permission scopes, memory/vector stores, MCP/external integrations, and fallback/kill-switch behavior.

### Hard Security Reality: Non-Sandbox Warning
Git worktrees, folders, and markdown instructions are **logical isolation**, NOT OS/kernel security sandboxes. Any agent running untrusted code, external inputs, or shell tools requires explicit container/VM/microVM sandboxing and least-privilege scoped tokens.

---

## 2. Empirical Context Engineering: The `AGENTS.md` Bloat Penalty
**Primary Empirical Study:** *“Evaluating AGENTS.md: Are Repository-Level Context Files Helpful for Coding Agents?”* — ETH Zurich SRI Lab (Gloaguen et al., 2026, evaluated on SWE-bench Lite & AGENTbench across Claude Code, Codex, and Qwen Code):

| Metric | Finding |
| :--- | :--- |
| **Auto-generated context files (e.g., `/init`)** | **~3% reduction** in task success rate |
| **Token / inference cost overhead** | **+20% or higher** cost inflation across reasoning loops |
| **Human-written context files** | Only **~+4%** success lift, still **~+19%** cost overhead |
| **Control experiment (docs stripped first)** | LLM-generated files *helped* **+2.7%** — proving the root harm is **redundancy**, not the file format |

### Why Context Files Hurt (2 Behavioral Traps)
1. **Redundancy Trap (Dilution of Attention):** Describing directory trees, dependencies, or conventions the agent can already discover from disk dilutes attention and wastes tokens on every turn.
2. **Anchoring Effect (Over-Obedience):** Agents treat rigid instruction prose as law, forcing unnecessary traversal, over-broad testing, and dead-end workflows even when local task context warrants minimalism.

### Universal Onboarding Rule for AI Context Files
- **Radical Minimalism + Negative-Constraints-First:** Only record *non-discoverable tribal knowledge, landmines, hard invariants, and explicit "Do NOT" rules* (e.g., *"Use `uv`, not `pip`"*, *"Do NOT touch `billing/`"*).
- **Hard Line Caps:** Tiered by archetype (`<= 60–80` lines for small scripts/services; `<= 120–150` lines for apps; hard max `200` lines at root, with progressive disclosure pointers for deeper domain docs).
- **Zero Auto-Dumped `/init` Bloat** in onboarding scaffolds.

## 3. Sources Consulted
- NIST AI RMF 1.0 / GenAI Profile (NIST AI 600-1) & OWASP Top 10 (LLM & Agentic/ASI) — `greymatter.io`, `pillar.security`, `acalvio.com`, `agileailabs.com`
- Cloud Security Alliance — Agent Bill of Materials (AgBOM) — `cloudsecurityalliance.org`
- Gloaguen et al. (2026), ETH Zurich SRI Lab (*Evaluating AGENTS.md*) — `ethz.ch`, `arxiv.org`, `marktechpost.com`, `addyosmani.com`
