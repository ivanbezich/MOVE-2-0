---
plan_id: PLAN-zero-waste-system-audit-and-heal
title: "MOVE Zero-Waste System Audit, Self-Patch & Heal (Recorded Repeatable Process)"
status: LOCKED_PHASE_0_READY
created_at: "2026-12-26"
anchored_sha: "75bbf2f"
privacy_tier: "tier-0-public"
feature_freeze: true
owner: "ivan-bezich"
coordinator: "davinci"
supporting_leads:
  - "cap-system-evaluator"
  - "cap-galileo"
  - "cap-ai-systems-engineer"
  - "cap-devops-pod"
---

# MOVE Zero-Waste System Audit, Self-Patch & Heal

> **Status:** Locked by Ivan on 2026-12-26. Feature freeze active (no new components built until audit & heal closes).  
> **Missing Piece Identified:** Explicit `cap-system-evaluator` **Before/After Scorecard** + **007 Cold-Boot Navigation Test** + **Live Role-Handoff Dry Run** wired into Phase 0 (baseline) and Phase 4 (verification & merge gate).  
> **Safety Posture:** All fixes and cleanups are staged on an **isolated git branch/worktree** (`audit/system-realign-2026-12`), tested thoroughly, and reviewed before any merge to `main`. Zero private data leaves local.

---

## 1. Repo Scope & Privacy Boundaries (`C:\src\`)

| Repo / Path | Privacy Tier | Allowed Compute Tier |
| :--- | :--- | :--- |
| `C:\src\move` | `tier-0-public` | Deterministic scripts + Local Ollama + Oracle Always Free ARM64 + Free API pool / Hermes |
| `C:\src\mcp-delegation-router` | `tier-0-public` | Deterministic scripts + Local Ollama + Oracle Always Free ARM64 + Free API pool / Hermes |
| `C:\src\seed-pipeline` | `tier-0-public` (verify descriptor first) | Deterministic scripts + Local Ollama + Oracle Always Free ARM64 + Free API pool / Hermes |
| `C:\src\organizations\{move-infra,opusmorph}` | Verify descriptor first | Local-only until descriptor confirms `tier-0-public` |
| `C:\src\users\ivan-bezich` | `tier-1-personal-private` | **Strictly deterministic scripts + Local Ollama only** |
| `C:\src\seed-vault` | `private-vault` | **Strictly deterministic scripts + Local Ollama only** |
| `C:\src\move-archive` | Read-only archive | Skip unless cross-checked read-only |

---

## 2. Live Verified Compute Supply (as of 2026-12-26)

- **Local Ollama (`http://127.0.0.1:11434`):** ONLINE (`qwen3:4b`, `qwen3-research:4b`, `qwen3:8b`, `qwen3:14b`, `qwen3-hermes:8b`, `gemma4:e4b`, `gemma4-compress:latest`, `deepseek-r1:14b`).
- **Oracle Always Free ARM64 (`https://oracle.opusmorph.com`):** ONLINE (`qwen3:30b-a3b`, `qwen3:8b`, `qwen3:4b`).
- **Kaggle GPU burst (`https://kaggle.opusmorph.com`):** OFFLINE (Cloudflare Error 1033 — excluded unless back online).
- **Hermes CLI (`C:\Users\Ivan\AppData\Local\hermes\bin\hermes.exe`) & `mcp-delegation-router`:** Available for public-tier delegation.
- **Installed local audit tools:** `ruff`, `pyflakes`, `pytest` (`vulture`, `deptry`, `lychee` not installed).

---

## 3. Repeatable 5-Phase Self-Patch & Heal Process

