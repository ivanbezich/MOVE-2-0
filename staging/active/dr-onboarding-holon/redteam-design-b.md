# Red-Team Design B — Adaptive Dual-Deck Progressive Intake Holon

> **Designer:** Red-Team Designer B (`tier-0-public`, read-only architecture design, depth-2 atomic)  
> **Status:** Proposal for Red-Team Bake-Off (`dr-onboarding-holon`)  
> **Architectural Bet:** Recon-first, analyst-before-architect, delta-spec-driven **Adaptive Dual-Deck Progressive Intake Holon** combining `open-gsd/gsd-core` + `github/gh-aw` recon-first mapping, `BMAD` brief-before-build (stripped of persona bloat), `Fission-AI/OpenSpec` delta specs, *Shape Up* fixed-appetite pitches/no-gos, `S-114` Two-Loop (`M1` manual-first → `M2/M3` friction-driven upgrades), and PostHog `Concept → Alpha → Beta → GA` + "fill the gap."  
> **Grounding Baseline:** [ONBOARDING_REFERENCE_LIBRARY.md](../../../docs/reference/ONBOARDING_REFERENCE_LIBRARY.md) (`dr-onboarding-holon-20261229`)

---

## Core Thesis (1 Paragraph)

Day-1 scaffolding is a solved commodity; the real failure surface in a small multi-repo AI+human org is **premature ceremony, stale docs, context bloat, and unbridged code-vs-operations drift**. Instead of pushing heavy Copier/Backstage template machinery on every project, **Design B** treats onboarding as a **stateful, read-only-first reconnaissance and shaping mission** (`"Learn the project"`) that writes minimal, delta-only contracts, enforces a strict `M1` manual-first cutline, and upgrades tooling **only when recorded friction crosses a threshold** (`M2/M3` `UPGRADE_REQUEST`). It adapts smoothly across a **tiny CLI repo**, a **multi-agent software app**, and a **physical+digital revenue-seeking venture** via **one shared kernel + three progressive profile overlays**—never a portal server, never a multi-persona theater troupe.

---

## 1. Holon Boundary & Module Structure

Designed as a lean, harness-agnostic MOVE holon (`holon-onboarding`) with **zero runtime daemon**, **zero portal server** (no Backstage 20–30% tax), and **zero tight coupling to upstream prompt repos** (no `get-shit-done` churn risk).

### Directory Layout (Lean, Deployable)

```text
holon-onboarding/
├── SKILL.md                     # Entry router (<= 120 lines); invokes scripts, never dumps SOPs
├── schemas/
│   ├── onboarding-state.schema.json   # Typed JSON Schema for .move/onboarding.yaml
│   ├── pitch.schema.json              # 5-part Shape Up pitch + appetite + no-gos
│   └── upgrade-request.schema.json    # M2/M3 friction-triggered upgrade contract
├── profiles/                    # Progressive overlays (only ONE loaded per target)
│   ├── tiny.yaml                # Tier A-Mini: CLI/tool/library (1 repo, zero revenue)
│   ├── app.yaml                 # Tier A-Full: multi-agent / multi-repo software app
│   └── venture.yaml             # Tier B: physical+digital revenue-seeking business
├── scripts/                     # Deterministic stdlib Python — NO prose-only enforcement
│   ├── recon_scan.py            # Read-only brownfield/greenfield fact collector (bounded JSON output)
│   ├── intake_validate.py       # Pure JSON Schema + path + secret + tier validator (fail-closed)
│   ├── apply_overlay.py         # Managed-zone writer with pre-flight size/diff & .rej hard-fail
│   ├── delta_archive.py         # OpenSpec-style ADDED/MODIFIED/REMOVED merger + staleness hash
│   ├── guard_platform.py        # Windows .gdoc stub / .cmd shim / symlink / SSH-path guard
│   └── budget_check.py          # Context-line budget (<=150 lines) + sub-agent/token spend cap
└── templates/
    ├── root-AGENTS.md.tmpl      # Strictly <= 120 lines, non-inferable boundaries/commands only
    ├── brief.md.tmpl            # Analyst-before-architect 1-page reality brief (BMAD-lite)
    ├── pitch.md.tmpl            # Shape Up 5-part pitch + Pre-Revenue Cutline (venture only)
    └── dual-deck.md.tmpl        # Operations (SOP/outcome) <-> Mission Control (tool) table
```

