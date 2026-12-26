---
corestream_state:
  item_id: "OI-routing-maintenance-and-resource-audit"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  builder_session_id: "01283140-6542-481e-a457-2dacc3e1ed65"
  reviewer_session_id: "del_0c18acea"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-routing-maintenance-and-resource-audit.md"
---

# Gate-2 Execution Blueprint — Routing Maintenance & Resource Audit

- **Source:** `OI-routing-maintenance-and-resource-audit` (`workbench/active/CONCEPT_OI-routing-maintenance-and-resource-audit.md`, Gate-1 approved 2026-12-26)
- **Target Repo & Mode:** `C:\src\move` (`public-engine`)
- **Privacy Tier & Plane:** `tier-0-public` | `engine`
- **Execution Mode & Hints (`009`):** `governed` (5 Red Lines + `DEC-06`)
  - **Slice 1 (`scripts/routing_maintenance.py` + `scripts/test_routing_maintenance.py`):** `strength: frontier`, `locality: any_approved`, `scheduling: interactive`, `autonomy: governed`
  - **Slice 2 (`cap-routing-maintenance` + `cap-galileo` extension + `registry.yaml`):** `strength: standard`, `locality: any_approved`, `scheduling: interactive`, `autonomy: governed`
  - **Slice 3 (`AGENTS.md` + continuity closure):** `strength: light`, `locality: any_approved`, `scheduling: interactive`, `autonomy: governed`
- **Fresh Phase-4 Reviewer (`DEC-06`):** Fresh reviewer session (`reviewer_session_id != builder_session_id`)
- **MVP Cutline:**
  - **In:** Deterministic R0 CLI (`sync-diff`, `spike-test`, `telemetry-digest`) + offline `unittest` suite; `cap-routing-maintenance` (`SKILL.md` `< 150` lines) + `capabilities/skills/galileo/references/resource-audit.md`; `registry.yaml` + `AGENTS.md` operationalization; HITL gates on `profile/` and `delegation-scopes.yaml` promotions.
  - **Out:** Autonomous background daemons mutating `profile/`, `resources.json`, or `delegation-scopes.yaml`; continuous real-time latency polling; paid API spend during audits; concrete model or provider names anywhere in `C:\src\move`.

---

## Exact File Touchlist

### Slice 1 — Deterministic R0 CLI & Offline Tests
- `[CREATE]` `scripts/routing_maintenance.py` — Read-only stdlib + PyYAML CLI with 3 subcommands (`sync-diff`, `spike-test`, `telemetry-digest`), zero `profile/` mutations, zero hardcoded endpoints.
- `[CREATE]` `scripts/test_routing_maintenance.py` — Offline `unittest` suite using synthetic fixtures (zero live network calls, zero concrete model/provider names).

### Slice 2 — Skill & GALILEO Extension
- `[CREATE]` `capabilities/skills/routing-maintenance/SKILL.md` — Cohesive skill (`< 150` lines, `tier-0-public`, `009`-compliant) covering `sync`, `spike-test`, `telemetry-digest`, bi-weekly `/schedule` + on-demand triggers, and HITL promotion gates.
- `[CREATE]` `capabilities/skills/galileo/references/resource-audit.md` — `006` `return_report` guide for scheduled/on-demand live `/models` & quota drift discovery handing off to `routing-maintenance`.
- `[EDIT]` `capabilities/skills/galileo/SKILL.md` — Add `routing-maintenance` to `related_skills` and a 1-line reference pointer to `references/resource-audit.md`.
- `[EDIT]` `capabilities/registry.yaml` — Register `cap-routing-maintenance` (`status: active`, `privacy_tier: tier-0-public`).

### Slice 3 — Operationalization & Continuity (Rule 12)
- `[EDIT]` `AGENTS.md` — Add 1-line operational convention pointer for bi-weekly/on-demand `routing-maintenance` under Delegation Scope Policy.
- `[EDIT]` `continuity/items/OI-routing-maintenance-and-resource-audit.yaml` + `[CREATE]` `continuity/receipts/RECEIPT_OI-routing-maintenance-and-resource-audit.md` — Phase 3/4 closure records.

