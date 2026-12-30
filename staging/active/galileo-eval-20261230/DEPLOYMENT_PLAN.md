# GALILEO Upgrade — 3-Lens Council Summary & Deployment Plan

- **Session:** `S-170` · **Baseline:** `main@1bd7785` · **Status:** **PLAN READY — AWAITING PRINCIPAL GO/NO-GO (zero canonical edits applied)**
- **Advisory Council:**
  - `cap-ai-systems-engineer` v0.3.0 (via `nvidia-nim-free` / `qwen/qwen4-35b-a3b` + DAVINCI local verification)
  - `cap-business-org-architect` v0.1.1 (via `groq-free` / `openai/gpt-oss-120b` + DAVINCI local verification — hallucinated `staging/flagged` and 48h SLA removed)
  - `cap-solution-architect` v0.3.0 (DAVINCI inline synthesis — interface seam & topology)

---

## 1. The Why / What / What For / How

| Question | Answer |
| :--- | :--- |
| **WHY** | `cap-galileo` v2.1.2 has strong governance boundaries, **but** empirical audit caught 10 live defects (1 `P0` spec contradiction, 4 `P1` integrity/handoff bugs, 5 `P2` research-rigor gaps). Adding prose frameworks alone would become shelfware. |
| **WHAT** | **Extend existing `cap-galileo` CLI, schemas, and references** (zero new DBs, zero new standing daemons) + repair the 6 corrupted tags and 11 `gdrive_file` excerpt classifications + add a concise progressive-disclosure **Knowledge-Seeking Framework Playbook**. |
| **WHAT FOR** | Higher citation trustworthiness (`0` silent tier drops, `0` disguised meta-descriptions), reproducible multi-source research (PRISMA-lite + SIFT lateral reading), and an actually-used True Seeker loop (KCS *Use it, Flag it, Fix it*). |
| **HOW** | Phased, backward-compatible **P0 → P1 → P2** patch sequence inside an isolated branch/worktree, warning-first validation so existing 44 entries & sibling `tier-1-*` indexes never break, gated by deterministic tests + `verify_move_contracts.py --strict` + fresh Independent Implementation Review. |

---

## 2. Alternatives Compared (AI Systems Engineer Verdict)

| Option | Verdict | Rationale |
| :--- | :---: | :--- |
| **No-change** | Rejected | Leaves P0 spec contradiction, corrupted tags, stripped `authority_tier`, and fake `verified_excerpt` entries active. |
| **Graph DB / SQLite rewrite** | Rejected | New runtime & sync surface; overkill at 44 entries (41.4 KB). Revisit only if an index exceeds `>= 250` entries or query latency hurts. |
| **Extend existing CLI/schemas + concise playbook** | **Recommended** | Every needed framework mechanism maps to optional JSON fields + 1 `staging/active/` JSONL log + 1 progressive-disclosure reference doc. |

---

## 3. Minimal Operating Model & KCS Loop (Business & Org Architect)

### KCS "Use It, Flag It, Fix It" (Zero New Ticketing Tool)
1. **Use it:** Consumer (`DAVINCI`, `solution-architect`, `technical-writer`, `folio`) queries `galileo-index.json` or receives a `citation-packet`.
2. **Flag it:** If a source is outdated, blocked, or contradicted, run `galileo_index.py set-status --entry-id <id> --status stale|contradicted --conflict-notes "..."` immediately (existing CLI prints read-only `BACKLINKS` impact).
3. **Fix it:** `GALILEO` (under `return_report`) verifies the replacement via `web-extract` / `repo_doc`, adds the new entry, sets `superseded_by`, and hands off to `SCRIBA` only when committing or certifying `folio` output.

### Measurable KPIs (Realistic Targets)
| KPI | Audited Baseline (`main@1bd7785`) | Target (After P0–P1 + 30d) | Measurement |
| :--- | :---: | :---: | :--- |
| **`authority_tier` coverage** | `14%` (6/44) | `≥ 80%` on new/touched entries | `galileo_index.py validate --stats` |
| **Tag & excerpt integrity** | `6` bad tags + `11` untyped meta-excerpts | `0` malformed tags, `0` disguised meta-descriptions | `galileo_index.py validate` |
| **True Seeker link rate** | `0/44` `contradicts[]`, `0/44` `superseded_by` | `100%` of superseded/disputed entries linked | `galileo_index.py validate` |
| **Flag → Fix latency** | `UNMEASURED` | Track via `updated_at` timestamp (no invented SLA yet) | Git log / Harvest audit |

---

## 4. Phased Deployment Plan (P0 → P1 → P2)

> **Blast-Radius Notice:** Touches `config/schema/*.json` and `scripts/galileo_index.py` (High-Blast-Radius Surface → **Governed lane**: isolated git worktree + deterministic tests + fresh Independent Implementation Review before merging).

### Phase P0 — Integrity & Contract Fixes *(Must land first; ~1 session)*
1. **`capabilities/skills/galileo/SKILL.md` (+ `.agents/` parity mirror):**
   - Resolve Defect #1: clarify *"zero literal tier-1/private Drive IDs or secrets in Git; public `tier-0-public` `drive_file_id` pointers allowed."*
   - Do **not** add a new `references/knowledge-seeking-playbook.md` file — fold the 5 lean habits (GRADE, SIFT lateral reading, KCS *Use it / Flag it / Fix it*, PRISMA-lite `search-log.jsonl`, minimal `related_to[]`) directly into existing `references/deep-research-fanout.md`.
