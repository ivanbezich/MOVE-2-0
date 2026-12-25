# Resource Drift Detection & Remote Ollama Pinning Runbook

**Owner:** `cap-deployment-operations` (execution after approval) · **Sensor:** `scripts/resource_register.py check-drift` (`R0`, 0 tokens) · **Investigator:** `cap-galileo` (`return_report`)

---

## 1. Self-Regulating Maintenance Loop

```text
[On-Demand / Session Start / Weekly Check]
  1. SENSOR (R0, read-only, 0 tokens)
     py -3 -B scripts/resource_register.py check-drift --register <path> --probe
     - Flags stale `verified_at` / `last_verified` (> 30d default TTL)
     - Reports Process vs. Windows HKCU\Environment presence (booleans ONLY — never values)
     - Probes declared Ollama `native_endpoint` (`/api/tags`, `/api/ps`)
  2. BENCHMARK (explicit opt-in ONLY — never on cron)
     --bench --bench-endpoint <url> --bench-model <tag>
     - Measures `eval_tok_s`, `prompt_tok_s`, `load_s`
     - Emits `cf_524_cold_load_risk` if `load_s > 100s` or HTTP 524 occurs
  3. INVESTIGATOR (cap-galileo, return_report)
     - Runs only when specs drift, quotas change, or a deprecation/retirement is suspected
  4. MAINTAINER (cap-deployment-operations, HITL-gated)
     - Applies approved edits to systemd overrides, consumer configs, or `resource-registry.yaml`
     - Re-runs `check-drift` to verify recovery before closing
```

---

## 2. Guardrails (`LAW-01`, `LAW-05`, `009`)
- **Zero routing in `C:\src\move\`:** MOVE Common does not hardcode model routing or provider fallbacks (`009`).
- **Zero secret leaks:** `check-drift` reports boolean env-var presence only and never prints header values, tokens, raw IPs, or OCIDs.
- **No silent mutations:** `check-drift` is read-only. Changes to `profile/`, systemd units, or harness configs require explicit human approval.
- **No runaway retries:** On HTTP `524` or unreachable endpoints, report `cold_load_timeout` / `unreachable` and stop.

---

## 3. ARM64 / Low-IOPS Sparse MoE Pinning Pattern
When hosting large sparse MoE models (e.g., `qwen3:30b-a3b`, ~17.3 GiB `Q4_K_M`, 3.3B active) on a CPU-only 24 GB RAM VM behind a Cloudflare Tunnel (120s HTTP `524` Proxy Read Timeout):

1. Set systemd overrides in `/etc/systemd/system/ollama.service.d/override.conf`:
   ```ini
   [Service]
   Environment="OLLAMA_HOST=127.0.0.1:11434"
   Environment="OLLAMA_MAX_LOADED_MODELS=1"
   Environment="OLLAMA_NUM_PARALLEL=1"
   Environment="OLLAMA_KEEP_ALIVE=-1"
   Environment="OLLAMA_LOAD_TIMEOUT=15m"
   Environment="OLLAMA_FLASH_ATTENTION=1"
   Environment="OLLAMA_KV_CACHE_TYPE=q8_0"
   ```
   *(Default `OLLAMA_LOAD_TIMEOUT=5m` can fail during cold ARM64 `CPU_REPACK` reads on low-IOPS boot volumes.)*
2. Add an enabled boot oneshot service (`ollama-warmup.service`, `After=ollama.service`) that preloads the model against `127.0.0.1:11434/api/generate` with `keep_alive: -1` and bounded `num_ctx` (e.g., `8192`).
3. Verify `UNTIL: Forever` in `ollama ps` and check `free -h` (`Swap: 0B` / safe headroom) before routing remote traffic through the tunnel.
