---
name: devops-pod
capability_id: cap-devops-pod
description: "Builder-phase Software Delivery / DevOps team coordinator unifying UX/UI, Application Build, post-build Deployment Operations, and Verification/Release across apps, sidecars, and software."
version: "0.1.0"
author: ivan-bezich
license: MIT
platforms: [windows, linux, macos]
domain: software-delivery
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: move-2.1
maturity: active
compatible_participants: [antigravity, hermes, codex, ivan-bezich]
metadata:
  hermes:
    tags: [devops-pod, software-delivery, builder, ux-ui, deployment-operations, civ, gitops]
    related_skills: [davinci, ux-ui-engineer, deployment-operations, solution-architect, implementation-guard, test-driven-development, systematic-debugging, git-worktree-isolation, completion-verifier, security-audit, scriba]
---
# Builder Software Delivery / DevOps Pod (`cap-devops-pod`)

Coordinates MOVE's **Builder Phase (C.O.R.E. Phase 3 / RENDER)** software delivery team for apps, sidecars, and software without replacing any specialist skill. Zero model/provider lock-in, zero silent self-certification, and strict 5 Red Lines compliance.

## Coordinated 4-Seat Team
1. **UX/UI:** `cap-ux-ui-engineer` (UX flows, `PRODUCT.md`/`DESIGN.md`/DTCG tokens, frontend build, closed-loop visual & WCAG 2.2 AA QA).
2. **Application Build:** `cap-solution-architect`, `cap-implementation-guard`, `cap-test-driven-development`, `cap-systematic-debugging` (using `cap-git-worktree-isolation` for multi-file or risky changes).
3. **Post-Build Deployment Operations:** `cap-deployment-operations` (packaging, 1-command local launchers, deploy/tunnel/auth boundaries, live reliability).
4. **Verification & Release:** `cap-completion-verifier`, `cap-security-audit`, `cap-scriba`, and a fresh-context Independent Implementation Reviewer.

## 4 Research-Backed Operating Guardrails
1. **Policy-Before-Action (Fail-Closed deterministic script Gates):** Never pass unverified artifacts between seats; every stage boundary requires deterministic deterministic script checks to pass first.
2. **Spec-Grounded CIV QA (No "Green-But-Broken"):** Separate Coordinator, Implementor, and Verifier. Verify outputs against the original `BLUEPRINT_*.md`, `PRODUCT.md`, and `DESIGN.md` — not just generic tests.
3. **GitOps Safety Anchor & "Anatomy of a Good Pause":** Never mutate live/production environments directly outside Git-tracked config. On any Red Line pause, present: (a) exact diff, (b) deterministic pre-check output, and (c) explicit rollback plan.
4. **Agent Intent Logs & Hard Circuit Breakers:** Record *why* architecture, UX, or infra choices were made (`DESIGN.md` / `RECEIPT_*.md` / `continuity/events.jsonl`). Default to Skill-Mount-First (90%); use `cap-parallel-teamwork` only for 2+ independent workstreams (10%); halt on Anti-Rework Escalation Rule 2-strike retry limit.

## References
- [stage-handoff-contracts.md](references/stage-handoff-contracts.md): Deterministic deterministic script stage gates (Gates A–D), Red Line pause-packet template, and Agent Intent Log rules.
