# AI-OS Systems Engineering Reference (`ai-systems-engineer`)

## 1. Runtime vs. Policy Enforcement
- **Prefer Deterministic Enforcement over Prompt Prose:** Whenever a rule can be checked by a script (`verify_move_contracts.py`, `compile_mission_control.py`, JSON Schema validation, unit tests), enforce it in Python/CI rather than relying on LLM memory.
- **Keep `SKILL.md` Lean (`<150 lines`, `description <= 250 chars`):** Put deep reference tables, schemas, and checklists in `references/` (progressive disclosure).

## 2. State, IPC & Quarantine Contracts
- **Single-Threaded State Engine:** All work-item mutations flow through `scripts/mission_control_transition.py` (lease + CAS + `idempotency_key` + Independent Implementation Review + Human Gate Approval Authority). Derived views compile via `scripts/compile_mission_control.py`.
- **Stage 3.5 Quarantine Exit-Seal:** `scripts/mission_control_handoff.py` records immutable session diffs (`start_sha..end_sha`, `touched_paths`, `execution_mode`, `harvest_status`) in `continuity/quarantine/<session-id>.json` (`config/schema/quarantine-seal.schema.json`). Asynchronous `cap-harvest` consumes `pending_audit` seals sequentially against `git diff`.

## 3. Harness-Owned Model Routing-Compliant Workload Sizing (`execution_hints`)
Never hardcode model, provider, or endpoint names in blueprints or work items. Tag work items/slices with abstract `execution_hints` (`config/schema/work-item.schema.json`):
- **`strength`:** `r0_deterministic | light | standard | deep | frontier` (reserve `deep` for Independent Implementation Review / architecture; `frontier` for Anti-Rework Escalation Rule triggers).
- **`locality`:** `local_only | remote_private_tunneled | any_approved` (`tier-1-*` barred from free/logging endpoints).
- **`scheduling`:** `interactive | deferrable | cooldown_preferred`.
- **`autonomy`:** `report_only | draft_patch | gated_interactive`.

## 4. Governance-Tax Pruning (3 Fast-Track Modes vs. Governed — `AGENTS.md` Rule 11)
- **Fast-Track Modes:** **Express** (`<= 2` non-contract files, `<= 3` turns), **Hotfix** (live blocker, rollback-first), and **Mission Control `DAVINCI Takeover`** (locked Spec/EPIC → sandbox build, live QA, `SCRIBA L2`, Sign-Off Gate).
- **`governed`:** Unsettled schemas, core governance, privacy/security boundaries, or Red-Line work → full Gate-2 Blueprint + 5 Red Lines + Independent Implementation Review.
