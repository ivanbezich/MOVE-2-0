---
session_id: "S-044"
session_count: 44
topic: "oracle-moe-pinning-and-resource-check-drift"
harness: "antigravity"
anchored_sha: "0ee15d6"
created_at: "2026-12-25T08:19:08Z"
privacy_tier: "tier-0-public"
previous_handoff: "workbench/outputs/HANDOFF_S-038_move_ai_bus_phase_2_governed_mode_intake_lifecyc.md"
---

# S-044 · oracle-moe-pinning-and-resource-check-drift · 2026-12-25 · move (tier-0-public) · `0ee15d6`

- **Goal** — Continue work in a clean session with Oracle qwen3:30b-a3b pinned, Hermes wired, and R0 resource_register.py check-drift live.
- **Decision** — Approved Option B (extend cap-devops + scripts/resource_register.py instead of new skill); approved keeping Rule 5 (009) intact (no config/routing.yaml in MOVE Common); approved Harvest proposals A+B+C; approved wiring oracle-ollama into Hermes.
- **Superseded instruction** — Replaces S-036 design pickup. No alias activation, migration, production blocking, external spending, push, unattended edits or profile writes.
- **Checkpoint** — Oracle A1 (ollama-arm-01) pinned qwen3:30b-a3b UNTIL Forever with OLLAMA_KEEP_ALIVE=-1, OLLAMA_LOAD_TIMEOUT=15m, FA=1, KV=q8_0, and ollama-warmup.service (13.23 tok/s warm local, 3.59s warm HTTPS chat, 4.9 GiB RAM free, 0B swap). ollama_worker.py updated with HKCU\Environment fallback, no_think=True on compress/fast, and deep->oracle qwen3:30b-a3b (11/11 tests pass). resource-registry.yaml updated (uncommitted in profile repo). Hermes ~/.hermes/config.yaml wired with oracle-ollama (HTTP 200 verified). resource_register.py check-drift (+opt-in --bench) and devops/references/resource-drift-and-pinning.md added (8/8 tests pass, live smoke test caught env_not_in_process). Harvest completed (galileo-index.json + AGENTS.md + plugin rules). Uncommitted changes remain in C:\src\move and C:\src\users\ivan-bezich\profile\resource-registry.yaml.
- **Return point** — Review and commit/push the staged MOVE Common changes (resource_register.py, test_resource_register.py, resource-drift-and-pinning.md, galileo-index.json, AGENTS.md) and profile/resource-registry.yaml via scriba if ready, or start a new topic.
- **Owner** — Ivan / next session
- **Next action** — Reload Antigravity window once if ollama-local-mcp has not yet picked up the new ollama_worker.py routing, then choose to commit/push the verified changes or start the next task.
- **Evidence**
  - verify_move_contracts.py --strict PASSED; test_resource_register.py 8/8 OK; test_ollama_worker.py 11/11 OK; galileo_index.py validate VALID (12 entries)
