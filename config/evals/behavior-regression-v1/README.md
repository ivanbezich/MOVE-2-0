# MOVE 2.1 Behavior Regression Suite (`behavior-regression-v1`)

Promptfoo harness automating the **18 existing behavior regression prompts**:
- **8 DAVINCI cases:** `capabilities/skills/davinci/references/decision-brief-templates.md`
- **10 Solution Architect cases:** `capabilities/skills/solution-architect/references/design-and-handoff.md`

**Privacy Tier:** `tier-0-public` (zero private data, zero telemetry).

## Why `ollama_provider.py` Is Required
Do **not** replace `file://ollama_provider.py` with Promptfoo's built-in `ollama:chat` provider for thinking models (e.g. `qwen3:*`). In the 2026-12-29 spike:
- Built-in `ollama:chat` concatenated `Thinking:` text into the output string, causing naive `icontains` assertions to **false-pass `3/3 (100%)`** by matching echoed rule words inside the thinking trace.
- `ollama_provider.py` strips unopened `...</think>` blocks directly from Ollama's JSON response and returns `""` when truncated before a final answer, producing real scores (`1/3 PASS, 2/3 FAIL` on local `qwen3:4b` at `num_predict: 600`).

## Run Command (Zero Telemetry)
```powershell
$env:PROMPTFOO_DISABLE_TELEMETRY="1"
Set-Location C:\src\move\config\evals\behavior-regression-v1
# Optional: override host/model for a faster non-thinking endpoint or Kaggle GPU burst
# $env:PROMPTFOO_OLLAMA_HOST="http://127.0.0.1:11434"
# $env:PROMPTFOO_OLLAMA_MODEL="qwen3:4b"
npx -y promptfoo@latest eval -c promptfooconfig.yaml --no-cache -j 1 -o results.json
```
*(Avoid committing generated `results.json` files.)*
