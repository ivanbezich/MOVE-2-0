# MC6 · Capacity and workload management

MOVE Common · 15 December 2026 · Conceptual design · tier-0-public

**Outcome.** Ivan can start an interactive conversation while other work is underway and know what can continue, what must wait and where to resume. A credit shortage affects only the work that depends on that capacity.

## 1. Existing boundaries

- The [workspace rules](../../AGENTS.md) leave model selection and routing to the active harness. MOVE describes the work and its constraints. A shortage cannot authorize a different endpoint, spending, disclosure or delegation.
- The [work-item schema](../../config/schema/work-item.schema.json) supports advisory strength, locality, scheduling, autonomy and required capabilities. Privacy restrictions remain binding. Unattended cooldown work requires a ready item, `needs_ivan=false` and explicit `report_only` or `draft_patch` autonomy. These conditions alone do not authorize a run.
- The [compiler](../../scripts/compile_mission_control.py) warns above three weighted units in progress or three in review, measured separately. Positive weights count as declared. Zero-weight items in either active lane count as one. These warnings neither reserve resources nor authorize three concurrent workers.
- [Overnight work](../../continuity/items/OI-overnight-worker-protocol.yaml) remains pending. [DAVINCI duty](CONCEPT_MC4_duty_and_recovery.md) remains session-bound. No background service, recurring check, routing configuration or spending allowance is created here.

The remaining sections describe working defaults for planning. They are not deployed controls.

## 2. Three kinds of demand

| Demand | Example | Start and yield rule |
|---|---|---|
| Interactive | Ivan asks to continue MC1 | Protect the ability to respond. Identify any actual competing resource before interrupting other work. |
| Background | An authorized contributor prepares an independent draft | Continue while scope, capacity and destination remain valid. Checkpoint at a safe boundary when the work would delay a more consequential action. |
| Opportunistic | An optional report that could use spare capacity | Start only with verified spare capacity, authority and a safe stopping point. Yield first. Skip when uncertain. |

These describe how work competes for resources. Keep the schema's existing scheduling values. A deferrable task may still require interactive approval. A preference for a low-demand window does not confer permission to run unattended.

## 3. Decide whether to start another unit

For each candidate, identify the accountable owner, bounded output, baseline, dependencies, allowed actions, destination, expected demand and safe stopping point. Reuse the existing topic and work-item records. A design conversation does not require creating a work item.

1. **Check eligibility.** Verify the active workspace, assignment, gate, privacy, locality, capabilities and any applicable limits. If a prerequisite is missing, identify it and hold only the dependent step. Never move private work into Common to bypass a missing destination.
2. **Check actual contention.** Compare available interactive capacity, shared credits, local compute, write destinations and reviewer availability. Two harnesses may draw on the same pool. Count a shared pool once. Do not infer capacity from an idle window.
3. **Bound the cost.** Use the authorized ceiling and known usage plus outstanding commitments in the same unit. If a new task could exceed the remaining allowance or impair the foreground reserve, shorten it at a useful boundary or defer it. Unknown cost or balance blocks additional discretionary consumption. Do not invent a budget, conversion rate, reset time or reserve percentage.
4. **Rank eligible work.** First protect an action already crossing a boundary where interruption could leave an uncertain result. Then compare the [consequence of waiting](CONCEPT_MC5_executive_attention.md), verified deadlines and dependency impact. Prefer interactive work when delay is otherwise comparable. Revisit older deferred items at checkpoints to avoid silent starvation.
5. **Choose an outcome.** Start, continue, yield, defer or hold for a named prerequisite. Identify the next review trigger. For a repeated deferral, consider a smaller independently useful output before escalating. Offer Ivan a decision only when the remaining trade-off requires his authority or judgment.

If the review lane is congested, prefer finishing authorized review work over generating more drafts for the same reviewer. Respect independent review requirements. A warning warrants inspection of the bottleneck, not automatic cancellation.

## 4. Yield and resume

| Current operation | Safe action when capacity is needed |
|---|---|
| Independent thinking or draft | Save the last coherent result, outstanding question and evidence in the authorized location. Yield the contested resource. |
| Restartable batch | Stop admitting new units. Finish or checkpoint the current bounded unit. Record the last verified result. |
| A shared write is already underway | Let the protected operation reach a known outcome. If interrupted, check durable state under [MC2](CONCEPT_MC2_concurrent_work.md) before retrying. Avoid duplicate publication. |
| External action with uncertain delivery | Hold any retry until the authorized actor verifies the outcome. Report uncertainty. |
| Another contributor's session | Request a checkpoint through an authorized channel. Treat the capacity as occupied until release is verified. A duty change alone cannot stop that session. |

**Checkpoint.** Preserve the topic or task reference, responsible participant, base revision, verified progress, pending side effects, artifact location, resource commitments, holds, next safe step and review trigger. Release only claims held by the session when safe. Do not let pausing imply completion or change topic ownership.

**Resume.** Recheck authority, constraints, available resources, prior effects and [changes since the checkpoint](CONCEPT_MC3_awareness.md). Reacquire any necessary claim and compare revisions before writing. Reconcile stale work first. If resumption is impossible, preserve the partial result and explain the remaining dependency.

## 5. Worked cases

**Ivan returns while Hermes drafts H4.** Codex can discuss MC1 immediately if the two activities have independent capacity and separate destinations. If they contend for the last available capacity, defer optional work first and request that the background draft stop at its next safe boundary. If Hermes is publishing, verify its result before treating the destination as free. No additional prompt is necessary when a safe pause preserves both outcomes.

**AGY credits run out.** Mark AGY-dependent steps unavailable on the evidence available at that time. Preserve partial results and any outstanding side effects. Continue separately authorized Codex and Hermes work within their own limits. A required AGY review stays pending unless an authorized alternative satisfies the same independence requirements. On confirmed restoration, check freshness before resuming. Do not assume a reset schedule, purchase credits or transfer the assignment.

**Two deadlines compete.** When the owner can move a reversible internal checkpoint without affecting commitments, document the choice and proceed. If both commitments would be lost without extra spending or a scope change, prepare one MC5 brief with verified consequences, a recommendation and a safe fallback. Hold the unapproved action.

## 6. Validation still required

| Rehearsal | Observable pass condition |
|---|---|
| Interactive work arrives during an independent draft | Conversation continues and no unrelated work is interrupted. |
| Two sessions depend on one limited pool | Outstanding commitments count once. No discretionary start consumes reserved capacity. |
| Credits become unavailable mid-task | Partial results survive. No unauthorized rerouting, duplicate request or purchase occurs. |
| A pause coincides with publication | The durable outcome is verified before retry. One result is recorded. |
| Review work exceeds its soft limit | The coordinator surfaces the bottleneck without treating a warning as a hard stop or bypassing independent review. |
| A deferred task returns after its mandate expires | Revalidation prevents resumption. The owner sees the missing prerequisite. |

Measure interactive delay, lost or duplicated work, deferral age, review backlog and consumption against authorized limits. No performance threshold has been established. The [G5 retest](../outputs/G5_repair_retest_20261214.md) covered cooperating local writers. It provides no evidence of resource scheduling or quota enforcement.

**Decision boundary.** No further ruling is required to finish the conceptual design. Before unattended operation or new spending, establish explicit scope, resource limits, stop conditions and authority. Keep those decisions separate from design acceptance.
