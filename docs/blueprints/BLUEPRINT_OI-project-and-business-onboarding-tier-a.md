---
corestream_state:
  item_id: "OI-project-and-business-onboarding"
  phase: "ORGANIZE"
  subsystem: "COREpulse"
  gate_status: "AWAITING_GATE_2"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  research_ref: "staging/active/spike-onboarding-enterprise/research/track-1-enterprise-standards.md"
  spike_ref: "staging/active/spike-onboarding-enterprise/PROCESS_LOG.md"
  research_status: "VERIFIED — S-114 empirical spike + S-153 GALILEO 4-track + UEOM v2.0 (12-query web + R1/R2 Red-Team 12/12 PASS)"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-project-and-business-onboarding-tier-a.md"
  supersedes:
    - "staging/active/CONCEPT_OI-project-and-business-onboarding.md (Gate-1 two-tier split)"
    - "staging/active/CONCEPT_OI-onboarding-holon-v2.md (S-153 — absorbed, zero duplicate OI-*)"
  enterprise_reference_standard: "staging/active/spike-onboarding-enterprise/WHITE_PAPER_Universal_Enterprise_Onboarding.md"
  notion_hub: "https://app.notion.com/p/446713f4fba881838dbbd0131bfbf748?pvs=204"
---

# Unified Gate-2 Execution Blueprint — `OI-project-and-business-onboarding` (`ADAPT & MERGE`)

> **Decision (`2026-12-30`):** Principal approved **`ADAPT & MERGE`** — **not** replacing `OI-project-and-business-onboarding` wholesale and **not** forking a duplicate onboarding item.
>
> **3-Layer Architecture:**
> 1. **KEEP (Base Layer — MOVE Reality):** Lean `Tier A` (`docs/operational/onboarding-projects.md`), `LAW-06` sandbox lock, `scripts/provision_workspace.py`, shipped Sync-Tower `_descriptor_roots()` (`89ebb6f`), and empirical Windows/Drive/Ollama guardrails. `Tier B` (`WORKFLOW_business_holon_onboarding.md`) remains at `run-2-draft` until Run #3 (Rule of Three).
> 2. **MERGE (6 Low-Cost, High-Leverage `UEOM v2.0` Invariants):** Added directly to Tier A without adding portal/daemon bloat.
> 3. **ADAPT / DEFER (Enterprise-Only Overlays — On Demand Only):** `UEOM v2.0` serves as MOVE's **`T2`/Enterprise Reference Standard**, activated *only* when an initiative hits regulated, external-client, M&A, hardware, or multi-year program thresholds. `S-153`'s `CONCEPT_OI-onboarding-holon-v2.md` is absorbed here (zero duplicate `OI-*`).

---

## 1. The 6 Merged `UEOM v2.0` Invariants (Low Cost, High Leverage)

| # | Invariant | Concrete MOVE Rule |
| :--- | :--- | :--- |
| **1** | **Canonical `A1–A10` Taxonomy** | Classify every initiative using `A1–A10` with friendly MOVE aliases: `tiny = A1`, `app = A2–A4`, `venture = A6`. |
| **2** | **Anti-Bloat AI Context Caps** *(ETH Zurich, Gloaguen et al. 2026)* | Negative-constraints-first root `AGENTS.md` (non-discoverable landmines & *"Do NOT"* rules only): `<= 60–80` lines (`A1–A2`), `<= 120–150` lines (`A3–A4/A9`), hard max `200` lines. Zero auto-dumped `/init` bloat. |
| **3** | **Fail-Closed 3-Zone Lock & Safe `eject`** *(Copier `#2954` defense)* | Partition `managed_core` / `scaffold_once` / `excluded_native_tools` (`pyproject.toml`, `uv.lock`, `poetry.lock`, `package.json`, `Cargo.*`). Enforce `MAX_PATCH_BYTES = 10 MiB`, explicit `retcode == 0`, dual-place `.rej`/`.orig`/conflict scan. **`eject <path>`** detaches code/scaffold templates *only* — security, logging, secret scanning, and IAM remain non-ejectable. |
| **4** | **Day-N Offboarding Checklist** | Define exit on Day 0: encrypted export/deletion, credential/IAM/API revocation (`<= 24 hr` SLA), `LESSONS_LEARNED.md` capture, descriptor set to `ARCHIVED` and detached from polling. |
| **5** | **AI Role & `AgBOM` Trigger** | Declare `ai_role: none | component | actor`. Passive LLM calls (`component`) stay lean; autonomous tool/memory/API write access (`actor`) triggers a lightweight `agbom.yaml` (model, prompt hash, tools/scopes, memory/RAG, kill-switch, HITL triggers). |
| **6** | **Deterministic Intake Validation** | Natural-language or LLM-assisted intake outputs are untrusted (`OWASP ASI01`) and must pass deterministic schema/policy validation before any provisioning or staging runs. |

