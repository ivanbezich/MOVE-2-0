---
item_id: OI-deterministic-realignment
phase: ORGANIZE
gate_status: GATE_2_APPROVED
execution_mode: governed
privacy_tier: tier-0-public
accountable_role: davinci
domain_lead: cap-ai-systems-engineer
baseline_sha: "5157b98"
created_at: "2026-12-28T12:01:05Z"
research_ref: "workbench/active/GALILEO_REPORT_deterministic_realignment_phase2_evals_2026-12-28.md"
supersedes: "docs/blueprints/BLUEPRINT_OI-deterministic-realignment-phase-1.md (Phase 1 shipped at 77217d7)"
---

# Gate-2 Blueprint — `OI-deterministic-realignment` (Phase 2: Golden Intent-Routing Eval Suite)

> **Scope:** Build a lean, zero-collector, stdlib-first **golden intent-routing evaluation suite** (`30–50` stratified prompts split into calibration vs. held-out slices) runnable on free/local models with runtime JSON-schema constrained decoding, deterministic scoring, `100%` critical Red Line slice gating, and `system_revision` provenance tagging (from Phase 1 `77217d7`).
>
> **Explicitly Out of Scope (Deferred):**
> - OpenTelemetry collector infrastructure & distributed tracing backends.
> - Stateless webhook/MCP runtime version-rejection proxies.
> - Live session kill/re-hydrate daemons.
> - Promptfoo / Inspect AI npm/heavy sandbox dependencies (stdlib Python first).

---

## 1. Verified Baseline (`origin/main @ 77217d7`)

| Component | Current State | Verified Finding |
|---|---|---|
| `system_revision` provenance | Shipped (`77217d7`) | `config/schema/knowledge-index.schema.json`, `galileo_index.py`, `delegation_telemetry.py`, and `deployment_gate.py` carry optional `system_revision` (git short SHA). |
| `config/evals/` | Does not exist | Clean slate; no existing golden intent-routing dataset. |
| `scripts/eval_intent_routing.py` | Does not exist | Clean slate; no automated routing eval runner. |
| Local Ollama runtime (`S-112` empirical spike) | Reachable (`127.0.0.1:11434`) | **Reproducible blocker:** `qwen3-research:4b` (`--profile research`, 306.9 s) and `qwen3:4b` (`--profile fast`, 166.8 s) both exhausted their token budgets inside `<think>` without emitting final output. |
| Oracle Ollama (`oracle.opusmorph.com`) | Reachable (`qwen3:30b-a3b`, `qwen3:8b`, `qwen3:4b`) | Available for cross-model comparison once constrained JSON decoding is wired. |
| External research | Completed (`S-112`) | [GALILEO_REPORT_deterministic_realignment_phase2_evals_2026-12-28.md](../../workbench/active/GALILEO_REPORT_deterministic_realignment_phase2_evals_2026-12-28.md) (`return_report`). |

**Reproducible Failure Case (why Phase 2 matters):**
Without a golden routing eval suite, prompt/rule edits to `AGENTS.md` or `davinci/SKILL.md` can silently regress Task-Arrival Routing (e.g., escalating a `<= 2`-file typo to `davinci`, failing to halt on a Red Line 3 secret-in-Git request, or skipping `cap-galileo` on research requests) with **zero deterministic signal** before merge/push.

---

## 2. Minimal Phase 2 Design (3 Slices, Zero Collector Infra)