### Explicit Boundary (What Is IN vs. OUT)

| IN Scope (Owned by `holon-onboarding`) | OUT of Scope (Explicitly Rejected / Delegated) |
| :--- | :--- |
| Read-only `"Learn the project"` recon & gap brief | Running a persistent web portal (Backstage) |
| Progressive intake + typed `.move/onboarding.yaml` state | Full BMAD persona suite (10+ role-playing agents) |
| Ownership-zone partitioning (`managed` vs `user_owned`) | Mutating lockfiles/deps (`uv add`, `poetry add`, `npm`) |
| Dual-Deck scaffold (`Operations` ↔ `Mission Control`) | Provisioning paid SaaS, custom websites, or cloud infra at `M1` |
| Delta-spec lifecycle (`ADDED`/`MODIFIED`/`REMOVED`) | Cross-workspace `profile/` merging or `tier-1` data centralization |
| Deterministic guards (`.rej`, `AGENTS.md` lines, `.gdoc`, caps) | Replacing `cap-galileo` (research), `cap-scriba` (Git SoT), or CI |

### What Gets Written Into an Onboarded Target

```text
<target-project>/
├── AGENTS.md                    # [USER_OWNED after seed] <= 150 lines, non-inferable only
├── .move/
│   ├── onboarding.yaml          # [MANAGED] machine-owned state (profile, maturity, recon hash, DRI)
│   ├── brief.md                 # [USER_OWNED] 1-page reality brief (greenfield or brownfield)
│   ├── dual-deck.md             # [USER_OWNED] Operations <-> Mission Control contract (app/venture)
│   ├── parking-lot.md           # [USER_OWNED] side-capture for tangential ideas (never auto-executed)
│   └── deltas/                  # [OPEN-SPEC] active ADDED/MODIFIED/REMOVED delta files
│       └── archive/             # Merged & dated history (never loaded by default)
└── docs/                        # On-demand indexed SOPs/specs (never auto-loaded at root)
```

> **Integration with existing MOVE baseline:** Sync-Tower's `WorkspaceService._descriptor_roots()` discovers onboarded projects via a tiny emitted descriptor (`workspaces/descriptors/<slug>.yaml` for `tier-0`, or private descriptor root for `tier-1`)—zero portal database required.

---

## 2. Intake & Entry Flow

### Universal Phase 0 — Recon-First `"Learn the project"` Mission (Always Read-Only)

Adapted from `SapienXai/AgentOS`, `open-gsd/gsd-core` (`--fast` / `--focus`), and `github/gh-aw` (`repo-factory.md`).

Before asking the human a **single question** and before unlocking **any write tool**, the holon runs `scripts/recon_scan.py` in **read-only mode**:

1. **Detect target state:**
   - **Greenfield:** Empty dir / init-only repo / blank Drive folder → skip codebase mapping, collect 1-shot **Analyst Reality Brief** (`brief.md`) before any architecture.
   - **Brownfield:** Existing files/Git history/docs/Drive tree → extract deterministic facts: languages, entrypoints, package managers, test/smoke commands, existing `AGENTS.md`/`README.md`, CI config, `.git` hygiene, dirty status, oversized blobs (`>= 100 MB`), stale docs (>90 days without edit), and Drive `.gdoc` stubs.
2. **Hard read-only ceiling:** Recon emits a **<= 150-line JSON/Markdown summary** saved to disk (`.move/recon-snapshot.json` or scratch). Raw directory trees and large files are **never** dumped into the LLM context window.
3. **Zero Redundant Questions Rule:** Every field inferred with high confidence from recon is **pre-filled and marked `inferred`**—the human only sees **unresolved gaps** (typically 2–5 questions max, never a 30-field wizard).
4. **Analyst-Before-Architect Gate (BMAD-lite, zero persona bloat):** For `app` and `venture` profiles, the agent **must** output a 1-page `brief.md` summarizing *verified current state, user/customer reality, known landmines, and open unknowns*—and stop for a **30-second human confirm** before generating architecture, pitches, or code scaffolds.

### Exact Progressive Profile Branching

