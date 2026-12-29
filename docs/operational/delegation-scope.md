# Delegation Scope Policy (3-Layer Multi-Tool Hub)

**Delegation Scope Policy (3-Layer Multi-Tool Hub, `009`-compliant):**
- Abstract task scopes (`compression`, `triage`, `drafting`, `bulk_synthesis`, `deep_reasoning`, `coding`) live in `config/delegation-scopes.yaml` (zero concrete model or provider names).
- At mission start, run `py -3 -B scripts/mission_control_router.py --boot-summary --register <workspace_resources_json>` when a workspace resource register is available to inspect live supply (`local_owned -> always_free -> free -> paid`).
- For delegatable scopes (`inline_allowed: false`), offload via the mounted local router MCP / `ollama-local` worker instead of burning paid parent-model credits inline; `tier-1-personal-private` data is strictly barred from non-ZDR free APIs (Rule 6).
- Harnesses that lack tool/MCP delegation operate under `inline_exemption` and tag outputs `[UNVERIFIED_INLINE]` for `DEC-06` verification.
- **Delegation Visibility (Mandatory — Always Shown):** At the end of **every** non-trivial turn — **including when zero tasks were delegated** — report who/what ran where (never skip because work ran inline):
  - **Inline-only non-trivial turns:** Emit a **1-line receipt**: `Delegation: parent (inline) · <model> (<tier>) · <scope> · <target> · done` (include `cost_justification` when a `paid` model runs a non-coding scope).
  - **Any delegated/multi-agent/MCP/Ollama work, or any milestone/closeout:** Emit a compact **4-column table** reporting **Who/What** (role, capability, or `parent agent (inline)`), **Model & Cost Tier** (exact model or `inherited: <model>` + `local_owned | always_free | free | payg_always_free | trial_credit | paid`), **Scope & Mode** (`delegation-scopes.yaml` scope + `parallel | sequential | read_only | bounded_write | inline (not delegated)`), and **Target & Status** (disjoint path/slice + `queued | running | done | failed`).
- Run `cap-routing-maintenance` (`py -3 -B scripts/routing_maintenance.py {sync-diff,spike-test,telemetry-digest}`) bi-weekly via `/schedule` or on-demand on `404`/`429` telemetry alerts (HITL approval required for `profile/` or `delegation-scopes.yaml` updates).
