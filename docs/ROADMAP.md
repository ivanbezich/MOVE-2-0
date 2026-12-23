---
version: "2.2.0"
status: "Canonical"
privacy_tier: "tier-0-public"
dependencies: "zero personal-intelligence dependency"
---

# MOVE 2.1 (`M10`–`M12`, CLOSED) & MOVE 2.2 ("From Engine to True AI OS", `M13`–`M15`)

> **Canonical Git SoT:** `docs/ROADMAP.md`  
> **Architecture Baseline:** `docs/architecture/MOVE_2_1_HOLONIC_ARCHITECTURE.md` (`v2.1.0` → `v2.1.1`)  
> **Guiding Principle:** *Remove friction first, automate guardrails second, scale to real ventures third — zero vendor lock-in (`009`).*

---

## 1. North Star & Version Discipline

MOVE 2.1 is an **AI factory and converged middleware hub** that builds (`Milestone 1: BOOTSTRAP`) and hands off (`Milestone 2: ONGOING`) isolated `user`, `project`, and `organization` holons without micromanaging daily operations or drowning the Principal in gate paperwork.

- **Why `MOVE 2.1` (not `2.2` yet):** Roughly 60% of MOVE 2.1 is already live (`mc_storage.py` WAL/locks, `mc_transition.py` CAS/leases, `mc_ranker.py`, Dual-Lens Visual Cockpit `apps/visualizer/`, `davinci` 5 Red Lines, `subsystem-manager`, `galileo` v2.1). Milestones `M10` and `M11` reconcile the remaining 40% still stuck on `2.0` macro-gate ceremony before `M12` onboards live ventures. `MOVE 2.2` is reserved for post-`M12` learnings from production holons.

---

## 2. Two Execution Modes: Fast-Track vs. Governed

Governance ceremony scales strictly with **blast radius and reversibility**:

| Dimension | **`fast-track` Mode** *(Patch / Minor Improvement)* | **`governed` Mode** *(Standard MOVE 2.1)* |
| :--- | :--- | :--- |
| **Use For** | Bugfixes, skill/doc refinements, CLI/dashboard/UI polish, test fixes, backlog/state cleanup | New capabilities or holons, schema/IPC changes, cross-repo work, architectural shifts |
| **Eligibility** | **0 of 5 Red Lines crossed**, localized & reversible (`<= 5` files), no breaking schema or `LAW-*` changes | Anything larger, cross-cutting, irreversible, or approaching a Red Line |
| **Ceremony Skipped** | No `COREspark`/`COREpulse` blueprint, no separate `DEC-06` reviewer session, no prose `RECEIPT_*.md` | Full 5-Red-Lines autonomous loop + fresh-context `DEC-06` review |
| **Mandatory Safety Floor** | 1. **5 Red Lines remain hard stops**<br>2. **`R0` checks pass** (`verify_move_contracts.py` + unit tests)<br>3. **`fast-track:` commit + `R0` Session Exit-Seal** (`start_sha..end_sha`) | Gate-2 Blueprint + `R0` suite + fresh `DEC-06` verification + Gate-4 Principal closure (`LAW-01`) |
| **Auto-Escalation** | Promotes to `governed` immediately if scope exceeds 5 files, breaks a schema, or touches a Red Line | Escalates on 2 consecutive failed fix attempts (`LAW-04`) |

---

## 3. Harness-Agnostic Workload & Quota Orchestration (`009` & `P-02`)

MOVE prescribes **zero model names, vendor SDKs, or `config/routing.yaml`**. Instead, every work item and blueprint slice declares vendor-neutral **`execution_hints`** (`config/schema/work-item.schema.json`) so the Principal and active harness (`antigravity`, `hermes`, `codex`, local/tunneled inference, etc.) conserve scarce frontier quota:

