---
version: "2.2.0"
status: "Canonical"
privacy_tier: "tier-0-public"
dependencies: "zero personal-intelligence dependency"
---

# MOVE 2.1 (`M10`–`M12`, CLOSED) & MOVE 2.2 ("From Engine to True AI OS", `M13`–`M15`)

> **Canonical Git SoT:** `docs/ROADMAP.md`  
> **Architecture Baseline:** `docs/architecture/MOVE_2_1_HOLONIC_ARCHITECTURE.md` (`v2.1.0` → `v2.1.1`)  
> **Guiding Principle:** *Remove friction first, automate guardrails second, scale to real ventures third — zero vendor lock-in (Harness-Owned Model Routing (`009`)).*

---

## 1. North Star & Version Discipline

MOVE 2.1 is an **AI factory and converged middleware hub** that builds (`Milestone 1: BOOTSTRAP`) and hands off (`Milestone 2: ONGOING`) isolated `user`, `project`, and `organization` holons without micromanaging daily operations or drowning the Principal in gate paperwork.

- **Why `MOVE 2.1` (not `2.2` yet):** Roughly 60% of MOVE 2.1 is already live (`mission_control_storage.py` WAL/locks, `mission_control_transition.py` CAS/leases, `mission_control_ranker.py`, Dual-Lens Visual Cockpit `apps/sync-tower/`, `davinci` 5 Red Lines, `subsystem-manager`, `galileo` v2.1). Milestones `M10` and `M11` reconcile the remaining 40% still stuck on `2.0` macro-gate ceremony before `M12` onboards live ventures. `MOVE 2.2` is reserved for post-`M12` learnings from production holons.

---

## 2. Execution Modes: 3 Fast-Track Modes + Governed Lane

Governance ceremony scales strictly with **blast radius and reversibility** (canonical SoT: [governance/core-lifecycle.md](../governance/core-lifecycle.md); Operations Takeover is deferred until a real Operations project runs as a `SPIKE`):

| Lane | Schema Value | When It Applies | Contract & Required Artifacts |
| :--- | :--- | :--- | :--- |
| **1. Express** *(fast-track)* | `fast-track` | Tiny reversible tweak (`<= 2` non-contract files, `<= 3` turns, zero Red Lines) | Run quick check / `SCRIBA L1` if applicable. No work item, no Blueprint. |
| **2. Hotfix** *(fast-track)* | `hotfix` | Live broken flow with known root cause, zero scope creep | Rollback-first + targeted test + `SCRIBA L1`. |
| **3. Mission Control `DAVINCI Takeover`** *(fast-track)* | `fast-track` | Locked Spec/EPIC ready to execute in isolated sandbox/branch/staging | **Mandatory Universal Pre-Flight Check-In** → autonomous team execution inside 5 Red Lines → Spec/Blueprint + docs + live QA + `SCRIBA L2` + short Session Report → **stops at Sign-Off Gate** → promote to versioned beta (`SCRIBA L3`), close, & harvest. |
| **4. Governed** | `governed` | Unsettled high-blast-radius work (schemas, governance, privacy/security, breaking migrations) | Full C.O.R.E. Gates 1–4 + fresh Independent Implementation Review (`DEC-06`). |

> **Inter-Agent Protocol (`v1.1.0`):** See [governance/inter-agent-protocol.md](../governance/inter-agent-protocol.md) for the 5-layer harness communication taxonomy, 3-way ACP disambiguation, Q1–Q4 runtime mapping, and Layer 1 human channel adapters (WhatsApp/Email).

---

## 3. Harness-Agnostic Workload & Quota Orchestration (Harness-Owned Model Routing (`009`) & Privacy-First Compute Routing (`P-02`))

MOVE prescribes **zero model names, vendor SDKs, or `config/routing.yaml`**. Instead, every work item and blueprint slice declares vendor-neutral **`execution_hints`** (`config/schema/work-item.schema.json`) so the Principal and active harness (`antigravity`, `hermes`, `codex`, local/tunneled inference, etc.) conserve scarce frontier quota:

