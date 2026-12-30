# Lesson — README-Only Summary Presented as Compatibility Vet

- **Date:** 2026-12-30
- **Scope Tags:** `[concept-vetting, import-skill, evaluation, verification]`
- **What failed:** Evaluated 6 external GitHub repos using web-search README summaries and local text-overlap grep only, then emitted a 4-bucket `ADOPT / ADAPT / SAVE FOR LATER / REJECT` matrix without inspecting actual source code, hook signatures, root `LICENSE` files, Windows/PowerShell compatibility, or installed runtime versions (`hermes.exe`).
- **Why:** `concept-vetting` Mode B Step 2 forbade promoting from filename/byte-size/version alone, but lacked an explicit `Evidence-Depth Gate` forbidding README-only compatibility verdicts and lacked `Evidence` column labeling (`CODE-VERIFIED` vs `PRE-SCREEN (README-ONLY)`). Also, 4 key entrypoints (`import-skill`, `davinci`, `learn`, `author-skill`) did not link back to `concept-vetting`.
- **Fix applied:** Added the Evidence-Depth Gate to `capabilities/skills/concept-vetting/SKILL.md`, wired `concept-vetting` into `import-skill`, `davinci`, `learn`, and `author-skill`, and relabeled `staging/active/VET_2026-12-30-youtube-agent-skills-batch.md` as `PRE-SCREEN — README-ONLY, NOT CODE-VERIFIED`.
