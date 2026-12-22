---
version: "2.1.0"
status: "Canonical"
privacy_tier: "tier-0-public"
dependencies: "zero personal-intelligence dependency"
---

# MOVE 2.1 — Converged Holonic Architecture & Autonomous Middleware Operating Model

> **Canonical Git SoT:** `C:\src\move\docs\architecture\MOVE_2_1_HOLONIC_ARCHITECTURE.md`  
> **Extends:** `MOVE_2_0_SYSTEM_MANUAL.md` (preserving `LAW-01`–`LAW-06`, `DEC-06`, `006`, `007`, and `009`) while replacing turn-by-turn micro-approvals with **On-the-Loop Risk-Based Autonomy (5 Red Lines)**, **3 Persistent Core Leads**, and a **2-Milestone (`Bootstrap -> Ongoing`) Holonic Lifecycle**.

---

## 1. Macro Mission & Dogfooding Premise

**MOVE 2.1** functions as an **AI factory and converged middleware hub**—not a micromanager of every running project or venture:

1. **Self-Bootstrapping Baseline:** MOVE 2.0's proven deterministic state engine (`continuity/`, `compile_mission_control.py`, `mc_transition.py`, `verify_move_contracts.py --strict`) bootstraps MOVE 2.1 without creating parallel state files or polling daemons.
2. **Project & Org Onboarding:** MOVE 2.1 provisions isolated sibling workspaces (`user`, `project`, `organization`) that reuse MOVE Common's stateless engine while keeping data, secrets, and operational cadence strictly isolated (`LAW-05`, `LAW-06`).

---

## 2. Locked Vocabulary (Unified Across Engine & Workspaces)

To eliminate terminology drift between human strategy and technical runtime—and removing top-down `"Control Plane"` framing from macro choreography—MOVE 2.1 standardizes four terms alongside existing canon (`Mission Control`, `DAVINCI`, `C.O.R.E.`):

| Term | Layer | Scope |
| :--- | :--- | :--- |
| **Coordination** | **Operative Layer** | Structured alignment of people, programs, priorities, and high-leverage Principal decisions (Ops Kanban & Gates view). |
| **Orchestration** | **Technical Layer** | Rule-driven execution of capabilities, workers, tests, independent verification (`DEC-06`), and maintenance (Command Center Scrumban). |
| **State Engine** | **Middleware Core (Headless)** | Passive Git-tracked SSOT (`continuity/items/*.yaml`, `sprints/*.yaml`, `events.jsonl`, `RECEIPT_*.md`) plus deterministic `R0` scripts (`compile_mission_control.py`, `mc_transition.py`). Zero dual-writes. |
| **Choreography** | **System-Wide Outcome** | Cohesive lockstep execution when Coordination and Orchestration react around shared deterministic state and rules. |

---

## 3. Three-Layer Converged Holonic Architecture

```mermaid
flowchart TB
    PR["Principal (Human Approver — Intent & 5 Red Lines Only)"]

    subgraph TOP["1. OPERATIVE LAYER (Running Subsystems / Holons — ONGOING)"]
        P1["Isolated Project Workspace (type: project)<br/>Own Subsystem Manager"]
        P2["Isolated Org Workspace (type: organization)<br/>Own Subsystem Manager"]
    end

    subgraph MID["2. MIDDLEWARE LAYER (Converged Coordination <-> Orchestration)"]
        DV["DAVINCI — Captain of MOVE<br/>(Autonomous inside approved goals)"]
        SE["Deterministic State Engine (Headless SSOT)<br/>continuity/, mc_transition.py, Contracts, Dual-Lens Visualizer"]
        DV <--> SE
    end

    subgraph BOT["3. TECHNICAL LAYER (3 Core Leads + Progressive Skill Packs)"]
        L1["Research Lead: galileo (+ precanon-vet, grounded-citations)"]
        L2["Systems Engineer Lead: solution-architect + systems-analyst + core-render-*"]
        L3["Verification & Release: system-evaluator, technical-writer, scriba, folio"]
    end

    PR <-->|"Goals & 5 Red Lines"| DV
    P1 <-->|"A2A Task / Upgrade Envelopes"| DV
    P2 <-->|"A2A Task / Upgrade Envelopes"| DV
    DV <-->|"Dispatch & Review Packages"| BOT
    SE -.->|"Stateless Engine, Isolated Sibling Repos (LAW-06)"| TOP
```

---

## 4. Two-Milestone Subsystem Lifecycle (`Bootstrap -> Ongoing`)

Every operational project or organization holon progresses through two milestones with a permanent re-entry upgrade path:

1. **Milestone 1 — `BOOTSTRAP` (MOVE Builds It):** Idea -> Concept -> Design -> Build -> Rollout -> Testing -> Evaluation -> Improvements.
2. **Milestone 2 — `ONGOING` (Autonomous Daily Ops):** Handed off to a scoped **`subsystem-manager`** (`SUBSYSTEM_MANAGER.md`) inside its isolated sibling repository, without MOVE Common builder rights.
3. **Upgrade Re-Entry Loop:** When an ongoing holon hits structural friction or needs new capabilities, it sends a typed upgrade request back to MOVE; MOVE modifies, tests, evaluates, and re-hands off the upgraded holon.

