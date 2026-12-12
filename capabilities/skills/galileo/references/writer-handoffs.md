# GALILEO Reference — Structured Writer Handoffs (`citation-packet`)

## 1. Strict Non-Prose & Non-Spawning Rule

- GALILEO **never** writes final prose documentation, tutorials, or release notes.
- GALILEO **never** spawns `technical-writer`, `folio`, or `scriba` autonomously.
- The orchestrator or Commander dispatches downstream writer capabilities using the emitted `citation-packet` (`config/schema/citation-packet.schema.json`).

## 2. Target Role Contracts

### A. `technical-writer`
- **Purpose:** Receives verified `repo_doc`, `gdrive_file`, and `web_reference` citations for internal documentation (`README.md`, `MOVE_2_0_SYSTEM_MANUAL.md`, Diátaxis reference/how-to guides).
- **Packet Rules:** `scriba_cert_required` may be `false`; `privacy_tier` matches the target workspace/repo tier (`tier-0-public` for `C:\src\move\`).

### B. `folio`
- **Purpose:** Receives `tier-0-public` citations for outward public-layer documentation, DevRel tutorials, and quickstarts.
- **Packet Rules (Enforced by Schema & `galileo_index.py`):**
  - `privacy_tier` **must** be `"tier-0-public"`.
  - `scriba_cert_required` **must** be `true` — inputs must pass through `scriba` (`scriba-folio-ready` certification) before `folio` consumes them.
  - When emitting a `folio` packet from a mixed-tier personal index (e.g., `workbench/active/galileo-index.json`), callers **must** pass `--entry-ids` scoped strictly to `tier-0-public` entries (omitting `--entry-ids` selects all entries and will be rejected if any `tier-1-personal-private` entry is present).

### C. `scriba`
- **Purpose:** Receives source-of-truth citation diffs and `external_pointers` metadata for Git SoT truth-checking and `projection-delta.schema.json` emission.
- **Packet Rules:** Includes exact `citations[]`, `conflicts[]`, and `gaps[]` for deterministic truth verification against Git state.

## 3. Packet Fields (`citation-packet.schema.json`)

- `packet_id` (`^[a-z0-9][a-z0-9-]*$`)
- `task_id`
- `target_role` (`technical-writer | folio | scriba`)
- `privacy_tier` (`tier-0-public | tier-1-personal-private`)
- `status` (`ready | needs_review | blocked`)
- `scriba_cert_required` (boolean; forced `true` for `folio`)
- `citations[]` (verified/stale/contradicted entry snapshots with `verified_excerpt`)
- `conflicts[]` (`entry_id`, `contradicts[]`, `conflict_notes`)
- `gaps[]` (missing evidence or unverified questions)
