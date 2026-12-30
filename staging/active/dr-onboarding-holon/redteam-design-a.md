# Red-Team Design A — Lifecycle-Engine-First MOVE Onboarding Holon

**Author:** Red-Team Designer A (`tier-0-public`, read-only architecture proposal)  
**Architectural Bet:** **Lifecycle-Engine-First Holon** — treat onboarding not as a chatty prompt or a self-hosted portal, but as a deterministic, file-local **state-machine + template-lifecycle engine** anchored on:
- `copier`-style machine-owned answers manifest (`.move-onboarding.lock.yaml`) + version-gated `_migrations`
- Strict **Managed Core** vs. **User-Owned** zone partitioning
- Backstage-style JSON Schema intake (`intake.schema.json`) + lightweight `catalog-info.yaml`-equivalent descriptor (`workspace-descriptor.yaml`, zero portal server)
- `gh-aw`-style read-only recon defaults, **safe outputs**, and hard credit caps (`local -> free -> paid`)

---

## 1. Holon Boundary & Module Structure

### What the Holon IS (and IS NOT)
- **IS:** A lean, zero-daemon CLI + schema + migration-pack holon deployable inside MOVE (`capabilities/skills/onboard-holon/` + `scripts/onboard/` + `templates/`). Runs locally in Python 3 stdlib (+ PyYAML/jsonschema), emits deterministic Git diffs and YAML/JSON receipts, and works across any AI harness or plain terminal.
- **IS NOT:** A Backstage-style React/Node portal server, a persistent database, a background sync daemon, or a bloated persona/agent army. Zero 20–30% platform maintenance tax.

### Exact Module Tree (Lean, Deployable MOVE Holon)

```text
move-onboarding-holon/
├── SKILL.md                          # Thin harness entrypoint (<= 100 lines, delegates to CLI)
├── schemas/
│   ├── intake.base.schema.json       # Minimal shared intake (tier, mode, archetype, repo root)
│   ├── profile.cli-tool.schema.json  # Delta schema: tiny CLI / library / script repo
│   ├── profile.agent-app.schema.json # Delta schema: multi-agent / full-stack software app
│   ├── profile.venture.schema.json   # Delta schema: physical+digital revenue-seeking business
│   ├── manifest.schema.json          # Schema for machine-owned .move-onboarding.lock.yaml
│   └── descriptor.schema.json        # Schema for lightweight catalog-info-style descriptor
├── engine/
│   ├── cli.py                        # Commands: init | recon | apply | upgrade | verify | archive
│   ├── recon.py                      # Read-only brownfield detector (Git, manifests, toolchains)
│   ├── validator.py                  # Pure JSON Schema + cross-field + OS/tooling trap checks
│   ├── renderer.py                   # Renders Managed Core vs. User-Owned (scaffold-once) trees
│   ├── upgrader.py                   # Pre-flighted 3-way merge + fail-closed patch guard
│   ├── migrations.py                 # Semver-gated before/after hooks (new >= declared > old)
│   ├── budget.py                     # Safe-output diff caps + token/AIC spend accounting
│   └── verifier.py                   # Deterministic checks (.rej scan, manifest HMAC, root lines)
├── packs/
│   ├── core-managed/                 # Universal Managed Core (CI guard, contract hook, stubs)
│   ├── cli-tool/                     # Profile pack: tiny CLI/tool (1-file AGENTS.md, no ceremony)
│   ├── agent-app/                    # Profile pack: multi-agent app (evals, sandbox, OpenSpec)
│   └── venture/                      # Profile pack: Dual-Deck (Ops + Mission Control), Cutline
├── descriptors/                      # Optional index cache (never a live DB; plain YAML files)
└── tests/
    └── fixtures/                     # Tiny CLI, dirty brownfield, >1GiB synthetic guard, venture
```

