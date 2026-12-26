---
receipt_id: "RECEIPT_OI-a2a-acp-inter-agent-protocol"
task_id: "OI-a2a-acp-inter-agent-protocol"
capability_id: "cap-session-closeout-sync"
active_workspace: "C:/src/move"
privacy_tier: "tier-0-public"
harness: "antigravity"
builder_session_id: "91f1be23-ee50-4c39-9575-d3c5f62b4bb3"
reviewer_session_id: "b50adad3-b759-47b1-9794-630eb6f0d621"
status: "CLOSED"
harvest_status: "complete"
harvest_audit:
  skill_workflow: "No new skill added; Quadrant 2 local ACP v1 stdio host is exposed via scripts/acp_host.py and governed by governance/inter-agent-protocol.md."
  prompt_pattern: "Enforced typed task envelopes (config/schema/acp-task-envelope.schema.json) with additionalProperties: false (Rule 009) and untrusted_data: true on all receipts (OWASP ASI01)."
  template_boilerplate: "Added governance/inter-agent-protocol.md, config/schema/acp-task-envelope.schema.json, scripts/acp_host.py, scripts/test_acp_host.py, and verify_move_contracts.py Check 12/IPC extension."
  decision_lesson: "Keep persistent-stdin framing open across the full ACP v1 JSON-RPC 2.0 lifecycle (initialize -> session/new -> session/prompt -> session/close) so native servers like hermes acp flush replies cleanly, and enforce a deterministic fail-closed 5-Red-Line permission interceptor at the host boundary."
  identity_context: "None in MOVE Common (tier-0-public hygiene verified; zero profile/ mutations)."
findings_vs_decisions:
  findings:
    - "Fresh-context DEC-06 Independent Implementation Review (reviewer_session_id=b50adad3-b759-47b1-9794-630eb6f0d621 != builder_session_id=91f1be23-ee50-4c39-9575-d3c5f62b4bb3) issued ACCEPT on commit d54d471 across Slices 1-3."
    - "All fresh R0 checks passed: 12/12 scripts/test_acp_host.py unittest PASS (0.131s), policy-check deny on profile/soul.md (exit 2, redline_profile_boundary) and allow on workbench/active/draft.md (exit 0, scoped_envelope_write), live read-only ACP v1 probes PASS on Antigravity ACP Server 1.6.4 (172 ms) and hermes-agent 1.1.1 (2744 ms), and verify_move_contracts.py Check 12/IPC PASS."
    - "Pre-existing unrelated Check 6/DEC-06 failure on untracked continuity/items/OI-mermaid-sot-convention.yaml remains untouched outside this item's scope."
    - "Non-blocking hardening notes for future follow-up: drain child stderr in AcpStdioClient to avoid >4KB pipe backpressure on noisy long runs, and add an explicit runtime envelope guard in run_envelope() for CLI callers."
  approved_decisions:
    - "Ivan approved Gate-4 local closure for OI-a2a-acp-inter-agent-protocol on 2026-12-26 (S-063); remote git push remains held per Red Line 4."
  open_items:
    - "Optional future hardening: AcpStdioClient stderr drain thread + runtime envelope validation in run_envelope()."
    - "A2A v1.0 remote HTTP/gRPC peer transport remains explicitly deferred until a live cross-machine holon peer requires it."
  permitted_next:
    - "Authorize remote git push for C:/src/move, run cap-harvest on pending quarantine seals (S-059, S-060, S-062), or resolve the pre-existing DEC-06 error on OI-mermaid-sot-convention.yaml."
lessons_learned:
  - "Separating local sync cross-harness orchestration (ACP v1 stdio + cli_exec fallback) from single-turn MCP offload, async AI Bus handoffs, and deferred remote A2A v1.0 avoids unnecessary local server surfaces while preserving strict OWASP ASI01 and 5-Red-Line boundaries."
  - "Mocking a persistent-stdin ACP v1 stdio subprocess in stdlib unittest verifies both NDJSON framing and live session/request_permission deny/allow interception deterministically offline."
---

# Gate-4 Receipt — OI-a2a-acp-inter-agent-protocol (Slices 1–3)

- **Commit Verified (local-only; remote push held per Red Line 4):**
  - `C:\src\move\` (`main` @ `d54d471`) — `governance/inter-agent-protocol.md`, `config/schema/acp-task-envelope.schema.json`, `scripts/acp_host.py`, `scripts/test_acp_host.py`, `scripts/verify_move_contracts.py` (Check 12/IPC), `docs/blueprints/BLUEPRINT_OI-a2a-acp-inter-agent-protocol.md`, `continuity/items/OI-a2a-acp-inter-agent-protocol.yaml`
- **Fresh-Context `DEC-06` Verdict:** **ACCEPT** (`reviewer_session_id: b50adad3-b759-47b1-9794-630eb6f0d621` != `builder_session_id: 91f1be23-ee50-4c39-9575-d3c5f62b4bb3`).
- **Fresh R0 Verification Results (S-063):**
  - `py -3 -B -m unittest scripts/test_acp_host.py -v` → **12/12 OK** (0.131s)
  - `py -3 -B scripts/acp_host.py policy-check --cwd "C:\src\move" --method "fs/write_text_file" --target "profile/soul.md"` → **DENY** (`redline_profile_boundary`, exit 2)
  - `py -3 -B scripts/acp_host.py policy-check --cwd "C:\src\move" --method "fs/write_text_file" --target "workbench/active/draft.md" --allow-glob "workbench/**"` → **ALLOW** (`scoped_envelope_write`, exit 0)
  - `py -3 -B scripts/acp_host.py probe --harness antigravity` → **PASS** (`Antigravity ACP Server 1.6.4`, 172 ms)
  - `py -3 -B scripts/acp_host.py probe --harness hermes` → **PASS** (`hermes-agent 1.1.1`, 2744 ms)
  - `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict` → **Check 12/IPC PASS** (0 errors on `OI-a2a-acp-inter-agent-protocol`; only pre-existing unrelated error is `Check 6/DEC-06` on untracked `continuity/items/OI-mermaid-sot-convention.yaml`).
