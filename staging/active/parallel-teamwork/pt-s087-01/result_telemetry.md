# Result Summary — `telemetry_minor_fixes`

- **Status:** `completed`
- **Baseline:** `main @ 9d9c9bc`
- **Task Mode:** `build` (atomic, depth 2)

## Changed Files
1. `scripts/mission_control_handoff.py`
2. `scripts/mission_control_dispatch.py`
3. `scripts/test_delegation_telemetry.py`

No other repo files were edited; no `git commit` or `git push` was run.

## Summary of Exact Changes
1. **`scripts/mission_control_handoff.py`** (lines 340–353):
   - Moved reading `continuity/.mc-local/session-start.json` outside `if not eff_start_sha:` so `session_started_at` is loaded even when an explicit `start_sha` is provided, while only filling `eff_start_sha` from `start_data["start_sha"]` when `eff_start_sha` is empty.
   - Preserves existing behavior when `session-start.json` is absent or malformed.
2. **`scripts/mission_control_dispatch.py`**:
   - Added `default_runtime_dir(root: Path | None = None) -> Path` (lines 63–70): returns `root.resolve() / "staging" / "active" / "dispatch"` when `root` is explicitly passed, honoring `MOVE_DISPATCH_DIR` only when `root is None`.
   - In `cmd_complete()` (lines 255–270): passed `cost_tier=task.get("cost_tier")` and `session_id=task.get("session_id")` to `record_delegation_event(...)`. When absent (`None`), `record_delegation_event` omits the keys cleanly without inventing values.
   - **Important note (out-of-scope file):** `scripts/delegation_telemetry.py` also defines `default_runtime_dir(root: Path | None = None)` (which is what `mission_control_handoff.py` imports and calls), and that copy still checks `MOVE_DISPATCH_DIR` before `root`. It was **not** modified because `scripts/delegation_telemetry.py` is outside the strict disjoint `target_files` for this task. Consider applying the same 2-line precedence fix there in a follow-up.
3. **`scripts/test_delegation_telemetry.py`**:
   - Added `test_handoff_loads_session_started_at_with_explicit_start_sha`
   - Added `test_dispatch_complete_emits_optional_cost_tier_and_session_id`
   - Added `test_dispatch_default_runtime_dir_ignores_env_when_root_explicit`

## Verification Output (R0)
Command:
```powershell
py -3 -B -m unittest scripts.test_delegation_telemetry scripts.test_mission_control_handoff scripts.test_mission_control_dispatch scripts.test_routing_maintenance -v
```
Exit code: `0`

