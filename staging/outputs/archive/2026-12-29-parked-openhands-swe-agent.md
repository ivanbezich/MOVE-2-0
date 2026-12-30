---
title: "Parked Tool Evaluation: OpenHands & SWE-agent (mini-SWE-agent)"
date: 2026-12-29
status: parked
privacy_tier: tier-0-public
lead: davinci
research_source: cap-galileo (return_report)
tags: [evaluation, coding-agents, ollama, openhands, swe-agent, parked, multi-gpu-trigger]
---

# Parked Evaluation: OpenHands & SWE-agent (`mini-SWE-agent`)

## Verdict
**Park both OpenHands and SWE-agent for now.** Do **not** install or wire them into MOVE 2.1 against the current local/Oracle Ollama stack or use them as a wrapper for rare paid-model emergencies.

Keep using MOVE 2.1's existing primitives in the meantime:
- `git-worktree-isolation` (branch/file isolation on Windows)
- `ollama-local` (bounded **single-shot** drafting, compression, tests — not autonomous multi-turn loops)
- `cap-completion-verifier` (deterministic test/lint/diff gate)
- Antigravity / Hermes directly for complex or extreme paid-model debugging (preserves MOVE rules, MCP tools, skills, and human-on-the-loop cost control)

---

## Baseline Stack Snapshot (2026-12-29)
- **`local-ollama`:** `qwen3:8b` (`code` profile, `num_ctx: 16384`, `num_predict: 4096`), `qwen3:14b`, `deepseek-r1:14b`, `gemma4:e4b`.
- **`oracle-ollama-arm-01`:** ARM64 CPU/RAM only (`vram_gb: 0.0`), `qwen3:30b-a3b` (`deep` profile, `num_ctx: 8192`, `num_predict: 4096`).
- **Kaggle GPU burst:** Offline during check (`HTTP 530` / Cloudflare Error 1033).

---

## GALILEO Findings (Requirements & Reliability)

| Dimension | OpenHands | SWE-agent / `mini-SWE-agent` | Gap vs. 2026-12-29 Stack |
| :--- | :--- | :--- | :--- |
| **Model class floor** | 32B–35B-A3B class (e.g., OpenHands LM 32B, Qwen 35B-A3B) | 30B–32B+ for reliable loops (smaller models need `thought_action` parser) | Local `8b`/`14b` too weak; Oracle has class but no GPU |
| **Minimum context (`num_ctx`)** | **22,000–32,768 tokens** (silent truncation / malformed JSON below this) | High multi-turn context (repo logs + diffs accumulate quickly) | Local `16k` / Oracle `8k` (2x–4x below floor) |
| **Hardware floor** | **>= 24 GB VRAM** GPU (Q4/Q8) or **64 GB** unified memory Mac | Lighter host loop, still needs strong inference backend | Oracle has `0.0 GB` VRAM; Kaggle ephemeral/offline |
| **Windows / Docker friction** | High: WSL2 + Docker Desktop WSL integration, `/mnt/c/...` paths (not PowerShell `C:\...`), `SANDBOX_USER_ID` mapping, `OLLAMA_HOST=0.0.0.0:11434` / `host.docker.internal:11434`, `.wslconfig` RAM tuning | Medium-High: WSL2 + Docker Desktop for sandboxes, `host.docker.internal:11434`, LiteLLM `cost_tracking: "ignore_errors"` & `parse_function.type: "thought_action"` | High maintenance tax on Windows host |

### SWE-bench Local Model Reliability
- **7B / 8B / 14B models:** `< 15%` resolve rate on SWE-bench Lite. Typical failures: malformed JSON/tool-call syntax drift, context loss, repeated file-read loops, inability to synthesize multi-file edits.
- **30B / 32B specialized coding/agent models (e.g., `Qwen2.5-Coder-32B-Instruct`, `OpenHands-LM-32B`, `SWE-agent-LM-32B`):** `~35%–40%+` on SWE-bench Verified (with SFT/RL agent tuning). Note: these figures are for specialized 32B fine-tunes at `32k+` context, not general-purpose `qwen3:30b-a3b` on CPU at `8k`.

### Why Not "Extreme Cases With Paid Models"?
- Rare, hard bugs with paid frontier models belong directly in **Antigravity / Hermes** (already frontier-capable, MOVE-aware, with MCP servers and human-on-the-loop cost control).
- Keeping OpenHands/SWE-agent parked solely for emergencies creates stale Docker/WSL2 shelfware and risks runaway multi-turn paid token spend without MOVE guardrails.

---

## When This Becomes a Good Fit (Revisit Triggers)

Revisit **once you deploy your planned multi-GPU local server** *or* meet the equivalent cloud criteria:

1. **Compute & Model Floor (planned local multi-GPU server):**
   - At least **24–48 GB total VRAM** across the GPUs (comfortable headroom for Q4/Q8 weights **plus** KV cache at long context).
   - Serving a **30B–35B+ coding/agent-tuned model** (e.g., Qwen3 / Qwen-Coder 32B–35B-A3B class, OpenHands-LM-32B, or SWE-agent-LM-32B) with **`num_ctx >= 32768`** explicitly set in Ollama (`OLLAMA_CONTEXT_LENGTH=32768` or custom `Modelfile`).
   - Run the sandbox/Docker worker on Linux (or WSL2 on Windows) close to the Ollama server so bind mounts and container networking stay simple.
2. **Workload Fit (at least one must be true):**
   - **High-volume, well-specced backlog bugs:** Steady queue (e.g., 10+/week) of bounded `<= 5`-file issues with **deterministic failing tests**, dispatched headlessly/overnight and gated by `cap-completion-verifier`.
   - **True OS/network isolation:** Running untrusted code, third-party scripts, or risky dependency installs where `git-worktree-isolation` (file/branch only) is insufficient.
   - **Repeatable model benchmarking:** Headless YAML trajectories comparing candidate local models on the same set of repo bugs.
3. **Not a fit even with multi-GPU:**
   - Live `Hotfix` incidents (keep those supervised and rollback-first).

### Recommended Pilot Order When Triggered
1. Start with **`mini-SWE-agent`** (much lighter than full OpenHands; supports `parse_function.type: "thought_action"` and straightforward YAML configs).
2. Run a bounded **1-to-3 bug SPIKE** on real `OI-*` issues with failing tests and compare wall-clock + human cleanup time vs. Antigravity/Hermes directly.
3. Adopt full **OpenHands** only if you later need its container runtime orchestration, UI, or broader tooling beyond what `mini-SWE-agent` covers.

---

## Sources (from `cap-galileo` web check, 2026-12-29)
- OpenHands docs & local Ollama config: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE-s_B4QpsVVp10rBzTsnND1QZx2ht68OMCGqJ1WfEkp5h4yoVmxJ-keJHWT9G_1JZj16YM5ZzwvArZHVBNlIG-4SVrfStqKiQoHCv-YTWenzpszi727XkZLzpD5lQ9V2BsU0IeFsX-Gc36mmJIaEzQ
- OpenHands Ollama configuration guide: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGO9pSggC_4GjNweb3UAKr6bDo-AZEyi9o88wFG6UphJ6EOxEU5om36E-hZk4ICFDyyEzmGguIiwBCmV_jLqz1znNQvK7ch-uhzjxV6-Geym00XmzR_QY98nkvxemom6D0FezCMbeZpRm39zGnLrLD_bXKxj1EccPmI
- Ollama context length docs: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG9h22DAntYzylxGc6m6s2eOrB1_xVv02MlZnceUJPd8RMXfMN8hirt9lTuAOZgChPsF9vOFmbfwttQ7y09UJ_PHxoFmB_UvSmScOplKVKyyH101FDdq5oCDGAGrg==
- OpenHands Windows/WSL2/Docker docs: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQEQlkTtwFE2BDk0HaK0FkAH5lP-lRDx1n6M0vmf5TXl-T0l_lR-3dv6LzsPZZNavwQ9AK9Rldk-hxg1MHX7NTHgfztYOMzzlx21ybvOXJdOL-7llblm-roQnIqCEsrjaD5BuroFqNbj27VOmX1tux07rHp0
- OpenHands Docker/WSL2 issues: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQHUYU4TJMiSQHBdk0BQ-8xhngVuyfCVsfs3ixgtheyaoettP28T9PEabIzWDL3RoTmHIaFhAlLfTrCrXgjxh-q0zPw8-t1W9o7tzm1bnBa1c_JjHGPmTB26gyQseKMeBsxoI8Qd7EezADMSNw==
- SWE-agent Ollama / `thought_action` docs: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQG0tNDsXxZXm-Ee_7_hM61tm9HVc5lSbXXEqQ5NlEUlbNTVwOK7243vdlqCI26beVxklypaStMIPf2A1vG0L_jEYhYdOgfsbdPC0U-4qqkgurlENLSTiCTWJSLoZ8MT5XsAR8KHTA==
- `mini-SWE-agent` LiteLLM/Ollama config: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQE2Lljws1OYZJP6-m1_VL1XtBucYO3uCMYNXlENM97qPEccefmhxJvC-AwmSczf_BmAvt-UkgFetdnn9osAeyOK_M-JC_oa3WHQKs_-ji4yVwyEES619wEQLc80g0Bn4E9VHBa4rnQvLift3CA=
- SWE-bench 32B local agent reference: https://vertexaisearch.cloud.google.com/grounding-api-redirect/AUZIYQGlIb9pEiUpj4ePxngdZf984t3MZOnz0QAd_JF-whOuGdrRUxZ3Wc32jweAjZDUssy7_3-kccPSSmoLxkRC4aA-WAcUOlu30kv1QcKN8KYNOeMbSzyN83H9U2__KqaRzi5CrAxNodLbJxP4EHVEI6eWzINeHZeuFNGTznPq70YB6NM=
