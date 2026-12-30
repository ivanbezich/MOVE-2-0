# System Audit, Optimization & Self-Heal Playbook (`cap-ai-systems-engineer`)

> **Origin:** Distilled from `S-082`/`S-083` (`PLAN_zero_waste_system_audit_and_heal.md`, `34/50 -> 43/50`, `AGENTS.md` `-64.6%`, 25 `SKILL.md` descriptions trimmed `<=250` chars, 6 ledger mismatches reconciled, 4 stale worktrees pruned) + `S-110` GALILEO 6-line research + Principal critique.  
> **Scoping Law ("Skeleton & Organs"):** Audit **live load-bearing paths only** — contracts, governance, always-on rules, active skills, core scripts, and live runtime manifests. **Never** waste tokens rewriting cold handoffs, archives, scratch outputs, or cosmetic formatting (*"not the cut hair and nails, nor the excrement"*).  
> **Privacy Tier:** `tier-0-public` (for `tier-1-*` / `private-vault` targets, strictly deterministic scripts + local Ollama only).  
> **Cadence:** Periodic / high-leverage (milestone boundary, token-budget drift, shelfware/integrity concern, or quarterly) — **not** an everyday task.

---

## 1. Ownership & Triggers

| Role | Responsibility | Boundary |
| :--- | :--- | :--- |
| **`cap-ai-systems-engineer`** | Leads diagnosis across the 12 optimization/audit lenses below; drafts surgical patch specs, verification commands & top-3 park-only evolution proposals | Strictly advisory & atomic; never edits code/docs, mutates branches, or dispatches workers directly |
| **`cap-system-evaluator`** | Runs **Phase 0 ("Before")** & **Phase 4 ("After")** 5D Scorecard (`0–50`), Cold-Boot Continuation Test, and Live Role-Handoff Dry Run | Independent scorer; never edits the system it scores |
| **`cap-davinci`** | Coordinates cross-repo execution, parallel delegation, isolated `audit/*` branch staging (after approval), and merge gate | Halts at the 5 Red Lines (no merge to `main`, push, delete, or `profile/` write without Ivan) |
| **`cap-scriba`** | Verifies Git SoT truth, contract gates, and commit/PR hygiene | No remote ops on `private-vault` repos |
| **`cap-security-audit`** | Runs Lens 13 (secrets, permissions, trust boundaries, dependency exposure, prompt-injection guards) | Strictly advisory; proposes findings & remediations (staged by `cap-davinci`/builder after approval); never touches live secrets |

**Triggers:**
- Milestone boundary (e.g., every 2–3 major milestones) or quarterly reset
- Always-on prompt surface drift (`AGENTS.md`, `SKILL.md` frontmatter, or MCP schemas growing noticeably)
- Suspected shelfware / orphaned skills, repeated agent mis-routing, or creeping runtime latency
- Principal request (*"run a whole-system audit / realignment"*)

---

## 2. The 13 Audit & Optimization Lenses

Use all 13 on a **Full Periodic Audit**; select a subset for a **Targeted Audit**. Apply the **Skeleton & Organs** filter to every lens.

### Part A — AI OS & Engineering Optimization (GALILEO Research Baseline)
1. **Context Engineering & Prompt Caching** — Audit always-on byte/token tax (`AGENTS.md`, `SKILL.md` frontmatter `description <= 250` chars enforced by `verify_move_contracts.py --strict`, MCP tool schemas). Enforce a **3-tier prefix layout**: immutable static rules/schemas (top, byte-identical for KV caching) → semi-static project/session (middle) → volatile history, RAG, tool outputs (tail). Flag dynamic timestamps/IDs leaking into cached prefixes and oversized tool outputs lacking head/tail caps.
2. **Progressive Disclosure & Memory Compaction** — Confirm heavy workflows live in `references/`, not always-on prompts. Check compaction triggers occur at safe semantic boundaries (keep rules + active state + last 3–5 turns; compact old logs; externalize durable facts; drop re-fetchable raw payloads). Confirm noisy exploration is isolated in short-lived subagents.
3. **Deterministic-First Kernel Separation** — Verify deterministic control planes (state machines, DAGs, validators, parsers) handle validation, routing, and math; reserve LLMs strictly for ambiguity, synthesis, and judgment. Look for repeated prose instructions that can become a 0-token script.
4. **Cost per Successful Task (`CpST`), Routing & `CLEAR` / `EDD`** — Optimize `CpST = sum(tokens + tool + retry compute) / successful_tasks`, not raw token price. Check `routing_telemetry.jsonl`: are 60–75% of bounded subtasks (triage, compression, extraction, formatting) routed to `local_owned`/`always_free`/`free`? Evaluate changes via `CLEAR` (Cost, Latency p50/p95, Efficacy, Assurance, Reliability) + `pass^k` consistency on a **Cost vs. Success Pareto frontier**.
5. **Classical Software Optimization (SRE + Profiling + DORA)** — Diagnose before patching: (a) **SRE Golden Signals** (p95/p99 latency, traffic, errors, saturation); (b) **white-box profiling** (`cProfile`, allocations, I/O, subprocess spawns); (c) **DORA safety rail** (if an optimization spikes Change Fail Rate or Lead Time, simplify the pipeline first).
6. **Evolutionary Architecture, Fitness Functions & Drift** — Enforce **dual-layer fitness functions**: *deterministic* AST/schema/contract gates (authority lives **outside** the model) + *agentic* rubric judges on **scoped diffs** (start advisory; promote to blocking only after calibration against human rulings). Watch both *structural drift* (boundary breaks, duplicates, stale blueprints) and *semantic drift* (passing checks while violating intent).

