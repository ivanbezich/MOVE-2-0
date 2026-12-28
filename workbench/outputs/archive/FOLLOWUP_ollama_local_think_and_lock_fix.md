---
status: "unconfirmed"
origin: "harvest-S-103-S-104"
privacy_tier: "tier-0-public"
created_at: "2026-12-28T03:00:00Z"
---

# Follow-Up: `ollama-local` Cooldown Runner `<think>` & `.ollama.lock` Bugs

## Observed Failures (`JOB-20261227-001..004`)
1. **`<think>` Budget Exhaustion:** `JOB-20261227-001..003` failed with `Model spent its token budget in <think> without producing final content` even after switching `profile` from `research` to `fast` (`qwen3:4b`) in `C:\Users\Ivan\.gemini\ollama-jobs\queue.json`. Throughput was `5.8–7.0 tok/s` (`333–532s` per job).
2. **Stale `.ollama.lock`:** Cancelling a running job left `C:\Users\Ivan\.gemini\ollama-jobs\.ollama.lock` behind, causing subsequent runs (and `JOB-20261227-004`) to fail with `Timed out waiting for Ollama lock`.

## Minimal Fix Checklist (External Plugin: `C:\Users\Ivan\.gemini\config\plugins\ollama-local\scripts\`)
- [ ] Enforce `think: false` in the Ollama API payload whenever `profile in ("fast", "compress")` (and verify `qwen3:4b` respects it).
- [ ] Add stale-lock recovery (record PID + timestamp in `.ollama.lock`; auto-clear if PID is dead or lock exceeds job timeout).
- [ ] Add a pre-flight warning when a single job's total file payload exceeds local 4B throughput comfort limits (suggest Oracle `qwen3:30b-a3b` or direct read-only analysis).
