---
artifact_id: BASELINE-SCORE-2026-12-26
plan_id: PLAN-zero-waste-system-audit-and-heal
phase: "Phase 0 — Baseline Inventory & System Evaluation (Before)"
evaluated_at: "2026-12-26"
anchored_sha: "75bbf2f"
audit_branch: "audit/system-realign-2026-12"
privacy_tier: "tier-0-public"
feature_freeze: true
evaluator: "cap-system-evaluator (read-only baseline + fresh 007 research subagent)"
total_score: 34
max_score: 50
verdict: "WARN"
---

# Phase 0 Baseline Evaluation ("Before") — MOVE Zero-Waste System Audit

> **Core Deliverable Status:** Architecture, contract verification, and holon lifecycle smoke tests are all **working (`PASS`)**; `main` remains untouched at `75bbf2f` with remote push held and Sync-Tower refactoring Gate 2 parked.  
> **Audit Branch:** `audit/system-realign-2026-12` (branched cleanly from `75bbf2f`; 14 modified + 104 untracked entries preserved in working tree, zero data lost).

---

## 1. 5-Dimension Before Scorecard (`34 / 50` — `WARN`)

| # | Dimension | Score | Status | Evidence & Deductions |
| :--- | :--- | :---: | :---: | :--- |
| 1 | **Skill / Role Clarity** | `8 / 10` | `PASS` | 52/52 capabilities active and in exact parity between `capabilities/skills/` and `.agents/skills/`. **-2:** 25/52 `SKILL.md` frontmatter descriptions exceed 250 chars (worst: `system-naming` at 790 chars); `current-state.yaml` references obsolete `cap-devops` instead of `cap-deployment-operations` / `cap-devops-pod`. |
| 2 | **Role Handoff & Proportionality Integrity** | `6 / 10` | `WARN` | Zero Independent Implementation Review violations (`dec06_violations: []`), 72 quarantine seals and 59 receipts present. **-4:** 4 pending quarantine seals (`S-079`..`S-082`), 4 closure gaps lacking linked receipts, 4 stale leases, `OI-cross-session-awareness` lists `reviewer_session_id: "/root/remediation_verifier"`, and `OI-hermes-harvest-and-reinstall` points `receipt_ref` to `workbench/inbox/...`. |
| 3 | **Deterministic Script Check Governance & Security** | `7 / 10` | `WARN` | `verify_move_contracts.py --strict` PASSED (`exit 0`); `config/routing.yaml` absent; zero `personal-intelligence` dependency; `seed-pipeline` `ruff` clean (`0` issues). **-3:** `compile_mission_control.py --verify` FAILED (`exit 1`, 6 ledger mismatches); `C:\src\move` `ruff` has 43 issues (1 `F821` undefined name `tool` + 1 `E902` invalid UTF-8); `mcp-delegation-router` has 2 `ruff` issues; 4 prunable stale detached worktrees in `C:\src\move`. |
| 4 | **Onboarding & Docs Readiness** | `5 / 10` | `WARN` | All 6/6 canonical entrypoints exist and are readable; `007` Cold-Boot Navigation Test verdict is `WARN`. **-5:** `current-state.yaml` vs. `mission-control-snapshot.json` drift (6 ledger conflicts, stale `as_of_checkpoint` / `active_blueprint`), `wip_summary` undercounts 45/46 items, stale capability count (`41` vs `52`) & version (`2.2.0` vs `2.1.0`), stale script names (`mc_handoff.py`, `docs_staleness.py`), and `README.md` maps `ROADMAP.md` as `(M10–M12)`. |
| 5 | **External & Adapter Readiness** | `8 / 10` | `PASS` | `test_holon_lifecycle_smoke.py` PASSED (`1 test in 4.631s`); `mcp-delegation-router`, `seed-pipeline`, `move-infra`, and `opusmorph` are clean git repos (`0` dirty/untracked). **-2:** `mcp-delegation-router` has 2 minor `ruff` issues; on-disk MCP tool schema surface is very large (`398` tools / `~258,136` est. tokens). |
| | **TOTAL ("Before")** | **`34 / 50`** | **`WARN`** | Solid architecture & contract foundation; primary debt is continuity drift, prompt/schema bloat, and lint hygiene. |

