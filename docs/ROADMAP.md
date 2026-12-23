---
version: "2.1.0"
status: "Canonical"
privacy_tier: "tier-0-public"
dependencies: "zero personal-intelligence dependency"
---

# MOVE 2.1 — Canonical Roadmap & Multi-Model Execution Strategy (`M10`–`M12`)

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

### Milestone `M10` — MOVE 2.1 Unification, Fast-Track, Quarantine Exit-Seal & Skill Consolidation
*Goal:* Eliminate `2.0 vs 2.1` split-brain bureaucracy, drop session closeout to a 2-second `R0` seal, and cut skill bloat (`41 → 37` skills) so every subsequent milestone runs faster and cheaper.
- **Blueprint:** `docs/blueprints/BLUEPRINT_M10-move-2-1-unification.md`
- **Reconciled Backlog Covered:**
  - Closes/syncs `OI-skill-candidates-catalog` (already delivered in `S-006`; refreshes catalog parity).
  - Delivers the Proportionality Tiers & canon-freshness core of `OI-documentation-system`.
  - Clears stale `S-007` general hold in `continuity/pickup.yaml` and removes manual `open_items` dual-write drift in `continuity/current-state.yaml`.
  - Upgrades `mc_handoff.py` with **Stage 3.5 Session Exit-Seal** (`start_sha..end_sha` in `continuity/quarantine/<session-id>.json` + `workbench/inbox/` unconfirmed staging), decoupling closeout from async/batch `cap-harvest`.
  - Retires 4 duplicate `core-organize-{analyze,structure,plan,validate}` wrappers and upgrades `solution-architect`, `systems-analyst`, `system-evaluator`, `davinci`, and `galileo` to MOVE 2.1.
- **Exit Criteria:** `verify_move_contracts.py --root . --strict` passes at `v2.1.0`; `SPRINT-M10-unification.yaml` active; `<2s` `mc_handoff.py seal` verified by unit tests; registry at 37 clean skills.

### Milestone `M11` — Zero-Tax `R0` Runtime Guardrails, Cross-Holon IPC & Cockpit Upgrades
*Goal:* Shift Red Lines 2, 3, and 4 from markdown reminders into `<2s` deterministic local checks, formalize cross-holon upgrade contracts, and wire Milestones + Quarantine into the Visual Cockpit.
- **Key Deliverables:**
  1. **Versioned `R0` Git Hooks (`scripts/install_git_hooks.py`):** Opt-in local `pre-commit` / `pre-push` hooks enforcing secret hygiene, `LAW-05` `private-vault` push bans, `profile/` approval tokens, and `<150`-line entry `SKILL.md` budgets.
  2. **Verifier Hardening:** Make `--strict` meaningful in `verify_move_contracts.py` and fix `capabilities/skills/security-audit/references/` directory layout.
  3. **Cross-Holon Versioning & IPC Schema:** Add `engine_version` compatibility check to `config/schema/workspace.schema.json` + `provision_workspace.py`, and add `config/schema/upgrade-request.schema.json` for `subsystem-manager` → `davinci` escalations.
  4. **Visual Cockpit & Launcher Polish (`apps/visualizer/`):** Add `scripts/start_visualizer.ps1` 1-command launcher, Milestone (`M10–M12`) progress header, `fast-track` & `execution_hints.strength` badges, and Quarantine `pending_audit` view in `DraftReviewPanel`.
  5. **Blocked-Item Resolution + Holon Smoke-Test:** Explicit keep-or-descope ruling on `OI-participant-onboarding` and `OI-topic-handoff-pilot`; automated temp-holon `Bootstrap → Ongoing → Upgrade` smoke test in `system-evaluator`.

### Milestone `M12` — Real Holon Dogfooding & Layer-0 Substrate
*Goal:* Stop meta-OS iteration in isolation and run real personal, project, and organization holons on MOVE 2.1.
- **Reconciled Backlog Covered:**
  - `OI-future-repos` — Provision and bootstrap `opusmorph` and `mariangeles-bezich` sibling repositories under `subsystem-manager`.
  - `OI-pr-ai-bus` — Finalize Personal Holon creation and Soul inheritance rules (`LAW-06`).
  - `OI-move-infra-layer0` & `OI-devops-capability` — Shared private infrastructure substrate (`LAW-06` ruling) and `cap-devops` deployment/packaging specialist.

---

## 6. Explicitly Parked Backlog Tail *(Do Not Pull Before `M12`)*

To protect focus and quota, these items remain parked in `backlog` (`CONCEIVE`) until `M12` venture dogfooding proves concrete demand:
- **`OI-overnight-worker-protocol`** — Partially superseded by Stage 3.5 Quarantine + offline cooldown Harvest batching; revisit worktree code-edit daemons only after `M12`.
- **`OI-gdrive-concept-intake-audit`** — Do not bulk-audit all 19 historical drafts; pull individual reference drafts via `galileo` only when an active `M10–M12` card requires them.
- **`OI-workspace-legacy-audit` & `OI-legacy-porting` (`xl`)** — Legacy `C:\Workspace` archival/porting; zero blocking dependency on MOVE 2.1 rollout.
- **`OI-seven-layer-ai-os-concern`** — Theoretical benchmark note; remains parked.
