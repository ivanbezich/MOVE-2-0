---
item_id: OI-deterministic-realignment
phase: ORGANIZE
gate_status: AWAITING_GATE_2
execution_mode: governed
privacy_tier: tier-0-public
accountable_role: davinci
domain_lead: cap-ai-systems-engineer
baseline_sha: "44c7fe5"
created_at: "2026-12-28T05:06:00Z"
research_ref: "UNVERIFIED — EXTERNAL RESEARCH SKIPPED (Phase 1a is a localized pre-commit ledger parity check; Phase 2 eval suite remains gated on GALILEO external check)"
---

# Gate-2 Blueprint — `OI-deterministic-realignment` (Phase 1a / 1b)

> **Scope (aligned after S-108 → S-109 handoff):**
> - **Phase 1a (implemented here, highest leverage):** Blocking pre-commit `[LedgerParity]` check in `scripts/install_git_hooks.py` when `continuity/items/*.yaml` or `continuity/events.jsonl` are staged, preventing S-107-style drift.
> - **Phase 1b (deferred, avoid shelfware):** Optional `system_revision` (git short SHA) provenance tags on `delegation_telemetry.py` and `galileo_index.py` (+ `config/schema/knowledge-index.schema.json` `additionalProperties: false` update) and `deployment_gate.py`, activated only when a live tombstoning or drift-query consumer exists.
>
> **Deferred (Phase 2):** 20–50 prompt deterministic golden intent-routing eval suite and optional local canary trace receipt. Remains **blocked** on a `GALILEO` external current-practice check (`UNVERIFIED — EXTERNAL RESEARCH SKIPPED` from S-088).
>
> **Out of Scope:** OpenTelemetry collector infra, stateless webhook/MCP version-rejection proxies, live session kill/re-hydrate daemons.

---

## 1. Verified Baseline (`main @ 44c7fe5`)

| File | Current State | Verified Finding |
|---|---|---|
| `scripts/deployment_gate.py` | 533 lines | Runs 6 checks: impact sweep, advisory scan, `verify_move_contracts.py --strict`, `compile_mission_control.py --verify`, conditional live HTTP probe, and `delegation_telemetry.check_delegation_compliance()`. **No `system_revision` check or field.** |
| `scripts/delegation_telemetry.py` | 324 lines | Appends JSONL records to `routing_telemetry.jsonl` (`id`, `ts`, `scope`, `privacy_tier`, `resource_id`, `ms`, `valid`, optional visibility fields). **No `system_revision` parameter or field.** |
| `scripts/galileo_index.py` | 442 lines | Validates/adds/queries entries in `galileo-index.json` against `config/schema/knowledge-index.schema.json`. **No `system_revision` field or `--system-revision` flag.** |
| `config/schema/knowledge-index.schema.json` | 179 lines (`schema_version: 1.0.0`) | **`additionalProperties: false` on BOTH root object and `$defs/indexEntry`.** Adding `system_revision` without updating the schema fails validation. |
| `docs/knowledge/galileo-index.json` | 24 KB | `git diff --stat` is empty (no content delta at baseline). |
| Existing test suites | `scripts/` | `test_delegation_telemetry.py`, `test_deployment_gate.py`, `test_galileo_index.py`. |

**Reproducible Failure Case (why schema-first ordering matters):**
Adding `"system_revision": "44c7fe5"` to an entry in `galileo-index.json` without updating `config/schema/knowledge-index.schema.json` fails `jsonschema.validate()` with `Additional properties are not allowed ('system_revision' was unexpected)`.

---

## 2. Minimal Phase 1 Design

### Slice 1 — Shared Helper & Schema (Dependency First)
1. **`config/schema/knowledge-index.schema.json`**
   - Keep `schema_version` at `"1.0.0"` (strictly backwards-compatible, optional property only).
   - Add optional `"system_revision"` to `$defs/indexEntry.properties` (and optionally root object):
     ```json
     "system_revision": {
       "type": ["string", "null"],
       "pattern": "^[0-9a-f]{7,40}$"
     }
     ```
   - Existing entries without `system_revision` remain 100% valid.