| `execution_hints.strength` | Target Share | Workload Profile | Typical Harness Mapping *(User/Harness Owned)* |
| :--- | :---: | :--- | :--- |
| **`r0_deterministic`** | ~20% | State transitions, snapshot compilation, contract lints, git hooks, session init/seal | `$0` deterministic Python/CLI scripts (`0` LLM tokens) |
| **`light`** | ~30% | Doc/catalog syncs, log summarization, boilerplate/test scaffolding, Harvest pre-triage | Local small models, fast/lite cloud tiers, cooldown batch workers |
| **`standard`** | ~35% | Bounded `FABRICATE` slices executing against an approved Blueprint touchlist & `R0` tests | Mid-tier coding models across any harness or private tunneled GPU |
| **`deep`** | ~10% | Multi-file synthesis, `GALILEO` contradiction audits, fresh-context `DEC-06` code review | High-context reasoning tier or scheduled offline deep review |
| **`frontier`** | ~5% | Ambiguous architecture framing, Roadmap/Blueprint design, `LAW-04` 2-strike escalations | Top-tier reasoning model — **never wasted on routine edits** |

> **Rule of Thumb:** Spend `frontier` hours *once* to lock a sharp Blueprint with exact file touchlists and `R0` test commands, then execute 80%+ of the slices on `r0_deterministic`, `light`, and `standard` workers across whichever harness has quota.

---

## 4. Dual-Tracker & Visual Cockpit Model (`apps/visualizer/`)

All workspaces (`move-common`, `user`, `project`, `organization`) share one Git-tracked State Engine (`continuity/items/*.yaml` + `continuity/sprints/*.yaml`) projected through two operational lenses in both CLI (`project-dashboard`) and the **Holonic Cockpit** (`apps/visualizer/`):

1. **Operational Kanban (`Ops Lens`):** Continuous flow (`Backlog → Ready → In Progress → Review (HITL) → Blocked → Done`), **Gates Inbox** (`needs_ivan`), and **Quarantine / Drafts Inbox** (`pending_audit` session seals). Built for ongoing operations and Principal decisions without sprint overhead.
2. **Technical Scrumban (`Command Center`):** Pull-based engineering (`Sprint / Backlog → Queued (Ready) → Running → Tech & HITL Gate → Halted / Blocked → Committed (Done)`) with WIP limits, active session leases, `SPRINT-*` filtering, `milestone_id` grouping (`M10–M12`), and `fast-track | governed` + `strength` badges.

---

## 5. Three-Milestone Sequencing (`M10` → `M12`)

```mermaid
flowchart LR
    M10["M10: Unify 2.1, Fast-Track,<br/>Stage 3.5 Seal & Skill Prune<br/>(3-5x Velocity Unlock)"] --> M11["M11: Zero-Tax R0 Hooks,<br/>Cross-Holon IPC & Cockpit UI<br/>(Automated Integrity)"]
    M11 --> M12["M12: Real Holon Dogfooding<br/>& Layer-0 Substrate<br/>(Venture Production)"]
```

### Milestone `M10` — MOVE 2.1 Unification, Fast-Track, Quarantine Exit-Seal & Skill Consolidation *(CLOSED)*
*Receipt:* `continuity/receipts/RECEIPT_M10-move-2-1-unification.md`
*Goal:* Eliminate `2.0 vs 2.1` split-brain bureaucracy, drop session closeout to a 2-second `R0` seal, and cut skill bloat (`41 → 37` skills at M10 close; later M12/AI-Bus additions brought `capabilities/registry.yaml` to `41` active capabilities) so every subsequent milestone runs faster and cheaper.
- **Blueprint:** `docs/blueprints/BLUEPRINT_M10-move-2-1-unification.md`
- **Reconciled Backlog Covered:**
  - Closes/syncs `OI-skill-candidates-catalog` (already delivered in `S-006`; refreshes catalog parity).
  - Delivers the Proportionality Tiers & canon-freshness core of `OI-documentation-system`.
  - Clears stale `S-007` general hold in `continuity/pickup.yaml` and removes manual `open_items` dual-write drift in `continuity/current-state.yaml`.
  - Upgrades `mc_handoff.py` with **Stage 3.5 Session Exit-Seal** (`start_sha..end_sha` in `continuity/quarantine/<session-id>.json` + `workbench/inbox/` unconfirmed staging), decoupling closeout from async/batch `cap-harvest`.
  - Retires 4 duplicate `core-organize-{analyze,structure,plan,validate}` wrappers and upgrades `solution-architect`, `systems-analyst`, `system-evaluator`, `davinci`, and `galileo` to MOVE 2.1.
