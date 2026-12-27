# Harness & Transport Adapters (Advisory Reference)

Keep the core `parallel-teamwork` protocol harness-agnostic. Because task contracts (`task_<id>.md`), results (`result_<id>.md`), and audits (`audit_<id>.json`) are transport-neutral files in `<active_workspace>/workbench/active/parallel-teamwork/<run_id>/`, any supported runtime or inter-agent transport can execute Depth-2 Workers and Critics:

| Runtime / Transport | Worker Spawn Primitive | Isolation & Least Privilege | Critic Primitive | Degraded / Serial Fallback |
| :--- | :--- | :--- | :--- | :--- |
| **Antigravity (`agy`)** | `invoke_subagent` (parallel batch) | `workspace: "branch"` or `git-worktree-isolation` (`build`); `research` read-only (`council`) | Fresh `invoke_subagent` (`research` / read-only) or cross-harness ACP/MCP peer | Run tasks sequentially in one worktree |
| **Hermes** | `delegate_task` (respect `max_concurrent_children`) | Sibling worktree via `git-worktree-isolation`; distinct provider per lane | Fresh `delegate_task` with read-only instructions on a distinct model family | Run tasks sequentially |
| **Codex** | Parallel subagent threads / worktree runner | Isolated worktree per worker | Dedicated fresh verification thread | Run tasks sequentially |
| **MOVE Delegation Router (MCP)** | `delegate_task` (`scope`, `privacy_tier`, `locality`) | Ideal for read-only `council` / synthesis / Critic tasks on `tier-0-public`; `build` file edits stay on tool-verified harness workers | Fresh `delegate_task` (`scope: "deep_reasoning"`) on a different model family | Fall back to local/tunneled or serial execution |
| **Cross-Harness ACP v1 Peer** | Verified read-only ACP v1 bridge (e.g., Antigravity Lead <-> Hermes Critic) | Policy-checked read-only envelope; never bypass Data Classification & Per-Plane Isolation privacy boundaries | Cross-harness Critic for maximum model-family & context independence | Same-harness fresh Critic |

## Concurrency & Provider-Spreading Hygiene
- **Provider Spreading:** Never schedule multiple concurrent Workers onto the same rate-limited provider or single-concurrency local/remote node (`num_parallel = 1`).
- **Batch Cap:** Keep `max_workers <= min(3, distinct_eligible_providers)`.
- **Sandboxing (2027-Ready):** Where the host harness supports ephemeral container or micro-VM sandboxes, prefer sandboxed Workers for untrusted repositories or external-web tasks; otherwise enforce scoped file paths and zero secret injection.
