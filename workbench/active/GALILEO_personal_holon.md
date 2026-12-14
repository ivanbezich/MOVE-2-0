---
receipt_id: GALILEO-personal-holon-20261213
task_id: OI-pr-ai-bus
capability_id: cap-galileo
permission_executed: return_report
active_workspace: move-common
privacy_tier: tier-0-public
harness: codex
builder_session_id: null
reviewer_session_id: null
status: needs_review
sources_checked: [MOVE-Common-e4cb9ad, prior-concept, closed-blueprints, isolated-fixtures, public-specifications]
findings_vs_decisions:
  findings: [staging-fallback, setup-overwrite, standalone-verification-gap, history-scan-cost]
  approved_decisions: []
  open_items: [OI-pr-ai-bus]
  permitted_next: [review_findings]
---

# Personal Holon discovery | 13 December 2026

Working evidence for DAVINCI. This report confers no approval to change policy, move assets or connect private data. Three research passes covered prior decisions, current runtime and external constraints. The coordinator reproduced the findings below using disposable fictional workspaces.

## What previous work settled

| Evidence | Reusable | Limit |
|---|---|---|
| [M06 onboarding](../../docs/blueprints/BLUEPRINT_M06-move-tuneup-and-onboarding.md) and [provisioner](../../scripts/provision_workspace.py#L92) | User and organization roots, skills, profile, workbench, continuity, optional ACL | Scaffolding alone does not migrate existing workspaces or establish who is present. |
| [Original concept](CONCEPT_OI-davinci-holon-and-soul.md#L29), [approved contract](../../docs/blueprints/BLUEPRINT_OI-davinci-holon-and-soul.md#L75), [closeout](../../continuity/receipts/RECEIPT_OI-davinci-holon-and-soul.md#L28) | Voice, values, risk appetite and history already belong to the Principal. One local private vault, no Git remotes, no organization inheritance. | Common contracts were completed. Personalized sessions across external participants were not demonstrated. A missing private destination still requires a halt. |
| [Private skills](../../capabilities/skills/import-skill/SKILL.md#L51), [knowledge references](../../scripts/galileo_index.py#L80) | Private ownership and asset references can remain separate from shared capabilities. | Verify that moving a provider preserves meaningful references, provenance, methods and access boundaries. |
| [Mission Control tests](../../scripts/test_mission_control.py#L109), [gate checks](../../scripts/mc_transition.py#L175) | Version checks, replay handling, leases and reviewer separation for work items | Caller labels and receipt file presence do not verify a web principal. Work-item controls do not automatically protect bus intake. |
| [Bus scope](../../docs/blueprints/BLUEPRINT_OI-async-ai-bus.md#L47), [stamp schema](../../config/schema/ai-bus-stamp.schema.json#L37) | Public projection, private inbound returns, quarantine and staging | Private outbound access, authenticated approval and conflict resolution require separate evidence. An intake stamp is a claim. |

## Reproduced gaps

At commit e4cb9ad, 18 tests passed across scripts.test_provision_workspace, scripts.test_move_ai_bus and scripts.test_mission_control. These tests use fixtures. No live provider or real private payload was tested.

1. **Destination isolation.** Using the provisioning test fixture with descriptor registration and a dummy Tier 1 local reference, [generated metadata](../../scripts/provision_workspace.py#L144) omitted the staging key. [Path resolution](../../scripts/move_ai_bus.py#L375) selected the synthetic Common workbench. No ingest ran. Require a correct destination on initial setup and a halt before writing if absent or mismatched.
2. **Preservation.** Repeating the same setup removed a unique synthetic event from continuity/events.jsonl. [Template writes](../../scripts/provision_workspace.py#L177) also cover local instructions and state. Verify preservation or explicit refusal on rerun before any real upgrade.
3. **Selective autonomy.** Calling [verify_mission_control](../../scripts/compile_mission_control.py#L274) on the generated user root failed on missing config/schema/work-item.schema.json. This does not demonstrate that every local action fails. Test a safe resume without Common separately from losing the private vault or identity verification.
4. **Startup cost.** [count_local_staged](../../scripts/move_ai_bus.py#L821) traverses retained receipts. Median of three local reads at each size, one directory per two-field YAML receipt, was 7.2 ms for 10, 80.4 ms for 100 and 656.7 ms for 1,000. These are fixture timings, excluding Drive and model latency. Measure time to first useful response independently of historical backlog.
5. **Replay.** [Intake](../../scripts/move_ai_bus.py#L966) uses lane, file ID and modified time. Two identical files with different IDs can queue twice. A corrected sidecar can be missed when the primary file is unchanged. Replay, concurrent contributions and interruption recovery remain untested here.

## External evidence and challenges for a future pilot

| Question | Evidence and falsifiable check |
|---|---|
| Can a returning user skip repeated introductions? | [OpenID Connect §5.7](https://openid.net/specs/openid-connect-core-1_0.html#ClaimStability) allows pairwise identifiers. [MCP authorization](https://modelcontextprotocol.io/specification/2025-11-25/basic/authorization) is optional. Compare initial link, warm resume, account switch and role elevation. Count prompts and manual transfers. Require zero wrong-user disclosure. |
| Does background sync improve useful freshness? | [Drive notifications](https://developers.google.com/workspace/drive/api/guides/push) expire and can overlap. [Change tracking](https://developers.google.com/workspace/drive/api/guides/manage-changes) is separate. Compare catch-up on resume against a continuous service with missed, duplicate and out-of-order events. Measure lag, recovery and duplicate promotions. |
| What remains usable during disconnection? | [RFC 7662 §4](https://www.rfc-editor.org/rfc/rfc7662.html#section-4) explains cached revocation delays. Disconnect Common, Drive and identity separately. Record available work, stale authority duration and whether revoked privileges still succeed. |
| Will private skills travel? | [Agent Skills specification](https://agentskills.io/specification) describes runtime requirements. [Drive export](https://developers.google.com/workspace/drive/api/guides/manage-downloads) imposes format and size constraints. Try one synthetic skill and asset in a second runtime. Compare results and missing dependencies. |
| Does approval become a second job? | Count prompts per accepted update, pending age, repeated suggestions and corrections. Separate temporary task state from durable profile edits. Require attributable approval for each exact profile change. Test that ordinary personal work never activates global authority. |

**Decision still open.** Which personal actions must survive a Common outage, and which can wait? Baseline a single cross-session task before making continuous sync, a new dashboard, provider migration or a general onboarding system prerequisites. No private drafts outside MOVE Common were reviewed.