### Part B — MOVE Whole-System Realignment Tracks (Scoped)
7. **Hot-Path MD Readability for AI (Logic-Preserving Rewrite)** — Rank by `bytes × load frequency` and revise **only the top ~10–15 load-bearing `.md` files** (constitutional rules, core skills, active architecture). Never rewrite cold handoffs, archives, or logs. Optimize **signal-to-noise and unambiguous structure** (tables, short imperatives, upfront preconditions) — **not minimum line count**; keep concrete examples/edge cases that prevent retry loops (`CpST`), and skip trivial byte trims that only bust prompt caches. *Gate:* explicit rule/constraint diff (before vs. after) confirms zero dropped conditionals (`unless`, `only when`, `never`), thresholds, Red Lines, or approval gates.
8. **Contract-Driven Normalization** — Fix **only** drift that breaks schemas, validators, discoverability, or path truth (`governance/internal-naming.md`, `docs/catalog.yaml`, stale `apps/sync-tower/` vs. `apps/sync-tower-mvp/`). Skip cosmetic YAML key reordering or prose style churn unless a file is already being edited.
9. **Load-Bearing Dependency & Environment Health** — Audit **missing, broken, unused, shadowed, or dead-endpoint** dependencies across core Python (`.venv` / `pyproject.toml`), Node (`package.json` / lockfiles), cross-repo imports, MCP servers, and external CLIs. **Do not** chase harmless minor/major version bumps on working local tools.
10. **Skill Integrity, Logic & Rollout Audit (High-ROI Deep Inspection)** — Actually open active skills (not just invocation counts!) to protect system integrity:
    - **Logic & edge-case integrity:** check preconditions, contradictions, broken CLI flags/paths, missing Red Lines, and stale assumptions inside `SKILL.md` + `references/`.
    - **Rollout & parity:** confirm `capabilities/registry.yaml` ↔ `capabilities/skills/` ↔ harness mirrors (`.agents/skills/`, `.hermes/skills/`) match byte-for-byte (enforced by `verify_move_contracts.py --strict`), and that every skill is wired into live callers/triggers/routing hints (not lost after promotion).
    - **Overlap & clarity:** spot duplicate responsibilities or ambiguous trigger descriptions between sibling skills.
    - *(Never retire a rare guardrail skill like `masked-secret-handoff` solely because its raw invocation count is low.)*
11. **Script-Driven Repo Hygiene (0-Token First)** — Use **deterministic scripts** (`scripts/system_audit_preflight.py`, not LLMs) to classify untracked sprawl, stale/detached git worktrees, `.gitignore` drift, hook parity, and archive candidates. Enforce a **mandatory incoming-reference check** (`--check-refs <path>`) before moving any file (prevent archiving live plans/playbooks) and never move files while another writer session is active.
12. **Gaps & Evolution Opportunities (Park-Only, Top-3 Cap)** — Step back and surface simpler, faster, cheaper, or more standard ways to solve recurring problems. **Strictly park-only during an audit:** record at most the **top 3 ranked proposals** (`leverage vs. effort`) for future milestones. Zero speculative builds mid-audit.
13. **Security & Trust-Boundary Audit (`cap-security-audit`)** — Run source-first security checks across live boundaries: secret hygiene (`${VAR_NAME}` only, zero committed keys/tokens), `tier-1-*` / `private-vault` isolation & remote bans, untrusted-input guards (`OWASP ASI01` on Drive/AI Bus/WhatsApp/web inputs), MCP/tool permission scoping, hook bypass checks, and critical/high CVEs in exposed dependencies.

---

## 3. Repeatable 5-Phase Execution Runbook

> **Safety posture:** Feature freeze during the audit (no speculative new components). Stage all edits on an **isolated git branch/worktree** (`audit/system-realign-YYYY-MM`). Zero private data leaves local.

