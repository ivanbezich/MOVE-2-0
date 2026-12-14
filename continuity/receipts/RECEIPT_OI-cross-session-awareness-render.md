---
receipt_id: RECEIPT_OI-cross-session-awareness-render
task_id: OI-cross-session-awareness
capability_id: cap-davinci
active_workspace: move-common
privacy_tier: tier-0-public
harness: codex
builder_session_id: "01a270b8-7525-78c2-a1aa-5ce32307e104"
reviewer_session_id: null
status: AWAITING_GATE_3
phase: RENDER
harvest_status: deferred
lessons_learned:
  - "Check the whole visible output, including correlation identifiers, for dependence on excluded records."
  - "Matching answers in a fictional comparison do not establish a time or capacity advantage."
findings_vs_decisions:
  findings:
    - "17 rehearsal checks and 18 regression checks passed. Two fresh readers each recovered seven of seven facts."
  approved_decisions:
    - "Gate 2 covered the offline simulator and tests only."
  open_items:
    - "Gate 3 decision pending. Independent Phase 4 verification remains separate."
  permitted_next:
    - "Review the evidence with Ivan. No live operations or release."
---

# Increment 1 | Evidence for Gate 3

[Authorization](RECEIPT_OI-cross-session-awareness-G2.md) · [Blueprint](../../workbench/active/BLUEPRINT_OI-cross-session-awareness.md) · [Driver](../../scripts/topic_rehearsal.py) · [Tests](../../scripts/test_topic_rehearsal.py) · [Walkthrough and scoring](../../workbench/active/WALKTHROUGH_OI-cross-session-awareness.md)

The exercise used a disposable SQLite journal, two fictional read-only slots and one local writer. There was no real inbox, private workspace, commissioned background service, provider connection or assignment. Only project tracking and evidence were updated outside the simulation.

| Scenario | Observed |
|---|---|
| Capture | Three grouped purposes including one recovered omission. One explicit confirmation, no job created. Missing appointment authority failed. Replaying deferred and rejected cues did not revive them. |
| Parallel work | Two issued jobs, duplicate linked, extra work queued. Simulated wait to cancellation was five seconds. Revocation, wrong actor, expired jobs and late returns failed. |
| Duty | Two returns remained attributable during a rotation. Deputy lacked ownership and lost visibility on expiry. Empty, partial, unavailable, stale and pending checks were distinct. |
| Reconciliation | Two stale conflicting returns preserved, one replay ignored, one decision recorded. Conflicting return ID rolled back the change. |
| Resume | Reconnect with the original driver succeeded. Substitution, pre-revocation rollback, clock regression, missing trust, corruption and missing register failed closed. Restricted fixture variation did not alter reader packet bytes. |
| Lineage | Original and successor remained addressable. Initiative link survived the merge. Reverse merge rejected. A separate topic closed without creating work. |

Python 3.14.6 / SQLite 3.50.4 ran 17 rehearsal tests. A repeated diagnostic run counted 24 expected refusals in the mutation API, excluding read and reconnect failures. Python 3.13.9 / SQLite 3.51.0 ran the same 17 plus Mission Control, provisioning and bus suites (35 total, all passed). Reproduce with Python and the repository's existing test dependencies:

~~~powershell
python -B -m unittest scripts.test_topic_rehearsal scripts.test_mission_control scripts.test_provision_workspace scripts.test_move_ai_bus
~~~

## Retained fictional summaries

Audience is the exercise reader. Verify exact SHA-256 before handoff. The strings below identify LF-normalized build artifacts as generated, prior to any checkout conversion.

| Artifact | SHA-256 |
|---|---|
| Driver | 39c01c13c86729124a0eda7aad1583ff371c46127db41e68122e5bc0850eb385 |
| [Example T1](../../workbench/active/RESUME_OI-cross-session-awareness.md) | b7cc6da3418f28ff3698547dafa191ca68f7515c0a10567ea7aa2721b872ce26 |
| [Alternate Cedar](../../workbench/active/BLIND_OI-cross-session-awareness.md) | 712778d6bf12e89fedc1c90dff67c04f9f265ee023eea2a88edca953de0069e1 |

The manual control came first. Separate fresh readers blind_control and blind_cedar received the same prompt with only their respective Cedar summary. Both identified all seven facts in one reply with zero restatements. There was no timed human trial. Scripts exercise supplied cues, simulated time, fixed privileges and a single trusted driver. No claim about recognition quality, real identity, multi-host synchronization, provider performance or saved effort follows. Driver loss requires a fresh simulation.

HARVEST reviewed the available approval and exercise discussion. No additional provisional topic surfaced. Access and stale state remain covered by S1, MC2 and MC3. No external conversations were examined and no candidate was promoted.