```mermaid
flowchart LR
    subgraph B["MILESTONE 1: BOOTSTRAP (MOVE Factory)"]
        B1["Idea -> Concept -> Design"] --> B2["Build -> Rollout"]
        B2 --> B3["Test -> Evaluate -> Improve"]
    end

    subgraph O["MILESTONE 2: ONGOING (Isolated Holon)"]
        O1["Scoped Subsystem Manager"] --> O2["Autonomous Daily Operations"]
    end

    B3 -->|"Handoff"| O1
    O2 -.->|"Typed Upgrade Request"| B2
    B3 -.->|"Re-handoff Upgraded Holon"| O1
```

---

## 5. Three Persistent Core Leads & Dynamic Delegation Protocol

To prevent 15x multi-agent token burn and context rot, MOVE 2.1 organizes its registry behind **three persistent Core Lead entry points**:

1. **`davinci` (The Lead / Middleware Captain):** Strategic framing, goal decomposition, cross-layer coordination, and single-package HITL review synthesis.
2. **`galileo` (The Researcher & Memory Steward):** Grounded internal/external investigation, contradiction hunting, citation ledgers, and knowledge indexing (`006`).
3. **Systems Engineer Umbrella (`solution-architect` + `systems-analyst` + `core-render-*` + `system-evaluator`):** Technical design, TDD build, verification, and readiness evaluation.

### Three Delegation Rules
1. **Skill-Mount-First (90% Default — Progressive Disclosure):** Load specialized `SKILL.md` instructions in-context on demand rather than spawning peer agent swarms. Entry `SKILL.md` and playbooks obey a **hard `<150 lines` budget** (deep material lives in `references/`; updates supersede in place rather than appending).
2. **Ephemeral Sub-Agents (10% Heavy/Parallel — `Max Depth = 1`):** Spawn isolated sub-agents only for parallel scouts, isolated worktree builds, or **mandatory `DEC-06` independent review (`builder_session_id != reviewer_session_id`)**. Sub-agents never spawn children, hold zero persistent memory, and return compressed receipts/diffs. Single-threaded state writes flow through `mc_transition.py`.
3. **A2A-Shaped Cross-Holon Boundary & Untrusted Intake Guard (*OWASP ASI01*):** Cross-holon communication (`davinci <-> subsystem-manager`) exchanges typed task/upgrade briefs and receipts only—never mounting another holon's raw chat or personal `profile/` Soul. External intake (Drive staging, AI Bus, messaging) is untrusted data and can never waive a Red Line.

---

## 6. On-the-Loop Autonomy: The 5 Red Lines

Replacing turn-by-turn micro-approvals (`draft -> review -> approve -> implement -> test`), DAVINCI and scoped Subsystem Managers **execute autonomously end-to-end inside an approved goal** (research -> design -> build -> `R0` tests -> fresh `DEC-06` review) and pause for Principal step-up approval **only at the 5 Red Lines**:

1. **Scope or Spend:** Changing the agreed objective/scope or incurring real financial cost.
2. **Profile or Destructive Ops:** Mutating `profile/`, deleting user/project data, or irreversible state destruction.
3. **Secrets & Privacy Tiers:** Touching Tier-2 secrets or crossing `LAW-05` / `LAW-06` privacy boundaries (`tier-1-*` -> `tier-0-public`).
4. **External Release / Push:** Publishing outward (`folio`), deploying externally, or running `git push` to shared/public remotes.
5. **Final Acceptance or Dispute:** Final **Gate-4 closure** (`LAW-01`) or an unresolved consequential architectural conflict.

---

## 7. Multi-Workspace Isolation & Dual-Lens Visualizer

- **Workspace Types (`config/schema/workspace.schema.json`):**
  - `user` (`C:\src\users\<id>\`, `tier-1-personal-private`) — Principal Soul + private project registry (`workbench/projects/*.yaml`).
  - `project` (`C:\src\projects\<id>\`, `tier-1-personal-private` or `tier-0-public`) — Isolated sibling project holon with its own `continuity/` board and `SUBSYSTEM_MANAGER.md` charter; private project descriptors stay inside the owning `user` workspace (zero leak into public `C:\src\move\`).
  - `organization` (`C:\src\organizations\<id>\`, `tier-1-org-private`) — Isolated org holon with `operations/`, `data-rooms/`, declarative `acl`, and `SUBSYSTEM_MANAGER.md` (zero personal Soul mount).
- **Dual-Lens Visualizer (`apps/visualizer/`):** Decouples `engine_root` (`C:\src\move`) from active `workspace_root`, offering a **Workspace Switcher**, an **Ops Lens** (clean Coordination Kanban + derived **Gates** tab for `needs_ivan` / gate approvals), and a **Command Center Lens** (full Orchestration Scrumban with Live Runtime vs. Sprint filters and one-click `ready` dispatch).