---

## Data Contracts / Interfaces

### 1. `scripts/routing_maintenance.py` Subcommands
- **`sync-diff --register <resources.json> --registry <resource-registry.yaml> [--json]`**
  - Read-only comparison of `resources[]` entries by `resource_id` (`status`, `cost_tier`, `zdr_status`, `routing_endpoint.model`, `routing_endpoint.priority_rank`).
  - Emits JSON/Markdown diff summary (`added`, `removed`, `drifted`, `in_sync_count`). Never writes to `profile/`.
- **`spike-test --register <resources.json> --resource-id <id> [--latency-ms 5000] [--deep-latency-ms 8000] [--expect-json] [--dry-run]`**
  - Enforces `LAW-06` (`tier-1-*` privacy block on non-ZDR free endpoints) before any probe; synthetic `tier-0-public` prompt only; `${VAR_NAME}` env secret resolution via `os.environ` / Windows HKCU (never logged).
  - Pass criteria for `staged -> active` recommendation:
    1. HTTP `200` within latency ceiling (`<= 5000 ms` standard / `<= 8000 ms` deep).
    2. `100%` valid JSON when `--expect-json` is set.
    3. Clean output with zero leaked reasoning tags (`<think>` / `</think>`) or empty/truncated payload.
    4. Verified `LAW-06` `tier-1-*` privacy block for non-ZDR free resources.
- **`telemetry-digest --runtime-dir <dir> [--min-proposal-runs 3] [--json]`**
  - Reads `routing_telemetry.jsonl`, `model_stats.json`, `quota_ledger.json`, and `routing_proposals.yaml`.
  - Surfaces error rates (`404`, `429`, timeouts), average latency, and staged `routing_proposals.yaml` categories with `validated_runs >= 3` for explicit HITL sign-off.

### 2. Governance & Security Invariants
- **Rule 5 (`009`):** Zero concrete model or provider names in `C:\src\move`; all endpoint metadata stays in workspace-local `resources.json` / `profile/resource-registry.yaml`.
- **Rule 6 (`LAW-06`):** `tier-1-*` items hard-blocked from non-ZDR free endpoints; `spike-test` uses synthetic `tier-0-public` payloads only.
- **Rule 2 & 5 Red Lines:** `profile/` and `config/delegation-scopes.yaml` remain strictly HITL-gated; `allow_paid_escalation: false` during audits.

---

## Deterministic Verification Commands (`R0` for Phase 3 `SMOKE-TEST`)
1. `py -3 -B -m unittest scripts/test_routing_maintenance.py -v`
2. `py -3 -B scripts/routing_maintenance.py --help`
3. `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`
4. `py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --verify`

---

## Station 4 (`VALIDATE`) — 6-Gate QA Checklist
- [x] **Canonical State & Path:** `corestream_state` YAML header (`phase: "ORGANIZE"`, `subsystem: "COREpulse"`, `gate_status: "AWAITING_GATE_2"`) at `docs/blueprints/BLUEPRINT_OI-routing-maintenance-and-resource-audit.md`.
- [x] **Fresh-Context Isolation (`DEC-06`):** Separate fresh Phase-4 Reviewer (`reviewer_session_id != builder_session_id`) required before Gate 4.
- [x] **Zero Scope Creep:** Every file in the touchlist maps directly to the Gate-1 approved MVP cutline.
- [x] **Anti-Recursion & Depth-2 Cap:** 1 cohesive skill (`< 150` lines) + 1 `cap-galileo` reference module; max fractal depth = 2.
- [x] **Privacy & Secret Safe:** `tier-0-public`; `${VAR_NAME}` placeholders only; zero concrete model/provider names; `tier-1-*` blocked from non-ZDR free endpoints.
- [x] **Blind-Execution Ready & Fallback Clear:** Exact CLI subcommands, thresholds, touchlist, and `R0` verification commands specified for blind Phase 3 execution.
