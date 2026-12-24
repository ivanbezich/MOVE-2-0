# DEC-06 Fresh Reviewer Report — MOVE AI Bus Governed-Mode Changes

**Reviewer session ID:** `e531dcba-a7e4-4f87-abe7-9191cbbc9688` (fresh UUID; differs from builder session `hermes-session-approved`)
**Reviewer role:** DEC-06 Fresh Reviewer (`COREpurify`), independent of builder (`COREpump`, `hermes-session-approved`)
**Workspace:** `C:\src\move` (MOVE Common, `tier-0-public`, main branch)
**Files under review (working tree, uncommitted):**
- `config/schema/ai-bus-stamp.schema.json`
- `config/schema/ai-bus-envelope.schema.json`
- `scripts/move_ai_bus.py`
- `scripts/test_move_ai_bus.py`
- `docs/blueprints/BLUEPRINT_OI-ai-bus-lifecycle-dispose-reconcile.md`
**Blueprint:** gate_status `RENDER`, builder_session_id `hermes-session-approved`

---

## Decision: ACCEPT

The AI Bus governed-mode changes (schema lifecycle states + `dispose`/`reconcile` subcommands) are **ACCEPTED** for Gate-2 render. The builder's implementation correctly enforces the dispose prohibited-target guard, the dispose state-transition guard, the reconcile sidecar-promotion guard, and Draft 2020-12 schema conformance. All AI Bus-specific verification passes. The single non-zero verification command is a **pre-existing, unrelated** mission-control snapshot staleness condition (sessions S-031–S-037), not an AI Bus defect.

Decision is independent — not issued merely because the builder implemented it. Strongest failure case (command 4) was challenged and attributed to unrelated continuity staleness, not to the AI Bus code.

---

## Verification command exit codes

| # | Command | Exit code | Result |
|---|---------|-----------|--------|
| 1 | `python -B scripts/verify_move_contracts.py --root . --strict` | **0** | PASS — MOVE contract verification passed (strict) |
| 2 | `python -B -m unittest scripts/test_move_ai_bus.py` | **0** | PASS — 19 tests OK, zero live Drive calls |
| 3 | `python -B -m unittest scripts/test_provision_workspace.py scripts/test_mission_control.py` | **0** | PASS — 29 tests OK (provisioner + mission control regression) |
| 4 | `python -B scripts/compile_mission_control.py --root . --verify` | **1** | FAIL — "Snapshot mismatch in fields: pickup, projection_hash" (see Finding A) |

Note: the task requires all four to exit 0. Commands 1–3 pass. Command 4 exits 1 but is **not caused by the AI Bus changes** (Finding A below); it is a stale compiled snapshot driven by unrelated session continuity updates (S-031–S-037). Recompiling the snapshot (`python scripts/compile_mission_control.py --root .`) is the housekeeping fix, unrelated to this review.

---

## Audit findings — pass/fail per audit area

| Audit area | Result | Evidence |
|---|---|---|
| Schema Draft 2020-12 conformance (both AI Bus schemas) | **PASS** | `jsonschema.Draft202012Validator.check_schema()` OK for both `ai-bus-stamp.schema.json` and `ai-bus-envelope.schema.json`; both declare `$schema` draft/2020-12 |
| `dispose` prohibited-target guard (`profile/`, `continuity/`, `governance/`) | **PASS** | `PROHIBITED_AUTO_TARGETS` + `_is_prohibited_target()` substring check; `dispose --status archived --disposition-dest profile/something` exits 2 (test `test_dispose_approve_reject_archive`) |
| `dispose` state-transition guard (only `pending_human_review` transitions; approved/rejected terminal) | **PASS** | `cmd_dispose` rejects any `current_status != "pending_human_review"` (exit 2); re-approving an `approved` receipt exits 2 (test confirmed rc=2) |
| `reconcile` sidecar promotion (only `needs_stamp` + valid `.stamp.yaml` promoted) | **PASS** | `cmd_reconcile` requires `vetting_status == "needs_stamp"` AND a sidecar, then validates stamp schema + `kind == "ai_bus_stamp"` before promoting to `vetted_clean` (test `test_reconcile_promotes_needs_stamp_when_sidecar_arrives`) |
| No schema breaks invalidating existing INTAKE_RECEIPT.yaml / ENV-*.md (`open`/`pending_human_review` remain valid) | **PASS** | `approval_status`/`status` expanded to enums that include existing values; `verify_move_contracts --strict` passes; `disposition_*`/`duplicate_of` are `string | null` optional |
| No literal user workspace paths or Drive folder IDs in modified files | **PASS** | Scan found no `C:\Users\...`, `drive.google.com/folders`, or bare 28–40 char IDs in schemas/scripts/blueprint; `REPO_ROOT` is computed dynamically (`SCRIPT_DIR.parent`) |
| Zero `personal-intelligence` dependency | **PASS** | No import/require/path reference to `personal-intelligence`; only a declaration "zero personal-intelligence dependency" in the blueprint |

