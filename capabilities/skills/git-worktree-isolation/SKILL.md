---
name: git-worktree-isolation
capability_id: cap-git-worktree-isolation
description: C.O.R.E. Phase 3 (RENDER) git worktree isolation workflow. Use when starting
  feature or implementation work that needs an isolated workspace/branch without polluting
  the main checkout.
version: 0.1.0
author: obra/superpowers (imported by ivan-bezich)
license: MIT
platforms:
- windows
domain: engineering-execution
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: antigravity
maturity: seed
provenance:
  created_by: antigravity
  created_at: '2026-12-11'
  source_agent: antigravity
  source_tool: import-skill
  context: corestream-builder-pack-import
  imported_from: https://github.com/obra/superpowers/tree/main/skills/using-git-worktrees
compatible_participants:
- hermes
- ivan-bezich
- antigravity
- chatgpt
- ollama-local
metadata:
  hermes:
    tags:
    - core-render
    - git
    - worktree
    - isolation
    - engineering-execution
    related_skills:
    - implementation-guard
    - completion-verifier
saying: Isolate the build, verify the baseline, protect main.
---

# Using Git Worktrees

Ensure work happens in an isolated workspace. Prefer your platform's native worktree tools; fall back to manual `git worktree` only when no native tool is available.

**Core principle:** Detect existing isolation first. Then use native tools. Then fall back to git. Never fight the harness.  
**Announce at start:** *"I'm using the using-git-worktrees skill to set up an isolated workspace."*  
**Shell snippets & rationalizations:** [worktree-commands-and-rationalizations.md](references/worktree-commands-and-rationalizations.md)

## Step 0: Detect Existing Isolation

1. Resolve `GIT_DIR` (`git rev-parse --git-dir`), `GIT_COMMON` (`git rev-parse --git-common-dir`), `BRANCH`, and `START_HEAD` (`git rev-parse --verify HEAD || echo unborn`). Keep `<START_HEAD>` visible.
2. **Submodule guard:** Run `git rev-parse --show-superproject-working-tree`. If it returns a path, you are in a submodule, not a worktree — treat as a normal repo.
3. **If `GIT_DIR != GIT_COMMON` (and not a submodule):** Already in a linked worktree. Skip to Step 2; do **not** create another worktree. Report branch state (or detached HEAD needing a branch at finish time).
4. **If `GIT_DIR == GIT_COMMON` (or in a submodule):** Normal repo checkout. Honor any declared worktree preference in instructions without asking; otherwise ask for consent (*"Would you like me to set up an isolated worktree? It protects your current branch from changes."*). If declined, work in place and skip to Step 2.

## Step 1: Create Isolated Workspace

### 1a. Native Worktree Tools (Preferred)
- If a native tool (`EnterWorktree`, `create_worktree`, `/worktree`, `--worktree`) exists, use it (passing `<START_HEAD>` when supported). Never bypass a native tool with `git worktree add`.
- Run all subsequent work inside the new worktree path.
- **Verify base commit before Step 2** (unless `<START_HEAD>` is `unborn`): if `HEAD != <START_HEAD>` and `HEAD` is an ancestor of `<START_HEAD>`, run `git merge --ff-only <START_HEAD>`; if diverged or fast-forward fails, **stop and ask your human partner** which commit to build on before resetting anything.

### 1b. Git Worktree Fallback (Only When No Native Tool Exists)
1. **Directory priority:** Explicit user/instruction preference → existing `.worktrees/` → existing `worktrees/` → default `.worktrees/` at project root.
2. **Mandatory ignore check (project-local directories only; skip outside repo):** Run `git check-ignore -q "<project-local-worktree-dir>/"`. If **not** ignored (exit 1), add to `.gitignore` and commit before creating the worktree.
3. **Create:** `git worktree add "$LOCATION/$BRANCH_NAME" -b "$BRANCH_NAME"` and operate inside that path.
4. **Sandbox fallback:** If `git worktree add` fails with a sandbox permission error, inform the user and run setup + baseline tests in place.

## Step 2 & Step 3: Project Setup & Clean Baseline Verification

- **Step 2 (Setup):** Auto-detect and install project dependencies when manifests exist (`package.json`, `Cargo.toml`, `requirements.txt`, `pyproject.toml`/`poetry.lock`, `go.mod`).
- **Step 3 (Baseline Tests):** Run the project's test suite (`npm test` / `cargo test` / `pytest` / `unittest` / `go test ./...`) **before** editing.
  - **If tests fail:** Report failures and ask whether to proceed or investigate.
  - **If tests pass:** Report `Worktree ready at <full-path> | Tests passing (<N> tests, 0 failures) | Ready to implement <feature-name>`.

## Quick Reference

| Situation | Action |
|-----------|--------|
| Already in linked worktree | Skip creation (Step 0) |
| In a submodule | Treat as normal repo (Step 0 guard) |
| Native worktree tool available | Use it + verify `<START_HEAD>` (Step 1a) |
| No native tool | `git worktree add` fallback (Step 1b) |
| `.worktrees/` vs `worktrees/` | `.worktrees/` wins; default `.worktrees/` if neither exists |
| Project-local dir not ignored | Add to `.gitignore` + commit before `git worktree add` |
| Permission error on create | Report sandbox block, fall back in place |
| Baseline tests fail | Report failures + ask human partner before proceeding |
| Plan touches multiple repos | Create matching worktree in each repo, same branch name |
