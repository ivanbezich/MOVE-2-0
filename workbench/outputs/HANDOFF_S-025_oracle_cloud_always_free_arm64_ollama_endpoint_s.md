---
session_id: "S-025"
session_count: 25
stream: "oracle-ollama-endpoint"
topic: "Oracle Cloud Always Free ARM64 Ollama endpoint setup (Tier-1 resource registered)"
harness: "antigravity"
anchored_sha: "0752628"
created_at: "2026-12-23T21:13:32Z"
privacy_tier: "tier-0-public"
previous_handoff: "workbench/outputs/HANDOFF_S-024_move_2_2_roadmap_m13_m15_sprint_m13_activation_m.md"
---

# S-025 · Oracle Cloud Always Free ARM64 Ollama endpoint setup (Tier-1 resource registered) · 2026-12-23 · move (tier-0-public) · `0752628`

- **Goal** — Verify Cloudflare Access service token env vars locally and optionally wire the remote ARM64 Ollama endpoint into ollama-local as a backup/cron node.
- **Decision** — Provisioned Oracle Cloud Always Free Ampere A1 VM (4 OCPU / 24 GB RAM / 100 GB) within PAYG billing shell + budget alert guard; bound Ollama strictly to localhost behind Cloudflare Tunnel + Access Service Auth; installed qwen3:4b and qwen3:8b; registered resource in personal Tier-1 workspace resources.json (no secrets, raw IPs, or OCIDs in MOVE Common).
- **Superseded instruction** — Supersedes S-022 remote push hold for a6b11f0..d49c70d (now pushed to origin/main); preserves holds on unapproved external spending, future unauthorized remote git pushes, unattended code-edit daemons, and unapproved profile/ writes.
- **Checkpoint** — Complete and verified. Zero changes made to MOVE Common code or S-024 MOVE 2.2 Roadmap pickup state. Remaining user action: save the Cloudflare Access service token Client ID and Client Secret from the open browser modal into password manager / local env vars.
- **Return point** — Personal Tier-1 workspace resources.json (oracle-ollama-arm-01); MOVE Common main stream remains at S-024.
- **Owner** — ivan
- **Next action** — Save the Cloudflare Access service token credentials locally, test authenticated access to the remote Ollama endpoint, and optionally add it as a node in the local Ollama MCP plugin.
- **Evidence**
  - None cited.
