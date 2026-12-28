# Harvest Receipt — `S-097` to `S-099` (+ S-100 Fast-Track / Workflow-Binding Governance Update)

- **Harvested At:** `2026-12-28T00:52:00Z` (`2026-12-27` local)
- **Seals Consumed:** `S-097.json` (`a87c727..da0c9e4`), `S-098.json` (`da0c9e4..e67794b`), `S-099.json` (`e67794b..409f133`)
- **Privacy Tier:** `tier-0-public` (zero `profile/` writes, zero Tier-2 secrets)
- **Verification Basis:** Trace-grounded against `git show --stat` and `HANDOFF_S-097`–`HANDOFF_S-099`

## 1. Per-Seal Findings (5 Harvest Questions)

| Seal | Range | Verified Outcome | Durable Lesson / Action |
| :--- | :--- | :--- | :--- |
| **`S-097`** | `a87c727..da0c9e4` | Closed `OI-dec06-plain-language-cleanup` (Waves 1–3 + strict verifier flip); fast-tracked Sync-Tower F1+F3 fixes (`76b46f7`). | Isolated reversible UI fixes work cleanly without full Blueprint ceremony. Folded into the unified **Express / Hotfix / DAVINCI Takeover / Governed** model. |
| **`S-098`** | `da0c9e4..e67794b` | Wired Q1/Q2/Q3 session-start, added `config/manifests/codex.yaml`, cut over Sync-Tower v1.0.0 to `:8787`, removed legacy `apps/sync-tower/` with Red Line 2 sign-off. | `hermes acp` probe passes (`2.69s`) but `session/prompt` hits `admitted_turn_failed` (~`32s`). Keep `codex exec` / local fallback expectations explicit. Legacy deletion correctly halted at Red Line 2. |
| **`S-099`** | `e67794b..409f133` | Shipped Sync-Tower v1.1.0 **Dispatch Outbox** (renamed from "Talk to DAVINCI"), upgraded `governance/inter-agent-protocol.md` to `v1.1.0` (5-layer taxonomy, 3-way ACP disambiguation, WhatsApp/Email as Layer 1 adapters), raised `acp_host.py` `session/new` cap `30s→60s`. | **Naming/UX lesson:** Name UI surfaces for their *actual mechanism* (`Dispatch Outbox`, not live chat). **Protocol lesson:** External messaging apps stay strictly Layer 1 Human Interface Adapters (`OWASP ASI01` untrusted inbound). |

## 2. S-100 Harvested Governance Updates (Applied)

- **3 Fast-Track Modes + Governed Lane** (eliminating the `<= 5`-file trap and unifying `Speed:`, `execution_mode`, and `workflow-menu.md`):
  - **`Express`** (`fast-track`): tiny reversible tweak (`<= 2` non-contract files, `<= 3` turns, zero Red Lines).
  - **`Hotfix`** (`hotfix`): live broken flow, rollback-first + targeted test.
  - **`DAVINCI Takeover (Spec-to-Ship)`** (`fast-track`, **Mission Control only**): locked Spec/EPIC → team dispatch per sprint plan inside sandbox/staging target → Spec/Blueprint + docs + live QA + **`SCRIBA L2`** truth-check + short Session Report → **stops at Sign-Off Gate** → Principal reviews, tests live, signs off → promote out of sandbox to official versioned beta (`SCRIBA L3`), close, & harvest. *(Operations Takeover explicitly deferred until the first real Operations project runs as a `SPIKE` under Rule of Three.)*
  - **`Governed`** (`governed`): unsettled schemas, core governance, privacy/security boundaries → full C.O.R.E. Blueprint + fresh Independent Review.
- **Files updated:** `governance/core-lifecycle.md`, `docs/operational/workflow-menu.md`, `capabilities/skills/davinci/SKILL.md`, `AGENTS.md`, `config/schema/work-item.schema.json`.

## 3. Execution-Wiring Audit Note (`/aside` Finding)

- Deterministic scan of 52 active skills (`continuity/receipts/`, `HANDOFF_S-075`–`S-099`, `scripts/*.py`) surfaced real execution gaps: **`cap-scriba`** (`14` receipts, `0` recent handoffs) and **`cap-technical-writer`** (`1` receipt, `0` recent handoffs).
- **Follow-up (optional, before scheduling overnight writers):** Run `scripts/docs_staleness_checker.py` + `SCRIBA L2` to produce a grounded missing-docs queue before running any overnight `technical-writer` sweep.
- **Unconsumed inbox notes observed:** `HARVEST_S-093_socratic_critique_mode_in_reviews.md` (already applied in `a87c727`), `FOLLOWUP_free_model_priority_order.md` (external router/personal workspace target), `SPARK_operations_glidepaths.md` (provisional spark).

## 4. Planned-vs-Actual 3-Line Method Trace
- **Method:** `BIND:cap-harvest` + Socratic Friction Critique Loop (Rule 14)
- **Deviations:** Reordered step 1 (addressed fast-track rules & `/aside` execution-wiring audit before sealing `S-097`–`S-099`, per Principal choice); deferred Operations Takeover rather than drafting speculative rules.
- **Lesson:** Audit *actual execution* in receipts/handoffs (not just registry presence) — and wire under-used roles like `SCRIBA L2/L3` directly into the `DAVINCI Takeover` stop-and-promote gates.