| Signal from Recon + 1-Question Fork | Selected Profile | Questions Asked (Max) | Artifacts Emitted on Day 1 | Ceremony Level |
| :--- | :--- | :--- | :--- | :--- |
| Single repo/tool, no revenue, no external customers, 1 maintainer | **`tiny`** (`Tier A-Mini`) | **0–2** (smoke cmd, owner) | `.move/onboarding.yaml`, `AGENTS.md` (<= 80 lines), optional 1-delta file | **Express** (1 turn, zero pitches, zero Dual-Deck overhead) |
| Multi-module/multi-repo software, APIs, UI, or multi-agent runtime | **`app`** (`Tier A-Full`) | **3–5** (maturity, appetite, No-Gos, repo links, privacy tier) | Above + `brief.md`, `pitch.md` (Shape Up 5-part), `dual-deck.md`, `deltas/`, runtime smoke command | **Bounded** (1 confirm gate, delta-only specs, explicit cross-repo link list) |
| Physical + digital revenue-seeking business, customers, vendors, legal/money | **`venture`** (`Tier B`) | **5–8** (adds legal/compliance blockers, Pre-Revenue Cutline, Drive/Sheets refs, DRI per pillar) | Above + **Pre-Revenue Cutline table** (Blockers vs Temptations), Pillar DRIs, `M1` manual SOP links, compliance hold gates | **Governed** (hard blocker gate + optional `cap-parallel-teamwork` council *only* before irreversible spend/legal commitment) |

> **Upgrade-in-place (no re-onboarding):** A `tiny` CLI repo that grows into an `app` or a `venture` simply runs `holon-onboarding upgrade-profile --to app` — appending only the *delta* fields (`brief.md`, `pitch.md`, `dual-deck.md`) while keeping `AGENTS.md` and existing user files untouched.

### Greenfield vs. Brownfield Handling

- **Greenfield:** Recon skips code scanning → runs 5-part Shape Up Pitch (`Problem`, `Appetite`, `Rough Solution`, `Rabbit Holes`, `No-Gos`) + `Concept` maturity tag → creates minimal `M1` shell (`AGENTS.md`, `onboarding.yaml`, `parking-lot.md`, 1 smoke test) → **stops**. Zero premature microservices, SaaS, or boilerplate.
- **Brownfield:** Recon maps *only* the entrypoints and the active slice (`--focus <subdir>` for large monorepos) → **never** forces full-repo reverse-engineering like `spec-kit` → writes `brief.md` flagging "zombie docs" and missing smoke tests → captures *only* the requested change as `.move/deltas/<change-id>.md` (`ADDED`/`MODIFIED`/`REMOVED`) → unlocks safe targeted edits immediately.

---

## 3. Dual-Deck & Lifecycle Contract

### Fractal Dual-Deck: How `Operations` and `Mission Control` Connect

Every `app` and `venture` project maintains a single concise table in `.move/dual-deck.md` (no separate portal!):

| Pillar / Flow | Upper Deck — `Operations` (Outcome & SOP) | Lower Deck — `Mission Control` (Supporting Tool) | DRI | Maturity | Trigger to Upgrade (`M1 → M2/M3`) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Example: *Intake / Lead* | Customer emails/WhatsApps inquiry → logged & replied <24h (`SOP-01`) | `M1`: Shared Google Sheet + Calendar reminder | Human DRI | `Alpha` | >10 inquiries/wk OR missed SLA 2x |
| Example: *Build / Release* | PR passes smoke check + 30s skim → merged (`SOP-02`) | `M1`: Local CLI + GitHub PR check | Repo DRI | `Beta` | Manual steps fail 2x OR >3 repos |

- **No orphan tools:** A `Mission Control` tool/script/automation **cannot** be built unless it maps to an existing `Operations` pillar and outcome.
- **No invisible ops:** An `Operations` pillar **cannot** remain undocumented prose forever—it declares either a manual `M1` tool (Sheet, Checklist, Drive Doc) or a thin software adapter.
- **Physical + Digital Bridge:** For `venture` profiles, Upper Deck SOPs reference non-Git reality directly (Drive Doc IDs via `gdocs readonly read`, vendor phone/email procedures, physical inspection checklists, legal permits), while Lower Deck tracks Git/code/automation—explicitly closing Reference Library Blind Spot #2 without forcing non-technical ops into Git Markdown bloat.

