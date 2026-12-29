## Pre-Canon Vetting Brief
- **Brief ID:** vet-2026-12-28-headroom-context-compression
- **Mode:** Mode A (Single Source — Multi-Concept Architectural Debrief)
- **Source(s):**
  - Submitted Principal / Architecture Debrief: *"Technical Debrief: Runtime Context Compression & Ephemeral I/O Bridge"* (supplied `Reference Repository: https://github.com`, truncated)
  - Upstream reference resolved via GALILEO (`return_report`): `https://github.com/headroomlabs-ai/headroom` (formerly `chopratejas/headroom`) — Python/Rust (PyO3) LLM context compression proxy & MCP server implementing **CCR (Compress-Cache-Retrieve)**
- **Author / Date:** Principal / Architecture · `2026-12-28`
- **Privacy Tier & Active Workspace:** `tier-0-public` | `C:\src\move`
- **Lead & Domain Specialist:** `cap-davinci` (v0.3.5) + `cap-ai-systems-engineer` (v0.2.0) + `cap-concept-vetting` (v0.2.0)
- **Verification Mode:** GALILEO `return_report` (inline web search + repo canon inspection, explicitly labeled inline — not an independent fresh-session review) + `mcp-delegation-router:delegate_task` (`deep_reasoning`, `gemini-ai-studio-free`)
- **R0 Verification:** `py -3 -B scripts/verify_move_contracts.py --root . --strict` (`PASS`)
- **Status:** signed (promoted via `SEED-022` -> `OI-artifact-slicer-ccr` in `M16` Wave 2)

---

### Step 1 — Pushback Gate (Challenge & Concrete Failure Cases)

