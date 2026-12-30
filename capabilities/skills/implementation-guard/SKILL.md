---
name: implementation-guard
capability_id: cap-implementation-guard
description: "COREstream (canon v1.1.3) C.O.R.E. Phase 3 after Gate-2: STAGE -> SCAFFOLD -> FABRICATE -> SMOKE-TEST with blind adherence, script-to-model tiering, max depth 2, Scope Protection, and Independent Implementation Review."
version: "0.2.4"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: core-lifecycle
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: hermes
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-11-30"
  source_agent: ivan-bezich
  source_tool: skill_manage
  context: core-phase-3-render
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
metadata:
  hermes:
    tags: ['implementation-guard', 'core-pump', 'render', 'phase-3', 'execution']
    related_skills: ['execution-blueprint-planner', 'session-closeout-sync', 'git-worktree-isolation', 'test-driven-development', 'systematic-debugging', 'completion-verifier', 'parallel-teamwork', 'devops-pod', 'deployment-operations', 'ux-ui-engineer']
---

# C.O.R.E. Phase 3 — `RENDER` Execution Guard (Implementation, Canon `v1.1.3`)

> **Canon SoT:** `C:\src\move\governance\core-lifecycle.md`  
> **Runtime Contract:** `subsystem: "COREpump"` | `orchestration_engine: "COREstream"` | **Max Fractal Depth:** `2` *(Macro C.O.R.E. → 4 Micro-stations; micro-stations never spawn sub-C.O.R.E. cycles)*  
> **Default Builder:** **Active Harness Primary Builder** + **`R0–R3` support** (deterministic script linters/tests, light local model IDE autocomplete, local/private model local small model, mid-tier model fast Tier-0 failover; escalate to frontier reasoning model after 2 failures per Harness-Owned Model Routing & Privacy-First Compute Routing)  
> **Telemetry Anchor (emit on entry & Gate 3 only):** `[COREpump | RENDER | Gate 3 Pending]`

Enforces disciplined, boring, deterministic production execution of a Gate-2 Execution Blueprint. Hosts legacy `AI_PROMPTER` as an internal prompt-worker module when rendering prompt, skill, or template artifacts.

---

## 0. Hard Execution Rules

1. **Blueprint vs. Fast-Track:** For `governed` work, **HALT** and invoke `execution-blueprint-planner` if no Commander-signed Gate-2 blueprint (`artifact_pointer` + `corestream_state`) exists. For `fast-track` (`<= 5` files, reversible, 0 Red Lines), a Gate-2 Blueprint is not required; run deterministic script verification and record `dec06_waiver` on close.
2. **Blind Execution Only (`governed`):** Strictly forbidden to invent features, rename interfaces, mutate contracts, or expand scope beyond the Gate-2 file touchlist.
   - For new or deliberately changed durable identities, compare built names, paths and exposed representations with the approved scope under the [internal naming standard](../../../governance/internal-naming.md). Check local siblings inline. Return drift to the coordinator without silently renaming. A missing legacy note alone is not drift.
3. **Max Fractal Depth = 2:** Execute `STAGE → SCAFFOLD → FABRICATE → SMOKE-TEST` as flat micro-stations only—never spawn nested C.O.R.E. sub-cycles.
   - **3-Way Mid-RENDER Escalation (`lifecycle-gate-router/SKILL.md` §2.5):** Route blockers horizontally by scope—**Case 1:** stateless `GALILEO` `return_report` lookup for details within the signed Blueprint (Anti-Rework Escalation Rule 2-attempt cap); **Case 2:** `HALT` → step back to `ORGANIZE` for Macro-Gate 2; **Case 3:** `HALT` → transition parent (`lane: "blocked"`, `gate_status: "HALTED"`, `depends_on`) and obtain Commander authorization before starting Depth-1 `CONCEIVE` on the sibling vertical.