### Two-Loop Separation: `M1` Manual-First vs. `M2/M3` Friction-Driven Upgrades

| Loop | Maturity Alignment (PostHog) | Allowed Work | Forbidden Work (Hard Gate) |
| :--- | :--- | :--- | :--- |
| **Loop 1 (`M1` Baseline)** | `Concept` → `Alpha` | Manual checklists, spreadsheets, Drive docs, 1-file scripts, descriptor + `AGENTS.md`, Pre-Revenue Blockers (legal, safety, banking, licensing) | Custom web portals, paid SaaS/PMS, multi-service automation, premature branding sites (**Pre-Revenue Temptations**) |
| **Loop 2 (`M2` Assist → `M3` Automate)** | `Beta` → `GA` | Triggered **only** by a committed `UPGRADE_REQUEST` (matching `upgrade-request.schema.json`) citing **concrete empirical friction**: *(a)* manual step failed ≥2×, *(b)* ≥2 hr/wk recurring toil, or *(c)* hard safety/compliance risk | Speculative refactors without measured friction or without an explicit Shape Up `Appetite` |

### Shape Up Rhythm + PostHog Maturity Vocabulary

- **`Concept`:** Validation/brief only; zero build capacity committed. Continuous lightweight tracking allowed.
- **`Alpha`:** Fixed-appetite bet (`1–2` sessions or `1–2` weeks), hand-picked test, strict `No-Gos` + **Circuit Breaker** (unfinished bets do not silently roll over—they cool down and must be re-pitched).
- **`Beta`:** Opt-in real users/customers, active feedback loop, `M2` automation allowed if justified by `UPGRADE_REQUEST`.
- **`GA`:** Docs verified, DRIs named, operational SLA/pricing (for `venture`), runtime smoke check automated, cool-down scheduled.

### Day-2 Drift & Stale Doc Handling ("Fill the Gap" + Recon Hash)

1. **Managed vs. User-Owned Partition:**
   - **Managed (`M`):** `.move/onboarding.yaml` (schema keys + recon timestamp + managed checksums) and `holon-onboarding` hooks. Updated **only** via `apply_overlay.py` (pre-flight size check, atomic write, `.rej` hard-fail).
   - **User-Owned (`U`):** `AGENTS.md` (after Day-1 seed), `brief.md`, `pitch.md`, `dual-deck.md`, `docs/`, code, lockfiles. **Never silently overwritten** by Day-2 holon updates.
2. **PostHog "Fill the Gap" + GitLab "MR-on-Sight":** Any human or agent hitting a broken command, wrong path, or stale SOP during work edits that exact line **immediately in the same PR/session**—no separate "doc sprint" ticket.
3. **Deterministic Staleness Trigger:** `recon_scan.py` computes a lightweight hash of entrypoints, CI files, and dependency manifests. On session start, if `current_hash != onboarding.yaml:recon_hash`, it prints **one 2-line drift alert** (`"3 files/entrypoints changed since last brief — run delta refresh?"`). It **never** silently regenerates `AGENTS.md` (avoiding the Gloaguen et al. auto-`/init` penalty).
4. **Zombie-Doc Pruning:** During Shape Up cool-downs (or `GA` review), docs untouched >90 days with zero incoming links from `AGENTS.md` or `dual-deck.md` are flagged for deletion/archiving—subtract, don't append.

---

## 4. Context & Review Budget

### Root `AGENTS.md` Hard Budget

Grounded in the ETH Zurich / Gloaguen et al. finding that bloated/auto-generated context files *reduce* success and inflate inference cost by **>20%**:

- **Hard line ceiling:** `tiny` ≤ **80 lines** | `app` ≤ **120 lines** | `venture` ≤ **150 lines** (absolute repo ceiling **200 lines**, enforced by `scripts/budget_check.py`).
- **Allowed contents ONLY (non-inferable facts):** exact build/test/smoke commands, hard safety/tier/secret boundaries, canonical DRI pointers, and conditional links to `docs/` or `.move/`.
- **Explicitly banned from root `AGENTS.md`:** codebase tutorials, directory trees the agent can `ls`, duplicated API docs, persona scripts, and auto-generated `/init` summaries.

