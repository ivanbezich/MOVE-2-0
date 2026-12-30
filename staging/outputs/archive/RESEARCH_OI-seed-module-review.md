---
receipt_id: "RESEARCH_OI-seed-module-review"
task_id: "OI-seed-module-review"
capability_id: "cap-galileo"
permission_executed: "return_report"
active_workspace: "C:/src/move"
privacy_tier: "tier-0-public"
created_at: "2026-12-27"
status: "completed"
---

# GALILEO Research Note — `OI-seed-module-review` (S.E.E.D. Module Review & MOVE 2.1 Alignment)

## Objective
Evaluate current 2025–2026 engineering and product-operations practices for standalone, vendor-free idea incubators (Markdown/Git RFC + Shape-Up pipelines), intake routers, and roadmap synchronization to inform `OI-seed-module-review`.

## Verified External Findings (`return_report`)
1. **Hybrid Shape-Up + Continuous Discovery Intake:**
   - Pure "no-backlog" Shape-Up loses long-horizon strategic insights, whereas traditional continuous-discovery ticket queues cause backlog bloat and commitment fatigue.
   - Modern teams separate a **non-commitment discovery repository** (where an intake router captures and tags rough sparks) from an **execution betting table** (where work enters active delivery only with a bounded appetite and explicit human commitment).
2. **Zero-Lock-In Markdown Pipelines ("5-Layer Rule"):**
   - Portable Git/Markdown pipelines (`incubator -> RFC -> ADR -> roadmap`) avoid "meta-lock-in" by keeping core YAML frontmatter domain-agnostic and placing tool-specific UI projections or sync bridges in a thin outer adapter layer.
   - Deterministic CLI linters own IDs, schema validation, and link/privacy checks; LLMs assist with triage/critique under human gate authority.
3. **Pre-Gate-1 Red-Team Synthesis (`del_4530f1bf`, `free` tier):**
   - *Stale UI risk:* Sync-Tower reading local `$SEED_VAULT` on demand should use mtime cache-busting (no duplicate DB copy) and display `closed (promoted)` tombstones clearly.
   - *Router misclassification risk:* Default-Safe auto-routing should only catch ambiguous/off-sprint sparks, always emit a 1-line reversible receipt, and send clear workspace bugs/tasks directly to the 5-Line Task-Arrival Card.
   - *Privacy leakage risk:* Sync-Tower's local adapter must read **frontmatter metadata only** (never full markdown bodies), bind strictly to `127.0.0.1`, and exclude `seed-vault` from logs, telemetry, and public snapshots.

## On-Disk Baseline Verified
- `C:\src\seed-pipeline` (`8983af6`, `mode: public-engine`): `.agents/skills.json` already inherits `../move/.agents/skills.json`; `docs/architecture.md:56` still carries legacy `pi:ADR-012` comment example.
- `C:\src\move\capabilities\skills\seed\SKILL.md` (`v0.1.0`) and `whatsapp-baileys` skill actively write to `C:\src\seed-vault` (`mode: private-vault`, local-only).
- `C:\src\move\staging\inbox\SPARK_operations_glidepaths.md` captures the Operations Glidepath counterpart to Mission Control Roadmaps.
