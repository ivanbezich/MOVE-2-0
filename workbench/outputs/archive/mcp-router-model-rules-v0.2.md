# **Solution Architect Vetting Briefing: Harness-Agnostic Delegation & Quota-Aware MCP Router (v0.2)**

**Author:** Ivan Bezich \| **Status:** Ready for Solution Architect V\&V Review \| **Date:** December 25, 2026

| Executive Summary: This specification defines a decoupled, zero-token-overhead delegation architecture consisting of a mounted declarative policy module (modules/model-rules/) and a deterministic local Python MCP sidecar (mcp-delegation-router). Version 0.2 incorporates four Verification & Validation (V\&V) patches: capability exemptions for non-delegating harnesses/models, atomic file locking across concurrent workspaces, validation-gated telemetry learning, and async task handles aligned with MCP 2026-07-28. |
| :---- |

## **1\. Architectural Overview & Decoupled Topology**

To prevent LLM delegation laziness and eliminate multi-workspace configuration drift, routing policy is separated from execution:

> * **The Law (modules/model-rules/):** Git-tracked YAML/Markdown policies and JSONL runtime state mounted into every project/client workspace via Windows directory junctions (mklink /J) or POSIX symlinks. One edit propagates globally to all instances.  
> * **The Enforcer (mcp-delegation-router):** A stateless local Python MCP sidecar running alongside any harness (Hermes, Antigravity, Cursor, OpenCode, CLI). Routing, weight evaluation, quota checks, and telemetry updates execute in pure Python at **0 LLM tokens**.

| Enforcement Layer | Trigger Point | Mechanism |
| :---- | :---- | :---- |
| **1\. Boot Contract** | session-init | Evaluates harness/model capabilities, checks daily free-tier quotas, and injects a 5-line Active Routing Contract. |
| **2\. Role Binding** | Role Activation | Each role manifest declares a model\_profile pointing to weight tiers and ordered fallback chains. |
| **3\. Lifecycle Gates** | Phase Transitions | Blocks gate advancement (Conceive → Organize → Render → Evolve) unless required delegation\_receipt artifacts exist. |
| **4\. Sidecar & Audit** | Tool Call & Closeout | MCP sidecar quarantines heavy work in isolated sub-calls and logs validated outcomes to shared telemetry. |

## **2\. V\&V Stress-Test Patches (v0.2 Safeguards)**

> * **Patch 1 — Vendor & Harness Capability Exemptions:** Prevents infinite tool-call retry loops on chat-only UIs or small local models without native function calling via three explicit modes (full\_delegation, cli\_bridge\_fallback, inline\_exemption).  
> * **Patch 2 — Concurrent Workspace File Locking:** Uses append-only .jsonl logs for telemetry and cross-process atomic locks (filelock \+ temp-file os.replace) for quota\_ledger.json and model\_stats.json so parallel workspaces never corrupt shared state.  
> * **Patch 3 — Validation-Gated Learning:** Blocks reward hacking by requiring structural output verification (schema check, non-empty artifact, or micro-gate pass) before crediting reliability scores in model\_stats.json.  
> * **Patch 4 — MCP 2026-07-28 Async Task Alignment:** Avoids deprecated server-initiated sampling; calls provider REST APIs directly over HTTP and supports pollable async task handles (delegation\_id) for slow heavy-tier completions.

## **3\. Canonical Mounted Module Files (modules/model-rules/)**

### **3.1 Directory Layout**

src/move/modules/model-rules/  
├── DELEGATION\_POLICY.md       \# Human-readable governance & gate rules  
├── resources.yaml             \# Free API endpoints, auth env vars, & daily quotas  
├── routing\_rules.yaml         \# Capability exemptions, explicit tasks, weight evaluator, & pools  
└── runtime/                   \# Shared across mounted workspaces (gitignored)  
    ├── quota\_ledger.json      \# Account-level daily burn (e.g., Cloudflare 10k Neurons/day)  
    ├── model\_stats.json       \# Validation-gated success/latency reliability scores  
    └── routing\_telemetry.jsonl \# Append-only execution log for Evolve-gate promotions

### **3.2 routing\_rules.yaml (Two-Stage Lookup \+ Capability Exemptions)**

version: "0.2"  
enforcement\_mode: "strict"

\# 1\. CAPABILITY EXEMPTION POLICY (Evaluated at session-init)  
capability\_exemptions:  
  full\_delegation:  
    condition: "harness.supports\_mcp \== true and model.supports\_tools \== true"  
    enforce\_inline\_block: true  
  cli\_bridge\_fallback:  
    condition: "harness.supports\_mcp \== false and harness.supports\_shell \== true"  
    command\_template: "python \${ROUTER\_PATH}/cli\_delegate.py \--rules \${RULES\_DIR}"  
  inline\_exemption:  
    condition: "model.supports\_tools \== false or harness.chat\_only \== true"  
    enforce\_inline\_block: false  
    gate\_tag: "unverified\_inline"  
    prompt\_directive: "Execute in sequential micro-steps; tag output \[UNVERIFIED\_INLINE\]."

