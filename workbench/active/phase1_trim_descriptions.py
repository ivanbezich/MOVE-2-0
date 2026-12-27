"""Phase 1 quick-win: propose <=250-char SKILL.md descriptions using FREE local Ollama (tier-0 public data only).
Writes proposals JSON; never edits SKILL.md."""
import json
import re
import pathlib
import yaml
import requests

ROOT = pathlib.Path(r"C:\src\move\capabilities\skills")
OUT = pathlib.Path(r"C:\src\move\workbench\active\phase1_description_proposals.json")
LIMIT, TARGET = 250, 230
MODELS = ["qwen3:8b", "gemma4:e4b"]
SYSTEM = ("You rewrite agent-skill descriptions to be shorter. Keep the core purpose and the 'Use when' trigger. "
          f"Reply with ONLY the rewritten description as one line of plain text under {TARGET} characters. "
          "No preamble, no quotes, no reasoning.")

def fm(txt):
    m = re.match(r"^---\r?\n(.*?)\r?\n---", txt, re.S)
    return yaml.safe_load(m.group(1)) if m else {}

def ask(model, desc, hint=""):
    r = requests.post("http://127.0.0.1:11434/api/chat", timeout=300, json={
        "model": model, "stream": False, "think": False,
        "options": {"temperature": 0.2, "num_predict": 200},
        "messages": [{"role": "system", "content": SYSTEM},
                     {"role": "user", "content": f"{hint}Rewrite:\n{desc}"}]})
    t = r.json()["message"]["content"]
    t = re.sub(r"<think>.*?</think>", "", t, flags=re.S).strip().strip('"').strip()
    return t

props = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
props = {k: v for k, v in props.items() if v.get("ok")}
for p in sorted(ROOT.glob("*/SKILL.md")):
    name = p.parent.name
    desc = " ".join(str(fm(p.read_text(encoding="utf-8")).get("description", "")).split())
    if len(desc) <= LIMIT or name in props:
        continue
    new, used, hint = "", None, ""
    for model in MODELS:
        for _ in range(2):
            try:
                t = ask(model, desc, hint)
            except Exception:
                t = ""
            if t and len(t) <= LIMIT and "\n" not in t and len(t) >= 60:
                new, used = t, model
                break
            hint = f"Your last answer was {len(t)} chars; it must be under {TARGET}. "
        if new:
            break
    props[name] = {"old_len": len(desc), "old": desc, "new": new, "new_len": len(new), "model": used, "ok": bool(new)}
    OUT.write_text(json.dumps(props, indent=1), encoding="utf-8")
    print(name, len(desc), "->", len(new), used, flush=True)
print("DONE", sum(v["ok"] for v in props.values()), "/", len(props))
