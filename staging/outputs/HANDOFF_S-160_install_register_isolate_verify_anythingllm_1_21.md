---
session_id: "S-160"
session_count: 160
topic: "Install, register, isolate, verify AnythingLLM 1.21.0 and wire GALILEO ZDR handoff"
harness: "antigravity"
anchored_sha: "95da7ea"
created_at: "2026-12-30T03:48:20Z"
privacy_tier: "tier-0-public"
previous_handoff: "staging/outputs/HANDOFF_S-158_tool_evaluations_openhands_swe_agent_garak_dspy_.md"
---

# S-160 · Install, register, isolate, verify AnythingLLM 1.21.0 and wire GALILEO ZDR handoff · 2026-12-30 · move (tier-0-public) · `95da7ea`

- **Goal** — Use AnythingLLM (local ZDR) for tier-1/offline RAG alongside NotebookLM (tier-0) and optionally clean up legacy Drive leftovers.
- **Decision** — 2026-12-29: 3-layer split locked (Git resources.json / non-git C:\src\anythingllm-data / Drive G:\My Drive\00_MOVE_Engine\10_Assets); local-anythingllm promoted to active (zdr_status: zdr); cap-galileo updated with AnythingLLM Local ZDR RAG Handoff and comparison table.
- **Superseded instruction** — Supersedes S-110 return point; preserves all default spend/push/profile-write holds.
- **Checkpoint** — Completed and pushed move@95da7ea to origin/main (views hash=a2e773f2fa4ad47f); committed ivan-bezich@5171fab locally (no remote). End-to-end API RAG smoke test passed (HTTP 200, top_score=0.765, cleanup HTTP 200). Pre-existing unrelated dirty files in move left untouched.
- **Return point** — Session closed cleanly after push of move@95da7ea.
- **Owner** — ivan-bezich
- **Next action** — Optional: delete empty MOVE-Assets and legacy Drive setup folders (10-LLM- with 4.7 GB duplicate models/engines + old .env/comkey); optionally back up ANYTHINGLLM_API_KEY via local masked PowerShell command.
- **Evidence**
  - move@95da7ea
  - ivan-bezich@5171fab
