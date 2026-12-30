---
session_id: "S-165"
session_count: 165
stream: "skill-eval-ponytail-refs"
topic: "Skill evals (superpowers, Open-Generative-AI, 12-skill list) + fold ponytail refs into implementation-guard"
harness: "antigravity"
anchored_sha: "7f43e18"
created_at: "2026-12-30T11:52:41Z"
privacy_tier: "tier-0-public"
previous_handoff: "staging/outputs/HANDOFF_S-162_galileo_authority_tier_gstack_deep_eval_skill_co.md"
---

# S-165 · Skill evals (superpowers, Open-Generative-AI, 12-skill list) + fold ponytail refs into implementation-guard · 2026-12-30 · move (tier-0-public) · `7f43e18`

- **Goal** — Fix Hermes CLI default model context overflow or pick next Mission Control item (e.g. impeccable vs ui-ux-pro-max spike)
- **Decision** — Discarded obra/superpowers, Anil-matcha/Open-Generative-AI, and thedotmack/claude-mem; folded DietrichGebert/ponytail v5.x patterns into implementation-guard/references/ and committed locally as 7f43e18 (push held).
- **Superseded instruction** — Supersedes S-110 return point; preserves all default spend/push/profile-write holds.
- **Checkpoint** — main@7f43e18 (+4 ahead of origin/main, push held). verify_move_contracts.py --strict PASS. hermes -z overflowed openai/gpt-oss-120b twice even after auto-reset.
- **Return point** — C:/src/move main @ 7f43e18 (push held)
- **Owner** — Ivan / next session
- **Next action** — Authorize git push of 4 local commits, fix Hermes CLI default model, or run 1-shot spike comparing impeccable vs ui-ux-pro-max-skill.
- **Evidence**
  - 7f43e18
  - capabilities/skills/implementation-guard/references/lean-coding-rules.md
  - capabilities/skills/implementation-guard/references/impact-review-checklist.md
  - docs/reference/SKILL_CANDIDATES_CATALOG.md