| `execution_hints.strength` | Target Share | Workload Profile | Typical Harness Mapping *(User/Harness Owned)* |
| :--- | :---: | :--- | :--- |
| **`r0_deterministic`** | ~20% | State transitions, snapshot compilation, contract lints, git hooks, session init/seal | `$0` deterministic Python/CLI scripts (`0` LLM tokens) |
| **`light`** | ~30% | Doc/catalog syncs, log summarization, boilerplate/test scaffolding, Harvest pre-triage | Local small models, fast/lite cloud tiers, cooldown batch workers |
| **`standard`** | ~35% | Bounded `FABRICATE` slices executing against an approved Blueprint touchlist & deterministic script-tier (`R0`) tests | Mid-tier coding models across any harness or private tunneled GPU |
| **`deep`** | ~10% | Multi-file synthesis, `GALILEO` contradiction audits, fresh-context Independent Implementation Review (`DEC-06`) code review | High-context reasoning tier or scheduled offline deep review |
| **`frontier`** | ~5% | Ambiguous architecture framing, Roadmap/Blueprint design, Anti-Rework Escalation Rule (`LAW-04`) 2-strike escalations | Top-tier reasoning model — **never wasted on routine edits** |

> **Rule of Thumb:** Spend `frontier` hours *once* to lock a sharp Blueprint with exact file touchlists and deterministic script-tier (`R0`) test commands, then execute 80%+ of the slices on `r0_deterministic`, `light`, and `standard` workers across whichever harness has quota.

---

## 4. Dual-Tracker & Visual Cockpit Model (`apps/sync-tower-mvp/`)

All workspaces (`move-common`, `user`, `project`, `organization`) share one Git-tracked State Engine (`continuity/items/*.yaml` + `continuity/sprints/*.yaml`) projected through two decks in both CLI (`project-dashboard`) and Sync Tower (`apps/sync-tower-mvp/`, `v1.1.0` Dispatch Outbox):

1. **Operations (Upper Deck — `track: ops`):** Continuous-flow Kanban (`Backlog → Ready → In Progress → Review (HITL) → Blocked → Done`), **Gates Inbox** (`needs_ivan`), and **Quarantine / Drafts Inbox** (`pending_audit` session seals). Built for business deliverables and running installed workflows without sprint or engineering overhead.
2. **Mission Control (Lower Deck — `track: sprint | runtime`):** Two-lane Scrumban (`Lane 1: track: sprint` WIP 1–2 with `SPRINT-*` & `milestone_id` grouping; `Lane 2: track: runtime` + 1 reserved `hotfix` slot WIP 2–3), active session leases, and `fast-track | governed | hotfix` + `strength` badges.

---

## 5. Three-Milestone Sequencing (`M10` → `M12`)

```mermaid
flowchart LR
    M10["M10: Unify 2.1, Fast-Track,<br/>Stage 3.5 Seal & Skill Prune<br/>(3-5x Velocity Unlock)"] --> M11["M11: Zero-Tax R0 Hooks,<br/>Cross-Holon IPC & Cockpit UI<br/>(Automated Integrity)"]
    M11 --> M12["M12: Real Holon Dogfooding<br/>& Layer-0 Substrate<br/>(Venture Production)"]
```