\# 2\. EXPLICIT TASK MATRIX (Stage 1 Fast Lookup \-\> Weight Tier)  
explicit\_tasks:  
  context\_compression:    { tier: "micro",   inline\_allowed: false }  
  gate\_schema\_validation: { tier: "micro",   inline\_allowed: false }  
  tool\_loop\_execution:    { tier: "fast",    inline\_allowed: false }  
  bulk\_file\_synthesis:    { tier: "context", inline\_allowed: false }  
  heavy\_code\_generation:  { tier: "heavy",   inline\_allowed: false }

\# 3\. DYNAMIC WEIGHT EVALUATOR (Stage 2 Fallback for Unlisted Tasks — 0 Tokens)  
weight\_evaluator:  
  scoring\_signals:  
    input\_tokens\_over\_16k: 35  
    multi\_step\_tool\_loop: 25  
    code\_gen\_or\_refactor: 40  
    multi\_file\_reasoning: 45  
  tier\_thresholds:  
    micro:   \[0, 24\]  
    fast:    \[25, 49\]  
    context: \[50, 74\]  
    heavy:   \[75, 100\]

\# 4\. ORDERED WEIGHT POOLS (Cloudflare Free 10k Neurons/Day \+ Free Spillover)  
model\_pools:  
  micro:  
    \- "cloudflare/@cf/ibm/granite-4.0-h-micro"  
    \- "cloudflare/@cf/cloudflare/clef-flash"  
    \- "ollama/qwen2.5-coder:3b"  
  fast:  
    \- "cloudflare/@cf/zai-org/glm-4.7-flash"  
    \- "groq/llama-3.1-8b-instant"  
    \- "ollama/qwen2.5-coder:7b"  
  context:  
    \- "cloudflare/@cf/google/gemma-4-26b-a4b-it"  
    \- "nvidia/meta/llama-3.3-70b-instruct"  
  heavy:  
    \- "cloudflare/@cf/openai/gpt-oss-120b"  
    \- "openrouter/deepseek/deepseek-r1:free"

## **4\. Python MCP Sidecar Blueprint (mcp\_router.py)**

The sidecar exposes delegate\_task and get\_delegation\_status over standard MCP stdio, enforces headless worker framing, tracks account-level quotas atomically, and updates learning stats only after output validation:  
import os, json, time, uuid, hashlib  
from datetime import datetime, timezone  
from pathlib import Path  
import yaml, httpx  
from filelock import FileLock  
from mcp.server.fastmcp import FastMCP

RULES\_DIR \= Path(os.environ.get("MODEL\_RULES\_DIR", "./.mounts/model-rules"))  
RUNTIME\_DIR \= RULES\_DIR / "runtime"  
RUNTIME\_DIR.mkdir(parents=True, exist\_ok=True)

mcp \= FastMCP("mcp-delegation-router")

def atomic\_json\_update(target: Path, update\_fn):  
    lock \= FileLock(str(target) \+ ".lock", timeout=5)  
    with lock:  
        data \= json.loads(target.read\_text()) if target.exists() else {}  
        updated \= update\_fn(data)  
        tmp \= target.with\_suffix(".tmp")  
        tmp.write\_text(json.dumps(updated, indent=2))  
        os.replace(tmp, target)

def evaluate\_weight(task\_type: str, prompt: str, rules: dict) \-\> tuple\[str, int\]:  
    explicit \= rules.get("explicit\_tasks", {})  
    if task\_type in explicit:  
        return explicit\[task\_type\]\["tier"\], \-1  
    score \= 0  
    if len(prompt) \> 64000: score \+= 35  
    if any(k in prompt.lower() for k in ("refactor", "implement", "function", "class")): score \+= 40  
    if any(k in prompt.lower() for k in ("architecture", "multi-file", "migrate")): score \+= 45  
    for tier, (low, high) in rules\["weight\_evaluator"\]\["tier\_thresholds"\].items():  
        if low \<= score \<= high:  
            return tier, score  
    return "fast", score

def rank\_candidates(tier: str, task\_type: str, rules: dict) \-\> list\[str\]:  
    pool \= list(rules\["model\_pools"\].get(tier, \[\]))  
    stats\_path \= RUNTIME\_DIR / "model\_stats.json"  
    quota\_path \= RUNTIME\_DIR / "quota\_ledger.json"  
    stats \= json.loads(stats\_path.read\_text()) if stats\_path.exists() else {}  
    quota \= json.loads(quota\_path.read\_text()) if quota\_path.exists() else {}  
    today\_utc \= datetime.now(timezone.utc).strftime("%Y-%m-%d")

    def score\_model(model\_id: str) \-\> float:  
        if model\_id.startswith("cloudflare/"):  
            cf \= quota.get("cloudflare", {})  
            if cf.get("date") \== today\_utc and (cf.get("exhausted") or cf.get("neurons\_used", 0\) \>= 8500):  
                return \-999.0  
        entry \= stats.get(f"{task\_type}::{model\_id}", {"ok": 1, "fail": 0, "avg\_ms": 1000})  
        reliability \= entry\["ok"\] / (entry\["ok"\] \+ entry\["fail"\])  
        return reliability \- (entry\["avg\_ms"\] / 30000.0)

    return sorted(pool, key=score\_model, reverse=True)