| Phase | Scope & Lenses | Cheapest Capable Compute | Exit Gate / Artifact |
| :--- | :--- | :--- | :--- |
| **Phase 0 — Baseline & "Before" Score** | Run `py -3 -B scripts/system_audit_preflight.py --root . --timings` (always-on token tax, skill mirror parity, hygiene, runtime timings); record dirty + committed state; run baseline **`cap-system-evaluator`** (5D Scorecard, Cold-Boot test, Role-Handoff dry run) + optional Promptfoo regression suite (`config/evals/behavior-regression-v1/README.md`, 18 prompts, zero-telemetry); create isolated audit branch *(via `cap-davinci` / authorized builder)*. | Deterministic scripts (`0` tokens) + `ruff` + `cap-system-evaluator` | `BASELINE_SCORE_YYYY-MM-DD.md`, token-tax table, runtime timing baseline, audit branch created |
| **Phase 1 — Tokenomics, Caching & MD Optimization** | Apply Lenses 1, 2, 7: trim always-on bloat, lock static cache prefixes, cap tool outputs, and run logic-preserving AI-readability passes on bloated `.md` files (starting with highest-traffic files so Phases 2–3 cost less); edits staged *(via `cap-davinci` / authorized builder)*. | `local_owned` / `always_free` / `free` (public only); `local_only` / ZDR for `tier-1-*` | Before/after token-tax delta table + semantic-preservation diff check on rewritten `.md` files |
| **Phase 2 — Core Structural, Skill & Security Audit** | Apply Lenses 3–6, 8–10, 12–13: build a **cross-repo** reference graph (`0` tokens); run a **5-file pilot spike** before scaling delegation; deep-inspect active skills for broken logic/missing guardrails/rollout parity; run `cap-security-audit`; check load-bearing deps & contract normalization; profile runtime hotspots; park **top 3** evolution proposals. `cap-ai-systems-engineer` emits surgical patch specs; `cap-davinci` / authorized builder stages approved patches on the audit branch. | Cross-repo AST/regex (`0` tokens) → `cap-davinci` delegates via active-harness supply (`local_owned`/`always_free`/`free` for public; `local_only`/ZDR for private) → Lead synthesis | Skill-integrity & security report, contradiction/dep ledger, top-3 evolution proposals, staged patch diff + unit tests |
| **Phase 3 — Scripted Repo Hygiene** | Apply Lens 11 via **0-token deterministic scripts** (untracked classifier + incoming-reference check before any move) with zero concurrent writer sessions. Classify into a reversible move/archive manifest (no deletes), staged on audit branch *(via `cap-davinci` / authorized builder)*. | Deterministic scripts (`0` tokens) + optional offline cooldown queue | Reversible move/archive manifest staged on audit branch |
| **Phase 4 — Re-Evaluation ("After") & Merge Gate** | Re-run **`cap-system-evaluator`** (Before/After 5D Scorecard, Cold-Boot, Role-Handoff) + optional Promptfoo regression diff (`config/evals/behavior-regression-v1/README.md`), full test suite, `verify_move_contracts.py --strict`, `compile_mission_control.py --verify`, and runtime timing re-check. Present **consolidated migration packet** to Ivan. | Deterministic checks + fresh-context `cap-system-evaluator` / Independent Review | Measurable Before/After delta + Ivan Red-Line merge decision |

### Stop Rule / Exit Criteria (Prevent Audit Sprawl)
A Full Periodic Audit **stops and merges/closes** as soon as:
1. Phase 0 & Phase 4 `cap-system-evaluator` scorecards are recorded (`After >= Before`, zero regressions on security or contract gates).
2. All `P0`/`P1` defects (broken skill logic, security/privacy boundary gaps, failing deps, broken runtime paths) are patched and tested on the audit branch.
3. Remaining items are explicitly parked (`<=3` evolution proposals + deferred hygiene manifest) — **never** keep digging endlessly inside the same audit branch.

---

## 4. Reference Runtime Baseline (`S-110`, `main @ 7524ccc`)

Compare future Phase 0/4 runs against these observed cold timings (Windows, single run):

| Target | `S-110` Timing | Status | Note |
| :--- | ---: | :--- | :--- |
| `GET http://127.0.0.1:8787/` | `23 ms` | OK | Static dist |
| `session_banner.py --harness antigravity` | `215 ms` | OK | Read-only |
| `compile_mission_control.py --dashboard --top 5` | `444 ms` | OK | Read-only |
| `GET http://127.0.0.1:8787/api/health` | `628 ms` | **Watch** | Slow for a health probe; target `<50 ms` |
| `compile_mission_control.py --format all --verify` | `1,957 ms` | Watch | Moderate |
| `ai_bus.py intake-check` *(TTL cached)* | `2,686 ms` | **Watch** | Slow for a cached peek |
| `verify_move_contracts.py --root . --strict` | `9,037 ms` | **Hotspot** | Runs on closeouts & CI |

---

## 5. Known Gotchas & Guardrails

- **Multi-repo false positives:** Never flag a script, skill, or function as `DEAD` from a single-repo scan; scan all sibling repos in scope together.
- **Logic-preserving `.md` edits:** Never delete conditions, thresholds, Red Lines, or approval gates while tightening prose. Diff old vs. new rules explicitly.
- **Dirty tree capture:** Record committed, staged, unstaged, and untracked files *before* branching.
- **Sticky workers:** Avoid mid-worker model switching (breaks prompt caches); switch only at batch/task seams.
- **Privacy isolation:** `users\ivan-bezich`, `seed-vault`, and any non-public org workspace **never** touch external free APIs or remote endpoints.
- **Authority outside the model:** Contract checks, fitness functions, and merge gates remain external and deterministic; the audited system never approves its own merge.
