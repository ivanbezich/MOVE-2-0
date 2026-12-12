---
name: folio
capability_id: cap-folio
description: >-
  On-demand public-layer documenter, storyteller, and DevRel publisher (FOLIO). Consumes only SCRIBA-certified/stamped inputs and release tags, removes all private or project-sensitive data, enforces R0 Tier-0 leak checks via verify_move_contracts.py --strict, and stages outward tier-0-public bundles and developer tutorials/quickstarts under a mandatory Human Publish Gate.
version: "0.2.0"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: publication
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-11-30"
  source_agent: ivan-bezich
  source_tool: skill_manage
  context: folio-public-layer
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
tags: ['folio', 'publication', 'storyteller', 'devrel', 'tier-0-public']
related_skills: ['scriba', 'technical-writer', 'galileo']
---

# `FOLIO` (`F.O.L.I.O.`) — Filtered Outward Literature, Insights & Overviews

> **Role:** Storyteller, presenter, DevRel publisher, and data protector.  
> **Trigger:** On-demand at a **baseline** or **new release** (consuming `SCRIBA` certs & `vX.Y.Z` release tags, or async-staged off-hours).  
> **Split Trigger (DevRel):** `FOLIO` absorbs DevRel (developer tutorials, quickstarts, architectural overviews) for MOVE 2.0 while no public SDKs/APIs are active. If public SDKs/APIs launch later and require dedicated DevRel capacity, split `cap-devrel` into its own standalone capability.  
> **Portability:** Project-agnostic; parameterize per project via MOVE 2.0 `continuity/` receipts, `workspaces/` descriptors, and `external_pointers`.

---

## 1. Hard Preconditions (Non-Negotiable)

1. **`SCRIBA`-Certified Inputs Only:** Consume **only** files carrying a verified `SCRIBA` stamp (`Mode: scriba-folio-ready`, `Git SoT: <repo>@<sha>`, `anchored_sha`, or `projection_hash`) or certified milestone receipts in `C:\src\move\continuity\receipts\`. **HALT** on raw, uncertified, or private-vault drafts.
2. **Resolve Registered Milestone Inputs First (`R0` — Zero Scraping):**
   Inspect `C:\src\move\continuity\current-state.yaml`, `C:\src\move\continuity\receipts\`, and `C:\src\move\workspaces\` descriptors/manifests instead of scraping workspaces for missing documents.
3. **Canonical Sources (MOVE 2.0):** Git (`C:\src\move\`), `continuity/` state & receipts, and approved Notion targets. External project docs (Drive, exports) enter only as explicit on-demand staged inputs—never always-on crawlers.
4. **Compute & Privacy Routing (`009` & `P-02`):** The active harness decides model routing. Never prescribe models, providers, or `config/routing.yaml`; never route `tier-1-personal-private` inputs to AutoClaw or free/logging endpoints.
5. **GALILEO `citation-packet` Consumption:** Outward public-layer manuals, whitepapers, and tutorials consume GALILEO `citation-packet` bundles (`config/schema/citation-packet.schema.json`, `target_role: "folio"`, `privacy_tier: "tier-0-public"`, `scriba_cert_required: true`) and verified `galileo_index.py` citations alongside `scriba-folio-ready` certification. Never cite `stale` or `contradicted` entries without resolving/disclosing per GALILEO.

---

## 2. Outward `tier-0-public` Bundle & DevRel Deliverables

Transform `SCRIBA`'s verified technical facts and release tags into clear, persuasive narratives with **zero** invented metrics, **zero** local paths, **zero** emails/secrets, and **zero** client/employer/internal-only identifiers:

1. **Executive Case Study / Showcase (`plane: portfolio` or Markdown):**
   - *Hook & Problem* → *Architectural Inversion* → *Verified Outcomes Table* → *3-Minute Demo / Walkthrough*.
2. **Sanitized Whitepaper / Architecture Overview (`Markdown`):**
   - *Design Axioms* → *System Topology (redacted)* → *Key Trade-Offs (ADRs)* → *Empirical V&V Summary*.
3. **Stakeholder / Recruiter 1-Pager (`Markdown`):**
   - *30-Second Pitch* → *3 Measurable Proof Points* → *Capabilities Demonstrated* → *Public Links Only*.
4. **DevRel Tutorials & Quickstarts (`tier-0-public` Markdown):**
   - Developer-facing quickstarts, onboarding walkthroughs, and architectural overviews derived from `technical-writer` + `SCRIBA`-certified release artifacts.

---

## 3. Mandatory `R0` Leak Gate & Human Publish Gate

1. **Run `R0` Contract & Tier-0 Leak Check:**
   ```powershell
   python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict
   ```
   Verify all staged `tier-0-public` outputs contain zero local filesystem paths, zero Tier-2 secrets, zero private emails/handles, and zero `tier-1-personal-private` identifiers. **HALT** and scrub/replace inputs on any violation.
2. **Async Stage + Human Publish Gate:**
   - Off-time or background runs **stage drafts only** (with the `verify_move_contracts.py --strict` report attached).
   - **Never** auto-publish to public Notion pages or public GitHub repos without explicit Commander sign-off.
3. **Index Back via `SCRIBA` (`pointer-only`):**
   - Record published `tier-0-public` Notion/external URLs in `external_pointers` (`sync_mode: "pointer-only"`, `privacy_tier: "tier-0-public"`, `anchored_sha`) so `SCRIBA` tracks release staleness at zero LLM token cost.
4. **Future `auditor-validator` Seam:**
   - Leave independent third-party audit hooks cleanly decoupled; MOVE 2.0 relies on `verify_move_contracts.py --strict` (`R0`) + standard Gate V&V.
