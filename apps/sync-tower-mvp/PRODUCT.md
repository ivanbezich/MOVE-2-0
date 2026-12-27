# Product — Sync-Tower MVP (Alternative Visualizer)

- **Surface Mode:** Operate
- **Platform:** Zero-dependency Python stdlib BFF (`http://127.0.0.1:8788`) + React / Vite / TypeScript / Tailwind SPA
- **Branch / Isolation:** `exp/sync-tower-mvp` (`.worktrees/sync-tower-mvp/`) — leaves `main` and incumbent `apps/sync-tower/` (`http://127.0.0.1:8787`) completely untouched.
- **Users:** Ivan (Principal) and MOVE operators across harnesses (`antigravity`, `hermes`, `codex`)
- **Primary Job-to-be-Done:** Provide a faster, keyboard-first, zero-venv alternative Mission Control visualizer over live MOVE continuity state (`C:\src\move` or any registered holon) with side-by-side Dual-Deck priority triage, canonical 6-lane board, Principal Gates & Independent Implementation Review verification queue, Stage 3.5 Quarantine & Event timeline, and deep-linkable read-only Artifact Inspector.
- **Constraints & Non-Goals:**
  - **Loopback-only (`127.0.0.1:8788`):** Zero external network calls, zero font CDNs, zero telemetry.
  - **Git SoT & `LAW-01`:** Read-only over `continuity/views/mission-control-snapshot.json`; all work-item mutations route strictly through `scripts/mission_control_transition.py`.
  - **Zero Tier-2 Secrets:** No credentials, tokens, or `.env` files in UI or backend state.
  - **No `main` mutation:** Built and verified entirely in the isolated worktree for morning review.
