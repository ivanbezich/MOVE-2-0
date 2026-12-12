---
corestream_state:
  item_id: "M05-capability-realignment-and-docs"
  phase: "EVOLVE"
  subsystem: "COREpurify"
  gate_status: "CLOSED"
  privacy_tier: "tier-0-public"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_M05-capability-realignment-and-docs.md"
  builder_session_id: "3ea45b0b-796c-40b7-b85a-e185ea67de41"
  reviewer_session_id: "c48cd2fb-97d6-4a18-84da-b9693e68e967"
---

# Gate-2 Execution Blueprint — `M05-capability-realignment-and-docs`

- **Source:** Inline Gate-1 Concept Brief (`INLINE-capability-realignment-and-docs`, Gate 1 Cleared) + GALILEO & Solution Architect GitHub Ops Evaluation
- **Target Repo & Mode:** `C:\src\move\` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency)
- **Privacy Tier & Plane:** `tier-0-public` | `personal`
- **Compute Route:** `R0` (deterministic `verify_move_contracts.py --strict`, YAML/frontmatter checks, `git` checks) + isolated Phase-3 worktree (`core-render-worktree`)
- **Phase-3 Builder Agent (`COREpump`):** Antigravity Pro IDE (fresh Phase-3 session, distinct from Organizer and Reviewer)
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per `DEC-06`):** Fresh AGY Reviewer / Hermes Reconciler (strictly `builder_session_id != reviewer_session_id`)

---

## 1. MVP Cutline

### IN Scope
1. **Capability Realignment (`capabilities/skills/` + `capabilities/registry.yaml`):**
   - Separate C.O.R.E. engine states from capability responsibilities:
     - **Add `product-manager` (`cap-product-manager`):** On-demand for ventures/products/multi-feature builds (PRDs, functional specs, acceptance criteria: *what & why*).
     - **Formalize `systems-analyst` (`cap-systems-analyst`):** Standalone capability decoupled from `core-organize-analyze` (technical requirements, I/O contracts, dependencies, `LAW-06` tier/plane, asset reuse scan); update `core-organize-analyze` to invoke/reference `systems-analyst`.
     - **Add `technical-writer` (`cap-technical-writer`):** Canonical internal/repo documentation authoring (`README.md`, architecture guides, Diátaxis reference manuals).
     - **Refactor `SCRIBA` (`cap-scriba`, replacing `cap-notion-post-commit-sync`):** Owns Git/GitHub Ops (`gh` CLI, PRs, `DEC-06` review enforcement, branch protection, `.github/workflows` CI, `vX.Y.Z` tags/releases, `LAW-05` `private-vault` ban), truth-checking against Git SoT, `scriba-folio-ready` certification, and generic projection deltas—removing hardcoded Notion DB coupling and long-form doc authoring.
     - **Update `session-closeout-sync`:** Keep `EVOLVE` continuity/receipts + local commits; delegate remote `push`/PR/release to `scriba`; align default branch reference to `main`.
     - **Expand `FOLIO` (`cap-folio`):** Absorb DevRel (developer tutorials, quickstarts, architectural overviews) alongside `tier-0-public` outward bundles, with explicit split trigger if public SDKs/APIs launch later.
2. **`R0` & GitHub Substrate:**
   - Extend `scripts/verify_move_contracts.py` to scan `github_pat_`, `gho_`, `ghs_`, `ghr_`, embedded remote URL credentials (`https://[^@]+@github\.com`), and forbid any configured git remote on `mode: private-vault` repos.
   - Add `.github/workflows/move-contracts.yml` (runs `verify_move_contracts.py --strict` on PR/push) and `.github/pull_request_template.md` (`DEC-06` + `R0` checklist).
