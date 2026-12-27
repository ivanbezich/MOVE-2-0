# Venture & Delivery Pod Gate Base Template — Holistic Execution Blueprint (All Modality Pods)

> **Contract:** MOVE 2.0 C.O.R.E. Lifecycle (`governance/core-lifecycle.md`, Canon `v1.1.3`) + `davinci` Strategic Direction  
> **Owner:** `davinci` (Strategy & Framing) + `solution-architect` (Topology) → `implementation-guard` (Implementation Builder)  
> **Status:** Template — fields in `<angle brackets>` are completed at mount time  
> **Actor-agnostic:** Seat bindings work identically for All-AI, Hybrid, or All-Human postures (harness-owned model routing per Harness-Owned Model Routing & Privacy-First Compute Routing).

---
project_id: "<isolated-project-slug>"
workspace_type: "<user | organization>"
modality_pod: "<1 | 2 | 3 | micro>"
seat_posture: "<All-AI | Hybrid | All-Human>"
privacy_tier: "<tier-0-public | tier-1-personal-private>"
date: "<YYYY-MM-DD>"
author: "davinci"
---

## 1. Problem Frame & Scope Lock (`CONCEIVE` / Ideation → Gate 1)

- **Root cause:** `<verified root cause — not the symptom>`
- **Constraints:** `<budget, timeline, privacy tier, regulatory>`
- **Reusable MOVE assets:** `<inventory from capabilities/registry.yaml and templates/>`
- **Raw inputs verified:** `<list of inputs verified directly>`
- **Non-goals (explicit):** `<what is out of scope>`
- **Gate-1 `PROMOTION_BRIEF` status:** `<PENDING | APPROVED>`

## 2. Hybrid Organization & Workspace Layout

Every provisioned sibling workspace under `<SRC_ROOT>` (`C:\src\users\<slug>\` or `C:\src\organizations\<slug>\`) follows the MOVE 2.0 hybrid layout:

| Logical Domain | Physical Folder | Contents |
| :--- | :--- | :--- |
| Workspace Contract & Manifest | `AGENTS.md`, `manifest.yaml`, `workspace.yaml` | Constitutional rules, workspace mode, privacy tier, capability mounts |
| Identity & Durable Memory | `profile/identity/`, `profile/memory/` | Human-approved (`profile_write: approval_required`) identity, lessons, domain rules |
| Local Capabilities | `skills/` | Workspace-specific skills (tier-0 candidates promoted via Harvest) |
| Autonomous Workbench | `workbench/inbox/`, `workbench/active/`, `workbench/outputs/` | Autonomous scratchpad, incoming proposals, active work, deliverables |
| Continuity & Receipts | `continuity/current-state.yaml`, `continuity/receipts/` | C.O.R.E. gate state, `RECEIPT_*.md` closeout records |
| Live Operations *(organization only)* | `operations/` | Runbooks, KPI dashboards, fulfillment logs, capacity schedules |
| External / Stakeholder Data Rooms *(organization only)* | `data-rooms/` | Partner/vendor comms, regulatory/permitting records, shared artifacts |

## 3. Governance, Autonomy & C.O.R.E. Gates 1–4

- **Lifecycle Engine:** Ideation (`CONCEIVE`) → **Gate 1** → Blueprint Planning (`ORGANIZE`) → **Gate 2** → Implementation (`RENDER`) → **Gate 3** → Independent Verification (`EVOLVE`) → **Gate 4**.
- **Independent Implementation Review Fresh-Context Separation:** `builder_session_id != reviewer_session_id` on all `CLOSED` blueprints and closeout receipts.
- **Hybrid Human-AI Autonomy Classifications:**
  - `[AI-AUTO]`: Autonomous execution within `workbench/` or approved Gate-2 blueprint.
  - `[AI-ASSIST]`: Drafted by agent, async human review before `profile/` or external commit.
  - `[HITL-GATE]`: Hard execution pause requiring explicit human approval (Macro-Gates 1–4, `profile_write`, irreversible releases).

| Seat | Action | Classification |
| :--- | :--- | :--- |
| `davinci` / Business & Org Architect | Strategy framing & workflow design | `[AI-ASSIST]` |
| `solution-architect` | Technical topology & Gate-2 blueprint | `[AI-ASSIST]` |
| `implementation-guard` (Implementation Builder) | Code/config within approved Gate-2 touchlist | `[AI-AUTO]` |
| `implementation-guard` (Implementation Builder) | Irreversible change / release | `[HITL-GATE]` |
| Commander / Governor | Macro-Gates 1–4 sign-off; `profile/` approval | `[HITL-GATE]` |
| Dynamic Domain SME | Vertical rules & compliance validation | `[AI-ASSIST]` |

## 4. Three-Tier Workflows

- **Meta (lifecycle engine):** State updates in `continuity/current-state.yaml`; deterministic script verification via `scripts/verify_move_contracts.py --strict`; escalation to `davinci` on architectural trade-offs.
- **Technical (`workbench/`):** Proposals & research findings land in `workbench/inbox/`; active execution in `workbench/active/`; verified deliverables in `workbench/outputs/`.
- **Operational (`operations/`):** Daily ops pulse, KPI scorecards, vendor/client coordination, and escalation management.

## 5. Verification, Risk & Independent Implementation Review Review (`ORGANIZE` → `RENDER`)

- **5-Point V&V:** (1) problem framing verified, (2) alternatives compared, (3) deterministic deterministic script acceptance checks defined, (4) risk register complete, (5) independent Independent Implementation Review fresh-context review (`reviewer_session_id != builder_session_id`).
- **Privacy & Secret Hygiene:** Zero Tier-2 secrets (`tier-2-secrets`) in Git; `${VAR_NAME}` placeholders only; `tier-1-personal-private` stays out of `tier-0-public` repos.

## 6. Continuous Learning & Harvest Loop (`EVOLVE` / Independent Verification)

Every completed milestone runs `governance/harvest-protocol.md` at `EVOLVE` (`session-closeout-sync`) so the organization, MOVE Common, and all major players (`davinci`, `galileo`, `scriba`, `systems-analyst`, `solution-architect`, `product-manager`, `technical-writer`, `folio`) continuously improve:

1. **Org & Player Harvest:** Capture validated domain rules, failure modes, and prompt/workflow improvements in `workbench/inbox/` (or `profile/memory/` upon human approval).
2. **MOVE Common Promotion:** Sanitize reusable skills, templates, and schemas to `tier-0-public` and promote into `C:\src\move\capabilities\` + `capabilities/registry.yaml`.
3. **Adapter Seam (`projection-delta.schema.json`):** `scriba` emits `config/schema/projection-delta.schema.json` deltas (`target_adapter`: `notion | linear | obsidian | karpathy-memory | custom`) for external knowledge graphs without coupling Git SoT to any single tool.
4. **Verify:** Run `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict` before Gate 4 closeout.