```text
test_check_compliance_states (scripts.test_delegation_telemetry.TestDelegationTelemetry.test_check_compliance_states) ... ok
test_dispatch_complete_emits_optional_cost_tier_and_session_id (scripts.test_delegation_telemetry.TestDelegationTelemetry.test_dispatch_complete_emits_optional_cost_tier_and_session_id) ... ok
test_dispatch_complete_emits_telemetry (scripts.test_delegation_telemetry.TestDelegationTelemetry.test_dispatch_complete_emits_telemetry) ... ok
test_dispatch_default_runtime_dir_ignores_env_when_root_explicit (scripts.test_delegation_telemetry.TestDelegationTelemetry.test_dispatch_default_runtime_dir_ignores_env_when_root_explicit) ... ok
test_emit_round_trip_and_routing_maintenance_compat (scripts.test_delegation_telemetry.TestDelegationTelemetry.test_emit_round_trip_and_routing_maintenance_compat) ... ok
test_handoff_loads_session_started_at_with_explicit_start_sha (scripts.test_delegation_telemetry.TestDelegationTelemetry.test_handoff_loads_session_started_at_with_explicit_start_sha) ... ok
test_handoff_returns_delegation_compliance_without_blocking (scripts.test_delegation_telemetry.TestDelegationTelemetry.test_handoff_returns_delegation_compliance_without_blocking) ... ok
test_dry_run_does_not_write (scripts.test_mission_control_handoff.TestMcHandoff.test_dry_run_does_not_write) ... ok
test_monotonic_increment_and_preserves_sources (scripts.test_mission_control_handoff.TestMcHandoff.test_monotonic_increment_and_preserves_sources) ... ok
test_pickup_report_shows_session_count_when_present (scripts.test_mission_control_handoff.TestMcHandoff.test_pickup_report_shows_session_count_when_present) ... ok
test_load_missing_task_returns_none (scripts.test_mission_control_dispatch.TestDispatchModuleFunctions.test_load_missing_task_returns_none) ... ok
test_receipt_save_and_load_roundtrip (scripts.test_mission_control_dispatch.TestDispatchModuleFunctions.test_receipt_save_and_load_roundtrip) ... ok
test_save_and_load_task_roundtrip (scripts.test_mission_control_dispatch.TestDispatchModuleFunctions.test_save_and_load_task_roundtrip) ... ok
test_utc_iso_format (scripts.test_mission_control_dispatch.TestDispatchModuleFunctions.test_utc_iso_format) ... ok
test_claim_non_pending_task_fails (scripts.test_mission_control_dispatch.TestEnqueueClaimComplete.test_claim_non_pending_task_fails) ... ok
test_claim_transitions_pending_to_claimed (scripts.test_mission_control_dispatch.TestEnqueueClaimComplete.test_claim_transitions_pending_to_claimed) ... ok
test_complete_generates_dec06_receipt (scripts.test_mission_control_dispatch.TestEnqueueClaimComplete.test_complete_generates_dec06_receipt) ... ok
test_complete_pending_task_fails (scripts.test_mission_control_dispatch.TestEnqueueClaimComplete.test_complete_pending_task_fails) ... ok
test_complete_reviewer_equals_builder_is_dec06_violation (scripts.test_mission_control_dispatch.TestEnqueueClaimComplete.test_complete_reviewer_equals_builder_is_dec06_violation) ... ok
test_enqueue_creates_pending_task (scripts.test_mission_control_dispatch.TestEnqueueClaimComplete.test_enqueue_creates_pending_task) ... ok
test_target_mismatch_on_claim_fails (scripts.test_mission_control_dispatch.TestEnqueueClaimComplete.test_target_mismatch_on_claim_fails) ... ok
test_list_filters_by_status (scripts.test_mission_control_dispatch.TestListReceiptStatus.test_list_filters_by_status) ... ok
test_list_returns_enqueued_tasks (scripts.test_mission_control_dispatch.TestListReceiptStatus.test_list_returns_enqueued_tasks) ... ok
test_receipt_for_uncompleted_task_fails (scripts.test_mission_control_dispatch.TestListReceiptStatus.test_receipt_for_uncompleted_task_fails) ... ok
test_receipt_returns_dec06_receipt (scripts.test_mission_control_dispatch.TestListReceiptStatus.test_receipt_returns_dec06_receipt) ... ok
test_status_returns_task_state (scripts.test_mission_control_dispatch.TestListReceiptStatus.test_status_returns_task_state) ... ok
test_task_not_found (scripts.test_mission_control_dispatch.TestListReceiptStatus.test_task_not_found) ... ok
test_evaluate_spike_result_gates (scripts.test_routing_maintenance.TestRoutingMaintenance.test_evaluate_spike_result_gates) ... ok
test_spike_test_dry_run_selects_deep_ceiling_and_law06_block (scripts.test_routing_maintenance.TestRoutingMaintenance.test_spike_test_dry_run_selects_deep_ceiling_and_law06_block) ... ok
test_sync_diff_detects_in_sync_and_drifted_entries (scripts.test_routing_maintenance.TestRoutingMaintenance.test_sync_diff_detects_in_sync_and_drifted_entries) ... ok
test_telemetry_digest_aggregates_errors_cooldowns_and_proposals (scripts.test_routing_maintenance.TestRoutingMaintenance.test_telemetry_digest_aggregates_errors_cooldowns_and_proposals) ... ok

----------------------------------------------------------------------
Ran 31 tests in 3.199s

OK
```
