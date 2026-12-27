# Sync-Tower Roadmap (Versioned)

**Canonical Version Source:** [`VERSION`](./VERSION) (read dynamically by `backend/app/server.py` and exposed on `GET /api/health`)  
**Rollout Status:** `exp/sync-tower-mvp` live on `:8788` during rollout; `:8787` becomes canonical after `apps/sync-tower/` is deprecated and removed.

---

## `v0.2.0-mvp` — Current Rollout Baseline (`:8788`)
- Dedicated Operations & Mission Control boards (`exp/sync-tower-mvp @ fcda53e`).
- Roadmap & Sprints view (`GET /api/roadmap`).
- Session History & live workspace switching (zero-venv Python stdlib backend).
- Single-source-of-truth `VERSION` file wired into `GET /api/health`.

## `v1.0.0` — Mainline Cutover & Legacy Deprecation *(Next — Governed)*
- **Port S.E.E.D. Overlay:** Port read-only `seed_overlay.py` (`GET /api/seed-overlay` via `$env:SEED_VAULT_PATH`, zero Git writes) and the **S.E.E.D.** incubator tab from legacy `apps/sync-tower/` into `apps/sync-tower-mvp/`.
- **Merge & Port Promotion:** Merge `exp/sync-tower-mvp` onto `main`, promote canonical port back to `:8787` (`:8788` retired).
- **Deprecate & Remove Legacy `apps/sync-tower/`:** Verify full test parity + Principal sign-off (Red Line 2), then remove legacy `apps/sync-tower/`.
- **Note on Legacy Reference:** Preserve a clean pointer to the legacy `OutboxDrawer.tsx` / `outbox_service.py` contract before deleting `apps/sync-tower/` so `v1.1.0` builds cleanly from it.

## `v1.1.0` — Dispatch Outbox (Q2/Q3 Multi-Harness Envelopes)
- **Origin Feature (legacy `apps/sync-tower/`):** Slide-over **"Dispatch to Lead (Outbox)"** drawer (`OutboxDrawer.tsx` + `outbox_service.py`), also launched from `Dispatch` on any work item card (pre-filling `item_id` + prompt). *(Renamed from the misleading "Talk to DAVINCI" label to **Dispatch Outbox** — it queues auditable envelopes rather than opening a live chat.)*
- **Upgraded v1.1.0 Scope:**
  - Support all active Q2/Q3 participants under `governance/inter-agent-protocol.md` (zero local A2A HTTP ports):
    - **Q2 Peer Harnesses (`scripts/acp_host.py`):** `antigravity`, `hermes` (`acp_stdio`), and `codex` (`cli_exec`). *(Track fix for `hermes acp` `admitted_turn_failed` observed in S-098.)*
    - **Q3 Async Postal (`scripts/ai_bus.py`):** Queue immutable `tier-0-public` `02_Outbox/` envelopes for web-chat participants (e.g., `gemini-web`).
  - Keep role selector (`DAVINCI`, `SUBSYSTEM_MANAGER`, Builder, Independent Reviewer, custom).
  - Write auditable queued JSON envelopes with command hints first; add live read-only status/receipt polling from `continuity/` and `workbench/active/dispatch/`.
- **Non-Goal:** Zero direct `profile/` writes, zero unapproved remote `git push`, zero hardcoded model/provider names (Rule 5 / Harness-Owned Model Routing).
