#!/usr/bin/env bash
# restore-ollama-on-kaggle.sh
#
# Paste this into a Kaggle notebook code cell (prefixed with `!` or run in
# %%bash) to (re)install Ollama, start ollama serve, pull models, and verify
# API access on a Kaggle GPU notebook.
#
# Kaggle notebooks are ephemeral: ~/.ollama is wiped when the session ends.
# Re-run this script each session (or restore models from a Kaggle Dataset).
#
# Notebook settings: enable Internet, add a GPU accelerator (T4/P100).

set -euo pipefail

echo "== 0. GPU check =="
nvidia-smi || echo "WARNING: no GPU detected — Ollama will run on CPU (slow)."

echo "== 1. Install Ollama =="
if ! command -v ollama >/dev/null 2>&1; then
  curl -fsSL https://ollama.com/install.sh | sh
else
  echo "Ollama already installed: $(ollama --version)"
fi

echo "== 2. Start ollama serve (background) =="
if pgrep -x ollama >/dev/null 2>&1; then
  echo "ollama serve already running."
else
  nohup ollama serve > /tmp/ollama-serve.log 2>&1 &
  for i in $(seq 1 30); do
    if curl -sf http://localhost:11434/api/tags >/dev/null 2>&1; then
      echo "ollama serve is up."
      break
    fi
    sleep 1
  done
  curl -sf http://localhost:11434/api/tags >/dev/null || { echo "ERROR: ollama serve failed to start; see /tmp/ollama-serve.log"; exit 1; }
fi

echo "== 3. Pull models =="
MODELS="${OLLAMA_MODELS:-qwen3:4b}"
for m in $MODELS; do
  echo "Pulling $m ..."
  ollama pull "$m"
done

echo "== 4. Installed models =="
ollama list

echo "== 5. API smoke test =="
curl -s http://localhost:11434/api/tags | python3 -m json.tool >/dev/null && echo "API reachable at http://localhost:11434"

echo "== 6. Example generate call =="
curl -s http://localhost:11434/api/generate \
  -H "Content-Type: application/json" \
  -d '{"model":"qwen3:4b","prompt":"Say OK if Ollama on Kaggle is working.","stream":false}' \
  | python3 -c "import sys,json; print(json.load(sys.stdin).get('response','<no response>'))"

echo "DONE. Ollama API: http://localhost:11434"
