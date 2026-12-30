"""Custom Promptfoo provider for Ollama that cleanly separates thinking traces.

Returns ONLY the final answer text (strips unopened `...</think>` and ignores `message.thinking`).
If the model truncates before closing `</think>`, returns "" so assertions FAIL cleanly
instead of false-passing on echoed prompt text inside thinking traces.

Optional env overrides:
  PROMPTFOO_OLLAMA_HOST  (default: http://127.0.0.1:11434)
  PROMPTFOO_OLLAMA_MODEL (default: qwen3:4b)
"""
import json
import os
import urllib.request


def call_api(prompt, options, context):
    cfg = (options or {}).get("config", {})
    model = os.environ.get("PROMPTFOO_OLLAMA_MODEL") or cfg.get("model", "qwen3:4b")
    host = (os.environ.get("PROMPTFOO_OLLAMA_HOST") or cfg.get("host", "http://127.0.0.1:11434")).rstrip("/")
    num_predict = int(cfg.get("num_predict", 800))
    temperature = float(cfg.get("temperature", 0))

    payload = {
        "model": model,
        "stream": False,
        "think": False,
        "options": {"num_predict": num_predict, "temperature": temperature},
        "messages": [{"role": "user", "content": prompt}],
    }
    req = urllib.request.Request(
        f"{host}/api/chat",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        data = json.loads(resp.read().decode("utf-8"))

    content = (data.get("message") or {}).get("content", "")
    if "</think>" in content:
        final = content.split("</think>")[-1].strip()
    elif data.get("done_reason") == "length":
        final = ""
    else:
        final = content.strip()

    return {
        "output": final,
        "tokenUsage": {
            "prompt": int(data.get("prompt_eval_count", 0) or 0),
            "completion": int(data.get("eval_count", 0) or 0),
            "total": int((data.get("prompt_eval_count", 0) or 0) + (data.get("eval_count", 0) or 0)),
        },
        "metadata": {
            "model": model,
            "done_reason": data.get("done_reason"),
            "had_separate_thinking": bool((data.get("message") or {}).get("thinking")),
            "had_close_think_tag": "</think>" in content,
        },
    }