### Milestone `M10` — MOVE 2.1 Unification, Fast-Track, Quarantine Exit-Seal & Skill Consolidation *(CLOSED)*
*Receipt:* `continuity/receipts/RECEIPT_M10-move-2-1-unification.md`
*Goal:* Eliminate `2.0 vs 2.1` split-brain bureaucracy, drop session closeout to a 2-second deterministic script-tier (`R0`) seal, and cut skill bloat (`41 → 37` skills at M10 close; later M12/AI-Bus additions brought `capabilities/registry.yaml` to `41` active capabilities) so every subsequent milestone runs faster and cheaper.
- **Blueprint:** `docs/blueprints/BLUEPRINT_M10-move-2-1-unification.md`
- **Reconciled Backlog Covered:**
  - Closes/syncs `OI-skill-candidates-catalog` (already delivered in `S-006`; refreshes catalog parity).
  - Delivers the Proportionality Tiers & canon-freshness core of `OI-documentation-system`.
  - Clears stale `S-007` general hold in `continuity/pickup.yaml` and removes manual `open_items` dual-write drift in `continuity/current-state.yaml`.
  - Upgrades `mission_control_handoff.py` with **Stage 3.5 Session Exit-Seal** (`start_sha..end_sha` in `continuity/quarantine/<session-id>.json` + `workbench/inbox/` unconfirmed staging), decoupling closeout from async/batch `cap-harvest`.
  - Retires 4 duplicate `core-organize-{analyze,structure,plan,validate}` wrappers and upgrades `solution-architect`, `systems-analyst`, `system-evaluator`, `davinci`, and `galileo` to MOVE 2.1.
- **Exit Criteria:** `verify_move_contracts.py --root . --strict` passes at `v2.1.0`; `SPRINT-M10-unification.yaml` active; `<2s` `mission_control_handoff.py seal` verified by unit tests; registry consolidated to 37 clean skills at M10 close (`41` active post-M12/AI-Bus).

### Milestone `M11` — Zero-Tax deterministic script-tier (`R0`) Runtime Guardrails, Cross-Holon IPC & Cockpit Upgrades *(CLOSED)*
*Receipt:* `continuity/receipts/RECEIPT_M11-zero-tax-guardrails-ipc-cockpit.md`
*Goal:* Shift Red Lines 2, 3, and 4 from markdown reminders into `<2s` deterministic local checks, formalize cross-holon upgrade contracts, and wire Milestones + Quarantine into the Visual Cockpit.
- **Key Deliverables:**
  1. **Versioned deterministic script-tier (`R0`) Git Hooks (`scripts/install_git_hooks.py`):** Opt-in local `pre-commit` / `pre-push` hooks enforcing secret hygiene, Private Vault Local-Only Boundary (`LAW-05`) `private-vault` push bans, `profile/` approval tokens, and `<150`-line entry `SKILL.md` budgets.
  2. **Verifier Hardening:** Make `--strict` meaningful in `verify_move_contracts.py` and fix `capabilities/skills/security-audit/references/` directory layout.
  3. **Cross-Holon Versioning & IPC Schema:** Add `engine_version` compatibility check to `config/schema/workspace.schema.json` + `provision_workspace.py`, and add `config/schema/upgrade-request.schema.json` for `subsystem-manager` → `davinci` escalations.
  4. **Visual Cockpit & Launcher Polish (`apps/sync-tower/`):** Add `scripts/start_sync_tower.ps1` 1-command launcher, Milestone (`M10–M12`) progress header, `fast-track` & `execution_hints.strength` badges, and Quarantine `pending_audit` view in `DraftReviewPanel`.
  5. **Blocked-Item Resolution + Holon Smoke-Test:** Explicit keep-or-descope ruling on `OI-participant-onboarding` and `OI-topic-handoff-pilot`; automated temp-holon `Bootstrap → Ongoing → Upgrade` smoke test in `system-evaluator`.

### Milestone `M12` — Real Holon Dogfooding & Layer-0 Substrate *(CLOSED)*
*Receipt:* `continuity/receipts/RECEIPT_M12-real-holon-dogfooding-and-layer0.md`
*Goal:* Stop meta-OS iteration in isolation and run real personal, project, and organization holons on MOVE 2.1.
- **Reconciled Backlog Covered:**
  - `OI-future-repos` — Provision and bootstrap `opusmorph` and `mariangeles-bezich` sibling repositories under `subsystem-manager`.
  - `OI-pr-ai-bus` — Finalize Personal Holon creation and Soul inheritance rules (Data Classification & Per-Plane Isolation (`LAW-06`)).
  - `OI-move-infra-layer0` & `OI-devops-capability` — Shared private infrastructure substrate (Data Classification & Per-Plane Isolation (`LAW-06`) ruling) and `cap-deployment-operations` deployment/packaging specialist.

