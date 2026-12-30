---
corestream_state:
  item_id: "INLINE-onboarding-holon-v2"
  phase: "CONCEIVE"
  subsystem: "COREspark"
  gate_status: "AWAITING_GATE_1"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "staging/active/CONCEPT_OI-onboarding-holon-v2.md"
  reference_library: "docs/reference/ONBOARDING_REFERENCE_LIBRARY.md"
---

# Gate-1 Concept Brief — Modular MOVE Onboarding Holon (`ABSORBED → OI-project-and-business-onboarding`)

> [!IMPORTANT]
> **Consolidated (`2026-12-30`):** Principal approved **`ADAPT & MERGE`** — this concept is **absorbed into** [BLUEPRINT_OI-project-and-business-onboarding-tier-a.md](../../docs/blueprints/BLUEPRINT_OI-project-and-business-onboarding-tier-a.md) (`OI-project-and-business-onboarding`, `phase: ORGANIZE`, `gate_status: AWAITING_GATE_2`). Zero duplicate `OI-*` item. Historical `S-153` research remains preserved in `staging/active/dr-onboarding-holon/`.

> **Status:** Clean-slate C.O.R.E. Phase 1 (`CONCEIVE`) concept synthesized from multi-pass GALILEO research (`dr-onboarding-holon-20261229`: 4 parallel tracks, Round-2 primary-source verifications, NotebookLM cross-source contradiction audit, 2-way Red-Team bake-off, Critic scoring, and 3-persona stress test). Existing `S-114` / Tier A / Tier B docs were used **strictly as reference inputs**.

---

## 1. Problem Statement & Appetite
- **Problem:** MOVE needs **one modular, deployable Onboarding Holon** that handles **greenfield and brownfield** onboarding from a **tiny CLI repo** to a **multi-agent software app** to a **physical+digital revenue-seeking business venture** — without Backstage-style portal bloat, BMAD/Spec-Kit ceremony drag, `copier` #2954 silent overwrites, or bloated auto-generated `AGENTS.md` files (>20% token tax).
- **Shape-Up Appetite:** Staged delivery across multiple sessions (`ORGANIZE` Blueprint → `RENDER` thin kernel + `tiny` profile first → `app` → `venture` + Day-2 upgrade engine).

---

## 2. Proposed Architecture — **Winning Hybrid Holon** (`move-onboarding-holon`)

**Zero daemon · zero portal server · zero nested `.git` · Python stdlib CLI + thin `SKILL.md` wrapper.**

