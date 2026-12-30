# Process Story Log — Universal Enterprise Onboarding Module (Clean-Slate Spike)

> **Mission:** Start from the top, run clean-slate deep research in an isolated folder, design an **enterprise-grade universal onboarding module** capable of onboarding **any kind of project, venture, or program**, produce **complete blueprints + an enterprise white paper**, iterate through **critical review until enterprise-grade**, and **publish the final package to Notion**. **No code build.**
> **Workspace Isolation:** `c:\src\move\staging\active\spike-onboarding-enterprise\` (zero writes to `scripts/`, `governance/`, `continuity/`, `profile/`, or S-153's `staging/active/dr-onboarding-holon/`).
> **Cost Discipline:** Route synthesis, drafting, and adversarial reviews through free/local supply (`mcp-delegation-router`, local Ollama, Oracle ARM64 Ollama) wherever possible.

---

## Chapter 1 — The Clean Reset (2026-12-30T00:14–00:20 CST)

### What happened
Ivan opened `/davinci` with a new `/goal` to test a sandboxed onboarding module as a spike. During intake, DAVINCI verified that prior session `S-153` had already completed a C.O.R.E. Phase 1 (`CONCEIVE`) research pass and parked `CONCEPT_OI-onboarding-holon-v2.md` (`AWAITING_GATE_1`) alongside `docs/reference/ONBOARDING_REFERENCE_LIBRARY.md`, with Sync-Tower live on `127.0.0.1:8787`.

DAVINCI initially proposed a thin vertical-slice code spike. Ivan **pivoted sharply and raised the bar**:
1. **Start from the top** — run fresh, clean-slate research in an isolated folder.
2. **No code build** — deliver **enterprise blueprints** and a **white paper** instead.
3. **Universal scope** — must handle *any* kind of project, venture, or program (from a 1-file CLI script to a regulated multi-year enterprise program or physical+digital business venture).
4. **Enterprise-grade review loop** — critique and refine repeatedly until it passes strict enterprise standards (not just a first draft).
5. **Publish in Notion** — make the deliverable readable and shareable in Notion.
6. **Keep the story** — log every major decision, discovery, contradiction, and review pivot here.
7. **Maximize free credits / free compute** — prefer local Ollama, Oracle Always Free ARM64, and free router supply.

### Tool & Supply Reality Check (Chapter 1 Findings)
- **`gemini-api` CLI / `GEMINI_API_KEY`:** Not installed / unset in this environment, so `deep-research-preview-04-2026` could not be invoked directly via CLI.
  - **Adaptation:** Executed **GALILEO Multi-Worker Deep Research Fan-Out** (`depth <= 2`) combining live web research (`search_web`) across 4 authoritative tracks + parallel extraction subagents + `mcp-delegation-router` / local+Oracle Ollama for free-tier synthesis and cross-family adversarial critique.
- **Local Ollama (`http://127.0.0.1:11434`):** **ONLINE** (`gemma4-compress`, `gemma4:e4b`, `qwen3-research:4b`, `qwen3:8b`, `qwen3:14b`, `deepseek-r1:14b`, `nomic-embed-text`).
- **Oracle Always Free ARM64 (`oracle-ollama-arm-01`):** **ONLINE** (`qwen3:30b-a3b`, `qwen3:8b`, `qwen3:4b`; `qwen3:8b` already warm in RAM).
- **Kaggle GPU Burst:** Offline (HTTP 530 / Cloudflare Error 1033).
- **Notion MCP:** Connected and authenticated. Found existing `MOVE 2.0 — Portfolio & Progress` hub (`434713f4-fba8-818b-9d56-d9646488433e`), home to `MOVE 2.0 & COREstream Whitepaper` and `Blueprints & System Evaluation Index`.

---

## Chapter 2 — Clean-Slate Deep Research Executed (2026-12-30T00:21–00:24 CST)

### What We Ran
- **Round 1 & Round 2 Web Research (12 targeted queries across primary standards):**
  - `research/track-1-enterprise-standards.md` — ISO 21502/21503/21504, PRINCE2 7, PMBOK 7/8 tailoring & Stage-Gates.
  - `research/track-2-platform-and-idp.md` — Backstage Golden Paths, OPA/Rego drift remediation, Copier silent `git apply` failure, OpenSSF Scorecard, SLSA L3+, CycloneDX/SPDX SBOM, M&A brownfield & Strangler Fig.
  - `research/track-3-venture-and-compliance.md` — EU AI Act, SOC 2, ISO 27001, ISO/IEC 42001, Operating Model Canvas, Shape Up Appetite/Circuit Breaker, Pre-Revenue Cutline, Day-N Offboarding/Archival.
  - `research/track-4-agentic-ai-governance.md` — NIST AI RMF + GenAI Profile, OWASP Top 10 (LLM & Agentic/ASI), AgBOM, non-sandbox warning, and ETH Zurich's empirical `AGENTS.md` context-bloat study (Gloaguen et al., 2026).
- **Free-Tier Cross-Family Delegation (`del_873863c6`):** Routed the **Universal Archetype Taxonomy** through `mcp-delegation-router` → `groq-free` (`openai/gpt-oss-120b`, **$0**, 2.0s latency!). Produced a 10-archetype taxonomy (A1 Atomic Script → A10 Enterprise-Wide Transformation Program) plus 5 misclassification edge cases.