---

## 6. MOVE 2.2 — "From Engine to True AI OS" (`M13` → `M15`)

*Theme:* **Zero new governance bureaucracy.** Turn the working MOVE 2.1 OS kernel into a **live, multi-harness AI OS** where day-to-day ops and heavy engineering collaborate across harnesses (`Rule 009`), local/tunneled compute absorbs routine load, and `GALILEO` + `S.E.E.D.` operate on live inputs.

```mermaid
flowchart LR
    M13["M13: Cross-Harness<br/>Nervous System<br/>(CLOSED)"] --> M14["M14: Living Sensory<br/>& Memory Layer"]
    M14 --> M15["M15: Dynamic Agent Foundry<br/>& Real Venture Mileage"]
```

### Milestone `M13` — Cross-Harness Nervous System *(CLOSED)*
*Receipt:* `continuity/receipts/RECEIPT_M13-cross-harness-nervous-system.md`
*Goal:* Eliminate cross-harness CLI/PATH friction, ship a thin Harness-Owned Model Routing (`009`)-compliant cross-harness dispatch bridge, and unify demand-vs-supply resource register routing across harnesses.
- **`M13.1` — Cross-Harness CLI Parity & Hygiene (`DONE`, `e6dc20d`):** Added `MOVE_GDRIVE_BIN` override in `scripts/ai_bus.py` so every harness resolves the same verified `gdrive` CLI regardless of `PATH` order.
- **`M13.1b` — DAVINCI Bugfix & Context Hygiene (`DONE`, `032a19c` / `98c3a1d`, Fast-Track):** Honored `dec06_waiver` on `fast-track` closes in `scripts/mission_control_transition.py`, deduplicated wake-up reads and added a reference-selector table + `<=500`-token `S1_FACTS_LOCKED` handoff capsule in `capabilities/skills/davinci/SKILL.md`.
- **`M13.2` — Live Cross-Harness Dispatch Bridge (`DONE`, `0752628` — `OI-multiharness-protocol`):** Shipped `scripts/mission_control_dispatch.py` (local-first dispatch bridge + isolated worktrees + `Rule 009` compliant receipt collection).
- **`M13.3` — Demand-vs-Supply Resource Register & Dynamic Claim Routing (`P1-high`):**
  - *Supply Side (`DONE`, `810a550` / `69baf60`):* Upgraded `config/schema/resource-register.schema.json` and `scripts/resource_register.py` with `capabilities[]`, `quotas{}`, `plan`, `zdr_status`, and `--include-register` overlay.
  - *`M13.3b` — Deterministic Claim-Time Router (`DONE`, `9dfbe50`):* Added `scripts/mission_control_router.py` (`evaluate_claim_route`) + `mission_control_transition.py route` and `claim --resource-register --strict-route` matching `execution_hints` demand against live supply under Harness-Owned Model Routing (`009`), Human Gate Approval Authority (`LAW-01`), and Data Classification & Per-Plane Isolation (`LAW-06`) (`5/5` `test_mission_control_router.py` + `24/24` `test_mission_control.py`).
  - *`M13.4` — Cloud Oracle Target (`DONE`, `S-131`):* Always Free ARM64 VM (`oracle-ollama-arm-01`) is **live** with Oracle Ollama (`https://oracle.opusmorph.com`, `qwen3:30b-a3b`), `move-comms-hub.service` behind Cloudflare Access (`https://comms.opusmorph.com`), and `hermes-gateway.service` webhook (`127.0.0.1:8644/webhooks/move-comms-hub`) wired with HMAC V2 signing (`X-Webhook-Timestamp` + `X-Webhook-Signature-V2`) from `move-comms-hub`. Local Ollama on `127.0.0.1:11434` remains primary.

### Milestone `M14` — Living Sensory & Memory Layer
*Goal:* Make knowledge and ideas flow into MOVE automatically instead of sitting in static folders.
The following checks define completion. Live intake, rule changes and baseline updates remain separate from this plan.

