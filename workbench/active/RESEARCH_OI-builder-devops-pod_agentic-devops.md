# GALILEO Research Brief: How AI OS & Agentic DevOps Teams Work (2025–2026)

- **Work Item:** `OI-builder-devops-pod` (`cap-devops-pod`)
- **Mode:** Inline `return_report` (`006` — zero canonical mutations)
- **Date:** 2026-12-26

---

## 1. Core Architectural Findings

1. **Implicit Policy Bypassing → Policy-Before-Action (Deterministic Gates):**
   - Rules buried only in markdown prompts ("research before design", "dry-run before deploy") are routinely bypassed by LLMs under multi-step load.
   - **Action:** Enforce rules as fail-closed deterministic `R0` checks (policy-as-code) at every stage boundary. Tracked systemically for MOVE in `continuity/items/OI-enforce-rule12-research-gate.yaml`.

2. **Coordinator–Implementor–Verifier (CIV) & Spec-Grounded QA:**
   - Monolithic or self-reviewing agents produce the **"Green-But-Broken" paradox** — weak self-written tests pass while real UX or business logic is broken.
   - **Action:** Separate Coordinator, Implementor (using isolated worktrees via `cap-git-worktree-isolation` for multi-file/risky builds), and Verifier; validate explicitly against the original spec (`BLUEPRINT_*.md`, `PRODUCT.md`, `DESIGN.md`), not just generic unit tests.

3. **GitOps Safety Anchor & "Anatomy of a Good Pause":**
   - Mature AI DevOps teams **never** allow direct-to-production mutations; every config, launcher, and deploy change flows through Git + reconciliation.
   - When pausing at a Tier-2 Human-in-the-Loop gate (Red Lines), the pod must present **3 concrete items**: (a) exact diff, (b) deterministic pre-check output, and (c) an explicit **rollback plan**.

4. **Platform Engineering as an Agent Control Plane + Agent Intent Logs:**
   - Agents act as scoped identities using curated MCP toolkits (`chrome-devtools`, `a11y-debugging`, etc.) and hard circuit breakers (`LAW-04` 2-strike retry cap, timeouts, token/cost ceilings).
   - Capture **Agent Intent Logs** (*why* each architecture, UX, or infra decision was made) in `DESIGN.md` / `RECEIPT_*.md` / `continuity/events.jsonl` rather than relying on raw command stdout alone.
