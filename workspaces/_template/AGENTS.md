# Workspace Contract — `{{DISPLAY_NAME}}` (`{{WORKSPACE_ID}}`)

**Workspace Type:** `{{WORKSPACE_TYPE}}`  
**Privacy Tier:** `{{PRIVACY_TIER}}`

## Constitutional Rules

1. **One Active Workspace Per Session:** Strictly one active workspace per session. Zero cross-workspace `profile/` merging or symlinks.
2. **Write Boundaries:**
   - `profile_write: approval_required` — Human-approved writes only (`profile/`).
   - `workbench_write: autonomous` — Autonomous scratchpad and output writes (`workbench/{inbox,active,outputs}/`).
3. **Zero Nested `.git` Directories:** Independent sibling repository with zero nested `.git` directories.
4. **Tier-2 Secret Hygiene:** Never store secrets in Git or `workspace.yaml`. Use `${VAR_NAME}` placeholders only.
5. **C.O.R.E. & Continuous Learning:** Follow `C:\src\move\governance\core-lifecycle.md` (`COREspark` → `COREpulse` → `COREpump` → `COREpurify`) and `governance/harvest-protocol.md` at milestone closeout.
6. **MOVE Communication Standard:** For all multiple-choice prompts, next-step recommendations, and `Yes` / `No` / `Other` decisions, show numbered options in text and use the harness's clickable choice UI when available, including **`Help me understand`** (`C:\src\move\capabilities\skills\help-me-understand\SKILL.md`) to pause and provide a plain-English big-picture snapshot before re-asking the decision.