| Phase | Purpose | Compute Tier (Cheapest Capable) | Exit Gate / Artifact |
| :--- | :--- | :--- | :--- |
| **Phase 0 — Baseline Inventory & System Evaluation ("Before")** | Snapshot committed + dirty state across all in-scope repos; measure exact always-on token tax (`AGENTS.md`, `registry.yaml`, top `SKILL.md`s, MCP/plugin surface); run `ruff` across Python repos; run **baseline `cap-system-evaluator`** (5-Dimension Scorecard, 007 Cold-Boot Navigation Test, Live Role-Handoff Dry Run); record 4 prunable stale detached worktrees in `C:\src\move`; create isolated audit branch/worktree. | Deterministic scripts (`0` tokens) + `ruff` + `cap-system-evaluator` | `BASELINE_SCORE_YYYY-MM-DD.md` + `INVENTORY_cross_repo.json` + exact token-tax table + audit branch created |
| **Phase 1 — Tokenomics & Resource Waste (#1 Priority)** | Rank biggest token leaks: always-on prompt bloat (`AGENTS.md`, `SKILL.md` frontmatter >250 chars, MCP tool schemas), redundant reads, cache-switching breaks, and paid-vs-local leakage. Apply **immediate quick-win trims** on the audit branch so Phases 2–3 run even cheaper. | Local Ollama / Oracle / Hermes + free pool (public only) | Token-tax delta table (before vs. projected after) + quick-win patches staged on audit branch |
| **Phase 2 — Shelfware, Dead Loops & Logical Flow Flaws (#2 Core)** | Build a **cross-repo** reference graph (`0` tokens) spanning all in-scope repos together to avoid sibling false positives. Run a **5-file pilot spike** first to verify free-endpoint/Hermes quality & zero leakage. Classify every file: `ACTIVE` / `PARTIAL` / `SHELFWARE` / `DUPLICATE` / `CONTRADICTORY` / `DEAD`. Map circular/redundant rule loops and governance-vs-script-vs-skill-vs-schema contradictions. Stage surgical self-patches on audit branch (whitelist dynamic hooks; never delete <100% confidence hits). | Cross-repo AST/regex graph (`0` tokens) → Oracle `qwen3:30b-a3b` / Hermes + free pool (public) / local `qwen3:14b` (private) → Lead synthesis | Full classification ledger + contradiction/loop report + staged patch diff + unit/regression tests |
| **Phase 3 — Repo Clutter & Folder Normalization (#3 Last / Overnight)** | Decoupled cooldown batch classifying misplaced files, untracked staging sprawl, stale worktrees, and deprecated artifacts into a reversible move/archive manifest (no deletes). | Offline cooldown queue (`run-cooldown-jobs.ps1` / `-Oracle` / Hermes local) | Reversible move/archive manifest staged on audit branch |
| **Phase 4 — Re-Evaluation ("After"), Tests & Merge Gate** | Re-run **`cap-system-evaluator`** (Before/After 5-Dimension Scorecard, 007 Cold-Boot Navigation Test, Live Role-Handoff Dry Run), full automated test suite, `verify_move_contracts.py --strict`, `deployment_gate.py --mode gate3`, and cross-repo interoperability smoke checks. Present **consolidated migration packet** to Ivan (Red Line). Nothing merges to `main` or deletes without explicit approval. | Deterministic checks + fresh-context `cap-system-evaluator` & Independent Implementation Review | Before/After Scorecard showing measurable improvement + Ivan merge decision |

---

## 4. Operationalization (Becoming a Recorded MOVE Self-Heal Loop)
Once the first run proves itself, distill this blueprint into a reusable, repeatable MOVE operational playbook (e.g., periodic self-patch & heal cycle triggered on milestone boundaries, token-budget drift, or shelfware buildup) — **without** building new components during the current feature freeze.

## 5. Known Gotchas & Guardrails
- **Dirty `main`:** `C:\src\move` currently has ~100+ untracked/modified files on `main` (and 17 unpushed commits). Phase 0 must record both committed and uncommitted files before branching.
- **Cache-switching penalty:** Keep model choice sticky per worker; switch only at natural seams (batch scripts, Hermes jobs, isolated sub-tasks).
- **Multi-repo false positives:** Never flag a script/function as `DEAD` from a single-repo scan.
- **Privacy isolation:** `seed-vault`, `users\ivan-bezich`, and any non-public org workspace NEVER touch external free APIs or remote endpoints.
- **Holds preserved:** Remote `git push` remains held; `OI-sync-tower-refactoring` Gate 2 remains parked.
