# SOP — Onboarding Projects & Workspaces (`tier-0-public`)

| Field | Value |
| :--- | :--- |
| **SOP ID / Status** | `SOP-ONBOARD-01` · Active (Tier A kernel workflow — **not** a standalone agent) |
| **Owner / Driver** | Principal (approves scope/privacy) · `DAVINCI` (runs steps & deterministic CLIs) |
| **Trigger** | Starting any new `user`, `project`, or `organization` workspace or repo |
| **Inputs** | Plain-language goal, slug, privacy tier (`tier-0-public` / `tier-1-*`), size (`tiny` / `app` / `venture`), AI role (`none` / `component` / `actor`) |
| **Outputs** | Independent sibling Git repo (`C:\src\projects\<slug>\` or `C:\src\organizations\<slug>\`), descriptor, lean `AGENTS.md`, `R0` pass, optional lesson note |
| **Stop / Escalation** | Halt on: `tier-1-*` leak into `tier-0-public`, Tier-2 secret without `${VAR_NAME}`, regulated/`T2`/M&A scope (switch to `UEOM v2.0` Notion Hub), or nested `.git` |
| **Business Ventures (Tier B)** | Conditional sub-chapter stays `run-2-draft` in [WORKFLOW_business_holon_onboarding.md](../../staging/active/WORKFLOW_business_holon_onboarding.md) pending Run #3 |

---

## Quick-Run SOP Checklist (Day 0 → Cutover → Day N)

- [ ] **Step 1 — Recall lessons:** Run `py -3 -B scripts/lesson_store.py query --store docs/knowledge/lessons.json --tags onboarding`.
- [ ] **Step 2 — Classify & lock sandbox:** Set plane (`engine | personal | organization`), `isolation_tier`, size (`tiny = A1`, `app = A2–A4`, `venture = A6`), and AI role (`none | component | actor`). If touching `tier-1-*` sources from MOVE Common, lock an isolated sandbox first.
- [ ] **Step 3 — Provision shell:** Run `provision_workspace.py` (§2) targeting `C:\src\projects\<slug>\` (projects) or `C:\src\organizations\<slug>\` (orgs/businesses), with private descriptors strictly under `<USER_WORKSPACE>/staging/projects/`.
- [ ] **Step 4 — Author lean `AGENTS.md` + sidecars (if needed):** Keep `AGENTS.md` to non-discoverable rules & *"Do NOT"* landmines (`<= 80` lines tiny, `<= 150` lines app/org, hard max `200`). Add `.onboarding.lock.yaml` if using templates; add `agbom.yaml` only if AI acts autonomously (`actor`).
- [ ] **Step 5 — Verify `R0` & discoverability:** Run `compile_mission_control.py` + `verify_move_contracts.py --strict` (§4) and confirm the project appears in Sync-Tower (§3).
- [ ] **Step 6 — Cutover & capture tactics:** Open subsequent sessions directly in the new repo (Rule 1). Stage any reusable, stripped lessons (`tier-0-public` only!) in `staging/inbox/` with `tags: ["onboarding"]` for `cap-harvest`.
- [ ] **Day N — Offboard on retirement:** Export/delete data, revoke credentials/API keys (`<= 24 hr` target), save `LESSONS_LEARNED.md`, and mark the descriptor archived.

---

## 1. Plane & `LAW-06` Sandbox Lock

Before reading any private source docs or creating files:
1. Query active onboarding tactics: `py -3 -B scripts/lesson_store.py query --store docs/knowledge/lessons.json --tags onboarding` (after each run, stage reusable stripped tactics in `staging/inbox/` for `cap-harvest` under `tags: ["onboarding"]` — zero `tier-1-*` data).
2. Classify **workspace plane** (`engine` | `personal` | `organization`) and **privacy tier** (`tier-0-public` | `tier-1-org-private` | `tier-1-personal-private`).
3. When operating from `tier-0-public` MOVE Common and touching `tier-1-*` sources, lock an isolated `<ArtifactDir>` sandbox **first**.
4. Never commit `tier-1-*` paths, names, emails, or Tier-2 secrets into `tier-0-public` (use `${VAR_NAME}` placeholders only).

---

## 2. Provision the Workspace Shell

Use the deterministic provisioning script to create an independent sibling repository (zero nested `.git` directories):

```powershell
py -3 -B scripts/provision_workspace.py --type <user|project|organization> --id <SLUG> --display-name "<NAME>" --workspace <DEST_PATH> --privacy-tier <TIER> --descriptor-dir <DESCRIPTOR_DIR> --register-descriptor
```

- **Default repo placement (avoid `C:\src\` clutter):** Put new projects in `C:\src\projects\<slug>\` and new businesses/orgs in `C:\src\organizations\<slug>\` (plain non-Git container folders; each repo inside remains independent with zero nested `.git`). Do not relocate existing live repos.
- **Private descriptor placement:** For private `project` / `organization` workspaces, place the descriptor strictly under `<USER_WORKSPACE>/staging/projects/` — never in `C:\src\move\workspaces\descriptors\`.

---

## 3. Sync-Tower Private-Descriptor Discovery

Sync-Tower discovers both public and private descriptors without committing `tier-1-*` paths into MOVE Common (`WorkspaceService._descriptor_roots()` in `apps/sync-tower-mvp/backend/app/workspace_service.py`, shipped at `89ebb6f`):

- `move_root/workspaces/descriptors` (and `engine_root/workspaces/descriptors` when distinct)
- `<move_parent>/users/*/staging/projects`
- Optional `MOVE_EXTRA_DESCRIPTOR_DIRS` environment variable (`os.pathsep`-delimited)

Descriptor keys recognized: `root_path | local_path | external_repo_path` and `privacy_tier | isolation_tier`.

---

## 4. `R0` Verification & Rule 1 Cutover

After provisioning or updating a workspace shell, run the deterministic baseline:

```powershell
py -3 -B scripts/compile_mission_control.py --root <WORKSPACE_ROOT>
py -3 -B scripts/verify_move_contracts.py --root <WORKSPACE_ROOT> --strict
```

Run `--check-compat` when verifying cross-holon `engine_version` compatibility. Once verified, open subsequent sessions directly on the new workspace (MOVE Rule 1: strictly one active workspace per session).

---

## 5. Empirical Tooling Guardrails (Windows / Drive / Local Ollama)

- **Windows Drive File Stream `.gdoc` stubs:** Do **not** run `Get-Content` on `*.gdoc` (throws `IOException: Incorrect function`). Use `gdrive readonly ls` + `gdocs readonly read <DOC_ID> --comments=false` (avoids `drive.googleapis.com` 403 rate bursts).
- **`gsheets mutate write` on Windows `.cmd` shim:** Avoid bare `%` characters inside pipe-delimited cell strings (`cmd.exe` expands them).
- **Google Calendar CLI boundary:** `gcalendar` CLI manages events on existing calendars only; creating a secondary shared calendar remains a 1-click manual user step.
- **Local Ollama & Oracle fallback:** See [ollama-fallback.md](./ollama-fallback.md) for 15.5 GB local RAM model choices (`gemma4-compress:latest` vs. `qwen3:4b`/`qwen3:8b`/`qwen3:14b`, `--unload`) and Oracle `qwen3:30b-a3b` cold-load timeout notes.

---

## 6. Six Merged Safety & Quality Rules *(From `UEOM v2.0` — `ADAPT & MERGE`)*

These lightweight rules apply to every new project without adding portal servers or changing `config/schema/workspace.schema.json`. Each rule states honestly whether a script enforces it today:

| # | Rule | Enforcement Today |
| :--- | :--- | :--- |
| **1** | **Size the project (`A1–A10`):** Use friendly aliases `tiny = A1`, `app = A2–A4`, `venture = A6` (see the Notion hub below for `A5/A7–A10`). | `[Manual Today]` |
| **2** | **Keep `AGENTS.md` lean** *(ETH Zurich, Gloaguen et al. 2026)*: Record non-discoverable rules & *"Do NOT"* landmines only — `<= 60–80` lines (`A1–A2`), `<= 120–150` lines (`A3–A4/A9`), hard max `200` lines. Zero auto-dumped `/init` bloat. | `[Manual Today]` |
| **3** | **3-Zone lock & safe `eject`** *(Copier `#2954` defense)*: If using templates/upgraders, separate `managed_core` / `scaffold_once` / `excluded_native_tools` (`pyproject.toml`, `uv.lock`, `poetry.lock`, `package.json`, `Cargo.*`), enforce `<= 10 MiB` patch guard + `retcode == 0` + `.rej`/conflict scan, and never `eject` secret scanning, logging, or IAM controls. | `[Manual Today — Sidecar .onboarding.lock.yaml]` |
| **4** | **Define Day-N Offboarding on Day 0:** When retiring a project, export/delete data, revoke credentials/API keys (`<= 24 hr` target), capture `LESSONS_LEARNED.md`, and mark the descriptor archived. | `[Manual Today]` |
| **5** | **Declare AI role (`none | component | actor`):** Passive LLM calls stay lean; autonomous agents with tool/memory/API write access ship an optional sidecar `agbom.yaml` (model, prompt hash, tool scopes, kill-switch, human approval triggers). | `[Manual Today — Sidecar agbom.yaml]` |
| **6** | **Validate untrusted intake:** Any natural-language or LLM-assisted intake output must pass deterministic checks before provisioning (`provision_workspace.py` validates flags & schema). | `[Enforced by Script: provision_workspace.py]` |

**Vocabulary Bridge (Keep MOVE Core Canonical):** Do **not** add competing privacy/lifecycle keys inside `workspace.yaml`. MOVE's canonical keys remain `isolation_tier` (`tier-0-public` | `tier-1-personal-private` | `tier-1-org-private`) and `lifecycle_milestone` (`bootstrap` | `ongoing`). Map `UEOM v2.0` terms (`privacy_tier`, `lifecycle_phase`) only inside optional sidecars or external enterprise docs.

- **Enterprise / `T2` Reference Standard (On Demand Only):** For regulated (`EU AI Act`, `ISO/IEC 42001`), M&A (`A7`), hardware (`A6` + `HBOM`), or multi-year programs (`A5/A10`, `ISO 21503`), consult the [UEOM v2.0 Hub in Notion](https://app.notion.com/p/446713f4fba881838dbbd0131bfbf748?pvs=204) or local `staging/active/spike-onboarding-enterprise/`.

---

## 7. Conditional Tier B Pointer — Onboarding Businesses (`run-2-draft`)

Only when onboarding a real revenue-seeking venture/business holon, consult [WORKFLOW_business_holon_onboarding.md](../../staging/active/WORKFLOW_business_holon_onboarding.md) for:
- **Dual-Deck Fractal** (`Operations` `track: ops` ↔ `Mission Control` `track: sprint`)
- **2-Loop separation** (`M1` manual-first baseline → `M2`/`M3` friction-driven `UPGRADE_REQUEST` after 3–5 real customer cycles)
- **Pre-Revenue Cutline** (blockers vs. temptations) and `cap-subsystem-manager` handoff

**Tracked Operations Deck Gaps (future `OI-*`, not built in Tier A):**
1. Recurring time-based operational triggers (`/schedule` / cron) for periodic `cap-subsystem-manager` reviews.
2. Automated external-event → `staging/inbox/` triage cards (calendar, sheet, email, messaging).