- **Exit Criteria:** `verify_move_contracts.py --root . --strict` passes at `v2.1.0`; `SPRINT-M10-unification.yaml` active; `<2s` `mc_handoff.py seal` verified by unit tests; registry consolidated to 37 clean skills at M10 close (`41` active post-M12/AI-Bus).

### Milestone `M11` — Zero-Tax `R0` Runtime Guardrails, Cross-Holon IPC & Cockpit Upgrades *(CLOSED)*
*Receipt:* `continuity/receipts/RECEIPT_M11-zero-tax-guardrails-ipc-cockpit.md`
*Goal:* Shift Red Lines 2, 3, and 4 from markdown reminders into `<2s` deterministic local checks, formalize cross-holon upgrade contracts, and wire Milestones + Quarantine into the Visual Cockpit.
- **Key Deliverables:**
  1. **Versioned `R0` Git Hooks (`scripts/install_git_hooks.py`):** Opt-in local `pre-commit` / `pre-push` hooks enforcing secret hygiene, `LAW-05` `private-vault` push bans, `profile/` approval tokens, and `<150`-line entry `SKILL.md` budgets.
  2. **Verifier Hardening:** Make `--strict` meaningful in `verify_move_contracts.py` and fix `capabilities/skills/security-audit/references/` directory layout.
  3. **Cross-Holon Versioning & IPC Schema:** Add `engine_version` compatibility check to `config/schema/workspace.schema.json` + `provision_workspace.py`, and add `config/schema/upgrade-request.schema.json` for `subsystem-manager` → `davinci` escalations.
  4. **Visual Cockpit & Launcher Polish (`apps/visualizer/`):** Add `scripts/start_visualizer.ps1` 1-command launcher, Milestone (`M10–M12`) progress header, `fast-track` & `execution_hints.strength` badges, and Quarantine `pending_audit` view in `DraftReviewPanel`.
  5. **Blocked-Item Resolution + Holon Smoke-Test:** Explicit keep-or-descope ruling on `OI-participant-onboarding` and `OI-topic-handoff-pilot`; automated temp-holon `Bootstrap → Ongoing → Upgrade` smoke test in `system-evaluator`.

### Milestone `M12` — Real Holon Dogfooding & Layer-0 Substrate *(CLOSED)*
*Receipt:* `continuity/receipts/RECEIPT_M12-real-holon-dogfooding-and-layer0.md`
*Goal:* Stop meta-OS iteration in isolation and run real personal, project, and organization holons on MOVE 2.1.
- **Reconciled Backlog Covered:**
  - `OI-future-repos` — Provision and bootstrap `opusmorph` and `mariangeles-bezich` sibling repositories under `subsystem-manager`.
  - `OI-pr-ai-bus` — Finalize Personal Holon creation and Soul inheritance rules (`LAW-06`).
  - `OI-move-infra-layer0` & `OI-devops-capability` — Shared private infrastructure substrate (`LAW-06` ruling) and `cap-devops` deployment/packaging specialist.

---

## 6. MOVE 2.2 — "From Engine to True AI OS" (`M13` → `M15`)

*Theme:* **Zero new governance bureaucracy.** Turn the working MOVE 2.1 OS kernel into a **live, multi-harness AI OS** where day-to-day ops and heavy engineering collaborate across harnesses (`Rule 009`), local/tunneled compute absorbs routine load, and `GALILEO` + `S.E.E.D.` operate on live inputs.