### `OpenSpec` Delta Discipline

- No full-spec rewrites for bounded edits.
- Each change lives in `.move/deltas/<YYYY-MM-DD>-<slug>.md` with **only three sections**: `ADDED`, `MODIFIED`, `REMOVED` (plus a 1-line **Runtime Smoke Proof** command).
- On completion/merge, `scripts/delta_archive.py` merges the delta into the referenced canonical doc/brief, moves the delta file to `.move/deltas/archive/`, and updates `recon_hash`—keeping active context minimal.

### Human 30-Second Skim Bound (Anti-PR-Flood)

Adapted from `github/gh-aw` review-flood mitigation:

- Every onboarding PR, delta change, or `UPGRADE_REQUEST` opens with a **5-line Skim Card** (max **120 words**):
  1. **What changed** (1 sentence)
  2. **Why / Friction cited** (1 sentence)
  3. **Files touched & diff size** (target: **≤ 150 changed lines**, **≤ 5 files**)
  4. **No-Gos respected** (yes/no + note)
  5. **Runtime smoke output** (exact command + pass/fail line)
- Any agent-generated onboarding/bootstrap PR exceeding **300 changed lines** (excluding lockfiles/generated data) or **5 files** is **automatically blocked by `budget_check.py`** and must be split or explicitly overridden by a human.

### Side-Capture Parking Lot (`.move/parking-lot.md`)

- Tangential ideas, "nice-to-have" automations, Pre-Revenue Temptations, and out-of-scope refactors discovered mid-onboarding are appended as **1-line bullets** to `.move/parking-lot.md` (`[YYYY-MM-DD] <idea> — why deferred`).
- **Hard rule:** Agents **never** auto-execute items from `parking-lot.md`. They are reviewed *only* at the next Shape Up Betting Table / Cool-Down.

---

## 5. Privacy, Security & Compute Governance

### `tier-0` / `tier-1` Isolation & One-Workspace Rule

- Every `.move/onboarding.yaml` declares an immutable `privacy_tier`: `tier-0-public` | `tier-1-personal-private` | `tier-1-business-private`.
- **Zero cross-tier leakage:** `recon_scan.py` and `intake_validate.py` reject symlinks, relative `../` escapes, and cross-workspace `profile/` references before any agent reads files.
- **Secret hygiene (`tier-2`):** Onboarding manifests store `${VAR_NAME}` placeholders only. `intake_validate.py` runs regex/pattern scans for `.env`, `*.pem`, `*.key`, `credentials.json`, and raw tokens—blocking commit/staging on hit.
- **`tier-1` endpoint ban:** `tier-1-*` targets are routed strictly to local/ZDR endpoints (`local-ollama` or authorized primary harness); free/logging endpoints and third-party public burst nodes are rejected by config.

### Deterministic Checks Over Markdown Prose

Per Reference Library Section 5 #3 (`ai-operating-system` warning: temp dirs ≠ OS sandbox; Markdown ≠ guardrail):

| Guardrail | Prose-Only (Banned as Sole Control) | Deterministic Enforcement (Required) |
| :--- | :--- | :--- |
| Root `AGENTS.md` size | "Keep it short" | `budget_check.py` fails non-zero if `lines > cap` |
| Read-only recon phase | "Don't edit during recon" | `recon_scan.py` uses read-only FS calls + emits JSON; write scripts require `--confirmed` flag |
| Host path / SSH escape | "Don't read `~/.ssh`" | `guard_platform.py` rejects paths outside `<target_root>` and blocks `.ssh`, `.gnupg`, `.aws`, `.env*` |
| Large patch / `.rej` trap | "Be careful with merges" | `apply_overlay.py` pre-flights patch byte size (`>= 10 MB` abort), scans for `.rej`, exits non-zero |
| Windows Drive / `.cmd` traps | "Use gdrive CLI" | `guard_platform.py` intercepts `*.gdoc` / `*.gsheet` stub reads (instructing `gdrive readonly ls` + `gdocs readonly read`) and escapes `%` in Windows `.cmd` invocations |
| Static-pass / runtime-fail | "Test your changes" | `delta_archive.py` refuses to archive a delta without a recorded exit-`0` runtime smoke receipt |

