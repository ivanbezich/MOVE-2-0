---
name: security-audit
capability_id: cap-security-audit
description: "Source-first security audit for codebases, APIs, and tools. Guidance by default; full audit on request. Reviews diffs, units, dependencies, and lifecycle with structured findings."
version: "0.2.0"
author: "Cloudflare (adapted by ivan-bezich)"
license: MIT
platforms: [windows, linux, macos]
domain: security-auditing
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-12-22"
  source_agent: hermes
  source_tool: import-skill
  context: OI-skill-candidates-catalog Mode A spike
  imported_from: "https://github.com/cloudflare/security-audit-skill (skills/security-audit/SKILL.md)"
  harvested_from: "https://github.com/google/mantis/tree/main/skills (mantis-critic, mantis-chain, mantis-history, mantis-summarize, mantis-threat-model; Apache-2.0)"
compatible_participants:
  - antigravity
  - hermes
  - ivan-bezich
metadata:
  hermes:
    tags: ['security-audit', 'auditing', 'vulnerability-review', 'threat-modeling', 'source-first']
    related_skills: ['system-evaluator', 'scriba', 'concept-vetting']
---

# Security Audit

Find vulnerabilities that violate a real trust boundary, then give owners source evidence, safe reproduction, priority, and the smallest effective fix. A candidate without a concrete affected principal, resource, or security outcome is not a confirmed finding.

## Companion domain guides

Depth lives alongside `SKILL.md` in this upstream bundle, one file per domain:

| Guide | Covers |
|---|---|
| `AI-AND-LLM.md` | AI/LLM agent settings, hooks, tool/server definitions, training signals |
| `ATTACK-CLASSES.md` | Attack classes by target class |
| `CLIENT-SIDE.md` | Client-side/browser security |
| `CLOUD-AND-DEPLOYMENT.md` | Cloud/provider deployment controls |
| `DATA-ISOLATION-AND-LIFECYCLE.md` | Multi-tenant data isolation and lifecycle |
| `DELEGATION.md` | Subagent delegation per harness |
| `DESKTOP-MOBILE-AND-LOCAL-IPC.md` | Desktop/mobile/local IPC endpoints |
| `DIFF-REVIEW.md` | Diff/branch/MR/PR review procedure |
| `FRAMEWORK-DEFAULTS.md` | Framework default settings audit |
| `HUNTING.md` | Coverage-led hunting waves and critic waves |
| `MEMORY-SAFETY-AND-BINARY.md` | Memory safety and binary review |
| `ORG-CONTEXT-TEMPLATE.md` | Organisation context file template |
| `PROTOCOLS-RPC-AND-MESSAGING.md` | Protocol/RPC/messaging targets |
| `RECONNAISSANCE.md` | Reconnaissance and coverage ledger setup |
| `RESOURCE-EXHAUSTION-AND-AVAILABILITY.md` | Resource exhaustion/availability |
| `SUPPLY-CHAIN-AND-RELEASE.md` | Supply chain and release security |
| `THREAT-MODEL.md` | Threat model draft procedure |
| `UNIT-REVIEW.md` | Unit review: divide files into units, review each |
| `VALIDATION-AND-REPORTING.md` | Candidate validation and findings contract |
| `WEB-PROTOCOL-AND-AUTH.md` | Web protocol and auth |
| `references/mantis-patterns.md` | Production viability & drift fail-safe, exploit-chain pass, VCS history pass, bottom-up summaries, and fail-closed threat-model intent *(harvested from `google/mantis`, Apache-2.0)* |

`prompt-parts.md` supplies `DATA_RULE`/`SECRET_RULE` for agent prompts. `report-schema.json` defines the findings schema.

## When to Use

Use for security questions, focused reviews, vulnerability research, security audits, pen tests, or reviewing one change (diff/branch/MR/PR). Run a full audit only for explicit codebase audit/pen-test requests, full/comprehensive/end-to-end reviews, or requested report artifacts.

Decide in this order:
1. One change → diff review (`DIFF-REVIEW.md`)
2. Security question / focused review → guidance mode (no audit files)
3. Full audit → unit review (`UNIT-REVIEW.md`), then second check, then cross-unit pass
4. Dependency check → only when the repo has lockfiles; sends public package names/versions out — ask the user first

If the request could mean guidance or full audit, ask one focused question before creating files or starting an audit.

## Operating Modes