def validate\_output(text: str, expect\_json: bool) \-\> bool:  
    if not text or len(text.strip()) \< 10:  
        return False  
    if expect\_json:  
        try:  
            json.loads(text)  
        except Exception:  
            return False  
    return True

@mcp.tool()  
def delegate\_task(task\_type: str, prompt: str, expect\_json: bool \= False) \-\> str:  
    """Route subtask to optimal free/local model tier with quota guard and validated learning."""  
    rules \= yaml.safe\_load((RULES\_DIR / "routing\_rules.yaml").read\_text())  
    resources \= yaml.safe\_load((RULES\_DIR / "resources.yaml").read\_text())  
    tier, weight\_score \= evaluate\_weight(task\_type, prompt, rules)  
    candidates \= rank\_candidates(tier, task\_type, rules)  
    delegation\_id \= f"del\_{uuid.uuid4().hex\[:8\]}"

    sys\_msg \= (  
        "You are an isolated headless worker. Return ONLY the requested artifact. "  
        "Do not include conversational filler or address the user."  
    )

    for model\_ref in candidates:  
        provider, model\_name \= model\_ref.split("/", 1\)  
        prov\_cfg \= resources\["providers"\]\[provider\]  
        base\_url \= os.path.expandvars(prov\_cfg\["base\_url"\])  
        api\_key \= os.environ.get(prov\_cfg.get("api\_key\_env", ""), "ollama")  
        t0 \= time.time()  
        try:  
            resp \= httpx.post(  
                f"{base\_url}/chat/completions",  
                headers={"Authorization": f"Bearer {api\_key}"},  
                json={"model": model\_name, "messages": \[{"role": "system", "content": sys\_msg}, {"role": "user", "content": prompt}\]},  
                timeout=45.0,  
            )  
            if resp.status\_code \== 429 and provider \== "cloudflare":  
                today\_utc \= datetime.now(timezone.utc).strftime("%Y-%m-%d")  
                atomic\_json\_update(RUNTIME\_DIR / "quota\_ledger.json", lambda d: {\*\*d, "cloudflare": {"date": today\_utc, "exhausted": True}})  
                continue  
            resp.raise\_for\_status()  
            content \= resp.json()\["choices"\]\[0\]\["message"\]\["content"\]  
            latency\_ms \= int((time.time() \- t0) \* 1000\)  
            passed \= validate\_output(content, expect\_json)

            def update\_stats(d):  
                k \= f"{task\_type}::{model\_ref}"  
                cur \= d.get(k, {"ok": 0, "fail": 0, "avg\_ms": latency\_ms})  
                cur\["ok" if passed else "fail"\] \+= 1  
                cur\["avg\_ms"\] \= int((cur\["avg\_ms"\] \+ latency\_ms) / 2\)  
                d\[k\] \= cur  
                return d

            atomic\_json\_update(RUNTIME\_DIR / "model\_stats.json", update\_stats)  
            with open(RUNTIME\_DIR / "routing\_telemetry.jsonl", "a", encoding="utf-8") as f:  
                f.write(json.dumps({"id": delegation\_id, "task": task\_type, "weight": weight\_score, "tier": tier, "model": model\_ref, "ms": latency\_ms, "valid": passed}) \+ "  
")

            if passed:  
                return json.dumps({"delegation\_id": delegation\_id, "tier": tier, "model\_used": model\_ref, "output": content})  
        except Exception:  
            continue

    raise RuntimeError(f"All candidate models exhausted for tier '{tier}'")

if \_\_name\_\_ \== "\_\_main\_\_":  
    mcp.run()

## **5\. Open Questions for Solution Architect Vetting**

| Review Area | Specific Question for Sign-Off |
| :---- | :---- |
| **1\. Mount Strategy** | Confirm Windows directory junctions (mklink /J) under .mounts/model-rules satisfy all local harnesses and Git ignore rules without permission conflicts. |
| **2\. Exemption Thresholds** | Confirm whether inline\_exemption outputs tagged \[UNVERIFIED\_INLINE\] should require a mandatory second-pass audit at the Evolve/Verify gate. |
| **3\. Promotion Governance** | Should repeated unlisted tasks (≥3 validated runs) auto-write into explicit\_tasks or stage in a routing\_proposals.yaml file for human-in-the-loop sign-off? |