---

## 2. In-Scope Repo Inventory & Privacy Tiers

| Repo / Path | Privacy Tier | Git Branch & HEAD | Dirty (Mod / Untracked) | Ahead / Behind | Worktrees |
| :--- | :--- | :--- | :---: | :---: | :---: |
| `C:\src\move` | `tier-0-public` | `main` → `audit/system-realign-2026-12` (`75bbf2f`) | `14` mod / `104` untracked | `0` behind / `17` ahead | 1 active + **4 prunable stale detached** (`HEAD 9d39496`) |
| `C:\src\mcp-delegation-router` | `tier-0-public` | `master` (`03532b2`) | `0` / `0` | no upstream | 1 |
| `C:\src\seed-pipeline` | `tier-0-public` | `main` (`8983af6`) | `0` / `0` | no upstream | 1 |
| `C:\src\organizations\move-infra` | `tier-1-org-private` | `main` (`0379e65`) | `0` / `0` | no upstream | 1 |
| `C:\src\organizations\opusmorph` | `tier-1-org-private` | `main` (`76186bf`) | `0` / `0` | no upstream | 1 |
| `C:\src\users\ivan-bezich` | `tier-1-personal-private` | `master` (`a1a5e55`) | `1` mod / `29` untracked | no upstream | 1 |
| `C:\src\seed-vault` | `private-vault` | `main` (`0544b47`) | `2` mod / `1` untracked | no upstream | 1 |
| `C:\src\move-archive` | Read-only archive | Not a git repo | N/A | N/A | N/A |

**Important Privacy Upgrade vs. Plan Assumption:** Both `move-infra` and `opusmorph` confirmed `isolation_tier: tier-1-org-private` in their `workspace.yaml`, so both must stay **local-only** (deterministic scripts + Local Ollama only) — never routed to external free APIs or remote endpoints.

---

## 3. Exact Always-On Token-Tax Baseline (`est_tokens ≈ chars / 4`)

### Core MOVE Common Files
| File | Bytes | Chars | Lines | Est. Tokens |
| :--- | ---: | ---: | ---: | ---: |
| `AGENTS.md` | 14,629 | 14,532 | 57 | **~3,633** |
| `README.md` | 6,175 | 6,129 | 71 | **~1,532** |
| `capabilities/registry.yaml` (52 active) | 9,394 | 9,126 | 268 | **~2,282** |
| `config/delegation-scopes.yaml` | 2,719 | 2,719 | 70 | **~680** |
| `continuity/current-state.yaml` | 31,284 | 31,105 | 176 | **~7,776** |
| `continuity/pickup.yaml` | 16,056 | 16,052 | 242 | **~4,013** |
| `continuity/views/mission-control-snapshot.json` | 113,107 | 113,107 | 2,365 | **~28,277** |

### Skills Surface (`capabilities/skills` ↔ `.agents/skills`, 52 skills, exact parity)
- **Total body size:** `330,094` chars (`~82,524` est. tokens across all 52 `SKILL.md` files).
- **Total frontmatter `description` size:** `12,283` chars (`~3,071` est. tokens loaded into harness skill index).
- **Descriptions > 250 chars:** **25 / 52** skills (`system-naming`: 790, `lifecycle-gate-router`: 448, `implementation-guard`: 420, `scriba`: 393, `folio`: 373, `session-reconcile-sync`: 350, `security-audit`: 346, `execution-blueprint-planner`: 343, `help-me-understand`: 334, `learn`: 324, ...).
- **Top 5 largest `SKILL.md` files:** `grounded-citations` (15,037 chars / ~3,759 tok), `davinci` (14,360 / ~3,590), `lifecycle-gate-router` (13,538 / ~3,384), `implementation-guard` (10,981 / ~2,745), `test-driven-development` (10,575 / ~2,644).

