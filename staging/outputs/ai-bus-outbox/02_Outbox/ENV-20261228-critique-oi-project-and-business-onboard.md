---
schema_version: '1.0'
kind: ai_bus_envelope
envelope_id: ENV-20261228-critique-oi-project-and-business-onboard
created_at: '2026-12-28T13:02:33Z'
privacy_tier: tier-0-public
target_role: external-critic
target_participant: gemini-web
title: 'Critique: OI-project-and-business-onboarding Dual-Deck Fractal Protocol'
objective: Review the 7-step project onboarding and dual-deck business onboarding
  draft (tier-0-public) for blind spots, premature-tooling risks, and Operations Deck
  gaps.
expected_return_format: markdown
max_return_bytes: 262144
status: open
item_id: OI-project-and-business-onboarding
outbox_message_id: null
digest_refs:
- 01_Digests/MOVE_CORE_DIGEST.md
- 01_Digests/MISSION_CONTROL_SUMMARY.md
due_by: null
---

# Critique: OI-project-and-business-onboarding Dual-Deck Fractal Protocol (`ENV-20261228-critique-oi-project-and-business-onboard`)

## Objective
Review the 7-step project onboarding and dual-deck business onboarding draft (tier-0-public) for blind spots, premature-tooling risks, and Operations Deck gaps.

## Prompt / Task
Review OI-project-and-business-onboarding (MOVE Common, tier-0-public): (1) 7-step project onboarding with LAW-06 isolated sandbox locking, private descriptors under <USER_WORKSPACE>/staging/projects/, R0 verification, and Windows/Ollama/Drive tooling guardrails. (2) Business onboarding sub-chapter: Dual-Deck Fractal architecture (Operations Upper Deck SOPs <-> Mission Control Lower Deck tools), 2-Loop Startup-vs-Operations separation (M1 shell/charter/compliance/manual baseline; M2->M3 only after 3-5 customer cycles via UPGRADE_REQUEST), Pre-Revenue Cutline blocking premature websites/SaaS/custom code. Return: (a) strongest counter-argument/failure case, (b) missing guardrails or escalation gaps, (c) top 3 concrete edits before Gate-1/Gate-2.

## Context Digests
- `01_Digests/MOVE_CORE_DIGEST.md`
- `01_Digests/MISSION_CONTROL_SUMMARY.md`

## Privacy Guardrails (`tier-0-public` Only)
- Do not include private workspace details, personal data, or credentials.

## Return Stamp Block (Include at Top of Returned `.md` or as `<file>.stamp.yaml`)
```yaml
---
ai_bus_stamp:
  schema_version: '1.0'
  kind: ai_bus_stamp
  producer: <your-ai-tool-name>
  created_at: '2026-12-28T13:02:33Z'
  privacy_tier: tier-0-public
  intake_kind: envelope_return
  envelope_id: ENV-20261228-critique-oi-project-and-business-onboard
  item_id: OI-project-and-business-onboarding
  summary: <1-line summary of deliverable>
---
```