- **Guidance mode** (default): loading this skill does not authorize a full audit or file creation. Use relevant parts only (ATTACK-CLASSES.md, HUNTING.md, VALIDATION-AND-REPORTING.md).
- **Full audit mode**: explicit audit/pen-test request or report artifacts. Unit review (default) or six-phase audit (reproduction in sandbox, coverage ledger, independent verification).
- **Diff review mode**: one bounded read-only pass over one change against the baseline.
- **Threat model draft**: one bounded read-only pass; write `THREAT-MODEL.md` where the user says, nothing else.

## Platform Terminology

- **Parent**: agent coordinating the run, owns shared state.
- **Task tool**: the platform's delegation/sub-agent mechanism.
- **`research` agent**: delegated agent for focused source exploration.
- **`general` agent**: delegated agent for broad investigation and bounded local execution.

Choose the delegation path for the active harness. Tell the user how many agents, the model, and expected time before launching; wait for approval.

## Universal Execution Safety

Recommend a disposable container/VM for the agent session and target code. Source inspection is read-only. Run target-controlled builds/tests/processes only inside an OS-enforced sandbox with: no external network (loopback only), empty allowlisted environment, read-only target/toolchain with scratch-local writes only, and explicit CPU/memory/process/file-size/disk/wall-clock limits. Set ecosystem offline flags (Go `GOTOOLCHAIN=local GOPROXY=off`, npm `npm_config_offline=true`, Cargo `CARGO_NET_OFFLINE=true`, pip `PIP_NO_INDEX=1`) before any toolchain command. If every control cannot be enforced, report the blocker and a safe validation plan; do not execute target code.

Dependency checking (OSV advisories) is the one step that sends data out (public package names and versions): ask the user first.

## Core Principles

1. **Require a boundary and result**: name lower-trust principal, accepted input/action, intended control, crossed boundary, affected principal/resource, concrete result. No missing-best-practice or guessed-deployment findings.
2. **Use bounded local evidence**: static analysis establishes the path; sandboxed local tests resolve behavior at minimum effect. Stop at first boundary result.
3. **Respect source visibility**: do not assume presence or absence of controls not in the repository; use `needs_validation` with the exact missing fact.
4. **Separate priority from certainty**: only `confirmed` records receive severity. `needs_validation` has no severity.
5. **Follow the repository's threat model**: read it first; treat as strong guidance; code wins on contradiction; critical/high defects reported even if the file excludes them.
6. **Use the organisation context file**: optional `.security-audit/context.md` with `## Topic` sections + `Signals:` lines.
7. **Recommend the smallest effective source fix**: narrowest source change at the last trusted decision point; regression tests preferred; skill describes fixes, does not modify target source.

## Six-Phase Audit Workflow

1. **Reconnaissance** — threat model, source map, trust boundaries, build paths, coverage ledger (`RECONNAISSANCE.md`).
2. **Coverage-led hunting waves** — isolated hunters from the ledger (`HUNTING.md`, `ATTACK-CLASSES.md`, companions).
3. **Candidate validation** — fresh source verifier per candidate (`VALIDATION-AND-REPORTING.md`).
4. **Structured output** — `findings.json` validated with `report-schema.json` and `validate-findings.cjs`; coverage claim with `validate-coverage-ledger.cjs`.
5. **Independent record verification** — fresh agents verify final source claims.
6. **Target-neutral report** — `REPORT.md`, `FINDINGS-DETAIL.md`, `NEEDS-VALIDATION.md`; no live-probe instructions.

Terminal states: (a) all Phase 6 artifacts written and both validators pass, or (b) `run_status: "incomplete"` with exact reason disclosed. Never stop mid-phase.

## Anti-Patterns

1. Checklist deviations presented as vulnerabilities. 2. Defense-in-depth advice with no reachable boundary violation. 3. Live/shared-environment testing where bounded local evidence suffices. 4. Guessing provider/proxy/browser/identity/deployment behavior not in source. 5. Same-principal authority treated as cross-boundary. 6. Parser/runtime effect stronger than observed. 7. Prose-only hunter results that cannot be deduplicated/verified. 8. Re-reporting carried prior confirmed records as hunt anchors. 9. Severity on `needs_validation` records. 10. Report before independent verification or prose/JSON disagreement.

## Scripts

- `advise.cjs` — plan a full audit: steps, agent/hour estimate, warnings, questions to ask the user
- `deps/scan-deps.cjs` — dependency advisories (OSV), user-gated network
- `diff-review/` — build-packet, gate, verify for diff review
- `unit-review/` — plan-units, merge-units, cross-unit, final-report, verify
- `validate-coverage-ledger.cjs`, `validate-findings.cjs` — output validators
