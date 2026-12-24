# Workspace Contract — `{{DISPLAY_NAME}}` (`{{WORKSPACE_ID}}`)

**Workspace Type:** `{{WORKSPACE_TYPE}}`  
**Privacy Tier:** `{{PRIVACY_TIER}}`

## Application naming

Use the local standard under `naming/releases/<pinned-version>/governance/`. Find the default for a new top-level app in `naming/baseline.json`. Adapt `naming/application.example.yaml` into `application-naming.yaml` at each independent app root. Choose the owner explicitly and distinguish the job from its siblings. Record native conventions, sources and coverage. Never register the example itself.

Nested independent apps declare their nearest containing owner and match its pins. Ordinary components, folders, scripts and sidebar labels follow the nearest owning app without extra files. Preserve the original owner of shared references. No inherited name grants access or activates a command.

Check the submitted set locally with `python -B naming/check_application_naming.py --root . --app application-naming.yaml` for a root app. For other layouts give the workspace-relative declaration paths, repeating `--app` for all relevant ancestors and siblings. Missing baseline or parent evidence means unverified. Stop that decision and report the gap without reading another workspace or changing versions.

## Constitutional Rules

1. **One Active Workspace Per Session:** Strictly one active workspace per session. Zero cross-workspace `profile/` merging or symlinks.
2. **Write Boundaries:**
   - `profile_write: approval_required` — Human-approved writes only (`profile/`).
   - `workbench_write: autonomous` — Autonomous scratchpad and output writes (`workbench/{inbox,active,outputs}/`).
3. **Zero Nested `.git` Directories:** Independent sibling repository with zero nested `.git` directories.
4. **Tier-2 Secret Hygiene:** Never store secrets in Git or `workspace.yaml`. Use `${VAR_NAME}` placeholders only.
5. **C.O.R.E. & Continuous Learning:** Follow `C:\src\move\governance\core-lifecycle.md` (`COREspark` → `COREpulse` → `COREpump` → `COREpurify`) and `governance/harvest-protocol.md` at milestone closeout.
6. **MOVE Communication Standard:** For all multiple-choice prompts, next-step recommendations, and `Yes` / `No` / `Other` decisions, show numbered options in text and use the harness's clickable choice UI when available, including **`Help me understand`** (`C:\src\move\capabilities\skills\help-me-understand\SKILL.md`) to pause and provide a plain-English big-picture snapshot before re-asking the decision.