3. **Canonical MOVE 2.0 Documentation Unification:**
   - Synthesize archived drafts (`C:\src\move-archive\move-2.0\C05..C08`, `PROJECT_ROADMAP.md`, `MIGRATION_HANDOFF_PACKAGE.md`) with active `C:\src\move\` records (`AGENTS.md`, `manifest.yaml`, `governance/*.md`, `docs/architecture/CORE_COREstream_Engine_Whitepaper.md`, `templates/g4b/`, `capabilities/registry.yaml`) into a canonical root `README.md` and `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md`.

### OUT of Scope
- Implementing external presentation/memory adapters (Notion, Linear, Obsidian, Karpathy memory) — only generic projection boundaries are defined here.
- Installing `gh` CLI globally, creating a live GitHub remote, or changing `C:\src\move\`'s local `master` branch to `main` (those remain separate HITL-gated operational actions once `origin` is ready).
- Modifying `C:\src\users\ivan-bezich\profile\` or introducing any `personal-intelligence` dependency / `tier-1-personal-private` data into `C:\src\move\`.

---

## 2. Exact File Touchlist

| Action | Target Path | Responsibility |
| :--- | :--- | :--- |
| `[CREATE]` | `C:\src\move\capabilities\skills\product-manager\SKILL.md` | Define `cap-product-manager` (on-demand for ventures/products: PRDs, user journeys, functional specs, acceptance criteria; clear boundary vs `davinci` & `systems-analyst`). |
| `[CREATE]` | `C:\src\move\capabilities\skills\systems-analyst\SKILL.md` | Formalize `cap-systems-analyst` (requirements, I/O contracts, dependencies, `LAW-06` privacy/plane classification, anti-recursion asset reuse scan). |
| `[EDIT]` | `C:\src\move\capabilities\skills\core-organize-analyze\SKILL.md` | Reference/invoke `systems-analyst` for Station 1 (`COREpulse` `ANALYZE`) instead of locking the role solely inside `COREpulse`. |
| `[CREATE]` | `C:\src\move\capabilities\skills\technical-writer\SKILL.md` | Define `cap-technical-writer` (canonical repo/system docs, `README.md`, Diátaxis reference/how-to manuals; hands off to `scriba` for truth-check/cert). |
| `[CREATE]` | `C:\src\move\capabilities\skills\scriba\SKILL.md` | Define refactored `cap-scriba` (Git/GitHub Ops, `gh` CLI guardrails, PR/`DEC-06` checks, CI, tags/releases, `LAW-05` `private-vault` ban, Git SoT truth-check, `scriba-folio-ready` cert, generic projection deltas; zero hardcoded Notion DB logic or long-form authoring). |
| `[DELETE]` | `C:\src\move\capabilities\skills\notion-post-commit-sync\SKILL.md` | Retire `notion-post-commit-sync` directory after `scriba` replaces it (update `related_skills` references in `folio`, `hermes-reconcile-sync`, `session-closeout-sync`). |
| `[EDIT]` | `C:\src\move\capabilities\skills\session-closeout-sync\SKILL.md` | Keep `EVOLVE` continuity/receipts/local commits; delegate remote `push`/PR/release to `scriba`; update `related_skills` (`scriba`) and default branch (`main`). |
| `[EDIT]` | `C:\src\move\capabilities\skills\hermes-reconcile-sync\SKILL.md` | Update `related_skills` / references from `notion-post-commit-sync` to `scriba`. |
| `[EDIT]` | `C:\src\move\capabilities\skills\folio\SKILL.md` | Expand to absorb DevRel (developer tutorials, quickstarts, architectural overviews) with explicit split trigger; consume `scriba` certs & release tags; update `related_skills` to `scriba`. |
| `[EDIT]` | `C:\src\move\capabilities\registry.yaml` | Register `cap-product-manager`, `cap-systems-analyst`, `cap-technical-writer`, `cap-scriba`; remove `cap-notion-post-commit-sync`. |
| `[EDIT]` | `C:\src\move\scripts\verify_move_contracts.py` | Add secret regexes (`github_pat_`, `gho_`, `ghs_`, `ghr_`, embedded remote URL creds `https://[^@]+@github\.com`) and fail if any `mode: private-vault` repo has a configured git remote. |
| `[CREATE]` | `C:\src\move\.github\workflows\move-contracts.yml` | GitHub Actions workflow running `python scripts/verify_move_contracts.py --root . --strict` on PR/push (`tier-0-public` only, zero secrets). |
| `[CREATE]` | `C:\src\move\.github\pull_request_template.md` | Standard PR template enforcing `DEC-06` (`builder_session_id` != `reviewer_session_id`), `R0` pass confirmation, and privacy-tier check. |
| `[CREATE]` | `C:\src\move\README.md` | Canonical MOVE 2.0 root entry point: what MOVE 2.0 is, constitutional rules, C.O.R.E. engine vs. capabilities, quickstart, and repo map. |
| `[CREATE]` | `C:\src\move\docs\architecture\MOVE_2_0_SYSTEM_MANUAL.md` | Unified canonical architecture & operations manual reconciling `C05`–`C08`, `CORE_COREstream_Engine_Whitepaper.md`, `governance/*.md`, `templates/g4b/`, and `capabilities/registry.yaml`. |

---

## 3. Data Contracts & Interfaces

1. **Skill Frontmatter & Registry Contract:**
   - Every new/refactored `SKILL.md` must include `name`, `capability_id`, `version`, `privacy_tier: tier-0-public`, and `dependencies: "zero personal-intelligence dependency"`, and match `capabilities/registry.yaml`.
2. **Engine vs. Capability Separation:**
   - C.O.R.E. (`CONCEIVE` → `ORGANIZE` → `RENDER` → `EVOLVE`) defines lifecycle states and gates.
   - Capabilities (`product-manager`, `systems-analyst`, `galileo`, `solution-architect`, `technical-writer`, `scriba`, `folio`) define role responsibilities invoked across states.
3. **Author → Certifier → Publisher Chain:**
   - `technical-writer` authors canonical internal docs → `scriba` verifies against Git SoT, stamps `scriba-folio-ready`, manages GitHub PR/release/projection deltas → `folio` produces outward `tier-0-public` bundles + DevRel tutorials under Tier-0 leak check + Human Publish Gate.
4. **`R0` Secret & `private-vault` Contract (`verify_move_contracts.py`):**
   - Must detect `ghp_`, `github_pat_`, `gho_`, `ghs_`, `ghr_`, and `https://[^@]+@github\.com` in tracked/workspace files, and fail if `manifest.yaml` has `mode: private-vault` with a non-empty `git remote`.

---

## 4. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. **MOVE Common Contract Gate (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict
   ```
2. **Registry & Skill Parity Check:**
   ```powershell
   rg -n "cap-product-manager|cap-systems-analyst|cap-technical-writer|cap-scriba" "C:\src\move\capabilities\registry.yaml"
   rg -n "notion-post-commit-sync" "C:\src\move\capabilities"  # must return 0 matches
   ```
3. **Extended Secret & `private-vault` Scanner Self-Test (synthetic check in Python, zero committed secrets):**
   ```powershell
   python -c "import re, pathlib; s = pathlib.Path(r'C:\src\move\scripts\verify_move_contracts.py').read_text(); assert all(k in s for k in ['github_pat_', 'gho_', 'ghs_', 'ghr_', 'private-vault']); print('SCANNER_PATTERNS_OK')"
   ```
4. **Canonical Docs Presence & Zero `personal-intelligence` / Tier-1 Leak Check:**
   ```powershell
   Test-Path "C:\src\move\README.md"; Test-Path "C:\src\move\docs\architecture\MOVE_2_0_SYSTEM_MANUAL.md"; Test-Path "C:\src\move\.github\workflows\move-contracts.yml"; Test-Path "C:\src\move\.github\pull_request_template.md"
   ```

---

## 5. `DEC-06` Builder vs. Fresh Reviewer Assignment

- **Phase-3 Builder (`COREpump`):** Fresh Antigravity Pro IDE session in an isolated worktree (`core-render-worktree`). Executes the touchlist, runs all `R0` verification commands, and pauses at Gate 3.
- **Phase-4 Fresh Reviewer (`COREpurify`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`). Independently verifies skill boundaries, `R0` scanner extensions, and canonical docs accuracy against `C05`–`C08` and `registry.yaml` before Gate 4 closeout.