```mermaid
flowchart LR
    M13["M13: Cross-Harness<br/>Nervous System<br/>(Active Sprint)"] --> M14["M14: Living Sensory<br/>& Memory Layer"]
    M14 --> M15["M15: Dynamic Agent Foundry<br/>& Real Venture Mileage"]
```

### Milestone `M13` — Cross-Harness Nervous System *(Active Sprint: `SPRINT-M13-cross-harness-nervous-system`)*
*Goal:* Eliminate cross-harness CLI/PATH friction, ship a thin `009`-compliant cross-harness dispatch bridge, and unify demand-vs-supply resource register routing across harnesses.
- **`M13.1` — Cross-Harness CLI Parity & Hygiene (`DONE`, `e6dc20d`):** Added `MOVE_GDRIVE_BIN` override in `scripts/move_ai_bus.py` so every harness resolves the same verified `gdrive` CLI regardless of `PATH` order.
- **`M13.1b` — DAVINCI Bugfix & Context Hygiene (`DONE`, `032a19c` / `98c3a1d`, Fast-Track):** Honored `dec06_waiver` on `fast-track` closes in `scripts/mc_transition.py`, deduplicated wake-up reads and added a reference-selector table + `<=500`-token `S1_FACTS_LOCKED` handoff capsule in `capabilities/skills/davinci/SKILL.md`.
- **`M13.2` — Live Cross-Harness Dispatch Bridge (`DONE`, `0752628` — `OI-multiharness-protocol`):** Shipped `scripts/mc_dispatch.py` (local-first dispatch bridge + isolated worktrees + `Rule 009` compliant receipt collection).
- **`M13.3` — Demand-vs-Supply Resource Register & Dynamic Claim Routing (`P1-high`):**
  - *Supply Side (`DONE`, `810a550` / `69baf60`):* Upgraded `config/schema/resource-register.schema.json` and `scripts/resource_register.py` with `capabilities[]`, `quotas{}`, `plan`, `zdr_status`, and `--include-register` overlay.
  - *`M13.3b` — Deterministic Claim-Time Router (`DONE`, `9dfbe50`):* Added `scripts/mc_router.py` (`evaluate_claim_route`) + `mc_transition.py route` and `claim --resource-register --strict-route` matching `execution_hints` demand against live supply under `009`, `LAW-01`, and `LAW-06` (`5/5` `test_mc_router.py` + `24/24` `test_mission_control.py`).
  - *`M13.4` — Cloud Hermes Target: Oracle Cloud Free Tier + Oracle Ollama + Cloudflare Tunnel (`P1-high`):* Provision an Always Free ARM64 (Ampere A1) VM in `us-chicago-1` (2 OCPUs / 12 GB) running Linux Hermes, importing the local Hermes data dir (`skills/`, `plugins/`, `cron/`, `memories/`, `state/`, SQLite DBs, `config.yaml`) and pointing at the GitHub-pushed MOVE repo as workspace source of truth. Local Ollama on `127.0.0.1:11434` is primary; `https://oracle.opusmorph.com` is the designated Oracle Cloud fallback per AGENTS.md. Cloudflare Tunnel exposes A2A v1.0 + CLI endpoints inbound without open public ports. Secrets injected as `${VAR_NAME}` placeholders (never in image); idle-reclamation keepalive to avoid 7-day Always Free reclaim. $0 cost — `fast-track` eligible under Rule 11 (≤5 files, zero Red Lines).

