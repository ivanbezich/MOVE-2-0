---
receipt_id: RECEIPT_OI-hermes-harvest-and-reinstall-G4
task_id: OI-hermes-harvest-and-reinstall
capability_id: cap-davinci
active_workspace: C:\src\move
harness: human-ivan
authorizer: Ivan
status: CLOSED
builder_session_id: davinci-session-20261214
reviewer_session_id: ivan-session-20261214
harvest_status: complete
lessons_learned:
  - Always write real newline-delimited YAML frontmatter in closure receipts so mc_pickup deterministic frontmatter parsing succeeds.
harvest_audit:
  skill_workflow: Verified native Hermes CLI reinstall and M2-4b continuation workflow.
  prompt_pattern: Enforced zero escaped-newline receipt generation.
  template_boilerplate: Aligned closure receipt frontmatter with verify_move_contracts Check 6.
  decision_lesson: Keep harness-specific runtime quirks outside MOVE Common (009).
  identity_context: None (tier-0-public operational receipt).
findings_vs_decisions:
  findings:
    - Escaped single-line frontmatter caused mc_pickup closure_gaps warning on OI-hermes-harvest-and-reinstall.
  approved_decisions:
    - Ivan authorized Gate 4 closure of OI-hermes-harvest-and-reinstall (version 2 CLOSED in continuity/items/).
  open_items:
    - None for OI-hermes-harvest-and-reinstall.
  permitted_next:
    - Proceed with MOVE 2.1 architecture and personal project onboarding.
created_at: "2026-12-14T21:00:00-06:00"
---

# Gate 4 Closure Receipt — OI-hermes-harvest-and-reinstall

## Decision
Ivan authorized Gate 4 closure of `OI-hermes-harvest-and-reinstall` (clean Hermes native-CLI reinstall + WhatsApp WinError 5 fix + M2-4b re-test), recorded in `continuity/items/OI-hermes-harvest-and-reinstall.yaml` (`lane: done`, `gate_status: CLOSED`, `version: 2`).
