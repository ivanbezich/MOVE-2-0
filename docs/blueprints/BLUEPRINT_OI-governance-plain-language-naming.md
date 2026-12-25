---
corestream_state:
  item_id: "OI-governance-plain-language-naming"
  phase: "RENDER"
  subsystem: "COREpump"
  gate_status: "GATE_2_APPROVED"
  builder_session_id: "antigravity-425cd4f9"
  reviewer_session_id: null
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_OI-governance-plain-language-naming.md"
---

# Gate-2 Execution Blueprint — Align Governance Rule Names & Codes to Plain Language

- **Work Item:** `OI-governance-plain-language-naming` (`P2-medium`, appetite `s`, track `sprint`, risk tier `T1`)
- **Target Repo & Mode:** `C:\src\move` (`public-engine`)
- **Privacy Tier & Plane:** `tier-0-public` | `engine`
- **Execution Mode & Hints (`009`):** `governed` (Independent Implementation Review + Human Gate Approval Authority) — slice-level `execution_hints` (`r0_deterministic`, `light`, `standard`, `locality: local_preferred`; zero vendor or model names)
- **Phase-3 Builder (`COREpump`) & Fresh Phase-4 Reviewer (`DEC-06`):** `builder_session_id != reviewer_session_id`

---

## 1. Problem Statement & Scope

Cryptic governance codes (`DEC-06`, `LAW-01`..`LAW-06`, `MC-TOPIC-01`, `MC-TRUST-01`, `MC-IDENTITY-01`, `P-02`, `G4b`) currently lead section headings and prose across `AGENTS.md`, `governance/*.md`, and `capabilities/skills/**/*.md`. Additionally, `governance/plain-language-glossary.yaml` currently has a `LAW-01` semantic collision (`Single Active Workspace Isolation` instead of `Human Gate Approval Authority`) and is missing 6 canonical codes (`LAW-04`, `MC-TOPIC-01`, `MC-TRUST-01`, `MC-IDENTITY-01`, `P-02`, `G4b`).

Per the **MOVE Internal Naming Standard (`1.0.0`)** (`governance/internal-naming.md`):
- **Plain-language titles lead everywhere** in headings and first-mention prose (`Independent Implementation Review (DEC-06)`).
- **Codes remain preserved in parenthetical metadata** so backward compatibility, machine grepability, and existing audit trails stay intact.

---

## 2. Canonical 12-Code Glossary Table (+ Existing Entries Preserved)

| Code | Canonical Plain-Language Name | Notes / Fix |
| :--- | :--- | :--- |
| `DEC-06` | Independent Implementation Review | Existing (`role_name: independent implementation reviewer`) |
| `LAW-01` | Human Gate Approval Authority | **Fix** (was erroneously `Single Active Workspace Isolation`) |
| `LAW-02` | Untrusted External Input Rule | Existing |
| `LAW-03` | Scope Protection | Existing |
| `LAW-04` | Anti-Rework Escalation Rule | **New** (halt after 2 consecutive failed attempts) |
| `LAW-05` | Private Vault Local-Only Boundary | Existing |
| `LAW-06` | Data Classification & Per-Plane Isolation | Existing |
| `MC-TOPIC-01` | Mission Control Topic Continuity | **New** |
| `MC-TRUST-01` | Federated Participant Trust | **New** |
| `MC-IDENTITY-01` | Origin-Owned Participant Identity | **New** |
| `P-02` | Privacy-First Compute Routing | **New** |
| `G4b` | Venture & Delivery Pod Gate | **New** |

*(Existing glossary entries for `006`, `007`, `009`, `R0-R4`, `OI-*`, and `COREspark / COREpulse / COREpump / COREpurify` remain intact.)*

---

## 3. Explicit Non-Goals (Scope Protection)

- **Do NOT rename** JSON/YAML schema keys (`dec06_waiver`, `builder_session_id`, `reviewer_session_id`).
- **Do NOT modify** `templates/g4b/`, `continuity/current-state.yaml` historical decision IDs, or historical `continuity/receipts/` and `workbench/outputs/HANDOFF_*.md` files.
- **Do NOT** execute remote `git push` or mutate `profile/` (`profile_write: approval_required`).

---

## 4. Execution Slices (`M1`–`M4`)

### Slice 1 — Glossary Fix & Automated Contract Test (`execution_hints`: `strength: standard`, `locality: local_preferred`)
- `[EDIT]` `governance/plain-language-glossary.yaml` — Fix `LAW-01` to `Human Gate Approval Authority`, add `LAW-04`, `MC-TOPIC-01`, `MC-TRUST-01`, `MC-IDENTITY-01`, `P-02`, and `G4b`.
- `[CREATE]` `tests/test_plain_language_glossary.py` — `unittest` suite verifying YAML load, unique `code` keys, non-empty `plain_name` and `meaning`, presence of all 12 canonical governance codes, and `LAW-01 == "Human Gate Approval Authority"`.

### Slice 2 — `AGENTS.md` & `governance/*.md` Plain-Language Alignment (`execution_hints`: `strength: light`, `locality: local_preferred`)
- `[EDIT]` `AGENTS.md` — Lead with plain-language titles and keep codes in parentheses.
- `[EDIT]` `governance/core-lifecycle.md`, `governance/federated-participant-trust.md`, `governance/harvest-protocol.md`, `governance/holon-inheritance.md`, `governance/internal-naming.md`, `governance/mission-control-topics.md`, `governance/onboarding-protocol.md` — Align headings and first-mention prose to plain-language-first while keeping parenthetical codes.

### Slice 3 — `capabilities/skills/**/*.md` Plain-Language Alignment (`execution_hints`: `strength: standard`, `locality: local_preferred`)
- `[EDIT]` Affected `capabilities/skills/**/*.md` files (31 files identified in `workbench/active/oi_governance_plain_language_inventory.md`) — Align headings and first-mention prose to plain-language-first with parenthetical codes, strictly preserving `<150`-line skill entry caps and YAML frontmatter.

### Slice 4 — Verification & Fresh-Context Independent Implementation Review (`execution_hints`: `strength: r0_deterministic` + `standard`)
- Run `py -3 -m unittest tests/test_plain_language_glossary.py`
- Run `py -3 -B scripts/compile_mission_control.py --root . --verify`
- Run `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict`
- Hand off to a fresh-context session (`builder_session_id != reviewer_session_id`) for Independent Implementation Review (`DEC-06`).

---

## 5. Staged Workbench Inputs & Drafts

- Occurrence Inventory (`R0`): `workbench/active/oi_governance_plain_language_inventory.md`
- Rewrite Drafts: `workbench/active/oi_governance_plain_language_rewrite_draft.md`
- Test Boilerplate Draft: `workbench/active/oi_governance_plain_language_test_draft.py`