4. **Scope Protection:** Route any emergent idea immediately to the optional external `seed-vault` (if configured):
   ```powershell
   python <SEED_PIPELINE_DIR>/scripts/seed.py --vault <SEED_VAULT_DIR> new "<idea>" --spark sporadic
   ```
5. **Anti-Rework Rule:** After **2 consecutive failed attempts** on local local/private model/mid-tier model, **HALT** and emit the compact Handoff Packet below for frontier reasoning model/Commander — never thrash or silently mutate the blueprint.

---

## 1. Four-Station Micro-Loop (Adaptive Micro-Gates, Depth 2)

### Station 1 — `STAGE` *(Build Engineer / Flight Controller)*
- **Contract Verification (Mandatory Entry):**
  1. For `governed` items: read `corestream_state`, verify `artifact_pointer` resolves to the approved Execution Blueprint, and confirm **Commander Gate-2 sign-off**.
  2. For `fast-track` items: confirm `<= 5` files, reversible scope, and zero 5 Red Lines.
- Verify target sibling repo or isolated Git worktree (`git config core.longpaths true`; strict 1 active IDE/build per worktree on Windows).
- Run `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict`.
- Run **Delegation Pre-Flight (`config/delegation-scopes.yaml`):** confirm live supply (`local_owned -> always_free -> free -> payg_always_free -> trial_credit -> paid`; Privacy Gate first). Delegate `compression`, `triage`, `drafting`, and `bulk_synthesis` (`inline_allowed: false`) instead of burning paid parent credits inline; only use `[UNVERIFIED_INLINE]` if no delegation tool/supply is reachable.

### Station 2 — `SCAFFOLD` *(Systems Integrator)*
- Create directory skeletons, `AGENTS.md` / `manifest.yaml`, `${VAR_NAME}`-only templates (zero secrets), and deterministic script lint/test harnesses matching the blueprint.

### Station 3 — `FABRICATE` *(Production Builder)*
- Implement files strictly matching the Gate-2 touchlist in small, verifiable increments (local micro-commits `$0`). Before editing, load [lean-coding-rules.md](references/lean-coding-rules.md) (6-rung minimal-change ladder, caller-grep, `shortcut:` markers, never-cut safety rules). When building apps, sidecars, or UI services, coordinate seats via `cap-devops-pod` (`cap-ux-ui-engineer` for frontend/UX/a11y QA prior to deployment handoff). When the approved Gate-2 blueprint partitions **2+ strictly disjoint file-ownership workstreams**, dispatch them via `cap-parallel-teamwork` (`mode: build`, `capabilities/skills/parallel-teamwork/SKILL.md`) with Lead-only serialized updates for shared control files.
- Execute with **Active Harness Primary Builder** for `coding` and integration; delegate boilerplate/tests/docstrings (`drafting`) and log/diff distillation (`compression`) when live local/free supply is online (Harness-Owned Model Routing / `config/delegation-scopes.yaml`), escalating to frontier reasoning model Frontier only per blueprint or after 2 failed attempts. Always emit the **Delegation Visibility Table** (**Who/What · Model & Cost Tier · Scope & Mode · Target & Status**) — including `inline (not delegated)` rows when nothing was offloaded.

#### `AI_PROMPTER` Prompt-Worker Module *(Prompt / Skill / Template Artifacts)*
When the Gate-2 touchlist includes a prompt, `SKILL.md`, or template artifact, Implementation runs `AI_PROMPTER` strictly as a deterministic compiler over the Gate-2 contract:
- **Contract-Bound Inputs Only:** Derive role, constraints, I/O schema, `${VAR_NAME}` placeholders, and privacy tier verbatim from the blueprint's **Data Contracts / Interfaces** and **MVP Cutline**—zero invented goals, personas, or capabilities.
- **Template Determinism:** Populate canonical section structure and frontmatter only; preserve existing unrelated conventions and enforce zero Tier-2 secrets or hardcoded credentials.
- **No Scope Drift:** Any emergent prompt enhancement or extra behavior idea is cut out and logged to `seed-vault` (`seed.py new`), never added to the artifact.
- **Deterministic Check:** Validate rendered markdown/YAML syntax and schema alignment via deterministic script checks before advancing to `SMOKE-TEST`.