### Scale-Out Without Bloat
| Scale Tier | Profile Pack | Onboarding Artifact Footprint | Ceremony Level |
| :--- | :--- | :--- | :--- |
| **Tiny CLI / tool repo** | `cli-tool` | `.move-onboarding.lock.yaml`, `workspace-descriptor.yaml`, minimal `AGENTS.md` (≤ 60 lines), `.gitignore` hook | Express (1 CLI command, ~0 AI tokens) |
| **Multi-agent software app** | `agent-app` | Above + `docs/openspec/` delta folder, `AGENTS.md` (≤ 150 lines), runtime smoke contract, compute cap config | Standard (recon + delta spec + smoke check) |
| **Physical+digital venture** | `venture` | Above + Dual-Deck layout (`ops/` SOPs vs. `mission-control/` tools), Pre-Revenue Cutline ledger, compliance/DRI table, Loop 1 (`M1` manual-first) vs. Loop 2 (`UPGRADE_REQUEST`) markers | Governed (explicit blockers, human DRI sign-off) |

---

## 2. Intake & Entry Flow (Greenfield vs. Brownfield)

### Core Rule: **Never Ask What Disk Already Knows**
Entry always starts with **`onboard recon <target>`** (strictly read-only, zero file writes, zero network calls). It inspects the target path and emits a `recon.json` snapshot.

```text
onboard init <target>
   │
   ├─► [target empty or no .git / no source] ──► GREENFIELD path
   │       └─ Prompt intake.base.schema.json (only uninferable fields)
   │
   └─► [existing .git / files / docs] ─────────► BROWNFIELD path
           ├─ Step 1: Deterministic recon (no LLM) -> recon.json
           │          (language, pkg manager, existing AGENTS/CLAUDE/README,
           │           Windows .gdoc stubs, repo size, dirty Git tree, lockfiles)
           ├─ Step 2: Optional local-model summary (budget-capped, compress tier)
           │          produces <= 30-line Delta Brief (missing vs. present)
           └─ Step 3: Prompt ONLY unresolved fields in intake.base + profile delta
```

### Progressive Profile Branching (Zero Redundant Questions)
1. **Base Gate (`intake.base.schema.json` — max 5 questions):**
   - `workspace_id` (validated slug, checked against existing descriptors to prevent collision)
   - `privacy_tier` (`tier-0-public` | `tier-1-personal-private` | `tier-1-work-confidential`)
   - `archetype` (`cli-tool` | `agent-app` | `venture`) — *pre-filled/locked if recon detects unambiguous signals, human confirms once*
   - `lifecycle_mode` (`greenfield` | `brownfield-delta`) — *auto-set by recon*
   - `owner_dri` (single human handle for security/billing/cross-repo escalation)
2. **Conditional Branch (loaded ONLY for chosen `archetype`):**
   - **`cli-tool`:** 2 questions max (`runtime_cmd`, `smoke_test_cmd`). Done. Total intake: ≤ 7 fields.
   - **`agent-app`:** 4 questions (`agent_framework`, `sandbox_mode`, `credit_cap_daily`, `cross_repo_deps[]`). Package manager (`uv`/`poetry`/`npm`/`cargo`) and test runner are **inferred by `recon.py`**, never asked unless ambiguous.
   - **`venture`:** 6 questions (`revenue_model_stage` [`pre-revenue`/`pilot`/`live`], `physical_ops_present` [bool], `compliance_jurisdiction[]`, `external_sot_refs[]` [Drive/Sheets/Calendar IDs — API-read only, never `.gdoc` raw read], `pre_revenue_blockers[]`, `m1_manual_first_confirm` [bool]).
3. **Pure Validation Before Any Write:**
   - `validator.py` evaluates JSON Schema + cross-field invariants (e.g., `tier-1-*` forbids `public_publish: true`; `venture` + `pre-revenue` flags any custom-software/SaaS item as `TEMPTATION` instead of `BLOCKER`; Windows host checks `.gdoc` path patterns and `%`-escaping in `.cmd` wrappers).
   - Fails fast with exact human-readable error strings before touching a single file in `<target>`.

