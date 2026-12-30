---
session_id: "S-123"
session_count: 123
stream: "delegation-visibility-rule"
topic: "Restore always-on hybrid Delegation Visibility rule in AGENTS.md"
harness: "antigravity"
anchored_sha: "389bfd3"
created_at: "2026-12-29T01:53:43Z"
privacy_tier: "tier-0-public"
previous_handoff: "staging/outputs/HANDOFF_S-119_move_email_bridge_spike_oracle_deployment_multi_.md"
---

# S-123 · Restore always-on hybrid Delegation Visibility rule in AGENTS.md · 2026-12-29 · move (tier-0-public) · `389bfd3`

- **Goal** — Keep Delegation Visibility visible on every non-trivial turn without inline table fatigue
- **Decision** — Approved 2-line hybrid rule in AGENTS.md (1-line receipt inline; 4-column table on delegation or milestone/closeout) synced to docs/operational/delegation-scope.md
- **Superseded instruction** — Supersedes S-110 return point; preserves all default spend/push/profile-write holds.
- **Checkpoint** — Audited 5 recent transcripts (3/5 skipped delegation-scope.md after 7306d47); applied and verified hybrid rule at 389bfd3; push held.
- **Return point** — MOVE Common main @ 389bfd3 (push held)
- **Owner** — ivan-bezich
- **Next action** — Authorize git push of 389bfd3 if desired, or resume main Mission Control stream
- **Evidence**
  - AGENTS.md
  - docs/operational/delegation-scope.md
