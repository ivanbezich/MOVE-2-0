# Overnight Bounded Doc-Audit Brief (`technical-writer` + `SCRIBA L2`)

- **Created:** `2026-12-27` (`main @ a84c753`)
- **Privacy Tier:** `tier-0-public` (zero secrets, zero `profile/` writes, zero `private-vault` files)
- **Safety Boundary:** **Read-only analysis & draft patch proposals only.** Zero silent edits to canon, zero `git commit`, zero `git push`.
- **Execution Target:** Local Ollama cooldown queue (`run-cooldown-jobs.ps1`, `node="local"`, zero paid credits)

## Scope (Grounded in `docs_staleness_checker.py` + `docs/catalog.yaml`)

1. **Job 1 — Architecture Manuals Drift Audit (`profile: research`, `node: local`):**
   Compare `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md`, `docs/architecture/MOVE_2_1_HOLONIC_ARCHITECTURE.md`, and `docs/architecture/CORE_COREstream_Engine_Whitepaper.md` against current `AGENTS.md` and `governance/core-lifecycle.md` (3 Fast-Track Modes + Mission Control `DAVINCI Takeover` + `SCRIBA L2/L3` gates). Return a concrete section-by-section drift list and exact proposed updates.
2. **Job 2 — Roadmap & AI Bus Charter Drift Audit (`profile: research`, `node: local`):**
   Compare `docs/ROADMAP.md`, `docs/ai-bus/BUS_AGENTS.md`, and `docs/ai-bus/README.md` against `governance/inter-agent-protocol.md` (`v1.1.0`, 5-layer taxonomy, 3-way ACP disambiguation, Layer 1 human channel adapters). Return stale claims, missing references, and concise rewrite suggestions.
3. **Job 3 — `docs/catalog.yaml` Coverage Proposal (`profile: fast`, `node: local`):**
   Propose exact YAML entries to add `governance/core-lifecycle.md`, `governance/inter-agent-protocol.md`, `docs/operational/workflow-menu.md`, and `apps/sync-tower-mvp/MANUAL.md` (plus `VERSION` / `ROADMAP.md`) into `docs/catalog.yaml`, flagging any missing owners.
4. **Job 4 — `SCRIBA L2` & Role-Pack Priority Plan (`profile: fast`, `node: local`):**
   Review `docs/catalog.yaml`'s 5 `placeholder` role packs (`security-dpia`, `ai-prompt-memory`, `qa-evals`, `devops-sre-finops`, `operator-end-user`) and emit a ranked authoring order with minimal viable outlines (keep concise, no boilerplate bloat).

## How to Run Offline & Review Tomorrow

```powershell
# Run queued cooldown jobs offline:
C:\Users\Ivan\.gemini\config\plugins\ollama-local\scripts\run-cooldown-jobs.ps1
```

Next session: inspect `ollama_queue_results` (`RUN_SUMMARY.md`), verify every kept claim against Git SoT (`SCRIBA L2`), and only then apply approved doc updates.
