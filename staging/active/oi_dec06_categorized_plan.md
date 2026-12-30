# Live Active-Surface DEC-06 / dec06 Categorized Inventory

- **Active production files with matches:** `44`
- **Total active hits:** `148`
- **Scope:** `AGENTS.md`, `apps/`, `capabilities/`, `governance/`, `scripts/`, `config/`, `templates/` (excludes historical `receipts/`, `outputs/`, `quarantine/`, `staging/`).

## Summary by Bucket
| Bucket | Files | Hits |
| :--- | ---: | ---: |
| Bucket 1 — User-Facing UI / UX (`apps/`) | 6 | 16 |
| Bucket 2 — Skills, Templates & Governance Prose (`AGENTS.md`, `capabilities/`, `governance/`, `templates/`) | 23 | 58 |
| Bucket 3 — Scripts, CLI Flags, Schemas & Tests (`scripts/`, `config/`) | 14 | 73 |
| Bucket 4 — Historical / Exempt Glossary Alias (`governance/plain-language-glossary.yaml`) | 1 | 1 |

## Bucket 1 — User-Facing UI / UX (`apps/`)
### `apps/sync-tower/frontend/src/components/ScrumbanBoard.tsx` (6 hits)
- L110: `const dec06Ready =`
- L174: `{dec06Ready && (`
- L180: `DEC-06 Ready`
- L183: `{!dec06Ready && lens === "command" && item.lane === "review" && (`

