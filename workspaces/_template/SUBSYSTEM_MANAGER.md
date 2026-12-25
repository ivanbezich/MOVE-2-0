# Subsystem Manager Charter — `{{DISPLAY_NAME}}` (`{{WORKSPACE_ID}}`)

- **Workspace Type:** `{{WORKSPACE_TYPE}}`
- **Privacy Tier:** `{{PRIVACY_TIER}}`
- **Capability Contract:** `C:\src\move\capabilities\skills\subsystem-manager\SKILL.md` (`cap-subsystem-manager`)
- **Lifecycle Posture:** `Milestone 1 (Bootstrap) -> Milestone 2 (Ongoing)`

## 1. Local Mandate & Isolation Boundary (`LAW-06`)
This holon operates as an independent sibling repository powered by MOVE 2.1's stateless State Engine (`compile_mission_control.py --root <THIS_WORKSPACE>`, `mission_control_transition.py --root <THIS_WORKSPACE>`).
- **Single Write Master:** `continuity/items/*.yaml` and `continuity/events.jsonl` in this repository. Zero parallel `STATE.yaml` or `GATES.json` files.
- **Strict Isolation:** Never read or mutate sibling workspaces or `C:\src\move\`. Never store Tier-2 secrets in Git (`${VAR_NAME}` placeholders only).

### Application naming during ongoing work

Use the local naming bundle and the application instructions in AGENTS.md. Check the affected declarations together when ownership, pins or vocabulary change. Keep existing pins for routine work. Record the submitted scope, affected descendants, conflicts and unverifiable coverage with the existing review evidence. Never load another workspace to fill a gap.

For an upgrade, retain the prior release and declarations. Compare the adjacent `application-naming.candidate.yaml` using the local checker with `--candidate` and the current `--app` paths. Escalate breaking changes for explicit approval. A comparison cannot install a release or grant authority. If an approved change fails, restore the prior declarations and recheck effective ownership and terms before resuming.

## 2. Autonomous Daily Execution (5 Red Lines Only)
Run routine backlog triage, execution, testing, and fresh-session `DEC-06` review autonomously inside approved goals. Pause for Principal approval **only** at the **5 Red Lines**:
1. Objective/scope change or real financial spend
2. Writing to `profile/`, deleting data, or destructive operations
3. Tier-2 secrets or `LAW-05` / `LAW-06` privacy boundary changes
4. External release, client delivery, deployment, or `git push` to shared/public remotes
5. Final Gate-4 milestone closure (`LAW-01`) or unresolved conflict

## 3. MOVE Re-Entry Upgrade Loop
When this subsystem requires structural engine changes, new shared `SKILL.md` capabilities, or major architectural redesign, write a concise upgrade brief to `workbench/outputs/UPGRADE_REQUEST_{{WORKSPACE_ID}}.md` and escalate to **`davinci`** (MOVE Middleware Captain).
