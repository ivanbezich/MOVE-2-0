# Mission Control | Topic capture and confirmation

**Mission Control Topic Continuity (`MC-TOPIC-01`) · Principal-approved rule · 2026-12-13**

Mission Control must automatically recognize emerging topics during a conversation and capture them provisionally without interrupting the conversation. At every session closure HARVEST must check for topics missed during the session. DAVINCI must propose provisional topics to the Principal for explicit confirmation before they become persistent topics.

1. **Capture silently.** Preserve enough context to resume the question, including its origin and links to related work. Respect the active workspace and privacy boundary. Keep private content out of Common.
2. **Consolidate before asking.** DAVINCI checks existing topics and work items, groups related candidates and preserves meaningful differences. At a natural pause, checkpoint or requested review, present a concise proposal identifying what would be retained. Avoid a prompt for each thought.
3. **Confirm scope.** The Principal may confirm named topics individually or as an identified group, merge, defer or discard them. Silence, continued discussion and saving a checkpoint do not count as confirmation. Unconfirmed candidates stay provisional.
4. **Keep permissions separate.** A working map may preserve provisional context across a checkpoint. Only explicit confirmation authorizes entry in the persistent topic register. Confirmation alone does not create an assignment, change a work item's priority, approve a gate, authorize private memory writes or grant access.

## Closing check

Before the [HARVEST](harvest-protocol.md) closeout receipt, compare the available authorized discussion, corrections, deferred questions and deliverables with the provisional map and existing records. Attach overlooked context to matching threads. Add distinct missed questions provisionally with their origin and mark them as recovered by HARVEST. Respect earlier rejections and deferrals. Report new candidates, reconciled overlaps and any coverage gaps, including when no new candidates surfaced. If the Principal is absent, defer confirmation to the next review.

**Example.** Two sessions raise the same question about missed updates. DAVINCI presents one candidate with both origins and any disagreement. If the Principal confirms only that candidate, other candidates remain provisional.

This rule governs behavior across harnesses. It does not assert that every participant already supports automatic capture or that a persistent topic service is deployed.
