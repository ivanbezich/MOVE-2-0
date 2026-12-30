# GALILEO Reference — True Seeker & Citation Verification

## 1. Status Lifecycle (`verified | stale | contradicted`)

Every entry in `knowledge-index.schema.json` carries a `status` field:
- **`verified`:** Excerpt and claims are directly observed in the referenced source (`gdrive_file`, `web_reference`, or `repo_doc`) on `accessed_date`, with no unresolved contradictions.
- **`stale`:** Source may be outdated, superseded (`superseded_by` points to the newer `entry_id`), or requires re-verification against upstream changes.
- **`contradicted`:** Source conflicts with another indexed source. Must populate `contradicts[]` (list of conflicting `entry_id` values) and `conflict_notes` explaining the discrepancy.

## 2. Contradiction Hunting Rules

1. Never silently overwrite or discard conflicting evidence; record both entries and link them via `contradicts[]`.
2. When a newer authoritative source replaces an older one, set `superseded_by` on the older entry and transition its status to `stale` (or `contradicted` if claims conflict).
3. Surface all active `conflicts[]` and `gaps[]` explicitly in downstream `citation-packet` handoffs.

## 3. Source Hierarchy & Excerpt Verification

1. **Authoritative Repo State (`repo_doc`):** Canonical `governance/`, `config/schema/`, and verified repo files in `C:\src\move\`.
2. **Filed & Verified Drive Assets (`gdrive_file`):** Immutable `drive_file_id` documents retrieved and verified via `gdrive readonly`.
3. **External Web References (`web_reference`):** Canonical `https://` URLs with exact `accessed_date` and non-empty `verified_excerpt`.
4. **Excerpt Rule (`excerpt_kind`):** Every entry **must** include a non-empty `verified_excerpt` (target `≤ 400` chars; full documents stay at source URL, `repo_path`, or Drive asset). Mark non-quote Drive/brand descriptions explicitly as `excerpt_kind: asset_descriptor` instead of disguising them as verbatim quotes (`verbatim`). Use `lead_only` for unverified discovery leads pending extraction.

## 4. GRADE Evidence Grading & KCS "Use It, Flag It, Fix It"

- **GRADE (minimal):** Pair `authority_tier` (`A1–A4`) with optional `certainty` (`high | moderate | low`). Both fields pass through `citation-packet.schema.json` to downstream writers and `SCRIBA`.
- **KCS Solve/Evolve Loop (zero new ticketing tool):**
  1. **Use it:** Pull an entry via `galileo_index.py query` or a `citation-packet`.
  2. **Flag it:** If outdated, blocked, or contradicted during real work, immediately run `galileo_index.py set-status --entry-id <id> --status stale|contradicted --conflict-notes "..."` (emits read-only `BACKLINKS` impact).
  3. **Fix it:** Verify the replacement under `return_report`, add the new entry, link `superseded_by`, and escalate to `SCRIBA` only when committing or certifying `folio` output.

## 5. Boundary vs. Companion Capabilities

- **Durable cross-session knowledge index & writer packets:** `scripts/galileo_index.py` (`cap-galileo`).
- **Task-scoped inline `[n]` citation ledger & verbatim quote verifier:** `capabilities/skills/grounded-citations/scripts/sources.py` (`cap-grounded-citations`).
- **Atomic web page extraction (staging handoff for `web_reference` sources):** `capabilities/skills/web-extract/SKILL.md` (`cap-web-extract`).
- **Pre-canon source & bulk delta-vetting:** `capabilities/skills/concept-vetting/` (`vet_scan.py`, `cap-concept-vetting`).