#### M14.1 — First live GALILEO Drive index (`OI-gdrive-concept-intake-audit`)

1. Use GALILEO to inventory the authorized portion of `04_Reference_Library/`. Record the scope, access date and any unreadable files. The [index tool](../scripts/galileo_index.py) accepts individual entries and does not enumerate Drive.
2. Return findings for review under `return_report`. With `file_approved_finding`, use `add-entry` for each approved finding in the designated index. Include the Drive file ID, folder tier, source tier and verified excerpt. Treat adoption as a separate decision under `adopt_as_authoritative`.
3. Run `validate` and query the saved entries by source. Reconcile the inventory against indexed, deferred and excluded sources. Record unresolved contradictions and the disposition of pending Tier-0 AI Bus drops separately from the library count.

#### M14.2 — Daily intake and provenance (`SEED-003`, `SEED-011`)

Review messages, Drive AI Bus drops and local inbox notes together within the active workspace. Keep private material in its authorized location. For each candidate, retain the source reference and compare it with existing records before creating a new item.

Use the [AI Bus stamp schema](../config/schema/ai-bus-stamp.schema.json) for bus returns. Preserve producer, creation time, privacy tier, intake kind and summary when mapping other channels. Flag missing provenance for review. A failed remote check leaves the remote count unknown.

**Completion check.** Trace one example from each channel to its source and disposition. Replay a duplicate across channels and confirm that both references lead to one item. Verify that an unstamped return remains outside the accepted set.

#### M14.2b — Harvest consolidation and retention

During [Harvest](../governance/harvest-protocol.md), compare each proposed rule with existing guidance. Record whether it repeats, refines or conflicts with a rule and link the supporting evidence. Route proposed replacements and retention decisions for review before changing durable records.

**Completion check.** Replay a repeated lesson and a conflicting lesson. The first should produce no duplicate rule. The second should preserve both sources until resolved. Identify stale logs eligible for pruning and verify that handoffs, seals and cited evidence remain traceable.

#### M14.3 — Living documentation checks (`OI-documentation-system` slim)

The [R0 checker](../scripts/docs_staleness_checker.py) hashes working-tree files listed in the [catalog](catalog.yaml) under `living_system_docs` and `role_packs`. Entries without watched paths are skipped. Check skill coverage explicitly.

**Completion check.** Time a full local run against the intended docs and skills and record coverage and elapsed time against the two-second target. Inspect `summary_counts` even when the command succeeds. Test an unchanged source, an edited source, a missing watched file and an entry without a baseline. Review mismatches with the document owner before refreshing any baseline.

### Milestone `M15` — Dynamic Agent Foundry & Real Venture Mileage
*Goal:* Unlock dynamic multi-lens synthesis and prove the full AI OS loop on real ventures.
- **`M15.1` — Real Holon Ops Mileage:** Run `opusmorph` and `move-infra` in daily `Subsystem Manager` ops and complete one live `UPGRADE_REQUEST` round-trip back to MOVE Common.
- **`M15.2` — Council of Experts on Demand (`SEED-002`), GraSP Recovery & `S2b` Specialists:** Lean skill for parallel multi-lens review (Architect, Security, Operator, Critic), local graph-repair primitives (*Rebind / InsertPrereq / Bypass*), and `S2b` dynamic domain-specialist packets on high-stakes decisions.
- **`M15.3` — VULCAN Lite (`SEED-015`), A2A v1.0 Readiness & 7-Layer AI OS Benchmark (`OI-seven-layer-ai-os-concern`):** Structured agent/holon spawning, optional A2A Agent Card readiness where cross-machine discovery is needed, and evaluation against the 7-layer AI OS concern.

