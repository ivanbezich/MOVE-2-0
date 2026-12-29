# Canonical Lifecycle Engine State Contract (`cap-lifecycle-gate-router`)

Any work item crossing a session or agent boundary carries this YAML header (stored in the Gate-1 Brief, canonical Gate-2 Blueprint at `C:\src\move\docs\blueprints\BLUEPRINT_<ID>-<slug>.md`, or Handoff Packet):

```yaml
corestream_state:
  item_id: "OI-XXX | SEED-XXX"
  phase: "CONCEIVE | ORGANIZE | RENDER | EVOLVE"
  subsystem: "COREspark | COREpulse | COREpump | COREpurify"
  gate_status: "IN_PROGRESS | AWAITING_GATE_1 | AWAITING_GATE_2 | AWAITING_GATE_3 | AWAITING_GATE_4 | HALTED | CLOSED"
  privacy_tier: "tier-0-public | tier-1-personal-private | tier-2-secrets"
  active_agent: "antigravity | chatgpt-plus | hermes | ollama-local | copilot-tier0 | claude-cowork | codex | unassigned"
  artifact_pointer: "<repo-relative path to Promotion Brief, Blueprint, or Diff/PR>"
  # Optional Independent Implementation Review fresh-context provenance (validated by scriba when both are set):
  builder_session_id: "<optional builder session/conversation ID>"
  reviewer_session_id: "<optional fresh reviewer session/conversation ID (!= builder_session_id)>"
```
