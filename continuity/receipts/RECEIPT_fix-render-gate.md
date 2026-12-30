---
receipt_id: RECEIPT_fix-render-gate
task_id: fix-render-gate
item_id: fix-render-gate
phase: RENDER
status: PASS
gate_status: VERIFIED
execution_mode: deterministic
privacy_tier: tier-0-public
branch: fix/render-gate
anchored_sha: a8e335f
generated_at: '2026-12-30T21:04:39Z'
receipt_sha256_prefix: 994e7f42897936d7
exit_code: 0
strict: true
harvest_status: none-needed
lessons_learned:
- Automated deterministic render gate verified all checks with exit code 0 prior to
  emitting receipt_ref.
findings_vs_decisions:
  findings:
  - 'smoke_tests (smoke): PASS (exit=0, 4971ms)'
  - 'verify_move_contracts (contracts): PASS (exit=0, 4534ms)'
  - 'dependency_map (dependencies): PASS (exit=0, 2ms)'
  - 'yaml_md_schemas (schemas): PASS (exit=0, 170ms)'
  approved_decisions:
  - Receipt generated automatically because every deterministic gate check exited
    0.
  open_items:
  - Attach this receipt_ref to the corresponding work item or PR when closing.
  permitted_next:
  - Proceed to independent review or Gate-4 closeout.
checks:
- name: smoke_tests
  stage: smoke
  status: pass
  exit_code: 0
  duration_ms: 4971
- name: verify_move_contracts
  stage: contracts
  status: pass
  exit_code: 0
  duration_ms: 4534
- name: dependency_map
  stage: dependencies
  status: pass
  exit_code: 0
  duration_ms: 2
- name: yaml_md_schemas
  stage: schemas
  status: pass
  exit_code: 0
  duration_ms: 170
---

# Render Gate Receipt — `fix-render-gate`

- **Branch:** `fix/render-gate` (`a8e335f`)
- **Generated:** `2026-12-30T21:04:39Z`
- **Digest:** `994e7f42897936d7`
- **Exit Code:** `0` (`strict=True`)

## Check Summary

| Check | Stage | Status | Exit | Duration (ms) |
| :--- | :--- | :--- | :---: | :---: |
| `smoke_tests` | `smoke` | **PASS** | `0` | `4971` |
| `verify_move_contracts` | `contracts` | **PASS** | `0` | `4534` |
| `dependency_map` | `dependencies` | **PASS** | `0` | `2` |
| `yaml_md_schemas` | `schemas` | **PASS** | `0` | `170` |
