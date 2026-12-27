# Oracle Cloud Ollama Fallback

**Oracle Cloud Ollama fallback for remote cron tasks (`oracle-ollama-arm-01`):**
- The Oracle Cloud Always Free ARM64 Ollama endpoint (`https://oracle.opusmorph.com`, `oracle-ollama-arm-01` in `C:/src/users/ivan-bezich/profile/resource-registry.yaml`) is the designated remote fallback for Ollama cooldown/cron jobs and the primary `deep` endpoint (`qwen3:30b-a3b` sparse MoE pinned warm with `OLLAMA_KEEP_ALIVE=-1`, `OLLAMA_LOAD_TIMEOUT=15m`, `OLLAMA_FLASH_ATTENTION=1`, `OLLAMA_KV_CACHE_TYPE=q8_0`), tried **before** any paid subscription (Antigravity Pro, ChatGPT Plus, Gemini Pro, etc.).
- Local Ollama (`http://127.0.0.1:11434`) remains the primary interactive endpoint (`compress`, `fast` with `think: false`, `research`, `code`). Oracle is tried for `deep` or when local is unreachable; paid subscriptions are the harness's last resort.
- The local Ollama worker (`C:/Users/Ivan/.gemini/config/plugins/ollama-local/scripts/ollama_worker.py`) recognizes `node: "oracle"` and `--oracle-host`; the cooldown runner (`run-cooldown-jobs.ps1`) supports the `-Oracle` switch.
- Requires `OLLAMA_ORACLE_CF_CLIENT_ID` and `OLLAMA_ORACLE_CF_CLIENT_SECRET` (Cloudflare Access Service Auth) — set locally, never in Git.
- This is an operational convention for the cooldown queue; Rule 5 (harness-owned model routing, no `config/routing.yaml`) continues to govern general model selection in MOVE Common.
