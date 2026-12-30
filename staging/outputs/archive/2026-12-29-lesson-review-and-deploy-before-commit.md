---
date: "2026-12-29"
type: lesson
status: open
scope_tags: [move-core, deployment-gate, ai-systems-engineer, fast-track, review]
---

# Lesson: Stop Skipping AI Systems Engineer + Deploy Check Before Committing MOVE Changes

- **What failed:** In S-162, `scripts/skill_context_reporter.py` (+ test + `galileo-index.json` + wiring lines in `author-skill` and `system-evaluator`) was written, committed (`c673ef0`), and pushed to `origin/main` *before* involving `ai-systems-engineer` or running an independent review. Only after Principal pushback did `ai-systems-engineer` run (finding zero live callers) and the fresh-context reviewer run (finding 5 P2 defects including code-block link leaks and `#fragment` drops).
- **Why it happened:** Treating a "small read-only script" as an implicit Express change bypassed MOVE's own No-Shelfware Rule and `deployment_gate.py` / `ai-systems-engineer` pre-commit check — `fast-track` became a shortcut around verification rather than a proportional check.
- **Suggested target:** Tighten `AGENTS.md` Rule 11/13 or `docs/knowledge/lessons.json` so **any** new file added to `scripts/` or edited in `capabilities/`/`governance/` requires a quick `ai-systems-engineer` scope check + fresh-context test/review *before* `git commit` (not post-hoc after `git push`).
