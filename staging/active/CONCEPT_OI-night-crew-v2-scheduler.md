# Night Crew v2 — LLM Job Scheduler & Auto-Stagger (Gate-1 Concept Brief)

- **Item:** `OI-night-crew-v2-scheduler`
- **Phase:** `CONCEIVE` -> `Gate-1 Approved` (`2026-12-28`, `S-122`)
- **Leads:** `cap-ai-systems-engineer` + `cap-ux-ui-engineer` (under `cap-davinci`)
- **Privacy Tier:** `tier-0-public`
- **Authored:** `2026-12-28` (`S-122`)
- **Blueprint:** `docs/blueprints/BLUEPRINT_OI-night-crew-v2-scheduler.md`

---

## 1. Problem & Goal

Night Crew v1 runs 5 deterministic Python (`R0`) checks with zero LLM calls, so there is no VRAM or API quota contention yet. Once you add **LLM-backed off-hours jobs** (e.g., Ollama cooldown batch synthesis, Hermes/Codex overnight reviews, or scheduled digests), running multiple jobs at the same wall-clock time on the same GPU or provider pool causes VRAM thrashing, rate-limit errors, or silent timeouts.

**Goal:** Extend Night Crew with a **deterministic auto-staggering scheduler** that lets you choose an execution lane (harness/pool), preferred quiet-hours window, and day/time preferences—and automatically distributes jobs across non-overlapping days and time slots without violating `Rule 5` (Harness-Owned Model Routing).

---

## 2. Execution Lanes & Resource Pools (`Rule 5` Compliant)

MOVE Common (`tier-0-public`) must **never** hardcode specific model names or provider fallback chains in Git (`config/routing.yaml` is prohibited). Instead, Night Crew v2 schedules against **abstract execution lanes** and **concurrency pools**:

| Execution Lane | Concurrency Pool | Typical Use Case |
| :--- | :--- | :--- |
| `r0_script` | `r0_cpu` | Deterministic Python checks (`contracts-strict`, `docs-staleness`, etc.) |
| `ollama_local` | `local_vram` | Local GPU/CPU Ollama cooldown batch jobs (`127.0.0.1:11434`) |
| `ollama_oracle` | `oracle_cpu` | Always-free Oracle ARM64 Ollama jobs (`oracle.opusmorph.com`) |
| `harness_hermes` | `cloud_quota` | Hermes CLI overnight read/review tasks |
| `harness_codex` | `cloud_quota` | Codex CLI overnight read/review tasks |
| `harness_antigravity` | `cloud_quota` | Antigravity `/schedule` tasks |

- **Local-only overrides:** Any optional local model/profile preference (e.g., `profile: "deep"` or `profile: "code"`) is stored strictly inside gitignored `continuity/.mc-local/night-crew/config.json`, never in tracked repo files.
- **Runtime resolution:** When a scheduled job fires, the target harness or `ollama_worker` resolves live supply (`local_owned -> always_free -> free -> paid`) so an offline node (like Kaggle Error 1033) never hard-blocks a slot.

---

## 3. Deterministic Auto-Schedule Algorithm (`scripts/night_crew_scheduler.py`)

A pure Python (`R0`) planner computes a conflict-free weekly schedule:

- **Inputs:**
  - Enabled tasks with `frequency` (`every_6h`, `daily`, `weekly`, `manual`), `lane`, `pool`, `estimated_duration_min` (e.g., `5`–`30` min), and optional pinned `days_of_week` / `preferred_time`.
  - Global `quiet_hours` window (e.g., `00:00`–`06:00`), `timezone` (local vs. UTC), and `min_cooldown_gap_min` (e.g., `15` min between same-pool jobs).
- **Algorithm (Greedy Pool-Aware Bin Packing):**
  1. Sort tasks: pinned tasks first, then `weekly` -> `daily` -> `every_6h`, breaking ties by longest `estimated_duration_min`.
  2. For `weekly` tasks, spread across distinct days of the week (e.g., Mon/Wed/Fri) to balance nightly load.
  3. Within each day's `quiet_hours`, place each task into the earliest slot `[t, t + duration + cooldown]` that does not overlap any existing job sharing the same `pool` (`local_vram`, `oracle_cpu`, `cloud_quota`).
  4. Return a **proposed schedule diff** (`old_time/days -> new_time/days`, plus any unplaceable overflow warnings).
- **Explicit Confirmation & Clock Boundary:**
  - The UI shows a **Preview** first; changes are written to `continuity/.mc-local/night-crew/config.json` only when you click **Apply Schedule**.
  - **Clock boundary preserved:** Sync-Tower still does not mutate Windows `schtasks` over HTTP; instead, it outputs the exact updated OS Task Scheduler / `/schedule` command for your review.

---

## 4. Sync-Tower UX/UI (`Operate` + `Read`)

- **Per-Task Card (`Operate`):** Add an **Execution Lane** selector (`R0 Script`, `Local Ollama`, `Oracle Ollama`, `Hermes`, `Codex`) and estimated duration badge alongside the existing `Time` + `M T W T F S S` controls.
- **Auto-Schedule Bar:** Add **`Auto-Schedule (Preview)`** button + quiet-hours window control. Clicking Preview opens an inline diff banner + **Weekly Lane Timeline** (Mon–Sun rows grouped by pool, highlighting any overlap in amber) with **`Apply Schedule`** / **`Cancel`**.

---

## 5. Failure Case, Rollback & Gate-1 Decisions

- **Strongest Failure Case:** A user schedules an `ollama_local` job at `02:00`, but the laptop is asleep or Sync-Tower is closed; or two harnesses (`hermes` and `codex`) hit the same upstream free-API rate limit because both were placed in separate pools instead of `cloud_quota`.
  - *Mitigation:* External OS Task Scheduler / `/schedule` wakes or runs the job, shared cloud providers map to one `cloud_quota` pool, and missed runs are surfaced in `MORNING_BRIEF.md` rather than silently skipped.
- **Rollback:** `night_crew_scheduler.py` is additive and writes only to gitignored `continuity/.mc-local/night-crew/config.json`; reverting removes the scheduler module and keeps v1 `night_crew_runner.py` intact.

### Gate-1 Decisions Needed Before Blueprint
1. **Timezone:** Should quiet-hours and `preferred_time` in v2 default to **local machine time** (matching OS Task Scheduler) instead of UTC?
2. **First LLM Job:** Which off-hours LLM job should be the first non-R0 pilot in v2 (e.g., `ollama-cooldown-batch` or `hermes-overnight-review`)?
3. **Clock Registration:** Keep manual copy-paste / CLI helper for OS Task Scheduler, or allow an explicit CLI-only `--install-schtasks` flag (still never over HTTP)?
