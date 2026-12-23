# Overnight Isolated Test — Next-Session Evaluation Prompt

Copy and paste the block below into a fresh session (Antigravity, Hermes, or Codex) tomorrow morning:

```text
Evaluate the isolated overnight local-Ollama test bundle at:
C:\src\move\workbench\outputs\overnight\2026-12-22\

Read:
- queue/outputs/RUN_SUMMARY.md
- outputs/01_closure_evidence_audit.md
- outputs/02_oi_devops_capability_draft.md
- outputs/03_overnight_protocol_review.md

Verify (DEC-06 fresh-reviewer pass, read-only first):
1. Did all 3 jobs complete cleanly on local Ollama? Report runtime, model, and any warnings/failures.
2. Spot-check factual accuracy of 01_closure_evidence_audit.md against the actual files in continuity/.
3. Score 02_oi_devops_capability_draft.md and 03_overnight_protocol_review.md on actionability and MOVE rule compliance (009, LAW-01, LAW-06, Rule 2).
4. Recommend: (a) which outputs are ready to promote/act on, and (b) whether the universal overnight dispatch system is ready to add a bounded .worktrees/overnight-worker code-edit lane.
```

## Safety Guarantees of Tonight's Run
- Isolated queue directory: `workbench/outputs/overnight/2026-12-22/queue/` (separate from `~/.gemini/ollama-jobs/`)
- Read-only inputs inside `C:\src\move\` (`tier-0-public` only; zero secrets, zero `profile/`, zero cross-workspace files)
- Zero edits to `master`, `continuity/`, `governance/`, `AGENTS.md`, or `capabilities/registry.yaml`
- Local Ollama only (`http://127.0.0.1:11434`, zero paid credits)