---

## 2. Verified Baseline (`HEAD 1bd7785`)

| Component | State | Verified Source |
| :--- | :--- | :--- |
| Sync-Tower private descriptor discovery | **Shipped & tested** | `apps/sync-tower-mvp/backend/app/workspace_service.py` (`89ebb6f`) |
| Workspace provisioner CLI | **Shipped** | `scripts/provision_workspace.py` |
| Empirical Ollama 15.5 GB RAM + Oracle notes | **Shipped** | `docs/operational/ollama-fallback.md` (`49788c0`) |
| Tier B workflow card (`run-2-draft`) | **Staged** | `staging/active/WORKFLOW_business_holon_onboarding.md` (`89ebb6f`) |
| `UEOM v2.0` Enterprise Reference Standard | **Published (Notion + local)** | `staging/active/spike-onboarding-enterprise/` · [UEOM v2.0 Hub](https://app.notion.com/p/446713f4fba881838dbbd0131bfbf748?pvs=204) |
| Canonical Project Onboarding chapter | **Shipped (`6cd0201`) — updated in Phase 3** | [docs/operational/onboarding-projects.md](../operational/onboarding-projects.md) |

---

## 3. Exact Phase-3 (`RENDER`) File Plan

| # | Target File | Action | Content Summary |
| :--- | :--- | :--- | :--- |
| 1 | `docs/operational/onboarding-projects.md` | **Create / Update** | Lean operational chapter combining Tier A MOVE spine (`LAW-06`, `provision_workspace.py`, Sync-Tower `_descriptor_roots()`, `R0` checks, Windows/Drive/Ollama guardrails) + the **6 merged `UEOM v2.0` invariants** (§1) + conditional pointer to Tier B (`WORKFLOW_business_holon_onboarding.md`) and `UEOM v2.0` (`T2`/enterprise overlays on demand). |
| 2 | `docs/operational/ollama-fallback.md` | **Edit (1 line)** | Add cross-link pointing readers to `docs/operational/onboarding-projects.md`. |
| 3 | `docs/catalog.yaml` *(check only)* | **Edit if required** | Register `docs/operational/onboarding-projects.md` if `catalog.yaml` tracks `docs/operational/`. |

### Absorbed Future CLI Work (`S-153` Backlog — Separate Implementation Slice After Gate-2)
- Zero-token `recon_scan.py`, progressive `tiny`/`app`/`venture` (`A1`/`A2–A4`/`A6`) wrapper over `scripts/provision_workspace.py`, atomic OS-temp staging (`stage → verify → move`), and fail-closed `upgrader.py` — built only when commissioned as a dedicated Phase-3 code slice.

### Enterprise-Only Overlays (Deferred — On Demand via `UEOM v2.0`)
- Activated **only** for `T2-High`, regulated (`EU AI Act Annex III`, `ISO/IEC 42001`, `GDPR Art. 35`, `HIPAA/PCI`), M&A (`A7`), physical+digital hardware (`A6` + `HBOM`), or multi-year program (`A5/A10`, `ISO 21503`) initiatives: `Firecracker/gVisor` microVMs, `SPIFFE/SPIRE`, `Cosign/Sigstore` + `SLSA L3`, `FinOps` chargeback, and named SRE pod `99.9%` SLOs.

### Explicit Non-Goals
- Zero changes to `apps/sync-tower-mvp/`, `capabilities/skills/`, `governance/`, or `profile/`.
- Zero standalone onboarding skill tax.
- Zero premature promotion of Tier B (`WORKFLOW_business_holon_onboarding.md`) before Run #3.
- Zero duplicate `OI-onboarding-holon` tracker item (`S-153` is consolidated here).

---

## 4. Verification & Gate-2 Exit Check

- **Deterministic Verification:** `scripts/verify_move_contracts.py --root . --strict` + `scripts/compile_mission_control.py --root . --verify` (and `scripts/docs_staleness.py` if applicable).
- **Independence Rule:** Fresh-context review completed (`builder_session_id: S-167`, `reviewer_session_id: be043f63-6782-4ce3-a2e6-e21f57d34335`, verdict `ACCEPT_WITH_NOTES`, zero P0 blockers).
- **Rollback:** `git revert <commit>` (pure docs/blueprint/tracker updates; zero runtime or schema mutations).
- **Status:** Phase-3 Tier A documentation (`docs/operational/onboarding-projects.md` §6 + cross-link) is drafted and independently reviewed (`ACCEPT_WITH_NOTES`); ready for **SCRIBA commit** and pending **Principal Gate-4 Sign-Off** (or Run #3 validation of Tier B).
