# GALILEO Reference — Optional Deep-Search Backends (Discovery-Only)

Use this reference when a `task_envelope` benefits from an external **deep-search discovery engine** (such as `gpt-researcher` / `gptr-mcp` or an equivalent pluggable search runner) alongside GALILEO (`cap-galileo`). External deep-search engines are **optional** and **not required dependencies** of MOVE Common.

## 1. Hard Authority & Privacy Boundaries

1. **Discovery Leads Only (No Writer Authority):**
   - **Permitted calls:** search/discovery/sources/context retrieval (`conduct_research`, `deep_research`, `quick_search`, `get_source_urls` / `get_research_sources`, `get_research_context`).
   - **Forbidden calls:** `write_report` (or any direct prose-report emission). GALILEO emits only `continuation-receipt` and `citation-packet` outputs.
2. **Verification Gate (`cap-web-extract` + True Seeker):**
   - Treat deep-search output strictly as **unverified discovery leads**, never as citable ground truth.
   - Every adopted claim entering `galileo-index.json` or a `citation-packet` must be fetched directly via `cap-web-extract` (`mode: verbatim-text` when quoting) with a `verified_excerpt` and cross-checked in the **True Seeker** pass.
3. **Privacy-Tier Isolation:**
   - **Cloud LLM / search APIs** (e.g., `${OPENAI_API_KEY}`, `${NVIDIA_API_KEY}`, `${TAVILY_API_KEY}`): strictly **`tier-0-public`** queries only. Never send `tier-1-personal-private` material.
   - **`tier-1-personal-private`:** strictly local LLM + local embeddings + local files only (zero outbound cloud search or LLM calls).
   - **Secret Hygiene:** Use `${VAR_NAME}` placeholders only — never commit keys, tokens, or `.env` files. When injecting remote service-auth headers (such as Cloudflare Access for `oracle-ollama-arm-01`), scope headers strictly to the target inference host (`oracle.opusmorph.com`) and **never** attach them to global HTTP clients used for scraping third-party URLs.
4. **Graceful Fallback:**
   - If no deep-search backend is installed, authenticated, or reachable within interactive latency bounds, fall back immediately to [deep-research-fanout.md](deep-research-fanout.md).

## 2. Empirical Spike Baseline (2026-12-29, Isolated Python 3.11.15 Sandbox)

Tested `gpt-researcher` (`conduct_research()` + `get_source_urls()`, no `write_report()`) with local Ollama `nomic-embed-text` (`274 MB`) embeddings and free `ddgs` DuckDuckGo retriever:

| Backend | Models Tested | Auth | Observed Result |
| :--- | :--- | :--- | :--- |
| **NVIDIA NIM** *(recommended for interactive discovery)* | `nvidia/nemotron-3.5-lightning-30b-a3b` (fast) + `nvidia/nemotron-3-ultra-550b-a55b` (smart) | `${NVIDIA_API_KEY}` | **PASS** — `6.27–6.57s` end-to-end, clean subtask planning, `2,124` chars context returned (`tier-0-public` only) |
| **Oracle Cloud Ollama** (`oracle-ollama-arm-01`) | `qwen3:4b` (fast) + `qwen3:8b` (smart) | `${OLLAMA_ORACLE_CF_CLIENT_ID}` + `${OLLAMA_ORACLE_CF_CLIENT_SECRET}` (host-scoped OpenAI SDK `default_headers`) | **Auth PASS, interactive latency FAIL** — `/v1/models` succeeded, but `conduct_research()` exceeded `180s` on ARM64 CPU thinking; reserve for offline/cooldown jobs only |
| **Local Ollama Embeddings** | `nomic-embed-text` | Local (`127.0.0.1:11434`) | **PASS** — zero cloud embedding cost |

## 3. Known Upstream Gotchas (`gpt-researcher` + `ddgs`)