### Installed Plugins & MCP Schema Surface
- **Installed plugins:** 23 plugins (`156` skills; `7` rule files totaling `26,063` chars / `~6,515` est. tokens — largest: `google-cloud-developer` with `14,120` chars / `~3,530` tok).
- **MCP tool schemas on disk:** **398 tools**, `1,032,542` bytes (**`~258,136` est. tokens** across 27 MCP servers). Largest contributors:
  - `notion_notion`: 65 tools (`~47,089` tok)
  - `cua-driver`: 63 tools (`~39,000` tok)
  - `data-agent-kit-plugin_*` (13 servers combined): 153 tools (`~143,140` tok)
  - `chrome-devtools`: 38 tools (`~8,974` tok)
  - `cloudflare_cloudflare`: 8 tools (`~5,106` tok)

---

## 4. `ruff` & Deterministic Script Checks

- **`C:\src\move` `ruff check`:** `exit 1` (**43 issues** across 69+ `.py` files):
  - `10` `F401` unused-import, `8` `F541` f-string-missing-placeholders, `7` `F841` unused-variable, `6` `E741` ambiguous-variable-name, `4` `E701`, `3` `E731`, `2` `E402`, `1` `E401`
  - **1 `F821` undefined-name:** `capabilities/skills/security-audit/delegate/omp-source.py:91:2` (`@tool`)
  - **1 `E902` invalid UTF-8:** `workbench/active/oi_governance_plain_language_test_draft.py:1:1`
- **`C:\src\mcp-delegation-router` `ruff check`:** `exit 1` (2 issues in `tests/test_mcp_router.py`: `F401` `atomic_json_update`, `E741` `l`)
- **`C:\src\seed-pipeline` `ruff check`:** `exit 0` (`CLEAN`, 0 issues)
- **`verify_move_contracts.py --strict`:** `exit 0` (`PASS`)
- **`compile_mission_control.py --verify`:** `exit 1` (`FAIL` — ledger mismatch on `OI-documentation-system`, `OI-future-repos`, `OI-gdrive-concept-intake-audit`, `OI-legacy-porting`, `OI-overnight-worker-protocol`, `OI-pr-ai-bus`)
- **`test_holon_lifecycle_smoke.py`:** `exit 0` (`PASS`, 1 test in `4.631s`)
- **Quarantine seals / receipts:** `72` quarantine `.json` seals (`4` pending harvest: `S-079`..`S-082`), `59` `RECEIPT_*.md` files.

---

## 5. `007` Cold-Boot Navigation Test Summary

- **Executor:** Fresh read-only `research` subagent (zero prior conversation context).
- **Verdict:** **`WARN`**
- **Entrypoints checked:** `6 / 6` present and readable (`README.md`, `MOVE_2_1_HOLONIC_ARCHITECTURE.md`, `ROADMAP.md`, `current-state.yaml`, `mission-control-snapshot.json`, `registry.yaml`).
- **Key cold-boot findings (ranked):**
  - **P1:** 6 ledger conflicts between `current-state.yaml` and `mission-control-snapshot.json`.
  - **P1:** 4 closure gaps (`OI-governance-plain-language-naming`, `OI-multiharness-protocol`, `OI-participant-onboarding`, `OI-topic-handoff-pilot`), 4 stale leases, and 4 pending harvest seals (`S-079`..`S-082`).
  - **P2:** `wip_summary` undercounts 45/46 items in snapshot; stale capability count (`41` vs `52`) & version (`2.2.0` vs `2.1.0`); stale references (`cap-devops`, `mc_handoff.py`, `docs_staleness.py`).
  - **P2:** Closed items carrying stale `open_questions` (`OI-move-infra-layer0`, `OI-sync-tower-dual-deck-alignment`, `OI-automated-deployment-gate`, `OI-a2a-acp-inter-agent-protocol`).