- **Verified SoT (Repo & GALILEO):**
  1. **MOVE 2.0/2.1 explicitly abolished `./.tmp/`, `wiki/`, `index.md`, `log.md`, `web-stealth-extract`, `start-session`, and `SCRIBA-CI`.** `capabilities/skills/author-skill/SKILL.md` (Rule 4), `aside/SKILL.md`, `parallel-teamwork/SKILL.md`, and `web-extract/SKILL.md` (Step 1) all enforce: *"Never write `./.tmp/` scratch files inside `C:\src\move\` — route transient artifacts to `<active_workspace>/workbench/{inbox,active,outputs}/`."*
  2. **Port `8787` collision:** Headroom's default HTTP proxy binds to `localhost:8787` — the exact port occupied by MOVE **Sync-Tower** (`http://127.0.0.1:8787`).
  3. **Directory & Internal Naming drift:** In `C:\src\move\`, stdlib Python engine CLIs live in `scripts/` using `snake_case.py` (`scripts/*.py`), while `tools/` holds standalone Node/TypeScript service bridges (`tools/whatsapp-bridge`, `tools/email-bridge`). Under `governance/internal-naming.md` (`1.0.0`), wordplay/slang like `payload-crusher` fails functional naming (`subject-function`, e.g., `payload_skeletonizer.py` or `artifact_slicer.py`).
  4. **Existing delegation compression layer:** MOVE already routes heavy log/file distillation to zero-cost local `ollama-local-mcp` (`ollama_analyze_files`, `compress` profile `gemma4-compress:latest` / `qwen3:4b`) and keeps `cap-web-extract` outputs on disk returning only `{output_path, status, word_count}`.
  5. **Static prompt headers are already static:** `AGENTS.md` and `capabilities/skills/*/SKILL.md` contain **zero** dynamic timestamps or random session UUIDs (`session-start` renders runtime state in turn output / `move_hud.html`, not by mutating static prompt prefixes).

- **(a) Strongest Challenge (Broken Premise):**
  The debrief was generated against an **obsolete MOVE 1.x / legacy mental model** (`./.tmp/` Handoff Protocol, `web-stealth-extract`, `wiki/`/`index.md`/`log.md`, `start-session`, `SCRIBA-CI`). More fundamentally, **an opt-in CLI script (`payload-crusher.py`) cannot automatically intercept raw harness MCP or shell tool outputs** in Antigravity, Hermes, or Codex — once a tool returns 30k tokens to the harness, those tokens have *already* entered the conversation transcript unless the producer skill/MCP server writes to disk first or the harness natively truncates tool output (which Antigravity already does at `800 lines / 46,080 bytes` to `.system_generated/steps/<N>/output.txt`). Adopting `./.tmp/raw/` verbatim would violate four active skill contracts, bypass `Data Classification & Per-Plane Isolation`, and ship dead shelfware unless wired directly into specific producer scripts/MCP bridges.

- **(b) Concrete Failure Case (Multi-Session & Privacy Breakage):**
  Sessions `S-134` (in `C:\src\move`) and a parallel worktree or personal Tier-1 task both run concurrently. Session A crushes an API response containing an unredacted `tier-1-personal-private` payload or `tier-2-secrets` header (`>12 KB`) into a shared root `./.tmp/raw/<sha256[:12]>.dat` and writes `<artifact>.stub.md` into `workbench/active/`. Session B finishes a routine doc tweak and runs `session-closeout-sync`, executing the proposed **"purge `.tmp/raw/` on closeout"** rule:
  1. Session A's in-flight `raw-peek --hash <id>` crashes mid-turn with `FileNotFoundError` (cross-session purge race).
  2. Session A's surviving `workbench/active/*.stub.md` now holds a dangling pointer (`[RAW_ARTIFACT: .tmp/raw/<hash>.dat]`) violating Cold-Boot Continuation (`007`).
  3. Worse, placing `.tmp/raw/` inside `C:\src\move\` (`tier-0-public`) spills Tier-1/Tier-2 raw payloads onto the public engine plane (`LAW-06` / Rule 6 & 7 violation).

---

### Step 2 — Deconstruction (1 Concept = 1 Verdict)

Per `concept-vetting` Mode A Step 2, the multi-part debrief splits into **5 distinct sub-concepts**:

| ID | Sub-Concept | Summary |
| :--- | :--- | :--- |
| **K1** | **Reject Global Headroom HTTP Proxy (`BASE_URL` override)** | Do not deploy `headroom proxy` globally in front of Antigravity, Hermes, or Codex. |
| **K2** | **Deterministic Format-Aware Skeletonizer + Hash-Addressed Ephemeral Store** | Zero-LLM Python stdlib predigestor for oversized JSON arrays, repetitive logs, and Python/TS signatures (`>12 KB`), backed by content-addressed raw storage. |
| **K3** | **Targeted Slice/Query Reader (`--lines`, `--grep`, `--json-path`)** | Deterministic CLI (and optional MCP tool) to inspect slices/keys of cached raw payloads without reading the full blob into context. |
| **K4** | **`./.tmp/raw/` Pathing, `tools/payload-crusher.py` Naming & Blanket Closeout Purge** | Reintroducing `./.tmp/raw/<sha256[:12]>.dat`, placing stdlib engine scripts in `tools/`, and wiping `.tmp/raw/` globally on `session-closeout-sync`. |
| **K5** | **Prompt Prefix KV-Cache Timestamp/UUID Stripping** | Stripping volatile timestamps and random UUIDs from static `AGENTS.md` / `SKILL.md` / `start-session` headers. |

---

### Step 3 — GALILEO Claim Verification (`return_report`, Inline)

Validated against `capabilities/skills/concept-vetting/references/galileo-verification-schema.md`:

```json
{
  "claims": [
    {
      "id": "C1",
      "claim": "Headroom (headroomlabs-ai/headroom) is a Python/Rust (PyO3) context-compression proxy and MCP server implementing Compress-Cache-Retrieve (CCR).",
      "tag": "VERIFIED",
      "proof": "Confirmed via public documentation and GitHub overview for headroomlabs-ai/headroom (formerly chopratejas/headroom): Rust PyO3 core + Python CLI/proxy/MCP with CCR lossless retrieval.",
      "source_url": "https://github.com/headroomlabs-ai/headroom"
    },
    {
      "id": "C2",
      "claim": "Deploying Headroom as a local HTTP proxy introduces port/routing collisions and runtime fragility in MOVE desktop harnesses.",
      "tag": "VERIFIED",
      "proof": "Headroom's default proxy port is localhost:8787, which directly collides with MOVE Sync-Tower (http://127.0.0.1:8787), and Antigravity/Codex manage authenticated streaming transports natively.",
      "source_url": "C:/src/move/scripts/sync_tower.py"
    },
    {
      "id": "C3",
      "claim": "MOVE Layer 2 uses a ./.tmp/ Handoff Protocol, canonical vaults wiki/index.md/log.md, web-stealth-extract, start-session, and SCRIBA-CI.",
      "tag": "CONTESTED",
      "proof": "Contradicted by MOVE 2.1 canon: author-skill, aside, parallel-teamwork, and web-extract explicitly ban ./.tmp/ scratch files in favor of <active_workspace>/workbench/{inbox,active,outputs}/; actual capabilities are cap-web-extract, cap-session-start, and cap-scriba.",
      "source_url": "C:/src/move/capabilities/skills/author-skill/SKILL.md"
    },
    {
      "id": "C4",
      "claim": "MOVE Common currently lacks a deterministic zero-LLM stdlib JSON-schema/array skeletonizer and --json-path / deduplicated-log slice reader for cross-harness workbench artifacts.",
      "tag": "VERIFIED",
      "proof": "Inspected C:/src/move/scripts/*.py: delegation relies on LLM-based ollama_analyze_files (compress profile) or Antigravity-only step truncation, leaving Hermes/Codex/AI-Bus file handoffs without a <10ms deterministic stdlib skeletonizer.",
      "source_url": "C:/src/move/scripts/"
    },
    {
      "id": "C5",
      "claim": "Static AGENTS.md and SKILL.md boot headers in MOVE Common currently inject volatile timestamps and random session UUIDs that break provider KV-caches.",
      "tag": "CONTESTED",
      "proof": "AGENTS.md and capabilities/skills/*/SKILL.md are static tracked Markdown files with zero volatile timestamps or random UUIDs; session-start emits runtime status as tool output / move_hud.html, not static system-prompt mutations.",
      "source_url": "C:/src/move/AGENTS.md"
    }
  ]
}
```

---

### Step 4 — Dual-Lens Audit (`cap-davinci` + `cap-ai-systems-engineer`)

1. **Constitutional & Invariant Check:**
   - **Rule #1 & `LAW-06` (One Active Workspace & Per-Plane Isolation):** Ephemeral raw blobs **must never** be written to a global `C:\src\move\.tmp\raw\` directory when the active workspace is `C:\src\users\ivan-bezich\` or `opusmorph`. Cache storage must be **workspace-local** (`<active_workspace>/workbench/.cache/raw/`), inheriting that workspace's privacy plane.
   - **Rule #7 (`tier-2-secrets` Hygiene):** Before persisting or skeletonizing any raw payload, run a deterministic secret-pattern pre-filter (reusing `verify_move_contracts.py` token regexes: `sk-*`, `ghp_*`, `gho_*`, `github_pat_*`, `Bearer`, `.env` blocks) — refuse or redact Tier-2 secrets rather than caching plaintext credential dumps.
   - **Rule #5 (`009` Harness-Owned Model Routing):** A stdlib-only deterministic Python script (`0` LLM calls) is `100%` `009`-compliant and works identically across Antigravity, Hermes, and Codex.
   - **Internal Naming Standard (`1.0.0`):** Replace slang `tools/payload-crusher.py` + `tools/raw-peek.py` with functional names in `scripts/` (or unified subcommands `skeletonize` + `peek` in **one** stdlib module `scripts/artifact_slicer.py` + `scripts/test_artifact_slicer.py`) so we avoid two separate scripts for one cohesive data store.
   - **Concurrency & Cold-Boot Continuation (`007`):** Replace global closeout purge with **TTL + session-lease garbage collection** (e.g., prune `.cache/raw/` blobs older than `24h` only when `0` active sessions in `.mc-local/active-sessions/` remain, and never allow canonical `continuity/` or `workbench/outputs/` receipts to depend on ephemeral `.cache/raw/` hashes — ephemeral stubs belong strictly in `workbench/active/`). Use `sha256[:16]` (64-bit prefix) + atomic temp-rename writes (`mission_control_storage.py` pattern).
   - **No-Shelfware Rule (`Rule 12`):** Do **not** build an eager MCP server in Phase 1–2 (avoids MCP tool-schema token tax across every turn!). Wire the stdlib CLI directly into actual high-volume MOVE callers first: `cap-web-extract` (for large pages `>16 KB`), `ollama-local` fallback / large test-log triage, and bridge payload dumps (`whatsapp-bridge` / `email-bridge` large JSON exports).

2. **Baseline Weakness Check:**
   - **Genuine Gap Confirmed (Narrowed):** While Antigravity truncates single tool outputs to `.system_generated/steps/` and `ollama-local` (`compress`) summarizes prose in `2–8s`, MOVE **does** lack a `<10ms`, zero-LLM, lossless-reversible structural skeletonizer for **large JSON arrays, multi-thousand-line stack-trace logs, and large `web-extract` / CLI dumps** shared across Hermes, Codex, and `workbench/active/` handoffs.

---

### Step 5 — Proposed 4-Bucket Disposition Matrix (For Ivan's Ruling)

| Sub-Concept | Bucket | Target Plane | Rationale & Required Refactoring | Revisit Trigger |
| :--- | :--- | :--- | :--- | :--- |
| **K1. Reject Global Headroom Proxy** | **`ADOPT` (Ruling)** | `MOVE Common` (Architecture Decision) | Confirmed port `:8787` collision with Sync-Tower + desktop streaming/auth fragility. Never proxy harness `BASE_URL` through Headroom. | Only if a headless containerized batch runner needs transparent proxy metrics off `:8787`. |
| **K2 + K3. Stdlib Format-Aware Skeletonizer & Slice Reader** | **`ADAPT [SPIKE-FIRST]`** | `MOVE Common` (`scripts/artifact_slicer.py`) | Merge `crusher` + `peek` into **one** zero-dependency stdlib CLI (`scripts/artifact_slicer.py {skeletonize,peek,gc}`) using `<active_workspace>/workbench/.cache/raw/<sha256[:16]>.dat`, secret redaction guard, JSON/Log/Markdown-heading modes (skip fragile regex TS AST minification in MVP), and `24h` lease-aware TTL GC. | Run a 1-session bounded `SPIKE` benchmark on real MOVE JSON/log/web-extract payloads (`>16 KB`) before touching any skill contracts. |
| **K4. `./.tmp/raw/` Pathing, `tools/payload-crusher.py` Name & Blanket Closeout Purge** | **`REJECT`** | — | Direct collision with MOVE 2.1's `./.tmp/` ban, `Internal Naming 1.0.0`, `scripts/` vs `tools/` boundary, Per-Plane Isolation (`LAW-06`), and parallel session worktree safety. | Never (superseded by workspace-scoped `workbench/.cache/raw/` + TTL GC). |
| **K5. Static Prompt Timestamp/UUID Stripping & Eager `raw-peek` MCP Wrapper** | **`SAVE FOR LATER`** | `Harness Local-Only` | Static `AGENTS.md` / `SKILL.md` headers already have zero timestamps/UUIDs; adding an eager MCP tool burns per-turn schema tokens across every conversation. | Revisit MCP wrapper only if `SPIKE` telemetry shows agents calling `artifact_slicer.py peek` via shell frequently enough (`>5x/session`) to justify a lazy MCP tool. |

---

### Ivan Ruling & Signed Next Action
- **Ruling:** **Promoted to MOVE `M16` Wave 2 Roadmap & Mission Control Scrumban Backlog (`OI-artifact-slicer-ccr`)** (`2026-12-29`, after closing `SEED-022` as `promoted` so `seed-vault` holds strictly genuine pre-workbench ideas).
- **Permitted Next:** Pull `continuity/items/OI-artifact-slicer-ccr.yaml` (`track: sprint`, `milestone_id: M16`) into a bounded sandbox `SPIKE` (`scripts/artifact_slicer.py` + `scripts/test_artifact_slicer.py`) when `M16` Wave 2 executes.
