---
corestream_state:
  item_id: "OI-davinci-holon-and-soul"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  approved_by: "ivan-bezich"
  approved_at: "2026-12-12"
  privacy_tier: "tier-0-public"
  owner: "ivan-bezich"
  author: "cap-davinci"
  created_at: "2026-12-12"
---

# Gate-1 Concept Brief — DAVINCI Holon, Principal Holon ("Soul"), and 4-Layer Operating Model

## 1. Strategic Intent & Why Now
- **Lesson from MOVE 1 → MOVE 2.0:** MOVE 1 became Ivan-centric because personal context ("personal intelligence") was coupled into the core OS. MOVE 2.0 rebuilt the engine (`C:\src\move\`) as a neutral, `tier-0-public`, multi-user foundation.
- **Current Gap:** `cap-davinci` is currently a stateless skill with zero declared `R0` tool bindings, no clean mount contract for the principal's personal context, no `tier-1-org-private` schema for multi-user organizations, and a learning-path conflict between `davinci/SKILL.md` (routes memory/filing through GALILEO) and `governance/harvest-protocol.md` (routes directly through harness tools).
- **Goal:** Evolve DAVINCI into a model-agnostic, harness-agnostic **DO / Council Convener / Captain of Mission Control** with explicit `R0` tools and governed learning—while keeping the Principal's personal context cleanly separated as a mountable **Principal Holon ("Soul")**.

---

## 2. The 4-Layer Operational Model

| Layer | Location / Plane | Privacy Tier | Role & Boundary |
| :--- | :--- | :--- | :--- |
| **1. Common Engine** | `C:\src\move\` | `tier-0-public` | Neutral OS: governance, schemas, `R0` CLIs (`mc_transition.py`, `galileo_index.py`, `provision_workspace.py`), `capabilities/registry.yaml`, and stateless `cap-davinci`. |
| **2. Principal Holon ("Soul")** | `C:\src\users\<user>\` | `tier-1-personal-private` | Replaces the "personal intelligence" label. Holds the principal's values, mental models, risk appetite, voice, and decision history (`profile/{identity,memory}`). Mounts per session via `workspaces/descriptors/<user>.yaml` (`profile_write: approval_required`). Never copied into `C:\src\move\` or inherited by orgs. |
| **3. Organization / Project** | `C:\src\organizations\<org>\` | `tier-1-org-private` *(new)* | Inherits MOVE Holons by referencing `capabilities/registry.yaml` (not copying skills). Holds org `operations/`, `data-rooms/`, `continuity/`, and declarative `acl` metadata. |
| **4. Harness & Tool Adapter** | Antigravity, Hermes, future systems | Harness-owned (`009`) | Owns model routing and native tool execution. Synced via declarative manifest + thin `R0` adapter (tracked as **`OI-harness-tool-sync`**), not a custom runtime. |

---

## 3. Locked CEO Framing Decisions (2026-12-12)

1. **`1A` — Session-Bound Captain (MVP v1):**
   - DAVINCI operates on demand in-session, reading `mission-control-snapshot.json` and `current-state.yaml`. Continuous 24/7 Hermes/WhatsApp intake is deferred until `OI-hermes-harvest-and-reinstall` and `OI-backlog-intake-and-triage` close.
   - **Backlog Target Clarity:** DAVINCI backlog items live in MOVE Mission Control (`continuity/items/`), with explicit target/recipient header fields ("what or who is receiving the changes"—e.g., Core Engine, `cap-davinci`, User Soul, or Org) to be formalized under `OI-backlog-intake-and-triage`.
2. **`2A` (v1) → Federated GM Cascade (v2+ Evolution):**
   - **v1:** An onboarded org's DO reports strictly to that org's `workspace.yaml` mandate and named sponsors, never silently to a principal's private Soul.
   - **v2+ Federated Evolution:** Each project or client receives an assigned **General Manager** (`Venture VP/PM` seat) reporting to DAVINCI / the parent lead, cascading scoped authority down a true federated structure.
3. **`3A` — OS / Git / Drive Enforcement + Declarative `acl`:**
   - Access to `tier-1-org-private` workspaces is enforced by Git, Google Drive sharing, and OS permissions. MOVE `workspace.yaml` stores declarative `acl` metadata (`owners`, `members`, `roles`) for routing approvals—no custom runtime RBAC in `R0` Python scripts for v1.

---

## 4. Hybrid Teams, Delegation & "Calling Meetings" (Process Before Silicon)
- **Delegating:** Binding a defined Council *Seat* (charter, allowed sources, I/O contract, stop conditions) to an authorized human, AI, or hybrid worker with least-privilege workspace context.
- **Calling a Meeting:** Convening a bounded Council: (1) frame decision + required evidence; (2) bind smallest sufficient roster (explicitly labeling simulated lenses vs. independent workers); (3) collect attributable findings and strongest dissent without synthetic consensus; (4) escalate one bounded decision to the Principal (`LAW-01`).
- **Separation of Duties (`DEC-06`):** DAVINCI frames, dispatches, and tracks; `GALILEO` (`006`) verifies facts/research; `Solution Architect` designs blueprints; `Builder` implements; `Fresh Reviewer` audits; `CEO` approves gates.

---

## 5. Known Seams & Gaps for `solution-architect` (Gate-2 Scope)
1. **Learning Path Alignment:** Reconcile `governance/harvest-protocol.md` with `davinci/SKILL.md` so lesson/memory filing routes through GALILEO's `006` 3-permission boundary (`return_report` → `file_approved_finding` → `adopt_as_authoritative`) rather than direct `profile/memory/` writes.
2. **`cap-davinci` Tooling & Drift:** Declare explicit `R0` tool bindings (`mc_transition.py`, `galileo_index.py`, `provision_workspace.py` with `--workspace` targets), add `session-closeout-sync` and `system-evaluator` to `related_skills`, and remove stale Hermes-only `009` routing text.
3. **DO vs. `Venture VP/PM` Boundary:** Codify DAVINCI (strategic framing, oversight Levels 1–3, Gate discipline) vs. `Venture VP/PM` (live post-acceptance ops / GM).
4. **Org Tier & Provisioner Drift:** Add `tier-1-org-private` + `acl` to `config/schema/workspace.schema.json` and align `scripts/provision_workspace.py` with `workspaces/_template/`.
5. **Backlog Dependency:** Log **`OI-harness-tool-sync`** and align `work-item.schema.json` recipient headers under `OI-backlog-intake-and-triage`.

---

## 6. Explicit Non-Goals (MVP v1)
- Autonomous `profile/` writes without Principal approval (`profile_write: approval_required`).
- Custom runtime RBAC in `R0` scripts or a custom cross-harness sync daemon.
- Mandatory continuous WhatsApp/Hermes intake at v1 launch.
- Interactive web UI (`OI-move-maintenance-visualizer` remains read-only) or bulk legacy porting (`OI-legacy-porting`).

---

## 7. Gate-1 Approval Request
- **Requested Decision:** Approve **Concept Brief `OI-davinci-holon-and-soul` at Gate 1**.
- **What Gate-1 Approval Authorizes:**
  - Locks the 4-layer model, "Soul / Principal Holon" terminology, and `1A` / `2A→Federated GM` / `3A` decisions.
  - Authorizes commissioning `solution-architect` for a Gate-2 Execution Blueprint (and logging `OI-davinci-holon-and-soul` + `OI-harness-tool-sync` once `OI-backlog-intake-and-triage` target headers are ready).
- **What Gate-1 Approval Does NOT Authorize:** Code, schema, or `SKILL.md` edits, workspace provisioning, or `profile/` mutations (those require Gate-2 sign-off).