### Milestone `M16` — Dual-Deck Architecture & Universal Session Control
*Goal:* Eliminate "plane-building while flying" collisions and enforce deterministic, risk-tiered session controls across `Operations` (`track: ops`) and `Mission Control` (`track: sprint | runtime`) without breaking `Rule 009`.
- **Wave 1 (`BLUEPRINT_M16-dual-deck-session-control.md`):** Backwards-compatible `work-item.schema.json` extensions (`track`, `risk_tier`, `linked_intent_id`, `log_ref`, `hotfix`), `work-intent.schema.json`, `governance-policy.schema.json` + `config/governance-policy.yaml`, deterministic Hotfix deterministic script-tier (`R0`) gate & `sprint_id` track guard (`mission_control_transition.py` + `compile_mission_control.py`), and roster/routing-stamp alignment (`davinci`, `subsystem-manager`, `primary-council-roster.md`). *(Sync Tower Visualizer UI `apps/sync-tower/frontend` explicitly untouched; queued as the next topic.)*
- **Wave 2 *(Sequenced After Wave 1)*:** Runtime control-plane hardening on MOVE-owned runtimes (`mission_control_dispatch.py`, Hermes hooks, MCP/CLI): Hibernate-on-Gate checkpoints, extended Tool-Call Idempotency Ledger, Island Mode offline policy cache, **Deterministic Artifact Skeletonizer & Slice Reader** (`OI-artifact-slicer-ccr` — `scripts/artifact_slicer.py` zero-LLM CCR pattern for `>16 KB` JSON/log/extract payloads), and **Unified Pre-Workbench vs. Active Tracker Routing & Continuation Gate** (`OI-tracker-entry-routing-and-continuation-gate` — deterministic intake & continuation enforcement across `S.E.E.D.`, Mission Control Scrumban, and Operations Kanban), and **Operations Glidepaths Layer A** (`OI-operations-glidepaths` — derived flow-health strip in `compile_mission_control.py` + `OperationsBoardPanel.tsx`, promoted from `SEED-019`).

#### Re-Evaluated Priority Weights (`M13`–`M15`)
| Rank | Slice / Item | Weight | Appetite | Rationale |
| :---: | :--- | :--- | :---: | :--- |
| **1** | `M13.2` Harness Bridge (`OI-multiharness-protocol`) | `DONE` | `l` | Landed (`0752628`, `scripts/mission_control_dispatch.py`). |
| **2** | `M13.1b` DAVINCI Bugfix & Hygiene | `DONE` | `xs` | Merged (`032a19c` / `98c3a1d`); `dec06_waiver` + `SKILL.md` hygiene. |
| **3** | `M13.3b` Deterministic Claim Router | `DONE` | `s` | Landed (`9dfbe50`, `scripts/mission_control_router.py` + `mission_control_transition.py`). |
| **4** | `M14.1`–`M14.3` Living Memory & Staleness | `P2-medium` | `m` | Automates intake, Harvest consolidation, and `<2s` doc staleness checks. |
| **5** | `M15` Real Venture Mileage, Council & 7-Layer Eval | `P2-medium` (ops) / `P3-low` (eval) | `m` | Let live `opusmorph` / `move-infra` ops dictate new specialist skills. |
| **6** | Parked Tail (`OI-future-repos`, `OI-workspace-legacy-audit`, `OI-legacy-porting`, `OI-overnight-worker-protocol`, `OI-pr-ai-bus`) | `P3-low` | — | Zero dependency on MOVE 2.2 rollout; hold until real holon demand. |

---

## 7. Explicitly Parked Backlog Tail *(Do Not Pull Until Explicitly Authorized)*

To protect focus and quota, these items remain parked in `backlog` (`CONCEIVE`) until real holon dogfooding proves concrete demand:
- **`OI-future-repos` (`mariangeles-bezich`):** Held for separate personal mandate (`opusmorph` and `move-infra` provisioned in `M12`).
- **`OI-workspace-legacy-audit` & `OI-legacy-porting` (`xl`):** Legacy `C:\Workspace` archival/porting; zero blocking dependency on MOVE 2.2 rollout.
- **`SEED-013` (Tutor Skill) & `SEED-014` (Nested Branched Side Sessions):** Parked in `seed-vault` until needed.