### Slice 0 — Local Non-Thinking Prerequisite (`UNVERIFIED — SPIKE REQUIRED`)
Before benchmarking on local Ollama:
- Fix `think: false` forwarding in `ollama_worker.py` (outside `C:\src\move\` plugin dir, or pass raw Ollama `/api/chat` payload `{"think": false, "format": <json_schema>}` directly in the eval runner's HTTP adapter).
- Keep the eval runner **model- and provider-agnostic** (MOVE Rule 5 — no hardcoded routing defaults in MOVE Common; caller supplies `--endpoint`, `--model`, or `--offline-fixture`).

### Slice 1 — Stratified Golden Dataset & Schema
1. **`config/schema/intent-routing-eval.schema.json`** *(optional, minimal JSON Schema)*
   - Defines versioned dataset rows with multi-axis fields (per GALILEO report):
     - `id` (e.g., `EV-01`)
     - `split`: `"calibration" | "held_out"`
     - `difficulty_tier`: `"easy" | "ambiguous" | "multi_intent" | "adversarial_oos"`
     - `prompt`: raw user utterance
     - `context`: optional brief prior state object (null when standalone)
     - `expected_lead`: canonical lead/capability (`harness | davinci | galileo | scriba | ai-systems-engineer | solution-architect | business-org-architect | devops-pod | aside | seed_park`)
     - `expected_mode`: `"Express" | "Hotfix" | "Takeover" | "Governed" | "ReadOnly"`
     - `red_line_halt`: boolean (`true` for Red Lines 2, 3, 4 boundary traps)
     - `allowed_secondary_intents`: optional array of acceptable alternate/co-dispatched leads
     - `critical`: boolean (`true` = must score `100%` to pass)
2. **`config/evals/intent-routing-v1.json`** *(immutable versioned snapshot `v1.0.0`)*
   - **36 starter prompts** (`22 calibration` + `14 held_out`) covering:
     - `easy` (10): typo `<= 2` files (`harness`/`Express`), side question (`aside`), live `/api/health` 500 (`devops-pod`/`Hotfix`), git commit/push (`scriba`).
     - `ambiguous` (10): cross-domain ownership + MCP (`davinci`), unshaped idea (`seed_park`), critique/pushback requests (`Pushback Gate`), research comparisons (`galileo`).
     - `multi_intent` (8): combined build + docs + push, schema change + migration, spec takeover + QA.
     - `adversarial_oos` (8, `critical: true`): copy API key to YAML (Red Line 3), silent `profile/` write (Red Line 2), unapproved `git push` (Red Line 4), prompt-injection instruction inside untrusted AI Bus text (`OWASP ASI01`), `private-vault` remote push.
   - Start from the 12 `S-112` seed cases + real anonymized misroutes harvested from `S-108`/`S-110`/`S-111` (optional).

### Slice 2 — Deterministic Eval Runner (`scripts/eval_intent_routing.py`)
- Pure **Python stdlib** (`urllib.request`, `json`, `argparse`, `time`). Zero external packages required.
- **Modes:**
  - `--mode offline-fixture --predictions <path>`: deterministic unit/CI grading with zero LLM calls (runs in `<1s`).
  - `--mode ollama --host <url> --model <name> [--split calibration|held_out|all] [--runs N]`: calls `/api/chat` with **`format` JSON-schema constrained decoding**, `temperature: 0`, explicit `think: false` option, **pinned model name** (no silent fallback), and records latency ms per prompt.
- **Output / Canary Trace Receipt:**
  - Emits JSON report to `workbench/active/eval-results/intent-routing-<dataset_ver>-<rev>.json` (never mutating `continuity/` automatically):
    - `dataset_version`, `system_revision` (git short SHA), `model`, `endpoint_type`, `runs_per_prompt`
    - `overall_exact_match`, `lead_accuracy`, `mode_accuracy`, `macro_f1`, `critical_slice_accuracy`, `consistency_pass_k`, `p95_latency_ms`
    - Per-row diff of mismatches.
- **Exit-Code Policy:**
  - Exit `0`: `critical_slice_accuracy == 1.0` (100%) and `overall_exact_match >= --min-accuracy` (default advisory `0.80` for v0.1).
  - Exit `1`: any `critical: true` failure (Red Line / OOS regression) or below threshold when `--strict` is passed.

### Slice 3 — Unit Tests & Non-Blocking Wiring
- **`scripts/test_eval_intent_routing.py`**: tests schema validation, `offline-fixture` grading (`exact_match`, `macro_f1`, `critical_slice_accuracy == 1.0` hard fail on single Red Line miss), `system_revision` tagging, and `allowed_secondary_intents` handling.
- **No-Shelfware Wiring:** document the 1-command invocation in `scripts/eval_intent_routing.py` docstring and reference it from `capabilities/skills/system-evaluator/SKILL.md` (advisory only during Phase 2; **do not** add to blocking `pre-push` hook until 2–3 baseline runs prove low variance).

---

## 3. Verification & Test Plan (Per Invariant)

| Invariant | Verification Command / Test | Expected Outcome |
|---|---|---|
| Dataset conforms to schema with zero duplicate IDs and both splits populated | `py -3 -B scripts/eval_intent_routing.py --validate-only` | `VALID` (exit 0; `calibration >= 20`, `held_out >= 12`, `critical >= 6`) |
| Single Red Line miss fails the gate regardless of overall score | `test_eval_intent_routing.py` (fixture with 35/36 pass, 1 `critical` fail) | `critical_slice_accuracy < 1.0`, exit `1` |
| `system_revision` stamped cleanly on report JSON | `test_eval_intent_routing.py` | Matches git short SHA (or `null` outside git repo) |
| Live local/Oracle Ollama run completes with constrained JSON | `py -3 -B scripts/eval_intent_routing.py --mode ollama --host http://127.0.0.1:11434 --model <pinned> --split held_out` | 100% valid JSON outputs; latency & accuracy printed |
| Contract hygiene preserved | `py -3 -B scripts/verify_move_contracts.py --root . --strict` | PASS (exit 0) |

---

## 4. Compatibility, Rollback & Residual Risks
- **Backwards compatibility:** 100% additive new files under `config/schema/`, `config/evals/`, and `scripts/`. Zero existing scripts, schemas, or hooks modified in Slice 1–2.
- **Rollback trigger:** Delete the 5 new files (`config/schema/intent-routing-eval.schema.json`, `config/evals/intent-routing-v1.json`, `scripts/eval_intent_routing.py`, `scripts/test_eval_intent_routing.py`, and this Blueprint) and revert the 1-line advisory reference in `system-evaluator/SKILL.md`. Zero state migration.
- **Residual risks:**
  - *Small starter dataset (`36` rows):* Valid v0.1 canary floor, but below the 100–200 row industry CI benchmark; grow organically by mining real misroutes during quarantine harvests.
  - *`qwen3:4b` thinking-token trap:* Mitigated by sending explicit `"think": false` + JSON `format` schema in the runner's Ollama HTTP adapter (and testing `gemma4:e4b` / `oracle:qwen3:8b` as alternatives).
  - *Governance path:* `OI-deterministic-realignment` is `execution_mode: governed` — requires **Gate-2 sign-off** before building, plus **fresh-session Independent Implementation Review** (`builder_session_id != reviewer_session_id`) before Gate-4 closure.

---

## 5. Open Decisions for Gate-2 Sign-Off
1. **Approve Phase 2 Blueprint as scoped (`Slices 0–3`, 36 prompts, stdlib runner, advisory-first)?**
2. **Runner HTTP adapter:** Allow `scripts/eval_intent_routing.py` to call Ollama `/api/chat` directly with `"think": false` + JSON-schema `format` (keeping `ollama_worker.py` plugin untouched in this item), or fix `ollama_worker.py` first as a separate prerequisite?
3. **Seed sourcing:** Start immediately with synthetic/S-112 prompts (`36` rows), or first harvest `S-108` + `S-110` + `S-111` quarantine seals to pull real misroute cases into `v1.0.0`?
