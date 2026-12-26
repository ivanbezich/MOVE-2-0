---
corestream_state:
  item_id: "OI-aside-skill"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  builder_session_id: "7c9b4445-e358-431c-8172-b3bb8941e940"
  reviewer_session_id: "63805dfc-d18d-4788-8033-fff8ff89c2c1"
  research_ref: "workbench/active/RESEARCH_OI-aside-skill.md"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-aside-skill.md"
---

# Gate-2 Execution Blueprint — `aside` Side-Delegate Skill (`OI-aside-skill`)

- **Source:** Gate-1 approval by Ivan on 2026-12-26 + `workbench/active/RESEARCH_OI-aside-skill.md`.
- **Target Repo & Mode:** `C:\src\move` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency).
- **Privacy Tier & Plane:** `tier-0-public` | `engine`.
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + `DEC-06`) | `execution_hints` per slice below.
- **Design Lead:** `cap-ai-systems-engineer` (v0.2.0) under `cap-davinci`.
- **Fresh Phase-4 Reviewer (`DEC-06`):** Fresh context (`reviewer_session_id != builder_session_id`).

---

## 1. MVP Cutline

### In Scope
1. **Slice `AS.1` (`standard`, `draft_patch`) — Author `capabilities/skills/aside/SKILL.md` (`cap-aside`, `<150` lines):**
   - Full MOVE frontmatter (`name: aside`, `capability_id: cap-aside`, `version: "0.1.0"`, `domain: orchestration`, `privacy_tier: tier-0-public`, `dependencies: "zero personal-intelligence dependency"`, `maturity: active`, `compatible_participants: [antigravity, hermes, codex, ivan-bezich]`, `tags`, `related_skills: [davinci, parallel-teamwork, seed, help-me-understand, galileo, lifecycle-gate-router]`).
   - **Mode A — Side-Question / Spot-Audit (Read-Only):** Isolated read-only subagent with a minimal `<=500`-token contract (question + exact file/rule pointers; zero full chat transcript dump) returning a concise, grounded report.
   - **Mode B — Side-Action / Capture (Bounded Write):** Bounded side-worker or deterministic `R0` CLI (e.g., S.E.E.D. capture, `workbench/inbox/` note) enforcing a **Disjoint-File Collision Guard** (never edits files active/modified in the main thread; zero destructive Git commands), 5 Red Lines enforcement (no `profile/` writes, no Tier-2 secrets, no remote push, no external spend), and a 1-line receipt.
   - **Harness-Owned Routing (`009`) & Privacy (`LAW-06`):** Maps to abstract scopes (`triage` / `bulk_synthesis` / `drafting` in `config/delegation-scopes.yaml`); `tier-1-*` tasks restricted to local/private/ZDR endpoints; supports `/aside` and natural phrases ("on the side", "by the way") without colliding with vendor `/btw`.
   - **Depth-2 Atomic Cap:** Side-workers never spawn subagents or nested C.O.R.E. cycles.
2. **Slice `AS.2` (`standard`, `draft_patch`) — Register & Operationalize (No Shelfware):**
   - `[EDIT]` `capabilities/registry.yaml` — register `cap-aside`.
   - `[EDIT]` `capabilities/skills/davinci/SKILL.md` — wire `aside` into Dynamic Delegation Protocol (Rule 2) and `related_skills` (keep `<150` lines).
   - `[EDIT]` `AGENTS.md` — add a concise operational convention describing when harnesses invoke `aside` (`/aside` or "on the side" requests) so it works across all harnesses without requiring DAVINCI to be pre-loaded.
3. **Slice `AS.3` (`standard`, `smoke_test`) — Live Non-Destructive Operational Spike Test:**
   - Execute a real Mode A read-only side-audit via an isolated `research` subagent and a real Mode B bounded workbench capture, recording verified evidence in `workbench/active/SPIKE_OI-aside-skill.md`.
4. **Slice `AS.4` (`deep`, `report_only`) — Fresh `DEC-06` Independent Implementation Review & Gate-4 Receipt:**
   - Fresh reviewer (`reviewer_session_id != builder_session_id`) audits all diffs, spike evidence, and `R0` verification outputs, and writes `continuity/receipts/RECEIPT_OI-aside-skill.md`.

### Out of Scope
- `AGENTS.md` / `concept-ideation` lead-routing governance fix (parked in `workbench/inbox/FOLLOWUP_lead_routing_governance_gap.md`).
- Multi-worker parallel builds or code refactors (`parallel-teamwork`).
- Remote `git push` (Red Line #4).

---

## 2. Exact File Touchlist

- `[CREATE]` `capabilities/skills/aside/SKILL.md` — Canonical `cap-aside` skill contract (`<150` lines).
- `[EDIT]` `capabilities/registry.yaml` — Register `cap-aside` as `active` (`tier-0-public`).
- `[EDIT]` `capabilities/skills/davinci/SKILL.md` — Wire `aside` into Dynamic Delegation Protocol and `related_skills`.
- `[EDIT]` `AGENTS.md` — Add operational convention for `/aside` / side-delegate invocation.
- `[CREATE]` `workbench/active/SPIKE_OI-aside-skill.md` — Live Mode A + Mode B operational spike evidence.
- `[CREATE]` `continuity/receipts/RECEIPT_OI-aside-skill.md` — Fresh `DEC-06` review receipt at Gate-4.

---

## 3. Data Contracts / Interfaces

- **Internal Naming Decision:** Job: lightweight single-shot side-question or bounded side-action without derailing the main thread · Owner: `ivan-bezich` · Proposed identity: `aside` / `cap-aside` (native trigger `/aside`, `tier-0-public`) · Closest siblings: `parallel-teamwork` (heavy 2+ worker orchestration), `seed` (idea vault CLI), `help-me-understand` (in-thread read-only orientation pause) · Vendor collision check: zero collisions with `/btw`, `/fork`, `/tasks`, `/goal`, `/teamwork`, `/swarm`, `/schedule`, `/learn`.
- **Side-Contract Schema (`<=500` tokens):** `mode` (`read_only` | `bounded_write`), `objective`, `target_pointers` (exact paths/rules), `forbidden_paths` (all files currently in-flight in the main thread), `privacy_tier`, `output_format` (`concise_report` | `one_line_receipt`).
- **Mode Guardrails:** Mode A = strictly read-only; Mode B = disjoint non-overlapping writes only, zero destructive Git commands (`checkout`, `reset`, `stash`), and strict 5 Red Lines enforcement.

---

## 4. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`
2. `py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --verify`