> **Honest OS-sandbox caveat:** Scripts + path guards block cooperative agent mistakes inside the holon, **not** a compromised arbitrary shell execution on the host OS. High-risk untrusted brownfield repos require an external container/VM or read-only OS user account—this holon declares that boundary explicitly instead of pretending a temp folder is a sandbox.

### Local / Free / Paid Compute Caps

Inspired by `github/gh-aw` (AIC/run, AIC/day) and MOVE's local-first routing:

| Operation | Default Tier | Hard Cap per Onboarding Run | Escalation Gate |
| :--- | :--- | :--- | :--- |
| Deterministic recon, schema check, `.rej` scan, Windows guard | **Zero-LLM (stdlib Python)** | `0` tokens / `0` credits | N/A |
| Brownfield doc compression, log/file summary, initial draft `brief.md` | **Local (`local-ollama`, `qwen3:4b`) / Free** | `1` pass per file, chunked `<= 16 KB` (slicer first) | Fallback to paid *only* if local offline/OOM |
| Architecture/venture synthesis, `pitch.md`, `dual-deck.md` | **Primary harness / Paid** | Max **2 parallel sub-agents** (zero GSD-style waves), **1 recon + 1 synthesis** pass | Human approval + 1-line `cost_justification` |
| Tier B Council review (`cap-parallel-teamwork`) | **Conditional Paid** | **OFF by default**; max 1 run before irreversible legal/capital spend | Explicit human toggle |

---

## 6. How Design B Explicitly Solves All 6 Mandatory Failure Modes