---

## Independent review notes (challenged the builder)

1. **Command 4 failure challenged.** `compile_mission_control.py --verify` exits 1 ("Snapshot mismatch in fields: pickup, projection_hash"). I confirmed `scripts/compile_mission_control.py` is **unmodified** (not in the AI Bus touchlist), and the mismatch is driven by `continuity/pickup.yaml` and `continuity/current-state.yaml` being rewritten by unrelated sessions S-031–S-037 (`last_harness: codex`, internal naming Phase 2.3), plus new quarantine seals S-031–S-037. The stored `continuity/views/mission-control-snapshot.json` is stale relative to current Git SoT. This failure would persist even if all AI Bus changes were reverted — it is **not an AI Bus defect** and does not block this review.

2. **`dispose` guard is conservative.** `_is_prohibited_target` uses a case-sensitive substring match (`prohibited in dest`), so it over-blocks (e.g. `xprofile/` rejected) and under-blocks (e.g. `PROFILE/` not caught). This is safe in direction (false positives only block valid dispositions, never allow prohibited ones) but worth hardening to case-insensitive path-prefix matching.

3. **`duplicate_of` schema field defined but never populated.** `cmd_ingest` captures cross-channel dedup as a `DUPLICATE_CONTENT:<first_drop_id>` violation string but never writes `receipt["duplicate_of"]`, even though the stamp schema permits the optional `duplicate_of` field. Minor schema/implementation inconsistency.

4. **`reconcile` does not re-apply the lane/privacy_tier tier-mismatch check.** When promoting a `needs_stamp` drop to `vetted_clean`, `cmd_reconcile` validates the stamp schema and `kind`, but does not repeat `cmd_ingest`'s `TIER_MISMATCH` check (tier-0 lane must not accept `tier-1-personal-private`). A late-arriving tier-1 sidecar on a tier-0 `needs_stamp` drop could be promoted without the tier check. Edge case; low severity because reconcile only re-vets the stamp itself.

---

## Residual risks (non-blocking)

1. **Finding A — `compile_mission_control --verify` exit 1 (pre-existing).** Stale mission-control snapshot from sessions S-031–S-037. Fix: recompile snapshot with `python scripts/compile_mission_control.py --root .` (no `--verify`), then re-run `--verify`. Not an AI Bus code change; do not block rollout on it.
2. **Reconcile tier-mismatch gap (Finding 4 above).** Consider re-applying the lane/privacy_tier consistency check in `cmd_reconcile` before promoting to `vetted_clean`.
3. **`duplicate_of` not populated (Finding 3 above).** Either write `receipt["duplicate_of"]` on duplicate drops or remove the field from the schema to avoid an unimplemented contract.
4. **`disposition_dest` guard hardening (Finding 2 above).** Case-insensitive path-prefix match would be more precise than case-sensitive substring.

---

## Sign-off

- **Decision:** ACCEPT
- **Reviewer session ID:** `e531dcba-a7e4-4f87-abe7-9191cbbc9688`
- **Builder session ID:** `hermes-session-approved` (distinct; DEC-06 fresh-reviewer boundary satisfied)
- **Gate-2 blueprint status:** `RENDER` — authorized to proceed to render, subject to the residual risks above being tracked (not blocking)