### Station 4 — `SMOKE-TEST` *(Test Engineer / Conformance Auditor)*
- Execute every deterministic script verification command listed in the Gate-2 blueprint (tests, linters, `seed.py lint`, secret scan). Run [impact-review-checklist.md](references/impact-review-checklist.md) on touched code and outside-the-diff callers before Gate 3 handoff.
- For shared identity changes in MOVE Common, use `--naming-report` once on the existing strict verifier pass when needed. Reuse evidence for identical snapshots and rules. Defaults compare HEAD with the working tree. Use `--naming-target index` for staged evidence or full commit IDs with `--naming-base` and `--naming-target` for history. Never scan another workspace. Skip naming reports for routine edits.
- Naming findings remain advisory. An incomplete report or unsupported reader is unverified even at exit 0. Preserve strict failures. Refer confirmed duplicates to the owner. Exclude unrelated findings except relevant collision counterparts.
- **Post-Build Deployment & Operationalization Check (Mandatory — No Shelfware):**
  - **Apps / sidecars / UI / services:** hand off to `cap-deployment-operations` (packaging, 1-command launcher, deploy/tunnel/auth boundary, live port/health check) before declaring Gate 3 Ready.
  - **All components (skills, scripts, schemas, rules):** confirm every new or modified component is wired into its live callers/entrypoints and run one fresh end-to-end check proving the caller actually invokes it.
- Inspect `git diff --stat` to confirm **zero unplanned files** and **zero Tier-2 secrets**.

---

## 2. Compact Handoff Packet (On 2-Failure HALT or Model Switch)

```markdown
### COREpump Handoff Packet (<2K tokens)
- **Blueprint / OI:** `<ref>` | **Station:** `<STAGE|SCAFFOLD|FABRICATE|SMOKE-TEST>`
- **Completed:** <verified files/checks>
- **Blocker (2 attempts failed):** <exact error + what was tried>
- **Next Action for R4 / Commander:** <1 concrete decision or fix needed>
```

---

## 3. Gate 3 Handoff
When all deterministic script checks pass and `git diff --stat` matches the Gate-2 blueprint, emit `[COREpump | RENDER | Gate 3 Ready]` alongside:
1. **`git diff --stat`** output confirming strict touchlist conformance.
2. **deterministic script verification output** (linters, tests, secret scan green).
   - Where applicable, include comparison scope, relevant findings, coverage gaps and the semantic decision in this evidence. State what the report could not verify.
3. **Gate-3 `corestream_state` YAML block** for Phase 4 (`EVOLVE` / Independent Verification via `session-closeout-sync`):

```yaml
corestream_state:
  item_id: "<OI-XXX | SEED-XXX>"
  phase: "RENDER"
  subsystem: "COREpump"
  gate_status: "AWAITING_GATE_3"
  privacy_tier: "<tier-0-public | tier-1-personal-private>"
  active_agent: "<antigravity | chatgpt-plus | hermes | ollama-local | copilot-tier0 | claude-cowork | codex | unassigned>"
  artifact_pointer: "<repo-relative blueprint path, e.g. docs/blueprints/BLUEPRINT_<ID>-<slug>.md>"
  builder_session_id: "<COREpump builder session/conversation ID>"
```

> **Fresh-Context Independent Implementation Review Handoff Requirement (Mandatory):** Pass **only** this Gate-3 handoff artifact (never raw builder chat history). Phase 4 (Independent Verification / `session-closeout-sync`) **must** run in a fresh reviewer context separate from the Implementation builder to prevent self-certification bias, and remains **blocked** pending explicit Commander Gate-3 sign-off.