2. **`config/schema/citation-packet.schema.json` + `scripts/galileo_index.py::build_citation_snapshot()`:**
   - Resolve Defect #4: add **optional** `authority_tier` (`A1–A4`) and `certainty` (`high|moderate|low`) to `citation-packet.schema.json` and pass them through in `build_citation_snapshot()`.
3. **`config/schema/knowledge-index.schema.json` (additive, optional fields only — zero new `required` keys!):**
   - Add optional `certainty` (`high|moderate|low`), `excerpt_kind` (`verbatim|asset_descriptor|lead_only`), `stale_after` (ISO date string).
4. **`scripts/galileo_index.py::validate_index_data()` & `cmd_add_entry()`:**
   - Resolve Defect #2: validate tag format (`^[a-z0-9][a-z0-9._/-]{0,63}$`) — **reject new malformed tags on `add-entry`; warn on legacy**.
   - Resolve Defect #5: add normalized `url` / `drive_file_id` / `repo_path` duplicate **warning** in `validate_index_data()`.
   - Resolve Defect #7: validate `accessed_date` ISO-8601 format as a **warning** on legacy.
5. **Data Cleanup (`docs/knowledge/galileo-index.json`):**
   - Repair the **6 malformed tags** (`web-apps-script-*`, `web-drive-*`, `web-workspace-api-*`, `web-cloud-run-*`).
   - Tag the **11 `gdrive_file` meta-description entries** with `excerpt_kind: "asset_descriptor"` (do **not** delete them or invent quotes!).

### Phase P1 — Fold 5 Lean Habits into `deep-research-fanout.md` & Lightweight Links *(~0.5 session)*
1. **No new reference file:** fold the **5 lean habits** (GRADE `authority_tier` + `certainty`, SIFT lateral cross-check, KCS *Use it / Flag it / Fix it*, PRISMA-lite `dr-<run-id>-search-log.jsonl`, minimal `related_to[]`) + Store Ownership anti-duplication rule + 3-mode selector directly into existing `capabilities/skills/galileo/references/deep-research-fanout.md` (and mirror to `.agents/skills/galileo/references/deep-research-fanout.md`).
2. Add optional `related_to[]` (Zettelkasten/A-MEM bidirectional links) and `decision_refs[]` (ADR/RFD links) to `knowledge-index.schema.json`.
3. **Add P1 follow-up flags (non-breaking):**
   - Warn in `galileo_index.py validate` when `verified_excerpt` exceeds `400` chars (current max: `821` chars in `gal-delegation-comparison-table`, median: `195`).
   - Open a tracked decision item to relocate sibling `tier-1-*` durable indexes out of ephemeral `staging/active/galileo-index.json` into sibling `docs/knowledge/galileo-index.json` (do **not** silently move existing workspace files).

### Phase P2 — PRISMA-Lite Audit Log & Optional Toulmin *(~0.5 session)*
1. Add optional `staging/active/dr-<run-id>-search-log.jsonl` template in `references/deep-research-fanout.md` (queries, source/engine, date, included/excluded reason, blocked count).
2. Add `validate --stats` (read-only KPI summary) to `scripts/galileo_index.py` so Harvest / `project-dashboard` can track `authority_tier`, malformed tags, and stale entries deterministically.
3. Optional Toulmin fields (`{claim, evidence_ref, warrant, rebuttal}`) documented for disputed `A1/A2` claims only — **not** forced onto simple lookups.

---

## 5. Verification Tests & Rollback Triggers

### Deterministic Verification Suite (Before Merge)
1. `py -3 -B scripts/galileo_index.py validate --index docs/knowledge/galileo-index.json` → `VALID`, `0` errors, `0` malformed-tag warnings.
2. Round-trip unit test: add temp `A1` entry with `certainty: high` → `emit-packet` → assert `authority_tier` & `certainty` **preserved** in output JSON.
3. Backward-compatibility test: validate an unchanged snapshot of `main@1bd7785`'s `galileo-index.json` against the new schema → **must pass** (0 errors, warnings only).
4. Negative tests: `cmd_add_entry --tags "['drive'"` must fail; duplicate URL must emit warning; `folio` packet with `tier-1` entry must still fail.
5. `py -3 -B scripts/verify_move_contracts.py --root . --strict` → PASS (including `.agents/` ↔ `capabilities/` parity).
6. Fresh-session **Independent Implementation Review** (`builder_session_id != reviewer_session_id`).

### Rollback Triggers (Single-Commit Revert; No Migration Needed)
- Any existing `galileo-index.json` entry (in `move-common` or sibling `tier-1-*` workspace) fails schema validation.
- `.agents/` ↔ `capabilities/` parity check fails.
- `verify_move_contracts.py --strict` reports any new error.
- Downstream consumers (`grounded-citations`, `folio`, `scriba`, `technical-writer`) fail packet import.

---

## 6. Open Decisions for Principal Approval (Before Editing Canonical Files)
1. **Approve Phase P0 + P1 + P2 scope?** (Or start with **P0 only** as a tighter first slice?)
2. **Confirm `tier-0-public` `drive_file_id` policy:** Keep literal public Drive file IDs in `docs/knowledge/galileo-index.json` and update `SKILL.md` wording (Recommended), vs. moving them behind env vars?
3. **Authorize isolated git worktree creation** for implementation after `GO`?
