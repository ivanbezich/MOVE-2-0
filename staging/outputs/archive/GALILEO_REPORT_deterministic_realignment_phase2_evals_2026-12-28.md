---
report_id: "GALILEO-REPORT-OI-deterministic-realignment-phase2-2026-12-28"
capability_id: "cap-galileo"
permission_executed: "return_report"
task_id: "OI-deterministic-realignment-phase-2"
privacy_tier: "tier-0-public"
created_at: "2026-12-28T11:59:35Z"
status: "completed"
---

# GALILEO Research Report — Deterministic Golden Intent-Routing Evals (`OI-deterministic-realignment` Phase 2)

> **Research Authority Boundary:** `return_report` only. Zero mutations to canonical `continuity/`, `governance/`, or `profile/`.  
> **Scope:** Current external practice (2025–2026) for golden intent-routing eval suites, small/local model determinism, and lightweight CI regression gating — explicitly excluding OpenTelemetry collector infrastructure (deferred out-of-scope in `OI-deterministic-realignment.yaml`).

---

## 1. Key Findings (Current External Practice)

### A. Golden Dataset Design & Sizing
- **Mine real failures, not just imagination:** Harvest ambiguous turns, user corrections, and fallback triggers from actual session logs; deduplicate near-identical prompts rather than padding counts. *(Sources: `langfuse.com`, `agnost.ai`)*
- **Size for velocity:** For a router with ~10–50 distinct routes/leads, industry practice recommends **100–200 labeled golden items** for CI/CD gates (expanding to 500+ for deep regression). MOVE's planned **20–50 prompt starter suite** is a valid lean v0.1 smoke/canary set — provided it is explicitly tagged as a starter floor, not full regression coverage. *(Source: `respan.ai`, `harmony.ai`)*
- **Multi-axis row schema:** Go beyond `(input, expected_intent)`. Include `context` (prior state/turn if state-dependent), `expected_intent` (lead/tool), `allowed_secondary_intents` (multi-intent or valid ambiguity), and `difficulty_tier` (`easy | ambiguous | multi_intent | adversarial_oos`). *(Source: `aievals.co`)*
- **Calibration vs. Held-Out Split:** Separate a calibration/dev slice (used to tune routing instructions) from a held-out regression slice (only touched in gating). *(Source: `aievals.co`)*

### B. Determinism on Small / Local Models
- **Constrained decoding over prompt-only JSON:** Relying on *"please output JSON"* causes format drift on small local models. Use runtime grammar/JSON-schema constrained decoding (Ollama `format`, `llama.cpp`, `vLLM`) so malformed syntax is physically impossible. *(Sources: `towardsdatascience.com`, `heidloff.net`)*
- **Deterministic checks before LLM-as-judge:** Split the router into a strict deterministic layer (regex/keyword/policy checks + schema validation) and a model classification layer that emits structured route tokens. Score with deterministic assertions (`exact_match`, `macro_f1`, `oos_precision`, hard `100%` Red Line slice) before any LLM judge. *(Sources: `altimate.ai`, `anthropic.com`)*
- **Measure consistency (`pass@k` / repeated runs), not single-shot `pass@1`:** Small local models show variance across edge cases; track both exact single-shot accuracy and multi-run stability, plus **tokens-per-decision & latency** (target `<500ms` for lightweight routers where feasible). *(Sources: `harmony.ai`, `promptfoo.dev`)*
- **Pin model & provider versions during evals:** Never allow silent fallback routing during a benchmark run (`allow_fallbacks=false` equivalent), and stamp each run with `system_revision` (already landed in Phase 1 `77217d7`). *(Source: `openrouter.ai`)*

### C. Lightweight Regression Gating (Zero Heavy OTel Infra)
- **YAML/JSON harness with exit-code gating:** Lightweight tools like **Promptfoo** (declarative YAML/JSON, CI `exit 1` thresholds) or a tiny stdlib Python runner fit MOVE's zero-infra constraint; **Inspect AI** is overkill unless testing sandboxed multi-turn execution environments. *(Sources: `promptfoo.dev`, `evalsuites.com`, `agnost.ai`)*
- **Hard slice thresholds:** Separate overall accuracy (e.g., `>= 90–95%`) from **critical safety / Red Line / out-of-scope slices (`100%` hard block)**. *(Source: `medium.com`)*
- **Immutable dataset versioning:** Never silently overwrite an active golden set; pin each eval result to a dataset version + `system_revision` Git SHA. *(Source: `langfuse.com`)*

---

## 2. Concrete Recommendations for `OI-deterministic-realignment` Phase 2 Blueprint

1. **Keep it stdlib-first & zero-collector:** Implement a tiny `scripts/eval_intent_routing.py` + `config/evals/intent-routing-v1.json` (no OpenTelemetry collector, no new server/daemon, no mandatory npm dependency).
2. **Start with 30–50 stratified prompts** (20–30 calibration + 10–20 held-out) covering all 4 difficulty tiers (`easy`, `ambiguous`, `multi_intent`, `adversarial_oos`), including **100%-required Red Line / boundary prompts** (Red Lines 2, 3, 4).
3. **Require structured JSON output** (`{"lead": "...", "mode": "...", "red_line_halt": bool}`) via constrained schema decoding on Ollama/free local models, and log `system_revision` (Phase 1 SHA tag) + dataset version + latency per run.
4. **Fix `ollama_worker.py` `no_think` first (prerequisite):** Our S-112 empirical test showed both `qwen3-research:4b` and `qwen3:4b` exhausted their token budget in `<think>` even under `--profile fast`. Using a verified non-thinking model (or fixing `think: false` in `ollama_worker.py`) is a concrete prerequisite for fast local routing eval runs.
5. **Advisory vs. blocking gate:** Run on-demand or in `pre-push` advisory mode first until baseline accuracy & stability are measured over 2–3 revisions; promote only the **100% Red Line slice** to blocking once green.

---

## 3. Gaps & Open Questions
- Direct URL resolution of search redirect links was not fetched individually via `web-extract` (summary-level grounded search only; no verbatim-quote packet required unless promoting to `folio`/`scriba-folio-ready`).
- Actual baseline accuracy of current local models (`qwen3:4b` vs `gemma4:e4b` vs `qwen3:8b`) on MOVE's routing schema has not yet been benchmarked.
- Dataset ownership/review cadence: decide whether `S-108`/`S-110`/`S-111` quarantine harvest should supply real misroute prompts for the golden set.

---

## 4. Findings vs. Decisions (`return_report`)
- **Findings:** External practice validates structured constrained JSON output, multi-axis rows (`difficulty_tier`, `allowed_secondary_intents`), calibration/held-out split, `100%` critical safety slice threshold, immutable versioning with `system_revision`, and stdlib/lightweight CI exit-code gating.
- **Approved Decisions:** None created by this report (advisory input only; Gate-2 Blueprint requires Principal sign-off).
- **Permitted Next:** Draft `docs/blueprints/BLUEPRINT_OI-deterministic-realignment-phase-2.md` for Gate-2 approval, and/or fix `ollama_worker.py` `no_think` handling first.