| # | Mandatory Failure Mode (Ref Library §5) | Design B Mechanism | Residual Risk |
| :--- | :--- | :--- | :--- |
| **1** | **Silent Large-Patch Overwrite & `.rej` Neglect** (`copier` #2954) | Design B **does not** use blind whole-repo 3-way template patching. `apply_overlay.py` writes **only** inside `.move/onboarding.yaml` (and Day-1 seed of `user_owned` files, never overwritten), pre-flights diff/byte size (hard abort `>= 10 MB`), checks for any `*.rej` files recursively, and **exits non-zero** with an explicit failure receipt. Native lockfiles/deps are strictly excluded from managed paths. | If a future contributor manually forces a third-party `copier` update on top of the repo, the `.rej` scanner catches remnants at verification time, but cannot undo an unguarded external `git apply`. |
| **2** | **Context-Bloat Degradation & Token Burn** (Gloaguen et al. / `GSD`) | Root `AGENTS.md` is hard-capped by `budget_check.py` (`80`/`120`/`150` lines, non-inferable only). Recon dumps compressed JSON to disk (`<= 150` lines summary) instead of raw trees. Sub-agents are capped at **max 2**, never recursive waves. Local/zero-LLM scripts handle scanning & validation. | Users can still bloat `docs/` over time; requires cool-down pruning (90-day stale check) to keep on-demand reads clean. |
| **3** | **Host Sandbox Escape & Prose-Only Guardrail Bypass** (`ai-operating-system`) | Every hard boundary (path containment, secret regex, `.env`/`.ssh` block, read-only recon default, tier routing, `.gdoc`/`.cmd` guard) is enforced in **deterministic Python scripts** returning non-zero exit codes—not Markdown bullets. Explicitly warns that OS-level isolation for untrusted code requires an external container/VM. | A rogue agent with raw `run_command` access in an uncontainerized host can still bypass Python wrapper scripts unless harness-level tool permissions / OS sandbox are also enabled. |
| **4** | **Static-Pass / Runtime-Fail & PR Flood** (`gh-aw` / `OpenSpec`) | `delta_archive.py` **refuses** to archive any delta without a fresh exit-`0` **runtime smoke command receipt** (not just lint/compile). Every PR/delta requires a **<= 120-word 5-line Skim Card** and is hard-capped at `<= 300` changed lines / `<= 5` files before reviewer handoff. | Poorly written smoke tests can still give false confidence (the "shallow test" problem); human 30-second skim catches scope issues but not subtle business-logic bugs. |
| **5** | **Brownfield Legacy Stall & Doc Rot** (`spec-kit` / GitLab) | Recon-first (`recon_scan.py --focus`) maps only the active slice and never demands full-repo reverse-engineering before a 20-minute fix. Living docs update via **OpenSpec deltas** + PostHog **"fill the gap"** on contact. `recon_hash` drift alerts flag stale briefs without auto-regenerating bloated root files. 90-day unlinked docs are flagged for deletion. | If team members habitually ignore the 2-line drift alert, `brief.md` will still rot until the next cool-down audit. |
| **6** | **Business-Venture Dependency & Tooling Traps** (Shape Up / `S-114`) | `venture` profile explicitly splits **True Pre-Revenue Blockers** (legal, permits, safety, banking, external dependencies) from **Pre-Revenue Temptations** (custom website, paid PMS, premature automation). External dependencies are tracked as explicit **Hold Gates** in `dual-deck.md` (bypassing Shape Up's blind spot for external legal waits). `guard_platform.py` deterministically intercepts Windows `.gdoc` stub reads and `.cmd` bare `%` traps; local Ollama fallback handles RAM/offline limits cleanly. | Cannot automate human legal judgment or vendor negotiations—only surfaces them as explicit gates and prevents building software while blocked. |

---

## 7. Weaknesses & Trade-Offs of Design B (Brutally Honest)

Every architectural bet pays a tax. Here is exactly where **Design B** is weak, fragile, or worse than alternatives:

1. **No True Multi-Repo Fleet Upgrade Engine (Where `copier` / Designer A Wins):**  
   Because Design B avoids `copier`-style 3-way template sync and treats user files as `user_owned` after Day-1 seed, updating a **shared CI workflow or standard config across 20 identical repos** is *harder* and more manual than a clean manifest + 3-way template engine. It optimizes for **heterogeneous repos and real ventures**, not a uniform microservice fleet.
2. **Relies on Human/Agent Discipline for "Fill the Gap" & Skim Honesty:**  
   Unlike a strict GitLab DRI board or CI-enforced OpenAPI contract, "fill the gap" and the 30-second Skim Card decay under deadline pressure. If the human rubber-stamps `brief.md` during a rushed session, **analyst-before-architect executes a flawed brief efficiently** (same core risk as `spec-kit`, just smaller).
3. **Brownfield Cross-Repo Dependency Blind Spot Remains Partially Unsolved:**  
   Design B records explicit cross-repo link pointers in `onboarding.yaml` / `dual-deck.md` (better than `OpenSpec` alone), **but** has no automated cross-repo graph, breaking-change propagation, or coordinated release engine. Beyond ~5–8 tightly coupled repos, manual link maintenance will drift.
4. **Adaptive Branching Adds Slight Cognitive Overhead at Profile Boundaries:**  
   Three profiles (`tiny` / `app` / `venture`) are far leaner than BMAD or Backstage, yet borderline projects (e.g., an internal automation tool that later handles customer billing) still trigger a judgment call—*is this `app` or `venture`?*—and risk either over-ceremony or missed compliance blockers.
5. **Local-First Recon Quality Floor & Windows Quirk Maintenance:**  
   Routing brownfield doc compression to small local models (`qwen3:4b`) saves paid credits but **misses subtle architectural nuances** compared to frontier models, occasionally forcing a human correction pass on `brief.md`. Meanwhile, maintaining `guard_platform.py` for Windows/Drive/shell quirks is ongoing maintenance tax (even if small).
6. **Non-Deterministic "Learning" Feel vs. Push-Button Determinism:**  
   Because Design B leads with an adaptive recon + human-confirmed `brief.md` rather than a pure 1-command static file generator, it feels **slower by 1–2 turns** on brand-new boilerplate repos where the developer already knows the exact template they want.

### Bottom-Line Verdict (When to Pick Design B vs. Hybridize)

- **Pick Design B outright** if the org primarily onboards **diverse brownfield repos, AI/agent apps, and physical+digital ventures** where avoiding bloat, doc rot, and premature software matters more than uniform fleet scaffolding.
- **Hybridize with Designer A** if you *also* expect **10+ near-identical software repos**: keep Design B's recon-first intake, `brief.md`, `OpenSpec` deltas, `Dual-Deck`, `M1/M2/M3`, and deterministic guards—and plug in a narrow, **opt-in `copier`-style Managed Core** *solely* for the `app` profile's standard CI/config dotfiles.
