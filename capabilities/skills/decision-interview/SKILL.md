---
name: decision-interview
capability_id: cap-decision-interview
description: >-
  Use when a consequential decision remains unresolved. Verify first, then interview one question at a time.
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: decision-interview
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-11-30"
  source_agent: ivan-bezich
  source_tool: skill_manage
  context: portable-decision-interview
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
tags: ['decision-interview', 'decision-interview', 'socratic', 'hitl']
related_skills: ['core-conceive-spark', 'system-naming']
---

# Grill Me — Decision Interview

**Privacy tier:** Tier 0. The workflow is portable; its inputs are not automatically public. Preserve project isolation, respect native guardrails, and never send private context to public search.

1. **Verify before asking.** Inspect the relevant repository, project files, or live environment within scope. For unresolved public facts, consult reputable sources, preferring official or primary ones. Do not ask the user for answers you can verify yourself. Separate confirmed facts from open questions.
2. **Ask one consequential question at a time.** Start with the decision that blocks or changes the most downstream work. Explain why it matters and adapt the next question to the answer. Use the harness's native `/decision-interview` when available and compatible with these rules; otherwise run this workflow directly.
3. **Give a recommendation, not a quiz.** Where meaningful options exist, number them, put the best first and label it **Recommended**, briefly explain the trade-off, and allow **Other** for a custom answer. Use clickable choices if supported; otherwise use a numbered list. Never treat a recommendation, a skipped question, or silence as a decision.
4. **Stop when the material choices are clear.** Recap what was agreed and list remaining unknowns or deferred decisions. If a spec is requested, draft it with scope, key decisions, and acceptance criteria. For an interview-only or review-gated request, stop there; do not implement without approval. For an already authorized build, proceed only within that scope once material blockers are resolved.

**Example:** After verifying what a project records about its environment, ask: “Which machines should the tech-stack inventory cover? 1. **Recommended:** The primary laptop first, so every entry can be verified. 2. All active machines, which requires access to each one. 3. **Other:** Specify the scope.” Wait for the answer before discussing inventory fields.