### Safe-Output Preview
`onboard apply --dry-run` (default) writes **nothing** to target; it outputs a structured diff manifest to `staging/outputs/` capped for a 30-second human skim. Actual writes require `--confirm` (or explicit Gate approval for `tier-1-*` / `venture`).

---

## 3. State, Manifest & Day-2 Upgrade Contract

### The Machine-Owned Manifest (`.move-onboarding.lock.yaml`)
Inspired by `copier`'s `.copier-answers.yml`, hardened against manual drift and partial failure:

```yaml
schema_version: 1
holon_id: move-onboarding-holon
pack:
  id: agent-app
  source_ref: "move-onboarding-packs@v1.4.0"
  commit_sha: "<40-char-sha>"
answers:
  workspace_id: "example-app"
  privacy_tier: "tier-0-public"
  archetype: "agent-app"
  owner_dri: "human:ivan"
ownership_zones:
  managed_core:           # Holon owns. Safe to 3-way merge / atomic replace.
    - ".move-onboarding.lock.yaml"
    - "workspace-descriptor.yaml"
    - ".github/workflows/move-contract.yml"
    - "scripts/check_onboarding_contract.py"
  scaffold_once:          # Created on Day 1 ONLY. Never touched by Day-2 upgrade.
    - "AGENTS.md"         # Holon only emits delta proposals in staging/outputs/
    - "ops/**"
    - "docs/openspec/**"
  excluded_native_tools:  # Hard-barred from template patching forever.
    - "pyproject.toml"    # Owned by uv / poetry
    - "uv.lock"
    - "poetry.lock"
    - "package.json"
    - "package-lock.json"
    - "pnpm-lock.yaml"
    - "Cargo.toml"
    - "Cargo.lock"
    - "data/**"
    - "*.bin"
managed_file_hashes:
  "workspace-descriptor.yaml": "sha256:..."
  "scripts/check_onboarding_contract.py": "sha256:..."
integrity:
  manifest_sha256: "sha256:..."   # Verifier detects silent hand-editing
last_upgrade:
  from_version: "1.3.0"
  to_version: "1.4.0"
  status: "VERIFIED"              # PENDING | VERIFIED | FAILED_CLOSED
  smoke_check_exit: 0
```

### Lightweight Catalog Descriptor (`workspace-descriptor.yaml`)
Replaces Backstage's portal server with a single static YAML file matching MOVE's `workspaces/descriptors/*.yaml` convention:
- `id`, `archetype`, `privacy_tier`, `owner_dri`, `repo_root`, `docs_ref: "dir:."`, `depends_on: []`, `compliance_status`, `last_verified_at`.
- Cross-repo dependency graphs are computed **on demand** by a 40-line stdlib script scanning `descriptors/*.yaml` — zero running server, zero portal upgrade tax.

### Exact Day-2 Upgrade Protocol (Fail-Closed Against `copier` #2954, `.rej`, and `uv`/`poetry`)