### Slice 2 — Optional `system_revision` Tagging on Writes
2. **`scripts/delegation_telemetry.py`**
   - Add a tiny helper `_resolve_git_short_sha(root: Path | None = None) -> str | None` (fails open to `None` outside a git repo or if `git` errors — never blocks telemetry).
   - Add optional `system_revision: str | None = None` to `record_delegation_event()` (auto-populated from `_resolve_git_short_sha()` only when explicitly requested or when omitted? **Recommendation:** auto-populate on CLI `emit` unless `--no-revision` is passed; keep programmatic default `None` or auto-resolve safely so existing unit tests expecting exact keys remain green).
   - Add `--system-revision` CLI flag on `emit`.
3. **`scripts/galileo_index.py`**
   - Add optional `--system-revision` flag on `add-entry` (and optional auto-fill via `git rev-parse --short HEAD` when `--stamp-revision` is passed; do **not** silently mutate existing entries).
   - Preserve `system_revision` as an optional field in `build_citation_snapshot()`? **No** — keep `citation-packet.schema.json` untouched in Phase 1 to avoid unnecessary cross-schema churn.

### Slice 3 — Extend `scripts/deployment_gate.py` (No Parallel Script)
4. **`scripts/deployment_gate.py`**
   - In `run_gate()` (non-`pre-commit` modes), add `report["system_revision"] = _run_git(root, "rev-parse", "--short", "HEAD")` (or `None` on failure) so every gate JSON/human report records the exact commit SHA verified.
   - Add a lightweight non-blocking advisory warning when `docs/knowledge/galileo-index.json` is in `changed_files` and any newly added entry lacks `system_revision` — never blocks legacy entries.
   - Zero new CLI script, zero new daemon, zero new HTTP port.

---

## 3. Verification & Test Plan (Per Invariant)

| Invariant | Verification Command / Test | Expected Outcome |
|---|---|---|
| Existing indices without `system_revision` remain valid | `py -3 -B scripts/galileo_index.py validate --index docs/knowledge/galileo-index.json` | `VALID` (exit 0) |
| Valid `system_revision` accepted; malformed rejected | `scripts/test_galileo_index.py` (new test cases) | `44c7fe5` passes; `"not-a-sha!"` fails schema validation |
| Telemetry emits `system_revision` when provided / CLI flag | `scripts/test_delegation_telemetry.py` (new test cases) | `resource_id`, `valid`, `error` preserved; `system_revision` written cleanly |
| Gate report carries `system_revision` and advisory check works | `scripts/test_deployment_gate.py` (new test cases) | `report["system_revision"]` matches short SHA; zero regression on `pre-commit`/`pre-push`/`gate3` |
| Full contract hygiene | `py -3 -B scripts/verify_move_contracts.py --root . --strict` | PASS (exit 0) |

---

## 4. Compatibility, Rollback & Residual Risks
- **Backwards compatibility:** All changes are additive and optional. Zero existing callers break; `citation-packet.schema.json` is untouched.
- **Rollback trigger:** Revert the 4 touched files (`knowledge-index.schema.json`, `delegation_telemetry.py`, `galileo_index.py`, `deployment_gate.py`). No data migration or state rewrite required.
- **Residual risks:**
  - *Dirty working tree SHA:* `git rev-parse --short HEAD` reflects the committed base, not uncommitted edits (mitigated by documenting it as a provenance hint, not a cryptographic build attestation).
  - *Governance path:* Because `OI-deterministic-realignment` is `execution_mode: governed`, **Gate-2 approval** is required before edits, followed by a **fresh-session Independent Implementation Review** (`builder_session_id != reviewer_session_id`) before Gate-4 closure.

---

## 5. Open Decisions for Gate-2 Sign-Off
1. **Approve Phase 1 Blueprint as scoped** (`Slices 1–3` above) and begin implementation in `S-109`?
2. **Telemetry default behavior:** Auto-populate `system_revision` on `delegation_telemetry.py emit` CLI calls (recommended), or only when `--system-revision` is explicitly passed?
3. **Phase 2 timing:** Keep deferred until after Phase 1 closes, or trigger `GALILEO` external research in parallel?
