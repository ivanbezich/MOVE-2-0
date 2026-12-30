---
receipt_id: "GALILEO_REPORT_free_llm_apis_2026-12-25"
task_id: "OI-mcp-router-model-rules-vetting"
capability_id: "cap-galileo"
permission_executed: "return_report"
active_workspace: "C:/src/move"
privacy_tier: "tier-0-public"
harness: "antigravity"
status: "verified"
date: "2026-12-25"
---

# GALILEO True Seeker Report — Live Free LLM APIs & Endpoints (2026-12-25)

> **Scope:** Independent cross-verification of free/no-credit-card LLM APIs combining official provider documentation with **live `/models` API probes** (using local key presence in `~/.hermes/.env` strictly in memory — zero secrets logged or written).

## Executive Findings (Contradictions Caught!)

1. **Both cloud model IDs currently in `C:\src\users\ivan-bezich\resources.json` are STALE:**
   - `groq-free` currently points to `llama-3.1-8b-instant` (NOT in Groq's live `/models` list) and `daily_limit: 1000` (current free tier dropped to **100 RPD / 10 RPM** on primary models).
   - `openrouter-hermes` currently points to `deepseek/deepseek-r1:free` (NOT in OpenRouter's live `:free` list) and `daily_limit: 200` (your key reports `is_free_tier: true` → **50 RPD / 20 RPM** until $10 lifetime credits are purchased).
2. **Cloudflare Workers AI token in `~/.hermes/.env` failed live auth (`HTTP 401`, error `10000`):** Needs token rotation or Workers AI Read permission before routing.
3. **2 widely cited "free APIs" are dead/changed:**
   - **GitHub Models:** Retired / shut down.
   - **Cerebras & Mistral:** Shifted away from open no-credit-card free APIs.

---

## Live-Verified Free Endpoints Ready Now (Tier-0 Public Only — Not ZDR)

| Priority | Provider | Live Probe | Base URL | Default / Key Live Model IDs | Verified Free Limits & Billing Guardrails |
| :---: | :--- | :---: | :--- | :--- | :--- |
| **1** | **OpenRouter (`:free`, $10 Balance Tier)** | **HTTP 200** (`is_free_tier=False`, `limit=0`) | `https://openrouter.ai/api/v1` | `z-ai/glm-5.3:free` (fallback: `nvidia/nemotron-3-ultra-550b-a55b:free`, `openrouter/free`, 12+ `:free` slugs) | **1,000 RPD** / 20 RPM; **$0.00 API key spend cap** enforced so only `:free` slugs execute |
| **2** | **Groq** | **HTTP 200** (11 models) | `https://api.groq.com/openai/v1` | `openai/gpt-oss-120b`, `openai/gpt-oss-20b`, `qwen/qwen3.8-27b`, `whisper-large-v3` | **100 RPD** / 10 RPM / 8K TPM / **200K TPD** per model. **DO NOT link a card** (permanently converts to billed pay-as-you-go Developer) |
| **3** | **AxForge** | **HTTP 200** (23 models) | `https://api.axforge.ai/v1` | `qwen3.8-27b`, `glm-5.3-flash`, `deepseek-v4.1-flash`, `gemma-4-26b-a4b`, `nemotron-3.5-lightning` | **3,000,000 tokens / 30 days** launch offer ($0 card check); ideal for heavy-token runs |
| **4** | **SambaNova Cloud** | **HTTP 200** (4 models) | `https://api.sambanova.ai/v1` | `gpt-oss-120b`, `gemma-4-31B-it`, `GLM-5.3`, `MiniMax-M3.1-Flash` | **20 RPD** / 20 RPM / **200K TPD** per model (40 RPD combined). **DO NOT link a card** (permanently forfeits free tier & requires credits) |
| **5** | **Google AI Studio (Gemini)** | **HTTP 200** (50 models) | `https://generativelanguage.googleapis.com/v1beta/openai` | `gemini-2.5-flash`, `gemma-4-31b`, `gemini-3.8-flash`, `gemini-3.6-flash`, `gemini-3.5-flash-lite` | `gemma-4-31b`: 30 RPM / 14,400 RPD; free tier **may train on prompts** (`tier-0-public` ONLY) |
| **6** | **NVIDIA NIM** | **HTTP 200** (33 models) | `https://integrate.api.nvidia.com/v1` | `nvidia/nemotron-3-ultra-550b-a55b`, `deepseek-ai/deepseek-v4.1-flash`, `moonshotai/kimi-k3.1-pro`, `qwen/qwen4-35b-a3b` | **~40 RPM** prototyping tier (no credit card, no depleting balance) |
| **7** | **Aion Labs** | **HTTP 200** (6 models) | `https://api.aionlabs.ai/v1` | `aion-labs/aion-3.5`, `aion-labs/aion-3.5-mini`, `aion-labs/aion-3.0`, `aion-labs/aion-2.0` | **15 RPM / 20,000 TPD** ($0 card check) |

---

## Private / ZDR Local & Tunneled Endpoints (`tier-1-personal-private` Allowed)

| Resource | Status | Notes |
| :--- | :--- | :--- |
| **Local Ollama** (`http://127.0.0.1:11434`) | **Live** | Always-on, `local_owned`, `zdr`, 16 GB unified RAM |
| **Oracle ARM64 Ollama** (`https://oracle.opusmorph.com`) | **Live** | Always-on CPU backup (`qwen3:30b-a3b`, `qwen3:8b`, `qwen3:4b`), `zdr` |
| **Kaggle GPU Ollama** (`https://kaggle.opusmorph.com`) | **Offline (HTTP 530 / 1033)** | Ephemeral T4 × 2 (32 GB VRAM) burst; session expires — restore only for heavy bursts, never cron |

---

## Staged Standby Free APIs (Not Yet Keyed Locally)

| Priority | Provider | Status | Limits / Conditions |
| :---: | :--- | :--- | :--- |
| **8** | **Cloudflare Workers AI** | **Staged** (10,000 Neurons/day) | Hard stop at 00:00 UTC reset. Needs rotated Workers AI token + `CLOUDFLARE_ACCOUNT_ID` in `~/.hermes/.env` (currently HTTP 401). |
| **9** | **Z.ai (International)** | **Staged** (unlimited Flash) | `https://api.z.ai/api/paas/v4` (`GLM-4.7-Flash`, `GLM-4.6V-Flash`, `GLM-4.5-Flash`), max concurrency 1; no `ZAI_API_KEY` yet. Tier-0 only. |
| **10** | **Nous Portal** | **Staged** (promo) | `upstage/solar-mini-4-5:free` promo scheduled through 2027-01-06 UTC ($0 card check); no `NOUS_API_KEY` yet. |
| — | **Cohere (Trial)** | **Unconfigured** | ~1,000 calls/month, 20 RPM, non-commercial, no card required |
| — | **GitHub Models** | **Retired / Shut Down** | Do not add |
| — | **Cerebras / Mistral** | **Changed** | Free API tiers require card / return payment required |

---

## Verified Source Citations
- Google AI Studio pricing & rate limits: `https://ai.google.dev/gemini-api/docs/pricing` & `https://ai.google.dev/gemini-api/docs/rate-limits`
- Groq rate limits: `https://console.groq.com/docs/rate-limits`
- OpenRouter free models & rate limits: `https://openrouter.ai/docs/api/reference/limits`
- Cloudflare Workers AI pricing: `https://developers.cloudflare.com/workers-ai/platform/pricing/`
- NVIDIA NIM free prototyping: `https://build.nvidia.com` (`integrate.api.nvidia.com/v1`)