### Key Contradiction / Insight Uncovered ("True Seeker" Moment)
> **The "More Context / More Governance = Safer" Fallacy:** Two completely independent bodies of evidence converged on the *same* trap:
> 1. In software agents, ETH Zurich proved auto-generated `AGENTS.md` files **reduce success ~3%** while **inflating cost >20%**.
> 2. In project governance, rigid one-size-fits-all PMO gates cause teams to bypass intake ("shadow projects" / "shadow AI") and kill lightweight experimentation.
> **Design Consequence:** Our universal module must be **Kernel-Minimal, Overlay-Composable, and Upgrade-In-Place** — *never* a 40-question form forced on a 1-file CLI script.

---

## Chapter 3 — First Drafts via Free-Tier Cross-Family Compute (2026-12-30T00:24–00:27 CST)

- **Blueprints 01, 02, and 03 (v1.0)** drafted in parallel via `mcp-delegation-router` → **`groq-free` (`openai/gpt-oss-120b`, $0, ~4.7s each)**: 31,472 characters total.
- **White Paper (v1.0)** drafted via `mcp-delegation-router` → **`gemini-ai-studio-free` (`gemini-3.5-flash-lite`, $0, 20.5s)**: 24,350 characters total.

## Chapter 4 — Enterprise Red-Team Audit & v2.0 Remediation (2026-12-30T00:27–00:30 CST)

### Why v1.0 Was Rejected
Both our manual cross-document audit and the free-tier Red-Team Review Board (`del_dad6109b`, `gemini-ai-studio-free` / `gemini-3.5-flash-lite`) **rejected v1.0 for pilot** after catching **10 concrete defects** (logged in `reviews/REVIEW_R1_enterprise_audit.md`), including 5 P0 blockers:
1. **EU AI Act inversion:** Blueprint 03 swapped Annex III (*High-Risk*) and Article 5 (*Prohibited*).
2. **Cross-document taxonomy drift:** `A2–A8`, overlay IDs, and lifecycle phase names diverged across Blueprints 01, 02, and the White Paper.
3. **Incomplete / flawed schemas:** Blueprints 02 & 03 truncated mid-table; `agbom.yaml` modeled container images instead of AI agents; `archetype` was conflated with `ai_role`.
4. **Intake prompt-injection gap:** Missing deterministic JSON Schema + OPA/Rego validation between LLM-assisted intake and provisioning.
5. **Unsigned template registry:** Missing Cosign/Sigstore + SLSA L3 verification on upstream UEOM templates.

### What Changed in v2.0
All 4 deliverables (`blueprints/01–03` + `WHITE_PAPER_Universal_Enterprise_Onboarding.md`) were upgraded to **v2.0.0** on one canonical spec (`A1–A10`, `O-GOV`..`O-DOC`, 7 phases), adding **HBOM** support for hardware ventures, restricted `eject` boundaries, **FinOps + SRE pod readiness**, **SPIFFE/SPIRE + microVM isolation**, corrected **OWASP ASI01–ASI06** and **NIST AI 600-1 (2024)** citations, complete offboarding checklists, and **quantitative Wave 0 pilot exit gates**.

---

## Chapter 5 — Review Round 2 & Notion Publication (2026-12-30T00:31 CST)

- **Review Round 2 (Deterministic Consistency Gate):** **12/12 PASS, 0 FAIL** across all 4 v2.0 documents (`BP01`: 9,338 chars, `BP02`: 10,160 chars, `BP03`: 8,764 chars, `WP`: 18,630 chars).
- **Verified Fixes:** EU AI Act Article 5 vs. Annex III corrected; zero Annex II inversions; single canonical `A1–A10` taxonomy & 6 overlays (`O-GOV`..`O-DOC`); `HBOM` & true `AgBOM` present; `Cosign/Sigstore` + `SLSA L3` template provenance present; `SPIFFE/SPIRE` + `microVM` non-sandbox warning present; zero truncated tables; zero fake live KPI numbers; `NIST AI 600-1 (2024)` accurate.
- **Published to Notion:** Hub page **`Universal Enterprise Onboarding Module (UEOM) — v2.0 Hub`** (`https://app.notion.com/p/446713f4fba881838dbbd0131bfbf748?pvs=204`) under `MOVE 2.0 — Portfolio & Progress` (`434713f4-fba8-818b-9d56-d9646488433e`), with 5 full child pages:
  1. `UEOM v2.0 — Executive & Technical White Paper`
  2. `Blueprint 01 — Architecture & Topology`
  3. `Blueprint 02 — Lifecycle, Schemas & Fail-Closed Day-2 Ops`
  4. `Blueprint 03 — Governance, Security, Compliance & SLOs`
  5. `Process Story Log & Red-Team Review Ledger (R1 → R2)`

## Final Status
- **Code Built:** **None** (per Principal instruction: research, blueprints, white paper, review, and Notion publication only).
- **Workspace Isolation:** 100% contained in `staging/active/spike-onboarding-enterprise/` (zero mutations to `scripts/`, `governance/`, `continuity/`, or `profile/`).
- **Planned-vs-Actual Method Trace:**
  - **Method:** `SPIKE` (clean-slate research + enterprise blueprints + white paper + Notion publication, no code build).
  - **Deviations:** `gemini-api` CLI (`deep-research-preview-04-2026`) was not installed (`GEMINI_API_KEY` unset); adapted cleanly with 12-query live GALILEO web research + free-tier cross-family router (`groq-free` & `gemini-ai-studio-free`).
  - **Lesson:** Running an adversarial cross-family review board *before* publishing caught 5 real P0 defects (including an EU AI Act inversion and taxonomy drift across parallel drafts) that single-pass drafting missed.
