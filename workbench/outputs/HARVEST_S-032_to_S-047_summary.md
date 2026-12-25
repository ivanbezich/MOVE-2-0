# Trace-Grounded Harvest Summary (`S-032` to `S-047`)

- **Date:** `2026-12-25`
- **Diff Anchor:** `2b75223..24b9a00`
- **Seals Audited (13):** `S-032`, `S-033`, `S-034`, `S-035`, `S-036`, `S-037`, `S-039`, `S-040`, `S-041`, `S-042`, `S-043`, `S-045`, `S-047` (`S-038` excluded as a separate AI Bus stream)
- **Proposed `capabilities/`, `governance/`, or `profile/` Mutations:** None (`0`)

---

## 1. Session Clusters Audited

1. **Sync-Tower v2.1 & M14 Roadmap (`S-032..S-033`, `f2b8bf0..96c4dbb`):**
   - Migrated Sync-Tower app paths, verified frontend readiness, applied v2.1 branding, added DAVINCI design roles, and defined M14 intake/harvest/staleness roadmap.
2. **Internal Naming Phases 1–2.6 & 1.0.0 Rollout (`S-034..S-043, S-045, S-047`, `40586ed..24b9a00`):**
   - Formalized `internal-naming` / `system-naming`, universal vocabulary & schemas, proportional creation-workflow checks across 11 skills, identity/alias resolver (`resolve_trigger_alias.py`), versioned application naming inheritance (`check_application_naming.py`, `provision_workspace.py`, `install_naming_baseline.py`), `apps/sync-tower/application-naming.yaml`, `AGENTS.md` standard reference, and Phase 2.6 offline assurance kit (`evaluate_naming_assurance_v2.py`).
   - Executed Antigravity & Hermes live trials (`S-041..S-046`); parked live cross-harness trials and alias activation (`config/trigger-aliases.yaml` remains `aliases: []`).
3. **AI Bus Phase 2 (`4c795b5`, separate `S-038` stream):**
   - Already closed/accepted in its own governed stream; left untouched.

---

## 2. Five Harvest Questions (`governance/harvest-protocol.md` §2)

1. **Skill / Workflow:** Already captured in `internal-naming` (`0.2.0`), `system-naming`, and the 11 creation workflow skills updated in Phase 2.3, plus `AGENTS.md`. No new skill needed.
2. **Prompt / Pattern:** Hermes non-TTY `--oneshot` read-only evaluations avoid `terminal` tool hangs when scoped with `-t file,skills`, and healthy fallback providers must sit in slots 1–3 of `fallback_providers` (harness-local operational note; kept outside `C:\src\move\` per Rule 5 / `009`).
3. **Template / Boilerplate:** Already captured in `workspaces/_template/naming/application.example.yaml`, `scripts/provision_workspace.py`, and `scripts/install_naming_baseline.py`.
4. **Decision / Lesson:** Advisory finding — `scripts/resolve_trigger_alias.py` (`load_catalog`) only accepts `status` in `{"active", "inactive", "private"}`, so any concurrent `status: draft` entry in `capabilities/registry.yaml` causes `test_trigger_aliases.py` (`test_real_registry_and_empty_index`) to raise `invalid_identity`. Recorded as advisory only (no unapproved edit).
5. **Identity / Context Delta:** `OI-internal-naming` `1.0.0` is rolled out and pushed at `24b9a00`; next pinned priority in Mission Control is `OI-native-skill-discovery` (`P0-critical`).