| Layer | Component | Origin | Purpose |
| :--- | :--- | :--- | :--- |
| **1. Recon-First Entry** | `recon_scan.py` (read-only, 0 LLM tokens) | Design B (`gsd-core`/`gh-aw`) | Emits `<= 150`-line JSON snapshot; infers stack/CI/lockfiles/dirty state/stale docs/`.gdoc` stubs so **never asks what disk already knows**. |
| **2. Progressive Profiles** | `tiny` / `app` / `venture` (upgrade-in-place) | Design B (`agentic-bootstrap`) | `tiny`: 0–2 q (Express) · `app`: 3–5 q + `brief.md` + `OpenSpec` deltas · `venture`: 5–8 q + Dual-Deck + Pre-Revenue Cutline + human DRI. |
| **3. 3-Zone Ownership & Lock** | `.move-onboarding.lock.yaml` (`manifest_sha256`) | Design A (`copier`) | Partitions `managed_core` vs. `scaffold_once` vs. `excluded_native_tools` (`uv`, `poetry`, `npm`, `Cargo`). Includes **`eject <path>`** escape hatch to eliminate boundary-bleed lock-in. |
| **4. Fail-Closed Day-2 Engine** | `upgrader.py` + `rollback` + semver `_migrations` | Design A + Critic fix | Pre-flight `MAX_PATCH_BYTES = 10 MiB`, explicit `retcode == 0`, `.rej`/`.orig`/conflict scan in upgrade **and** CI, atomic temp-worktree rollback (`onboard rollback`). |
| **5. Dual-Deck & Cutline** | `.move/dual-deck.md` + `UPGRADE_REQUEST` | Design B (`S-114` / *Shape Up*) | Links Upper Deck `Operations` (Drive/legal/physical SOPs) to Lower Deck `Mission Control` (code/tools). `M1` manual-first → `M2/M3` automation **only** on measured friction (`>=2` fails, `>=2 hr/wk`, or safety risk). |
| **6. Context & Review Bounds** | `budget_check.py` + `delta_archive.py` | Hybrid (`AGENTS.md`/`OpenSpec`/`gh-aw`/`GSD`) | **Negative-constraints-first** root `AGENTS.md` (*"Do NOT build/touch X"* / *"No custom code; use existing tools"* written *before* the first ticket), hard line caps (`60–80` / `120–150` / `150`, max `200`), 5-line `<=120`-word **30s Skim Card**, `<=300`-line PR cap, mandatory exit-`0` **runtime smoke receipt**, `.move/parking-lot.md` (flat `CAPTURES.md`-style side-capture). |
| **7. Security & Platform Guards** | `guard_platform.py` + `tier-0/1` routing | Hybrid (`ai-operating-system` + `S-114`) | Blocks `.env`/`.ssh`/raw tokens (`${VAR_NAME}` only), enforces `tier-1-*` local/ZDR routing, blocks raw `.gdoc` reads & unescaped Windows `.cmd` `%`, explicitly labels Git worktrees as **non-OS-sandboxes**. |
| **8. Fleet Discovery (No Server)** | `workspace-descriptor.yaml` | Design A (`backstage` lightweight) | Plugs directly into Sync-Tower's existing `WorkspaceService._descriptor_roots()` (`89ebb6f`). Zero portal tax. |
| **9. Atomic Stage, Token Caps & Offboarding** | `stage → verify → move` + `archive_project` | v1.0 Dispatch Briefing (filtered) | Stages new spawns in OS temp dir outside `C:\src\` with auto-cleanup on failure; extends token ceilings (`max_charter_tokens`, `max_sop_tokens`) into profile schemas; adds clean Day-N **Offboarding/Archival** (`LESSONS_LEARNED.md` extraction → `status: archived` → detach from polling). Optional **departmental handoff contracts** (Sales→Ops→Finance) unlock lazily at `M2+`, never as 3 separate repos on Day 1. |

---

## 3. Explicit Non-Goals (Dropped)
- No Backstage-style React/Node portal server.
- No multi-persona role-play suite (`BMAD` theater) or parallel sub-agent waves (`GSD` token burn).
- No auto-generated `/init` context dumps (ETH Zurich / Gloaguen et al. >20% cost penalty).
- No template patching over `pyproject.toml`, `uv.lock`, `poetry.lock`, `package.json`, or `Cargo.*`.
- No silent `git apply` ignoring exit codes (`copier` #2954).

---

## 4. 3-Persona Stress-Test Summary
| Persona | Verdict | Guardrail Holding It Together |
| :--- | :--- | :--- |
| **Tiny 1-file CLI tool** | `PASS_WITH_CONDITIONS` | `tiny` profile bypasses full intake/Dual-Deck/pitches (0–2 q, 0 LLM tokens, `AGENTS.md <= 60–80` lines). |
| **Multi-agent software app** | `PASS` | `OpenSpec` deltas, hard root caps, `<=300`-line PR cap, exit-`0` smoke receipt, explicit non-sandbox warning. |
| **Physical+digital venture** | `PASS_WITH_CONDITIONS` | `.move/dual-deck.md` bridges Drive/legal/physical ops; Pre-Revenue Cutline + external Hold Gates prevent premature code. |

---

## 5. Known Open Caveats (Carry Into Gate 2)
1. **True Cross-Family Review Pending:** Stage 3 Critic (`del_8c63c47a`) ran on `gemini-3.5-flash-lite` (same Gemini family) because Oracle `qwen3:30b-a3b` hit HTTP 524 and local `qwen3:8b` timed out in `<think>`. Run a **fresh non-Gemini** review at Gate 2 / Gate 4 (e.g., `qwen3:8b` with `think: false` or Hermes/Codex peer).
2. **Existing `OI-project-and-business-onboarding` Reconciliation:** Decide at Gate 1 whether this supersedes `OI-project-and-business-onboarding` (updating that tracker item) or spawns a clean sibling `OI-onboarding-holon`.
3. **Reuse of `scripts/provision_workspace.py`:** Gate-2 Blueprint should extend/wrap the existing `provision_workspace.py` & Sync-Tower descriptor contract instead of rewriting working plumbing.

---

## 6. Gate-1 Decision Requested
1. **Approve Gate 1 → Enter C.O.R.E. Phase 2 (`ORGANIZE`)** *(Recommended — draft Gate-2 Blueprint reusing `provision_workspace.py` + thin hybrid kernel first, superseding `OI-project-and-business-onboarding`)*
2. **Revise Concept / Run Another Research Pass** *(specify which area to deepen — e.g., cross-repo orchestration, secret scanning, or `notebooklm` follow-up queries)*
3. **Park in S.E.E.D. / Pause for Next Session** *(Reference Library & all Stage 1–3 artifacts are safely persisted on disk)*
4. **Help me understand** *(plain-language snapshot before deciding)*