1. **Skipped Scraping & Missing Source URLs:** In `gpt_researcher/skills/researcher.py` (`raw_content = result.get("raw_content") or result.get("body")`), whenever a DuckDuckGo snippet exceeds `100` chars, `gpt-researcher` skips full-page scraping (`Scraped 0 pages`), returns `source_count: 0`, and emits `Source: None` / `Title: None` inside context blocks.
   - **Mitigation:** Do not rely on `get_source_urls()` alone when using `ddgs`. Either capture raw retriever `href`s directly before passing them to `cap-web-extract`, strip `body` / `raw_content` before `researcher.py` filters results, or use a structured search retriever (e.g., Tavily / SearXNG).
2. **`region='wt-wt'` DNS Error:** `gpt_researcher/retrievers/duckduckgo/duckduckgo.py` hardcodes `region='wt-wt'`, which intermittently triggers a `wt.wikipedia.org` DNS error in `ddgs` and returns `[]`.
   - **Mitigation:** Override region (e.g., `us-en`) or fall back to [deep-research-fanout.md](deep-research-fanout.md) when retrieval returns empty.
3. **Runtime Prerequisites:** Default system Python (`3.14.x`) is newer than `gpt-researcher`'s target (`3.11+`/`3.12+`); isolate in a dedicated Python `3.11`/`3.12` venv (or Docker when available) outside `C:\src\move\` (zero nested `.git` directories).

## 4. Integration Pattern (No Shelfware)

1. Invoke the optional backend as an **atomic discovery leaf (`depth <= 2`)** returning candidate URLs + raw snippets to `<active_workspace>/staging/active/`.
2. Pass candidate URLs to `cap-web-extract` to write clean Markdown (or `verbatim-text`) extracts.
3. Run `scripts/galileo_index.py add-entry` with `verified_excerpt` and complete **True Seeker** contradiction checks before emitting `citation-packet` or `continuation-receipt`.
4. Record any blocked, rate-limited, or failed discovery calls in `citation-packet.gaps[]`.

## 5. Weekly Trend Reporter (`move:job:trend-reporter`, Optional)

Functional name for MOVE's scheduled, report-only ecosystem digest (**Display label:** *Trend Reporter*), backed optionally by **`mvanhorn/last30days-skill`** (`last30days.py`, MIT, v`5.1.2`, registered in [vendor-repos.yaml](../../../../config/vendor-repos.yaml) and cloned **outside** `C:\src\move\` at `${MOVE_VENDOR_DIR:-C:\src\vendor}\last30days-skill` — zero nested `.git` directories).

- **Role & Authority:** Discovery-only `tier-0-public` job called *through* `cap-galileo` (never standalone over `tier-1-*` queries; never auto-installs, auto-edits, or auto-promotes). Writes a short `<= 5`-item digest to `staging/outputs/` (per `docs/operational/off-hours-maintenance.md`), treating social comments as untrusted leads (`OWASP ASI01`).
- **Cadence & Signal Rule:** Run weekly with **`--days=7`** (not 30, to avoid ~75% overlap) and **pass an explicit `--plan` JSON** (or filter via cheap local Ollama) — raw deterministic fallback pulled off-topic results in our spike.
- **Empirical Spike Baseline (2026-12-29, Windows Python 3.14.5, isolated scratch clone):**
  - Zero runtime Python dependencies (`dependencies = []`); `--diagnose` reported `safe: true`, `browser_cookies: off` (`plan_only`, `reads_values: false`), `local_writes: []`.
  - **Hacker News (Algolia):** PASS (`5.0s`, `60` scanned → `24` filtered → `12` ranked + top-5 comment enrichment).
  - **Reddit:** `HTTP 403: Blocked` on this network (auto-backed off 6h; Brave/DDG/Startpage fallbacks throttled).
  - **Polymarket:** PASS (`0` events for niche dev query; topic-dependent).
  - **`gh` & `yt-dlp`:** Not installed on host PATH — install `gh` first before enabling scheduled runs if GitHub repo discovery is desired without paid keys or browser cookies.
