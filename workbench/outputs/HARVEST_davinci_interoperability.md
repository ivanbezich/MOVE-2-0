# HARVEST · DAVINCI and Mission Control · 2026-12-14

MOVE Common · exploratory session · local candidate record

Ivan corrected the proposed fixed workflow. DAVINCI runs operations and chooses how to assemble resources as conditions change. Mission Control provides visibility, connections and controls. Keep Ivan in the conversation for decisions. A change of channel grants no additional authority.

## Reusable findings

| Review | Finding and disposition |
|---|---|
| Workflow | Candidate playbook for selecting and replacing a communication route. Confirm that the receiving session accepted the task before relying on it. On uncertain delivery, check for an existing assignment before retrying. |
| Reasoning | Ask “What must Ivan be able to do while this work runs, and which available route has demonstrated that?” Keep this question in the playbook candidate. No standalone prompt needed. |
| Template | For each direction record sender, receiver, task, permissions, last verified time, evidence of acceptance, reply path, pause and recovery behavior, and unknowns. Trial this format before promotion. |
| Decision and lesson | Preserve the division of responsibility in the [concept](../active/CONCEPT_davinci-mission-control-interoperability.md). An installed tool, a handshake, an accepted task and a completed exchange each establish different facts. |
| Context | Ivan reported Hermes reinstalled and plugins being reset. Limited exchanges later succeeded. Revalidate readiness at use time. No profile change or blanket claim of integration. |

## Topic reconciliation

HARVEST recovered one provisional extension to [B1](../active/DAVINCI_topics_001.md) from Ivan's request for infrastructure improvisation. How can DAVINCI switch routes after a lost acknowledgment without duplicating work or losing an approval? Link recovery to B3, decision history to B2 and operational judgment to D1/D2. No duplicate topic proposed.

## B1 communication options

These are candidates for the playbook. No protocol or fallback order was selected. Evidence is directional and local to this session.

| Option | Use to evaluate | Observed evidence |
|---|---|---|
| A2A (Agent2Agent) | Delegate a task between independent agents and follow its status | No compatible pair verified |
| ACP (Agent Client Protocol) | Start or resume an agent conversation from a client | Codex test client received AGY initialization only. Hermes launcher blocked by sandbox. Neither proves Hermes can initiate a Codex session. |
| MCP (Model Context Protocol) | Expose a bounded operation as a callable tool | No cross-harness tool round trip verified |
| HTTP API | Submit a request and retrieve its result | Hermes routes found in installed source. Default local health endpoint unreachable from this session. |
| CLI | Invoke a harness with structured output | AGY and Codex help exposed noninteractive options. No coding task dispatched in this assessment. |
| Native messaging | Address an existing session | Codex thread send returned an error. Delivery unconfirmed. |
| Codex CLI queue | Submit to a session UUID | Verified enqueue and independent readback of synthetic text in a disposable local thread. No resume or execution tested. |
| Codex App Server | Control a thread over local stdio | Verified initialization, thread creation and inspection, and experimental queue listing. Interactive approvals and replies remain untested. |
| Shared artifacts | Resume work from a handoff | G4 sequential exchange and G5 separate contributions demonstrated. No automatic pickup established. |
| Message bus | Carry status changes and replies | Proposed only. No bus tested. |
| Human relay | Preserve an explicit handoff when automation is unavailable | Manual copy and paste reported by Ivan. |

Start with Hermes to Codex and the return path to Ivan. For each route identify who initiates, who accepts and how a reply reaches the original conversation. Test the reverse direction separately.

### Codex local probe · CLI 0.177.4

Separate CLI and stdio processes shared a temporary CODEX_HOME. After an initial startup timeout, thread/start and thread/read succeeded. An empty thread returned “no rollout found” on enqueue. With a synthetic history item added via thread/inject_items, codex queue returned exit 0 and a message ID. With experimentalApi enabled, thread/queue/list returned the unique test text MOVE_SYNTHETIC_PING_14. The temporary thread was disposable. No model turn, production session or external agent participated.

Queue success proves storage only. CLI help warns that --resume can fail despite exit 0. Next test should use a disposable Hermes-initiated request, verify the worker acknowledges the same request, pause for Ivan and return the response to the originating conversation.

## Evidence and pickup

The [handoff](DAVINCI_interoperability_handoff.md) distinguishes recorded file exchanges from session observations. AGY initialization succeeded. Hermes ACP and Codex messaging remain unverified end to end. No saved protocol traces establish live interruption or reconnect.

Proposed acceptance test for later authorization: interrupt one synthetic request after receipt, recover the same assignment exactly once, and show that execution waits for Ivan's decision before resuming. No live test or promotion performed.

**Receipt** - Ivan approved retaining the Infrastructure Playbook and dynamic resource orchestration under B1 on 2026-12-14. No separate topic, skill, registry entry or profile write. Implementation remains unapproved.