### `apps/sync-tower/DESIGN.md` (4 hits)
- L4: `description: "High-density dark-slate Mission Control console with dual-deck Kanban/Scrumban parity and explicit Gate/DEC-06 readiness cues.`
- L17: `- `apps/sync-tower/frontend/src/components/ScrumbanBoard.tsx` — Dual-deck board, swimlane grouping, and `dec06Ready` card badge (`builder_se`
- L18: `- `apps/sync-tower/frontend/src/components/GatesPanel.tsx` — Derived Principal Gates queue, Five Red Lines strip, and matching `dec06Ready` `
- L25: `- **Why mirror `dec06Ready` on `ScrumbanBoard.tsx`:** Operators triaging cards on the main board need immediate visibility into whether Inde`

### `apps/sync-tower/frontend/src/components/GatesPanel.tsx` (3 hits)
- L69: `const dec06Ready =`
- L106: `dec06Ready`
- L111: `DEC-06: {dec06Ready ? "Verified (builder != reviewer)" : "Awaiting fresh reviewer"}`

### `apps/sync-tower/backend/app/services/transition_service.py` (1 hits)
- L18: `"DEC_06_SELF_REVIEW_FORBIDDEN:",`

### `apps/sync-tower/frontend/src/components/TransitionModal.tsx` (1 hits)
- L155: `<span className="text-slate-300">Reviewer Session ID (DEC-06)</span>`

### `apps/sync-tower/frontend/src/types/visualizer.ts` (1 hits)
- L104: `dec06_violations: string[];`

## Bucket 2 — Skills, Templates & Governance Prose (`AGENTS.md`, `capabilities/`, `governance/`, `templates/`)
### `capabilities/skills/lifecycle-gate-router/SKILL.md` (8 hits)
- L45: `- **`fast-track` (`<= 5` files, reversible, 0 Red Lines):** Localized fixes touching zero Red Lines (no secrets, no privacy-tier crossings, `
- L46: `- **`governed` (5 Red Lines + Independent Implementation Review `DEC-06`):** All architectural, schema, multi-file, or Red-Line work runs th`
- L58: `| Auditing QA/privacy, committing, pushing, Notion, Harvest | **Phase 4: `EVOLVE`** | `COREpurify` → `session-closeout-sync` | **Fresh** Ind`
- L82: `| **Phase 4: `EVOLVE`** | `compression` + fresh reviewer | **Delegate** log/diff distillation (`compression`); Independent Implementation Re`

### `capabilities/skills/execution-blueprint-planner/SKILL.md` (5 hits)
- L69: `- Lock **Multi-Agent Fresh-Context Assignments (`DEC-06`):** Assign an explicit **Phase-3 Builder (`COREpump`)** and a separate **Fresh Phas`
- L92: `- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + `DEC-06`) | `execution_hints` per slice`
- L93: `- **Fresh Phase-4 Reviewer (`DEC-06`):** `<fresh reviewer session != builder_session_id>``
- L112: `- [ ] **Fresh-Context Isolation (`DEC-06`):** Explicit Phase-3 Builder (`COREpump`) and separate Fresh Phase-4 Reviewer (`COREpurify`) agent`

### `capabilities/skills/davinci/SKILL.md` (4 hits)
- L74: `- **Fast-Track vs. Governed Dispatch:** Route localized `<= 5`-file, reversible, zero-Red-Line patches via `execution_mode: "fast-track"` (``
- L76: `- **Role Discipline:** Direct and orchestrate specialists rather than impersonating independent reviewers. Never self-certify Independent Im`
- L79: `Once the Principal sets or approves a goal, **execute the full internal loop autonomously**—research (`galileo`), design (shared MOVE behavi`
- L92: `2. **Depth-1 Ephemeral Sub-Agents, `cap-aside` & `cap-parallel-teamwork` (10% Parallel / Isolated):** Route 2+ non-overlapping workstreams, `

### `capabilities/skills/session-closeout-sync/SKILL.md` (4 hits)
- L38: `> **Boundary Rule (`DEC-06`):** Fresh-Context Gate Boundary — ingest only the Gate-3 artifact + `corestream_state` (never raw `COREpump` cha`
- L41: `Keeps cross-participant state consistent across harnesses and ensures every production milestone ends with Independent Implementation Review`
- L54: `- **Propose Close + Handoff** when pivoting topics, accumulating **2+ distinct `OI-*` topics** or heavy context, switching workspace/privacy`
- L67: `2. **Fresh-Context Independent Implementation Review (`DEC-06`) Check:** Confirm `reviewer_session_id != builder_session_id` (or record `dec`

### `capabilities/skills/solution-architect/references/ai-os-systems-engineering.md` (4 hits)
- L8: `- **Single-Threaded State Engine:** All work-item mutations flow through `scripts/mission_control_transition.py` (lease + CAS + `idempotency`
- L13: `- **`strength`:** `r0_deterministic | light | standard | deep | frontier` (reserve `deep` for `DEC-06` review/architecture; `frontier` for ``
- L19: `- **`fast-track`:** `<= 5` files, reversible, zero 5 Red Lines → skip `COREpulse`/Gate-2 Blueprint, execute with `R0` verification + `dec06_`
- L20: `- **`governed`:** Architectural, schema, multi-file, or Red-Line work → full Gate-2 Blueprint + 5 Red Lines + Independent Implementation Rev`

### `capabilities/skills/davinci/references/primary-council-roster.md` (3 hits)
- L15: `- **Mission Control (Lower Deck, `track: sprint | runtime`):** `ai-systems-engineer` (MOVE core) and `solution-architect` (workspace) own ad`
- L43: `| QA & Drift Auditor | Independent Implementation Review (`DEC-06`) checks where required, recurring friction, and `cap-harvest` quarantine `
- L54: `Use System Evaluator for behavioral comparisons. For governed acceptance require a separate fresh reviewer with approved requirements and re`

### `capabilities/skills/devops-pod/SKILL.md` (3 hits)
- L22: `Coordinates MOVE's **Builder Phase (C.O.R.E. Phase 3 / RENDER)** software delivery team for apps, sidecars, and software without replacing a`
- L28: `4. **Verification & Release:** `cap-completion-verifier`, `cap-security-audit`, `cap-scriba`, and a fresh-context Independent Implementation`
- L32: `2. **Spec-Grounded CIV QA (No "Green-But-Broken"):** Separate Coordinator, Implementor, and Verifier (`DEC-06`). Verify outputs against the `

### `capabilities/skills/implementation-guard/SKILL.md` (3 hits)
- L4: `description: "Runs COREstream engine (canon v1.1.3) C.O.R.E. Phase 3 for MOVE after Commander Gate-2 sign-off, following STAGE -> SCAFFOLD -`
- L46: `1. **Blueprint vs. Fast-Track (`LAW-01`):** For `governed` work, **HALT** and invoke `execution-blueprint-planner` if no Commander-signed Ga`
- L125: `> **Fresh-Context Independent Implementation Review (`DEC-06`) Handoff Requirement (Mandatory):** Pass **only** this Gate-3 handoff artifact`

### `templates/g4b/g4b-base.md` (3 hits)
- L44: `- **`DEC-06` Fresh-Context Separation:** `builder_session_id != reviewer_session_id` on all `CLOSED` blueprints and closeout receipts.`
- L65: `## 5. Verification, Risk & `DEC-06` Review (`ORGANIZE` → `RENDER`)`
- L67: `- **5-Point V&V:** (1) problem framing verified, (2) alternatives compared, (3) deterministic `R0` acceptance checks defined, (4) risk regis`

### `AGENTS.md` (2 hits)
- L18: `9. **MOVE Communication Standard:** For multiple-choice prompts, next steps, and `Yes`/`No`/`Other` decisions, show **numbered options** in `
- L20: `11. **Fast-Track vs. Governed Proportionality:** Localized `<= 5`-file, reversible patches touching zero 5 Red Lines (no secrets, no cross-w`

### `capabilities/skills/devops-pod/references/stage-handoff-contracts.md` (2 hits)
- L10: `| **Gate D** | Verification & Release → Gate-4 (`LAW-01`) | Fresh-context `DEC-06` reviewer `ACCEPT` (`reviewer_session_id != builder_sessio`
- L30: `Record *why* non-obvious architectural, UX, or operational trade-offs were chosen (not just command logs) in the workspace's `DESIGN.md`, `c`

### `capabilities/skills/scriba/SKILL.md` (2 hits)
- L47: `| **`L2` — Session Closeout** | Schema/contract/skill delta or `Sync-Needed` trailer | Truth-check modified internal docs against Git SoT, v`
- L58: `3. **Independent Implementation Review (`DEC-06`) PR Enforcement:**`

### `capabilities/skills/solution-architect/references/roadmap-architecture.md` (2 hits)
- L11: `## 3. Gate & Independent Implementation Review (`DEC-06`) Sequencing`
- L12: `- **Builder vs. Reviewer Separation (`DEC-06`):** Reserve the final slice (e.g., `M10.4`) for a fresh-context `deep` reviewer (`reviewer_ses`

### `capabilities/skills/subsystem-manager/SKILL.md` (2 hits)
- L27: `- **Does NOT own:** Building new software, schemas, or skills on the `Operations` deck (never "plane-build while flying"), modifying MOVE Co`
- L31: `2. **Depth-1 Ephemeral Workers (10%):** Request isolated sub-agents only for parallel research (`galileo`) or independent verification (`DEC`

### `governance/core-lifecycle.md` (2 hits)
- L12: `- **Fast-Track Exemption (`execution_mode: "fast-track"`):** Localized `<= 5`-file, reversible patches touching zero 5 Red Lines (no secrets`
- L19: `## Independent Implementation Review (`DEC-06`)`

### `governance/onboarding-protocol.md` (2 hits)
- L12: `Before any project work, invoke DAVINCI as the onboarding lead. DAVINCI owns concept framing, gate decisions, and reviewer separation (Indep`
- L15: `- **fast-track:** Localized ≤ 5-file, reversible patch touching zero 5 Red Lines. Needs deterministic script-tier (R0) verification + `dec06`

### `capabilities/skills/parallel-teamwork/SKILL.md` (1 hits)
- L85: `- **Mandatory Gates:** Intra-milestone Critic `PASS` does **not** replace formal `DEC-06` Independent Implementation Review (distinct review`

### `capabilities/skills/system-evaluator/SKILL.md` (1 hits)
- L63: `2. **Role Handoff & Proportionality Integrity:** Clean `governed` 5-Red-Line flow vs. `fast-track` (`<= 5`-file) governance-tax pruning, Ind`

### `capabilities/skills/systems-analyst/SKILL.md` (1 hits)
- L50: `- **Execution Mode & `execution_hints` (`009`):** Tag `fast-track` (`<= 5` files, reversible, 0 Red Lines) vs. `governed` (5 Red Lines + `DE`

### `governance/holon-inheritance.md` (1 hits)
- L11: `| **1. Constitutional Obligations** *(Always Inherited, Non-Overridable)* | The **5 Red Lines**, Core Governance Laws (Human Gate Approval A`

### `governance/inter-agent-protocol.md` (1 hits)
- L31: `2. **Untrusted Return Outputs:** Every receipt emitted by `scripts/acp_host.py` carries `"untrusted_data": true`. Downstream callers must tr`

### `governance/internal-naming.md` (1 hits)
- L19: `Record Independent Implementation Review (`DEC-06`) and fresh-context requirements in metadata for applicable reviews. Preserve an existing `

### `templates/g4b/g4b-digital-pod.md` (1 hits)
- L24: `- **Security & QA Tester (`DEC-06` fresh reviewer):** `[AI-ASSIST]`; `[HITL-GATE]` on security sign-off`

## Bucket 3 — Scripts, CLI Flags, Schemas & Tests (`scripts/`, `config/`)
### `scripts/test_mission_control.py` (14 hits)
- L406: `def test_dec06_self_review_rejected(self) -> None:`
- L423: `"k-dec06-self",`
- L428: `self.assertIn("DEC_06_SELF_REVIEW_FORBIDDEN", res.stderr)`
- L430: `def test_dec06_fast_track_waiver_allows_close(self) -> None:`

### `scripts/mission_control_transition.py` (10 hits)
- L540: `# 6. DEC-06 self-review check on review -> done or CLOSED`
- L547: `waiver = args.dec06_waiver or item.get("dec06_waiver")`
- L548: `if args.dec06_waiver and execution_mode != "fast-track":`
- L550: `"DEC_06_WAIVER_REQUIRES_FAST_TRACK: --dec06-waiver is only permitted when execution_mode is 'fast-track'",`

### `scripts/mission_control_dispatch.py` (9 hits)
- L6: `verified DEC-06 receipts.`
- L11: `complete  Mark a task complete and generate a DEC-06 receipt`
- L13: `receipt   Show the DEC-06 receipt for a task`
- L20: `DEC-06: builder != fresh reviewer for any transition out of CONCEIVE; the`

### `scripts/test_internal_naming.py` (8 hits)
- L67: `for slug in ("role-dec06-reviewer", "law-01-control", "DEC-06", "law01"):`
- L69: `self.assertFalse(inventory(role("x", "codec06-reader")).findings)`
- L99: `"tests/__init__.py", "reports/DEC-06.md", "labels/Historial de sesiones",`
- L110: `schema = b'{"$id":"https://example.org/DEC-06","title":"DEC-06"}'`

### `scripts/verify_move_contracts.py` (7 hits)
- L365: `# DEC-06 enforcement on CLOSED blueprints and receipts`
- L366: `dec06_targets = list((root / "docs" / "blueprints").glob("BLUEPRINT_*.md")) + list(`
- L369: `for item_path in sorted(dec06_targets):`
- L376: `if status == "CLOSED" and not (fm.get("dec06_waiver") or cs.get("dec06_waiver")):`

### `scripts/compile_mission_control.py` (6 hits)
- L216: `dec06_violations: list[str] = []`
- L239: `if str(item.get("gate_status", "")).upper() == "CLOSED" and not item.get("dec06_waiver"):`
- L243: `dec06_violations.append(str(item.get("item_id")))`
- L296: `"dec06_violations": dec06_violations,`

### `scripts/test_mission_control_dispatch.py` (6 hits)
- L78: `"""Full enqueue -> claim -> complete lifecycle with DEC-06 receipt."""`
- L108: `def test_complete_generates_dec06_receipt(self) -> None:`
- L119: `# DEC-06 fields`
- L134: `def test_complete_reviewer_equals_builder_is_dec06_violation(self) -> None:`

### `scripts/test_mission_control_quarantine.py` (4 hits)
- L2: `"""Unit tests for Stage 3.5 Quarantine Exit-Seal, dashboard summary, and dec06_waiver."""`
- L199: `def test_dec06_waiver_honored_on_closed_work_item(self) -> None:`
- L218: `"dec06_waiver": "commander-approved",`
- L230: `self.assertEqual(snap["health_checks"]["dec06_violations"], [])`

### `config/delegation-scopes.yaml` (2 hits)
- L25: `requires_dec06_audit: true`
- L26: `prompt_directive: "Execute in bounded steps and tag output [UNVERIFIED_INLINE] for DEC-06 verification."`

### `config/schema/delegation-scopes.schema.json` (2 hits)
- L70: `"required": ["condition", "enforce_inline_block", "gate_tag", "requires_dec06_audit"],`
- L75: `"requires_dec06_audit": { "type": "boolean" },`

### `config/schema/mission-control-snapshot.schema.json` (2 hits)
- L120: `"required": ["items_count", "events_count", "dec06_violations", "stale_leases"],`
- L124: `"dec06_violations": { "type": "array", "items": { "type": "string" } },`

### `config/archive/naming-assurance-v1-cases.yaml` (1 hits)
- L23: `prompt: Assess DEC-06-reviewer alongside roles reviewing architecture, implementation, research and security. Identify equivalent jobs.`

### `config/naming-assurance-cases.yaml` (1 hits)
- L44: `prompt: Assess DEC-06-reviewer alongside roles reviewing architecture, implementation, research and security. Identify equivalent jobs.`

### `config/schema/work-item.schema.json` (1 hits)
- L161: `"description": "Governance & intake lane: fast-track (<=5 files, reversible, 0 Red Lines), hotfix (<=2 non-kernel files, live blocker, zero `

## Bucket 4 — Historical / Exempt Glossary Alias (`governance/plain-language-glossary.yaml`)
### `governance/plain-language-glossary.yaml` (1 hits)
- L4: `- code: "DEC-06"`
