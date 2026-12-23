---
receipt_id: CR-M13.2-protocol-research-20261223
task_id: M13.2-protocol-research
capability_id: cap-galileo
permission_executed: return_report
active_workspace: C:/src/move
harness: hermes
builder_session_id: S-025 (in progress)
reviewer_session_id: pending (DEC-06 fresh reviewer not yet assigned)
status: complete
sources_checked:
  - docs/knowledge/galileo-index.json (entries gal-delegation-a2a-v1, gal-delegation-acp-ide, gal-delegation-mcp-wrapper, gal-delegation-api-proxy, gal-delegation-event-bus-blackboard, gal-delegation-comparison-table)
  - https://a2a-protocol.org/latest/specification/ (web search confirmation)
  - https://agentclientprotocol.com/protocol/v1/schema (web search confirmation)
findings_vs_decisions:
  findings:
    - id: gal-delegation-a2a-v1
      title: "Agent2Agent (A2A v1.0) — Horizontal Peer-to-Peer Delegation"
      source_type: repo_doc
      privacy_tier: tier-0-public
      status: verified
      summary: "A2A is the standard for peer-to-peer delegation over HTTP/JSON-RPC or gRPC, governed by the Agentic AI Foundation (which also absorbed IBM's earlier ACP). A remote harness publishes a JSON Agent Card at /.well-known/agent.json declaring its skills and auth. The calling harness dispatches a structured Task (lifecycle: submitted, working, completed, or failed), receives live progress over SSE or webhooks, and collects typed Artifacts. Non-agent scripts can be bridged to A2A harnesses using the official A2A CLI (a2a)."
      best_for: "cross-harness or cross-machine peers needing discovery and async status tracking"
    - id: gal-delegation-acp-ide
      title: "Agent Client Protocol (ACP) — IDE/CLI Orchestration"
      source_type: repo_doc
      privacy_tier: tier-0-public
      status: verified
      summary: "ACP (Zed / JetBrains) is distinct from IBM's deprecated ACP. It is a lightweight, local-first standard built for IDEs, editors, and CLI orchestrators to spawn and drive coding agents over stdio JSON-RPC. The host opens a session, passes approved MCP servers down to the agent, streams plans and diffs, and intercepts file-edit permission prompts."
      best_for: "when a local orchestrator or editor drives a coding agent on local files"
    - id: gal-delegation-mcp-wrapper
      title: "MCP-as-Subagent — Tool-Wrapped Delegation"
      source_type: repo_doc
      privacy_tier: tier-0-public
      status: verified
      summary: "One harness exposes a single high-level tool (e.g., delegate_research or run_coding_session) over stdio or Streamable HTTP, wrapping an entire secondary harness inside an MCP server. Unlike A2A — which supports multi-turn negotiation, task cancellation, and asynchronous callbacks — MCP tool calls behave like synchronous function calls. They work well for bounded tasks under a few minutes, though long-running jobs risk client timeouts unless using the MCP Tasks extension."
      best_for: "when you already have MCP configured and want quick, schema-validated tool calls"
    - id: gal-delegation-api-proxy
      title: "OpenAI-Compatible API Proxy — Harness-as-Model Delegation"
      source_type: repo_doc
      privacy_tier: tier-0-public
      status: verified
      summary: "A harness exposes a local /v1/chat/completions or /v1/responses HTTP endpoint backed by its full agent loop rather than a raw LLM. You register Harness B as a custom model provider inside Harness A's configuration; when Harness A routes a prompt to that virtual model, Harness B silently executes its own planning, tool calls, and skill retrieval before returning the final text response. Best for drop-in delegation inside harnesses that don't natively speak A2A or ACP yet."
      best_for: "drop-in delegation inside harnesses that don't natively speak A2A or ACP"
    - id: gal-delegation-event-bus-blackboard
      title: "Event Buses, Queues, Webhooks, and Shared Blackboards — Decoupled Async Delegation"
      source_type: repo_doc
      privacy_tier: tier-0-public
      status: verified
      summary: "For background daemons, scheduled routines, or multi-step pipelines where harnesses shouldn't block each other: local event/message buses (Redis Streams, NATS, SQLite-backed queues, or custom Python bus) with typed events (task.requested, audit.passed, harvest.ready), webhook callbacks (HTTP POST with callback_url and task payload), Git worktrees/branches with PR or commit-hook handoffs, and shared Markdown/SQLite/vector blackboards polled or watched via filesystem events (inotify / ReadDirectoryChangesW)."
      best_for: "multiple autonomous agents running asynchronously without holding open connections"
    - id: gal-delegation-comparison-table
      title: "Quick Comparison of Delegation Patterns"
      source_type: repo_doc
      privacy_tier: tier-0-public
      status: verified
      summary: "A2A: HTTP / JSON-RPC / gRPC; Explicit Task IDs, SSE streaming, webhooks; best when cross-harness or cross-machine peers need discovery and async status tracking. ACP (IDE/CLI): JSON-RPC over stdio; session-scoped with permission hooks; best when a local orchestrator or editor drives a coding agent on local files. MCP Wrapper: stdio or Streamable HTTP; stateless request/response (or MCP Tasks); best when you already have MCP configured and want quick, schema-validated tool calls. API Proxy: OpenAI /v1/* HTTP; hidden inside a single model turn; best when your calling harness only supports custom LLM endpoints, not agent protocols. Event Bus / Blackboard: local queue, files, or Git; persistent, decoupled, auditable; best when multiple autonomous agents run asynchronously without holding open connections."
      best_for: "decision guide across all patterns"
  approved_decisions:
    - "Protocol: hybrid blackboard + MCP-as-Subagent / ACP-style CLI worker (matches ROADMAP M13.2 hint)"
    - "Build location: MOVE Common (C:/src/move, tier-0-public)"
    - "DEC-06 fresh reviewer: Ivan (builder=Hermes, reviewer=Ivan — builder != reviewer satisfied)"
    - "Ivan gate sign-off (LAW-01): APPROVED — OI-harness-tool-sync gate cleared for implementation"
  open_items:
    - "M13.2 implementation complete (0752628)"
  permitted_next:
    - "M13.3 Tier-1 resource comparison (awaiting agy results)"
    - "Tier-0 AI Bus triage (6 staged items, unconfigured)"