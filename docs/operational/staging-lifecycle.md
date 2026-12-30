# Staging Lifecycle (`staging/{inbox,active,outputs}/`)

Reference for the 4-step file lifecycle in MOVE workspaces and Sync-Tower (`?view=inbox`).

1. **Capture (`staging/inbox/`)** — Drop raw notes, sparks, or drafts into `staging/inbox/`.
2. **Iterate (`staging/active/` — *Scratch / Active Files*)** — Click **Move to Scratch** to refine working files while keeping them visible in Sync-Tower. Files older than `7` days display an amber `Stale · Xd` badge.
3. **Promote (`continuity/items/OI-*.yaml`)** — Click **Promote to `OI-*` Card** to run `scripts/mc_intake.py`, create the tracked Mission Control card, refresh the compiled snapshot, and archive the loose source file to `staging/outputs/archive/` (archived only after `mc_intake.py` exits `0`).
4. **Execute (`staging/outputs/`)** — Track work on the `OI-*` card and write finished deliverables and handoffs to `staging/outputs/`.
