---
corestream_state:
  item_id: "M02-agy-core-wiring"
  phase: "RENDER"
  subsystem: "COREpump"
  gate_status: "AWAITING_GATE_3"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_M02-agy-core-wiring.md"
  builder_session_id: "f58fc435-b68b-43ae-955c-2bab157fc3ae"
  reviewer_session_id: "pending-gate-2-fresh-reviewer"
---

# Gate-2 Execution Blueprint — `M02-agy-core-wiring`

**Objective:** Selectively scaffold/migrate the 15 core governance & C.O.R.E. lifecycle skills into `C:\src\move\capabilities\skills\`, register them in `C:\src\move\capabilities\registry.yaml`, create `C:\src\move\move.code-workspace`, and rewire Antigravity's `C:\Users\Ivan\.gemini\config\skills.json` to load MOVE 2.0 Common skills directly so the legacy `personal-intelligence` skill source is no longer needed by Antigravity.

**Constitutional Constraints (`AGENTS.md` / `verify_move_contracts.py --strict`):**
- Zero `personal-intelligence` dependency, active path reference, or runtime import inside `C:\src\move\`.
- Zero `config/routing.yaml` (active harness owns model routing per `009` & `P-02`).
- Zero nested `.git` directories and zero Tier-2 literal secrets.
- `C:\src\users\ivan-bezich\profile\` is untouched (`profile_write: approval_required`).

---

## 1. MVP Cutline

### IN Scope
1. **15 Core Governance & C.O.R.E. Skills** copied into `C:\src\move\capabilities\skills\<skill-name>\` and scrubbed for MOVE 2.0:
   - Strategic / Architecture (from Hermes `autonomous-ai-agents`):
     - `davinci` (includes `SKILL.md` + `references/{decision-brief-templates.md,evaluation-and-dispatch.md,primary-council-roster.md}`)
     - `solution-architect` (includes `SKILL.md` + `references/design-and-handoff.md`)
   - C.O.R.E. Router & Phase 1 (`CONCEIVE`):
     - `core-gate-router` (`SKILL.md`)
     - `core-conceive-spark` (`SKILL.md`)
   - C.O.R.E. Phase 2 (`ORGANIZE` / `COREpulse`):
     - `core-organize-analyze` (`SKILL.md`)
     - `core-organize-blueprint` (`SKILL.md`)
     - `core-organize-plan` (`SKILL.md`)
     - `core-organize-structure` (`SKILL.md`)
     - `core-organize-validate` (`SKILL.md`)
   - C.O.R.E. Phase 3 (`RENDER` / `COREpump`):
     - `core-render-debug` (`SKILL.md` + `condition-based-waiting-example.ts`, `condition-based-waiting.md`, `defense-in-depth.md`, `find-polluter.sh`, `root-cause-tracing.md`)
     - `core-render-guard` (`SKILL.md`)
     - `core-render-tdd` (`SKILL.md` + `writing-good-tests.md`)
     - `core-render-verify` (`SKILL.md`)
     - `core-render-worktree` (`SKILL.md`)
   - C.O.R.E. Phase 4 (`EVOLVE` / `COREpurify`):
     - `session-closeout-sync` (`SKILL.md`)
2. **Registry Update:** Add capability entries (`cap-<skill-name>`) for all 15 skills in `C:\src\move\capabilities\registry.yaml` alongside `cap-galileo`.
3. **Antigravity Skill Wiring:** Back up `C:\Users\Ivan\.gemini\config\skills.json` and update its `entries` to point to `C:/src/move/capabilities/skills` (removing the legacy `personal-intelligence` and Hermes `autonomous-ai-agents` entries).
4. **IDE Workspace File:** Create `C:\src\move\move.code-workspace` for clean multi-root/repo opening in Antigravity/VS Code.

### OUT of Scope
- Venture, domain, or personal skills (`carrollton-permit-pipeline`, `whatsapp`, `folio`, `notion-post-commit-sync`, `hermes-reconcile-sync`, etc.).
- Legacy `personal-intelligence` `memory/*` files, `adapters/build_adapters.py`, `move_sync_bus.py`, `seed-vault` / `seed.py` porting, or Notion sync map porting.
- Hermes `config.yaml` or `M2-4b` Hermes binary repair.
- Provisioning `opusmorph` or `mariangeles-bezich` repos.

---

## 2. Touchlist (`[CREATE | EDIT]`)

| Action | Target Path | Description & Path-Scrubbing Rules |
| :--- | :--- | :--- |
| `[CREATE]` | `C:\src\move\capabilities\skills\davinci\*` | Copy from `C:\Users\Ivan\AppData\Local\hermes\skills\autonomous-ai-agents\davinci\`. Preserve `references/` (3 files). Update `SKILL.md` frontmatter (`capability_id: cap-davinci`, `privacy_tier: tier-0-public`, `dependencies: "zero personal-intelligence dependency"`). Verify `0` v1 path refs (`0` found in scan). |
| `[CREATE]` | `C:\src\move\capabilities\skills\solution-architect\*` | Copy from `C:\Users\Ivan\AppData\Local\hermes\skills\autonomous-ai-agents\solution-architect\`. Preserve `references/design-and-handoff.md`. Update `SKILL.md` frontmatter (`capability_id: cap-solution-architect`, `privacy_tier: tier-0-public`, `dependencies: "zero personal-intelligence dependency"`). Verify `0` v1 path refs (`0` found in scan). |
| `[CREATE]` | `C:\src\move\capabilities\skills\core-gate-router\SKILL.md` | Copy from `<LEGACY_PI_SKILLS>\core-gate-router\SKILL.md`. Scrub v1 paths (`C:\Workspace\move\...` → `C:\src\move\...`, `docs/architecture/core/...` → `governance/core-lifecycle.md`). Remove `origin_project` / legacy `personal-intelligence` refs; mark `seed-vault` as optional external vault if not yet ported. |
| `[CREATE]` | `C:\src\move\capabilities\skills\core-conceive-spark\SKILL.md` | Copy from `<LEGACY_PI_SKILLS>\core-conceive-spark\SKILL.md`. Scrub v1 `C:\Workspace\move\` → `C:\src\move\` and remove active `personal-intelligence` path refs. |
| `[CREATE]` | `C:\src\move\capabilities\skills\core-organize-analyze\SKILL.md` | Copy from `<LEGACY_PI_SKILLS>\core-organize-analyze\SKILL.md`. Remove `origin_project` / active `personal-intelligence` refs. |
| `[CREATE]` | `C:\src\move\capabilities\skills\core-organize-blueprint\SKILL.md` | Copy from `<LEGACY_PI_SKILLS>\core-organize-blueprint\SKILL.md`. Scrub 5 v1 `C:\Workspace\move\` refs → `C:\src\move\`, remove `move_sync_bus.py` / `personal-intelligence` refs, reference `scripts/verify_move_contracts.py --root "C:\src\move" --strict` for R0 QA. |
| `[CREATE]` | `C:\src\move\capabilities\skills\core-organize-plan\SKILL.md` | Copy from `<LEGACY_PI_SKILLS>\core-organize-plan\SKILL.md`. Scrub 2 v1 `C:\Workspace\move\` refs → `C:\src\move\`, remove `move_sync_bus.py` / `personal-intelligence` refs. |
| `[CREATE]` | `C:\src\move\capabilities\skills\core-organize-structure\SKILL.md` | Copy from `<LEGACY_PI_SKILLS>\core-organize-structure\SKILL.md`. Scrub 2 v1 `C:\Workspace\move\` refs → `C:\src\move\` and remove `personal-intelligence` refs. |
| `[CREATE]` | `C:\src\move\capabilities\skills\core-organize-validate\SKILL.md` | Copy from `<LEGACY_PI_SKILLS>\core-organize-validate\SKILL.md`. Scrub v1 `C:\Workspace\move\` → `C:\src\move\`, replace `move_sync_bus.py` check with `verify_move_contracts.py --strict`, remove `personal-intelligence` refs. |
| `[CREATE]` | `C:\src\move\capabilities\skills\core-render-debug\*` | Copy from `<LEGACY_PI_SKILLS>\core-render-debug\` (all 6 files). Remove `origin_project` / `personal-intelligence` ref in `SKILL.md`. |
| `[CREATE]` | `C:\src\move\capabilities\skills\core-render-guard\SKILL.md` | Copy from `<LEGACY_PI_SKILLS>\core-render-guard\SKILL.md`. Scrub 4 v1 `C:\Workspace\move\` refs → `C:\src\move\`, replace `move_sync_bus.py` ref with `verify_move_contracts.py --strict`, remove `personal-intelligence` refs. |
| `[CREATE]` | `C:\src\move\capabilities\skills\core-render-tdd\*` | Copy from `<LEGACY_PI_SKILLS>\core-render-tdd\` (2 files). Remove `origin_project` / `personal-intelligence` ref in `SKILL.md`. |
| `[CREATE]` | `C:\src\move\capabilities\skills\core-render-verify\SKILL.md` | Copy from `<LEGACY_PI_SKILLS>\core-render-verify\SKILL.md`. Remove `origin_project` / `personal-intelligence` ref. |
| `[CREATE]` | `C:\src\move\capabilities\skills\core-render-worktree\SKILL.md` | Copy from `<LEGACY_PI_SKILLS>\core-render-worktree\SKILL.md`. Remove `origin_project` / `personal-intelligence` ref. |
| `[CREATE]` | `C:\src\move\capabilities\skills\session-closeout-sync\SKILL.md` | Copy from `<LEGACY_PI_SKILLS>\session-closeout-sync\SKILL.md`. Major scrub: replace 7 `C:\Workspace\move\` refs → `C:\src\move\`; replace 10 `personal-intelligence` (`memory/open-items.md`, `adapters/build_adapters.py`) refs with MOVE 2.0 `continuity/current-state.yaml`, `continuity/receipts/`, and `C:\src\users\<user>\workbench\`; replace `move_sync_bus.py` with `python C:\src\move\scripts\verify_move_contracts.py --root "C:\src\move" --strict`. |
| `[EDIT]` | `C:\src\move\capabilities\registry.yaml` | Add `cap-davinci`, `cap-solution-architect`, `cap-core-gate-router`, `cap-core-conceive-spark`, `cap-core-organize-{analyze,blueprint,plan,structure,validate}`, `cap-core-render-{debug,guard,tdd,verify,worktree}`, and `cap-session-closeout-sync` with `status: "active"`, `privacy_tier: "tier-0-public"`, and `path: "capabilities/skills/<name>/SKILL.md"`. |
| `[CREATE]` | `C:\src\move\move.code-workspace` | Create VS Code / Antigravity workspace JSON opening `C:\src\move` (MOVE Common) and `C:\src\users\ivan-bezich` (Personal Workspace) with clean settings. |
| `[CREATE]` | `C:\Users\Ivan\.gemini\config\skills.json.bak` | Exact pre-edit backup of `C:\Users\Ivan\.gemini\config\skills.json`. |
| `[EDIT]` | `C:\Users\Ivan\.gemini\config\skills.json` | Replace `entries` with single MOVE 2.0 entry: `{"path": "C:/src/move/capabilities/skills"}` (which loads `galileo` + the 15 migrated core skills). |

### Mandatory Path-Scrubbing Rule (`verify_move_contracts.py --strict` Check 4)
Every file created or edited under `C:\src\move\` **MUST** have:
1. **Zero** `C:\Workspace\move` or `C:/Workspace/move` strings.
2. **Zero** active `personal-intelligence` path references, Python imports, or dependency declarations (`PI_ACTIVE_PATH_RE`, `PI_IMPORT_RE`, `PI_DEP_RE`). Only negated policy statements (e.g., `dependencies: "zero personal-intelligence dependency"`) are permitted.
3. **Zero** `move_sync_bus.py` or `build_adapters.py` active invocations; use `verify_move_contracts.py --root "C:\src\move" --strict` instead.

---

## 3. Deterministic `R0` Verification Commands

Run in PowerShell after Phase-3 `FABRICATE`:

```powershell
# 1. Strict MOVE 2.0 contract verification (Checks 1-6 including Check 4 zero-PI scan & Check 5 secret scan)
python C:\src\move\scripts\verify_move_contracts.py --root "C:\src\move" --strict

# 2. Verify zero v1 C:\Workspace\move\ references remain in C:\src\move\capabilities\skills\
Select-String -Path (Get-ChildItem -Path "C:\src\move\capabilities\skills" -Recurse -File).FullName -Pattern "C:[/\\]Workspace[/\\]move|move_sync_bus\.py|build_adapters\.py"

# 3. JSON parse validation on Antigravity skills.json and move.code-workspace
python -c "import json; json.load(open(r'C:\Users\Ivan\.gemini\config\skills.json', encoding='utf-8')); json.load(open(r'C:\src\move\move.code-workspace', encoding='utf-8')); print('JSON_OK')"

# 4. Git status & diff check on C:\src\move\
git -C "C:\src\move" status
```

**Pass Criteria:**
- `verify_move_contracts.py --strict` exits `0` (`MOVE CONTRACT VERIFICATION PASSED (strict=True)`).
- `Select-String` returns `0` matches.
- `JSON_OK` printed with exit code `0`.
- `git status` shows only the expected `capabilities/skills/*`, `capabilities/registry.yaml`, `docs/blueprints/BLUEPRINT_M02-agy-core-wiring.md`, and `move.code-workspace` changes.

---

## 4. Rollback Plan & `DEC-06` Separation of Duties

### Rollback Plan
1. **Antigravity `skills.json`:** Restore the pre-edit backup immediately:
   ```powershell
   Copy-Item -Path "C:\Users\Ivan\.gemini\config\skills.json.bak" -Destination "C:\Users\Ivan\.gemini\config\skills.json" -Force
   ```
2. **`C:\src\move\` Repo:**
   - If uncommitted: `git -C "C:\src\move" checkout -- capabilities/registry.yaml` and remove untracked `capabilities/skills/<migrated>` and `move.code-workspace`.
   - If committed: `git -C "C:\src\move" revert <commit_sha>`.

### `DEC-06` Builder != Fresh Reviewer Assignment
- **Gate-2 Author (this blueprint):** Solution Architect subagent (`ad7bebf2-c7ea-4e60-a739-7d737bc98be8`).
- **Phase-3 Builder (`COREpump`):** `pending-gate-2-builder` (authorized only after Ivan's Gate-2 sign-off).
- **Phase-4 Fresh Reviewer (`COREpurify`):** `pending-gate-2-fresh-reviewer` — **MUST** be a separate, fresh session from the Phase-3 Builder (`builder_session_id != reviewer_session_id`), receiving only this blueprint, git diff, and `R0` verification outputs.