```text
onboard upgrade <target> --to v1.5.0
```
1. **Clean-Tree & Integrity Gate:** Abort (exit `2`) if Git working tree is dirty or if `manifest_sha256` / `managed_file_hashes` mismatch (prevents silent drift from hand-edited manifests).
2. **Zone Partition Filter:** Compute diff strictly over `ownership_zones.managed_core`. Hard-drop anything matching `scaffold_once` or `excluded_native_tools` (`pyproject.toml`, `uv.lock`, `poetry.lock`, `package.json`, etc.). *Result: `uv add` / `poetry add` / `npm install` can NEVER collide with holon upgrades.*
3. **Pre-Flight Size & Binary Guard (Fixes `copier` #2954):**
   - Check total rendered diff byte size and per-file size **before** invoking `git apply`.
   - Hard ceiling: `MAX_PATCH_BYTES = 10 MiB` (100× below Git's 1 GiB cliff), `MAX_FILE_BYTES = 1 MiB`.
   - If exceeded, **abort immediately (exit `3`)** and instruct operator to split into a version-gated migration script instead of a text diff.
   - Check `subprocess` return code explicitly: `retcode is None` or `retcode != 0` is treated as **hard failure** (never silently mapped to `0`).
4. **Atomic Staging Worktree + Version-Gated `_migrations`:**
   - Render `old_commit -> new_commit` in a temporary Git worktree, never mutating the main branch directly.
   - Execute `_migrations` strictly when `new_version >= declared > old_version` in two phases:
     - `before`: transform `answers` / manifest schema (pure data transform).
     - `after`: emit structured file edits / run contract checks.
     - Env vars passed explicitly: `MOVE_VERSION_FROM`, `MOVE_VERSION_TO`, `MOVE_STAGE`, `MOVE_WORKSPACE_TIER`.
5. **`.rej` & Conflict-Marker Hard Gate (Fixes `.rej` Neglect):**
   - Scan entire repo for `*.rej`, `*.orig`, and `<<<<<<< ` conflict markers after patch application.
   - If **any** exist: rollback/keep isolated on upgrade branch, write `.move-onboarding.lock.yaml` with `status: FAILED_CLOSED`, and **exit `4`**.
   - Wire this same scan into `scripts/check_onboarding_contract.py` (pre-commit / CI) so `.rej` files can never be gitignored or merged silently.
6. **Mandatory Runtime Smoke Check:**
   - Execute the declared `smoke_test_cmd` (or descriptor/schema verification for non-code ventures).
   - Only if `exit == 0` does the upgrade commit and update `last_upgrade.status = VERIFIED`.

---

## 4. Context & Review Budget

### Root `AGENTS.md` Budget (Research-Backed Against ETH Zurich / Gloaguen et al.)
Auto-generated `/init` context bloat inflates inference cost >20% and degrades task accuracy. Therefore:
- **Hard line caps enforced by `verifier.py` (fails CI on exceed):**
  - `cli-tool`: `AGENTS.md` ≤ **60 lines**
  - `agent-app`: `AGENTS.md` ≤ **150 lines** (hard global ceiling: **200 lines**)
  - `venture`: `AGENTS.md` ≤ **150 lines** (pointers only to `ops/` SOPs and `mission-control/` tools)
- **Non-inferable content only:** Allowed sections are (1) Commands that aren't obvious, (2) Privacy tier & hard bans, (3) Ownership zones, (4) Links to on-demand docs. *Barred:* file-tree dumps, architecture prose essays, coding-style restatements that linters already enforce.
- **Brownfield doc-rot defense:** `recon.py` flags any existing `AGENTS.md` / `CLAUDE.md` > 200 lines as `CONTEXT_BLOAT` and offers a read-only trim proposal — never appends to it.

### `OpenSpec`-Style Delta Discipline
- Structural changes after Day 1 never rewrite giant living specs in place.
- Each change writes a tiny delta file in `docs/openspec/<id>.md` containing only `ADDED` / `MODIFIED` / `REMOVED` bullets (≤ 80 lines).
- Merged on archive; stale unmerged deltas older than 30 days trigger a staleness warning in `verify`.

### Human 30-Second Skim Bound (`gh-aw` Anti-Flood)
Every onboarding PR, brownfield delta brief, or Day-2 upgrade receipt **must** emit a top-of-PR **30-Second Skim Card**:
- Max **15 lines**, 4 fields:
  1. `What changed` (≤ 3 bullets, Managed Core paths only)
  2. `Risk & Tier` (`tier-0`/`tier-1`, touched boundaries, any new external deps)
  3. `Checks` (`manifest`, `.rej=0`, `root_lines=X/150`, `smoke=PASS`)
  4. `Decision needed` (`MERGE` | `REJECT` | `SPLIT`)
- **Diff cap:** Automated onboarding/upgrade PRs are hard-capped at `≤ 300 changed lines` (excluding lockfiles/generated hashes). Exceeding this splits into separate PRs or escalates to manual review.

---

## 5. Privacy, Security & Compute Governance

### `tier-0` / `tier-1` Isolation (Zero Leakage)
- `privacy_tier` is mandatory in `.move-onboarding.lock.yaml` and mirrored in `workspace-descriptor.yaml`.
- **Deterministic routing guard (`budget.py`):**
  - `tier-0-public`: allowed compute ladder `local_owned -> always_free -> free -> payg_always_free -> paid`.
  - `tier-1-*`: **hard block** (exit `5`) on any free/logging/public cloud endpoint; local-only (`127.0.0.1`) or approved ZDR only.
- **No raw secrets:** `validator.py` rejects literal API keys / tokens / private key patterns in `answers` or `workspace-descriptor.yaml`; requires `${VAR_NAME}` placeholders only.

### Deterministic Checks Over Markdown Prose
Every critical rule lives in `verifier.py` / `validator.py` — **not** as a polite sentence in `AGENTS.md`:
| Guardrail | Deterministic Enforcement |
| :--- | :--- |
| Root context bloat | Line-count check in `verifier.py` (fail if > 150/200) |
| Silent manifest tampering | `manifest_sha256` verification before upgrade/commit |
| `.rej` / conflict markers | Glob + regex scan exiting non-zero in pre-commit & CI |
| Large-patch overwrite | `MAX_PATCH_BYTES` + explicit `retcode is not None and retcode == 0` |
| Native-tool collisions | Hard deny-list filter in `upgrader.py` (`uv`, `poetry`, `npm`, `Cargo`) |
| Windows `.gdoc` / `.cmd` traps | Path/command lint blocking raw `Get-Content *.gdoc` and unescaped `%` in `.cmd` |
| Host sandbox awareness | Declares explicit `sandbox_mode`: `git-worktree` is labeled **NOT an OS sandbox**; SSH/network exposure for untrusted automation requires OS/container isolation |

### Hard Compute & Credit Caps (`gh-aw`-Inspired)
- **Default recon & upgrade = 0 LLM tokens** (100% deterministic Python).
- Optional AI synthesis (brownfield delta summary, venture pitch review) runs through a strict budget envelope:
  - `cli-tool`: `max_llm_calls = 1`, `max_tokens_per_run = 4_000`, `allowed_tier = local/free`
  - `agent-app`: `max_tokens_per_run = 20_000`, `max_paid_cost_day = $0.50`
  - `venture`: `max_tokens_per_run = 40_000`, `max_paid_cost_day = $1.00`, requires human sign-off before exceeding
- **No parallel sub-agent waves** during onboarding (anti-GSD token-burn rule): max 1 bounded synthesis call per phase.

---

## 6. Explicit Resolution of All 6 Mandatory Failure Modes (Ref. Library §5)

| # | Mandatory Failure Mode | How This Design Explicitly Solves It |
| :-: | :--- | :--- |
| **1** | **Silent Large-Patch Overwrite & `.rej` Neglect** (`copier` #2954) | Pre-flight `MAX_PATCH_BYTES = 10 MiB` & `MAX_FILE_BYTES = 1 MiB` before `git apply`; explicit `retcode is None or retcode != 0` fail-closed exit; `.rej`/`.orig`/conflict-marker scan fails upgrade (`exit 4`) **and** runs in pre-commit/CI; `excluded_native_tools` prevents patching `uv`/`poetry`/`npm` files. |
| **2** | **Context-Bloat Degradation & Token Burn** (Gloaguen et al. / `GSD`) | Zero LLM calls for core `recon`/`validate`/`upgrade`; hard `AGENTS.md` line cap (60/150/200) enforced by `verifier.py`; non-inferable content only; single bounded synthesis call (no parallel sub-agent waves); hard per-run/per-day token caps. |
| **3** | **Host Sandbox Escape & Prose-Only Guardrail Bypass** (`ai-operating-system`) | Every invariant is a Python check exiting non-zero, never prose-only; `temp dir` / `git worktree` explicitly labeled *non-sandbox*; `tier-1-*` blocks external free/logging endpoints in code; secret-pattern regex rejects plaintext keys. |
| **4** | **Static-Pass / Runtime-Fail & PR Flood** (`gh-aw` / `OpenSpec`) | Upgrade cannot reach `status: VERIFIED` until `smoke_test_cmd` exits `0`; mandatory 15-line **30-Second Skim Card**; hard `≤ 300 changed lines` diff cap per automated PR; `OpenSpec` delta-only files (`ADDED`/`MODIFIED`/`REMOVED`). |
| **5** | **Brownfield Legacy Stall & Doc Rot** (`spec-kit` / GitLab) | Read-only `onboard recon` enters *any* messy repo without requiring a clean rewrite; prompts only unresolved delta fields; flags `AGENTS.md` > 200 lines & stale `OpenSpec` deltas > 30 days; `scaffold_once` never clobbers legacy user files. |
| **6** | **Business-Venture Dependency & Tooling Traps** (Shape Up / `S-114`) | Dedicated `venture` pack enforces Dual-Deck (`ops/` + `mission-control/`), explicit `pre_revenue_blockers[]` vs. `TEMPTATION` flagging (Pre-Revenue Cutline), human DRI for legal/compliance, `M1` manual-first flag, and deterministic Windows `.gdoc` / `.cmd` `%`-escape guards. |

---

## 7. Brutally Honest Weaknesses & Trade-Offs

1. **Managed Core vs. User-Owned Boundary Still Bleeds in Practice.**  
   Sooner or later a developer *will* need to tweak a file inside `managed_core` (e.g., `.github/workflows/move-contract.yml`). The moment they do, my strict `manifest_sha256` / clean-tree gate blocks upgrades until a human either moves the tweak into a hook/extension point or forks the file out of `managed_core`. Without a frictionless "eject file to `scaffold_once`" command, teams will either bypass the verifier or abandon upgrades.
2. **Rigid Engine Struggles With Non-Code, Ambiguous Venture Reality.**  
   JSON Schema intake and semver `_migrations` feel crisp for `cli-tool` and `agent-app`, but real physical+digital businesses are messy, iterative, and full of half-formed assumptions. Over-validating a `venture` on Day 1 risks creating **Schema Bureaucracy** — just a cleaner Python version of `spec-kit`/`BMAD` theater.
3. **No Magic Solution for Cross-Repo Refactoring.**  
   Scanning `descriptors/*.yaml` gives visibility *without* a Backstage portal tax, but it is **passive discovery, not coordinated execution**. If an API contract or MOVE governance rule changes across 12 repos, this holon can open 12 separate 30-second-skim PRs — it cannot atomically orchestrate their merge order.
4. **Maintaining Template Packs + `_migrations` Is Still Real Engineering Work.**  
   Every breaking pack change requires writing and testing `before`/`after` migration scripts against real fixture repos. If pack authors skip migration tests, `_migrations` rots just like Backstage actions — only with fewer runtime dependencies.
5. **High Upfront Build Cost Relative to a Prompt-Only Skill.**  
   Building `engine/{recon,validator,renderer,upgrader,migrations,budget,verifier}.py` + schemas + fixture tests is substantially heavier than a `SKILL.md` workflow. For the first 2–3 repos it will feel over-engineered; it only pays back once you manage ~5+ active repos/ventures that actually need Day-2 upgrades.
6. **Hard Patch Cap (10 MiB) Shifts Pain to Migration Authors.**  
   Refusing >10 MiB patches prevents `copier` #2954 silent data loss, but it means any big structural refactor *must* be hand-authored as an imperative migration script rather than generated automatically.
7. **Deterministic `AGENTS.md` Line Caps Are a Blunt Proxy for Relevance.**  
   A 140-line `AGENTS.md` full of stale commands passes `verifier.py` while a genuinely useful 210-line guide fails. Line count prevents bloat, not staleness or poor signal-to-noise.
