---
session_id: "S-099"
session_count: 99
topic: "sync-tower-v1-1-dispatch-outbox-5-layer-protocol-and-acp-cap"
harness: "antigravity"
anchored_sha: "409f133"
created_at: "2026-12-27T23:58:25Z"
privacy_tier: "tier-0-public"
previous_handoff: "staging/outputs/HANDOFF_S-098_q1_q2_q3_session_start_sync_tower_v1_cutover_pus.md"
---

# S-099 · sync-tower-v1-1-dispatch-outbox-5-layer-protocol-and-acp-cap · 2026-12-27 · move (tier-0-public) · `409f133`

- **Goal** — Test hermes -p laptop-davinci acp to isolate admitted_turn_failed, run async harvest on pending quarantine seals (S-097..S-099), or start next Mission Control item.
- **Decision** — Principal Ivan approved Combo A (Sync-Tower v1.1.0 + .worktrees/sync-tower-mvp cleanup + dist/ rebuild + Hermes ACP trace + S-097/S-098 digest), GALILEO protocol research, adopting 5-layer taxonomy + Q3 AI Bus + Dispatch Outbox + Layer 1 channel adapters (WhatsApp/Email) in governance/inter-agent-protocol.md v1.1.0, renaming Talk to DAVINCI -> Dispatch Outbox, committing locally as 409f133, and pushing e67794b..409f133 to origin/main.
- **Superseded instruction** — Supersedes S-098 return point; replaces Talk to DAVINCI label with Dispatch Outbox; clarifies Zed/JetBrains ACP (Layer 1 harness-as-client) vs IBM ACP (merged into A2A) vs OpenAI/Stripe Agentic Commerce ACP; preserves seed-pipeline @ d7b09eb push hold and default spend/push/profile-write holds.
- **Checkpoint** — main @ 409f133 (0 unpushed; synced with origin/main); Sync-Tower v1.1.0 Dispatch Outbox live on http://127.0.0.1:8787 (pid 36424, dist/assets/index-BTG0OuX3.js verified); .worktrees/sync-tower-mvp removed; governance/inter-agent-protocol.md upgraded to v1.1.0; scripts/acp_host.py session/new timeout raised 30s->60s (clears 70-plugin discovery, but default profile still returns admitted_turn_failed inside Hermes acp/connection.py at ~31.3s). Pending quarantine seals: S-097, S-098, S-099 (S-097/S-098 read-only digest completed).
- **Return point** — main @ 409f133 (synced with origin/main); Sync-Tower v1.1.0 Dispatch Outbox live on :8787; governance/inter-agent-protocol.md v1.1.0 active.
- **Owner** — Ivan / next session
- **Next action** — Run session-start (v0.2.0 Q1/Q2/Q3) and choose between: (1) test hermes -p laptop-davinci acp or create lean automation profile for admitted_turn_failed, (2) async harvest on pending seals (S-097..S-099), or (3) next ranked item (OI-sync-tower-refactoring / OI-workspace-legacy-audit).
- **Evidence**
  - commit 409f133 pushed (e67794b..409f133 main -> main)
  - Sync-Tower v1.1.0 backend tests 9/9 OK; frontend tsc+vite build OK (Dispatch Outbox)
  - scripts/test_acp_host.py 12/12 OK; session/new 60s cap verified live
  - verify_move_contracts.py --root . --strict PASS; compile_mission_control.py --root . --verify PASS
  - GALILEO return_report verified 3-way ACP disambiguation, 5-layer taxonomy, AG-UI/A2UI, ANP/UCP/AP2