### Milestone `M14` — Living Sensory & Memory Layer
*Goal:* Make knowledge and ideas flow into MOVE automatically instead of sitting in static folders.
- **`M14.1` — First Live `GALILEO` Drive Index:** Run `scripts/galileo_index.py` over `04_Reference_Library/` (`OI-gdrive-concept-intake-audit`) and triage pending Tier-0 AI Bus drops.
- **`M14.2` — Multi-Channel Intake Funnel (`SEED-003`) & Universal Provenance Stamps (`SEED-011`):** Unify messaging, Drive AI Bus drops, and local inbox notes into one daily triage loop with lightweight provenance headers.
- **`M14.2b` — Harvest Rule-Consolidation & Episodic Pruning:** Ensure `cap-harvest` consolidates/replaces rules and prunes stale episodic logs rather than appending unbounded rules that cause persona/memory drift.
- **`M14.3` — Living Docs `R0` Staleness Check (`OI-documentation-system` slim):** Deterministic `<2s` staleness check for canonical docs and skills without heavy documentation bureaucracy.

### Milestone `M15` — Dynamic Agent Foundry & Real Venture Mileage
*Goal:* Unlock dynamic multi-lens synthesis and prove the full AI OS loop on real ventures.
- **`M15.1` — Real Holon Ops Mileage:** Run `opusmorph` and `move-infra` in daily `Subsystem Manager` ops and complete one live `UPGRADE_REQUEST` round-trip back to MOVE Common.
- **`M15.2` — Council of Experts on Demand (`SEED-002`), GraSP Recovery & `S2b` Specialists:** Lean skill for parallel multi-lens review (Architect, Security, Operator, Critic), local graph-repair primitives (*Rebind / InsertPrereq / Bypass*), and `S2b` dynamic domain-specialist packets on high-stakes decisions.
- **`M15.3` — VULCAN Lite (`SEED-015`), A2A v1.0 Readiness & 7-Layer AI OS Benchmark (`OI-seven-layer-ai-os-concern`):** Structured agent/holon spawning, optional A2A Agent Card readiness where cross-machine discovery is needed, and evaluation against the 7-layer AI OS concern.

#### Re-Evaluated Priority Weights (`M13`–`M15`)
| Rank | Slice / Item | Weight | Appetite | Rationale |
| :---: | :--- | :--- | :---: | :--- |
| **1** | `M13.2` Harness Bridge (`OI-multiharness-protocol`) | `DONE` | `l` | Landed (`0752628`, `scripts/mc_dispatch.py`). |
| **2** | `M13.1b` DAVINCI Bugfix & Hygiene | `DONE` | `xs` | Merged (`032a19c` / `98c3a1d`); `dec06_waiver` + `SKILL.md` hygiene. |
| **3** | `M13.3b` Deterministic Claim Router | `DONE` | `s` | Landed (`9dfbe50`, `scripts/mc_router.py` + `mc_transition.py`). |
| **4** | `M14.1`–`M14.3` Living Memory & Staleness | `P2-medium` | `m` | Automates intake, Harvest consolidation, and `<2s` doc staleness checks. |
| **5** | `M15` Real Venture Mileage, Council & 7-Layer Eval | `P2-medium` (ops) / `P3-low` (eval) | `m` | Let live `opusmorph` / `move-infra` ops dictate new specialist skills. |
| **6** | Parked Tail (`OI-future-repos`, `OI-workspace-legacy-audit`, `OI-legacy-porting`, `OI-overnight-worker-protocol`, `OI-pr-ai-bus`) | `P3-low` | — | Zero dependency on MOVE 2.2 rollout; hold until real holon demand. |

---

## 7. Explicitly Parked Backlog Tail *(Do Not Pull Until Explicitly Authorized)*

To protect focus and quota, these items remain parked in `backlog` (`CONCEIVE`) until real holon dogfooding proves concrete demand:
- **`OI-future-repos` (`mariangeles-bezich`):** Held for separate personal mandate (`opusmorph` and `move-infra` provisioned in `M12`).
- **`OI-workspace-legacy-audit` & `OI-legacy-porting` (`xl`):** Legacy `C:\Workspace` archival/porting; zero blocking dependency on MOVE 2.2 rollout.
- **`SEED-013` (Tutor Skill) & `SEED-014` (Nested Branched Side Sessions):** Parked in `seed-vault` until needed.
