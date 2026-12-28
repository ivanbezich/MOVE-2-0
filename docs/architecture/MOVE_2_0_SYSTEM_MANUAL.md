---
version: "2.0.0-alpha.1"
status: "Canonical"
privacy_tier: "tier-0-public"
dependencies: "zero personal-intelligence dependency"
---

# MOVE 2.0 — Canonical System & Operations Manual

> **Canonical Git SoT:** `C:\src\move\docs\architecture\MOVE_2_0_SYSTEM_MANUAL.md`  
> **Synthesizes:** `AGENTS.md`, `manifest.yaml`, `governance/*.md`, `docs/architecture/CORE_COREstream_Engine_Whitepaper.md`, `templates/g4b/`, `capabilities/registry.yaml`, and the `C05`–`C08` concept/review foundation.

---

## 1. Purpose & Design Axioms

**MOVE** (*Model for Virtuous Operational Evolution*) is a personal and multi-agent AI operating ecosystem designed to solve three recurring failure modes identified in the `C05`–`C08` foundation:

1. **No Chat-History Reconstruction:** A fresh session must recover what was approved, what remains open, and what may be done next strictly from authorized Git records (`continuity/current-state.yaml`, `continuity/receipts/`, `governance/`, `docs/blueprints/`).
2. **Boundary-Preserving Selective Evolution:** Private context (`tier-1-personal-private`) is never silently imported into shared methods (`tier-0-public`), and capabilities are evaluated and registered one at a time in `capabilities/registry.yaml`.
3. **Readiness ≠ Approval (`LAW-01`):** A completed stage, green `R0` check, or returned report never grants gate approval. Commander sign-off is explicit at Macro-Gates 1–4.

---

## 2. Topology & Data Classification (`LAW-05` & `LAW-06`)

All MOVE 2.0 repositories live as **independent sibling repositories** under `<SRC_ROOT>` (`C:\src\` on Windows; `~/src/` on Unix) with **zero nested `.git` directories** and **zero `personal-intelligence` dependency**:

- **MOVE Common (`C:\src\move\`):** `tier-0-public` governance, schemas, capabilities, templates, and continuity records.
- **User / Org Workspaces (`C:\src\users\<user>\`, `C:\src\organizations\<org>\`):** Isolated sibling repositories validated against `config/schema/workspace.schema.json`. Strictly **one active workspace per session**.
- **Optional Private Vaults (`mode: private-vault`, e.g., `seed-vault`):** Strictly local-only; **never** configured with a `git remote`, pushed to GitHub, or mirrored externally.

| Tier | Label | Rules |
| :--- | :--- | :--- |
| **Tier 0** | `tier-0-public` | Non-secret MOVE Common governance, schemas, capability contracts, templates, and descriptors. Safe for `C:\src\move\` Git history. |
| **Tier 1 (Personal)** | `tier-1-personal-private` | Personal workspace profiles ("Soul"), continuity decisions, private tasks. **Barred from AutoClaw and free/logging endpoints.** |
| **Tier 1 (Org)** | `tier-1-org-private` | Organization workspace operations, data rooms, mandates, and declarative `acl` (`owners`, `members`, `roles` enforced via OS/Git/Drive). **Barred from AutoClaw and free/logging endpoints; never mounts a principal's private `profile/` Soul.** |
| **Tier 2** | `tier-2-secrets` | API keys, tokens, credentials, `.env` files. **Never stored in Git or `workspace.yaml`.** Use `${VAR_NAME}` placeholders only. |

**Commercial Plane Isolation (`LAW-06`):** `personal` and `domain-advisory` / `opusmorph` planes never mix.

**Shared Substrate, Per-Plane Isolation (`LAW-06` Amendment, M12):** A dedicated `tier-1-org-private` infrastructure workspace (`C:\src\organizations\move-infra\`, informal "Layer 0") may serve both the `ivan-bezich` personal plane and `opusmorph` org plane when credentials, namespaces, and data remain strictly per-plane isolated, zero personal `profile/` Soul is mounted, and external clients are excluded.

### 4-Layer Operating Model & Principal Holon ("Soul") Mount Contract
1. **Layer 1 — Git SoT & Continuity (`continuity/`):** `current-state.yaml`, `items/*.yaml`, `events.jsonl`, `receipts/*.md`, and derived `views/mission-control-snapshot.json`.
2. **Layer 2 — Capabilities & Holons (`capabilities/`):** Role contracts (`cap-davinci`, `cap-galileo`, `cap-scriba`, `cap-folio`, `cap-system-evaluator`, etc.) with `R0` CLI bindings.
3. **Layer 3 — Isolated Workspaces (`workspaces/descriptors/<id>.yaml` -> sibling `C:\src\users\<user>\` or `C:\src\organizations\<org>\`):** Exactly one active descriptor mounted per session. Missing `external_repo_path` = HALT. User workspaces mount the Principal Holon ("Soul") with `profile_write: approval_required`; candidate lessons stage in `workbench/inbox/` via GALILEO's `006` 3-permission boundary (`return_report` -> `file_approved_finding` -> `adopt_as_authoritative`) and never mutate `profile/` autonomously. Organization workspaces (`tier-1-org-private`) mount their own mandate and declarative `acl` without inheriting a principal's Soul.
4. **Layer 4 — Active Harness (`antigravity`, `hermes`, etc.):** Owns model routing and spend controls (`009` / `P-02`).

---

## 3. C.O.R.E. / `COREstream` Lifecycle Engine

**C.O.R.E.** is the 4-phase lifecycle system orchestrated by **`COREstream`** across four depth-2 subsystems (`Max Fractal Depth = 2`; micro-stations never spawn nested C.O.R.E. cycles):

| Phase | Subsystem | Micro-Stations | Gate & Primary Artifact |
| :--- | :--- | :--- | :--- |
| **1. `CONCEIVE`** | `COREspark` | `CLARIFY → SHAPE → FRAME → STABILIZE` | **Gate 1:** Inline Concept Brief or `PROMOTION_BRIEF_<ID>.md` |
| **2. `ORGANIZE`** | `COREpulse` | `ANALYZE → STRUCTURE → BLUEPRINT → VALIDATE` | **Gate 2:** `docs/blueprints/BLUEPRINT_<ID>-<slug>.md` |
| **3. `RENDER`** | `COREpump` | `STAGE → SCAFFOLD → FABRICATE → SMOKE-TEST` | **Gate 3:** Rendered artifacts + green `R0` + `git diff --stat` |
| **4. `EVOLVE`** | `COREpurify` | `INSPECT → REFINE → CERTIFY → HARVEST` | **Gate 4:** Checkpoint Receipt + `CLOSED` state + `harvest-protocol.md` |

### Governance Laws (`LAW-01`–`LAW-06`) & Key Decisions
- **`LAW-01` (Gate Sovereignty):** Macro-Gates 1–4 require explicit Commander sign-off.
- **`LAW-02` (Zero-Trust Inputs):** Verify repo/environment facts directly (`R0`).
- **`LAW-03` (Scope Protection):** Emergent ideas during `RENDER`/`EVOLVE` are routed to `seed-vault` (`seed.py new`), never added to active scope.
- **`LAW-04` (HALT & Anti-Rework):** After 2 consecutive failed fix attempts, `COREpump` halts and emits a `<2K` Handoff Packet.
- **`DEC-06` (Fresh-Context Isolation):** `builder_session_id != reviewer_session_id` is mandatory; `COREpurify` inspects only the Gate-3 artifact and `corestream_state` (never raw builder chat).
- **Proportionality Lanes (`governance/core-lifecycle.md`):** **3 Fast-Track Modes** (**Express** `<= 2` non-contract files, **Hotfix** rollback-first, **Mission Control `DAVINCI Takeover`** with Mandatory Universal Pre-Flight Check-In + sandbox QA + `SCRIBA L2` + Sign-Off Gate → beta `SCRIBA L3`; Operations Takeover deferred) + **Governed** lane (full Gates 1–4 + fresh Independent Implementation Review).
- **`009` & `P-02` (Harness-Owned Model Routing):** The active harness selects models; `config/routing.yaml` is prohibited.

---

## 4. Capability Architecture & Registry (`capabilities/registry.yaml`)

C.O.R.E. defines **lifecycle states**; capabilities define **role responsibilities** invoked across those states:

| Capability | ID | Responsibility |
| :--- | :--- | :--- |
| **`galileo`** | `cap-galileo` | Authorized research & memory stewardship (`return_report`, `file_approved_finding`, `adopt_as_authoritative`) |
| **`davinci`** | `cap-davinci` | Session-bound strategic framing, decision synthesis, Level 1–3 oversight, and `R0` dispatch (`mission_control_transition.py`, `galileo_index.py`, `provision_workspace.py`) without self-approving gates (`LAW-01`); hands off post-acceptance delivery to `Venture VP/PM` |
| **`product-manager`** | `cap-product-manager` | On-demand PRDs, user journeys, functional specs, acceptance criteria (*what & why*) |
| **`systems-analyst`** | `cap-systems-analyst` | Technical requirements, I/O contracts, dependencies, `LAW-06` tier/plane, asset reuse scan |
| **`solution-architect`** | `cap-solution-architect` | Technical architecture, trade-offs, and blueprint specification |
| **`technical-writer`** | `cap-technical-writer` | Canonical internal/repo docs (`README.md`, system manuals, Diátaxis reference/how-to) |
| **`scriba`** | `cap-scriba` | Git/GitHub Ops (`gh` CLI, PRs, `DEC-06` checks, CI, `vX.Y.Z` tags/releases, `LAW-05` `private-vault` ban), Git SoT truth-checking, `scriba-folio-ready` cert, generic projection deltas |
| **`folio`** | `cap-folio` | Outward `tier-0-public` bundles & DevRel tutorials/quickstarts (consumes `scriba`-certified inputs only; explicit split trigger for `cap-devrel` if public SDKs/APIs launch) |
| **`system-evaluator`** | `cap-system-evaluator` | Universal system & org readiness evaluator (5-dimension Before/After Scorecard, `007` Cold-Boot Test, bounded Live Role-Handoff Dry Run, target-specific `R0` checks) |
| **`deployment-operations`** | `cap-deployment-operations` | Post-build app packaging, 1-command local launchers, deploy/auth/tunnel boundaries, and shared-substrate infra runbooks |
| **`ux-ui-engineer`** | `cap-ux-ui-engineer` | General-purpose UX/UI engineering, W3C DTCG design systems, `PRODUCT.md`/`DESIGN.md` memory, closed-loop visual/a11y QA, and post-build handoff to `deployment-operations` |
| **`devops-pod`** | `cap-devops-pod` | Builder-phase Software Delivery / DevOps team coordinator unifying UX/UI, Application Build, post-build `deployment-operations`, and Verification/Release |

**Author → Certifier → Publisher Chain:** `technical-writer` authors canonical docs → `scriba` truth-checks against Git SoT and stamps `scriba-folio-ready` → `folio` produces outward `tier-0-public` bundles and DevRel tutorials under `R0` leak checks and a mandatory Human Publish Gate.

---

## 5. Templates (`templates/g4b/`) & `R0` Verification

- **G4b Blueprint Templates (`templates/g4b/`):** Four MOVE 2.0-aligned templates (`g4b-base.md`, `g4b-digital-pod.md`, `g4b-commercial-pod.md`, `g4b-physical-pod.md`) define the hybrid org layout (`profile/`, `skills/`, `workbench/`, `continuity/`, plus `operations/` and `data-rooms/` for organizations), actor-agnostic seat bindings (`[AI-AUTO]`, `[AI-ASSIST]`, `[HITL-GATE]`), C.O.R.E. Gates 1–4 (`DEC-06`), and the built-in Continuous Learning & Harvest Loop (`governance/harvest-protocol.md`) for organizations, MOVE Common, and all major players (`davinci`, `galileo`, `scriba`, `systems-analyst`, `solution-architect`).
- **Workspace Provisioner (`scripts/provision_workspace.py`):** Deterministic `R0` CLI (`--type user|organization --id <slug> --display-name "<Name>" --workspace <path> [--privacy-tier tier-0-public|tier-1-personal-private|tier-1-org-private] [--owner <id>] [--acl-file <path>] [--register-descriptor] [--dry-run]`; `--dest` alias preserved) that stamps `workspaces/_template/` into sibling workspaces (including `operations/` and `data-rooms/` for organizations), emits `knowledge_index` and optional declarative `acl`, validates against `config/schema/workspace.schema.json`, and runs `verify_move_contracts.py --strict` (tested by `scripts/test_provision_workspace.py`).
- **Adapter-Agnostic Projection Deltas (`config/schema/projection-delta.schema.json`):** JSON Schema defining `scriba` projection deltas (`delta_id`, `source_repo`, `anchored_sha`, `projection_hash`, `privacy_tier`, `target_adapter`, `mode`, `idempotency_key`) for external adapters (`notion`, `linear`, `obsidian`, `karpathy-memory`, `custom`).
- **Mission Control & Continuity Data Plane (`M08`, Layer 1):** Unidirectional `R0` pipeline from Git SoT (`continuity/items/*.yaml`, `continuity/sprints/*.yaml`, `continuity/events.jsonl`, `continuity/current-state.yaml`, `continuity/receipts/*.md`, validated by `config/schema/work-item.schema.json` with optional `sprint_id`, `config/schema/sprint.schema.json`, and `config/schema/continuity-event.schema.json`) → `scripts/compile_mission_control.py` (`--root`, `--format json|md|mermaid|all`, `--verify`) → git-ignored derived views (`continuity/views/mission-control-snapshot.json` conforming to `config/schema/mission-control-snapshot.schema.json`, `board.md`, `roadmap.mmd`) with soft `wip_warnings`. State changes flow through `scripts/mission_control_transition.py` (`claim`, `release`, `transition`), enforcing short-lived leases (`continuity/leases/`), CAS `--expected-version`, `--idempotency-key` replay safety, `DEC-06` (`builder_session_id != reviewer_session_id` on `review -> done`), and `LAW-01` (`gate_approved` requires `--harness human-ivan` or valid `--receipt`).
- **MOVE Maintenance Visualizer (`apps/sync-tower-mvp/`):** Local-first FastAPI BFF (`127.0.0.1:8787`) + React/Vite/TypeScript/Tailwind SPA (`127.0.0.1:5173`, `v1.1.0` Dispatch Outbox) over Mission Control JSON and `continuity/sprints/*.yaml`. Enforces `LAW-01` transitions via `scripts/mission_control_transition.py`, `009`-compliant Outbox + Harness Adapters (`AntigravityAdapter`, `HermesAdapter`, `CliAdapter`), sandboxed read-only draft/diff review (`workbench/`, `docs/blueprints/`, `continuity/receipts/`), and SSE live session + `"Subagents Only"` visibility. **Security boundary:** Loopback-only (`127.0.0.1`) in MVP; any future remote/Cloudflare Tunnel exposure **must** replace loopback `--harness human-ivan` assumptions with real authentication.
- **Deterministic `R0` Gate (`scripts/verify_move_contracts.py`):** Verifies required files, absence of `config/routing.yaml`, zero nested `.git`, zero active `personal-intelligence` references, valid `workspace.schema.json` conformance, secret hygiene (`sk-` including hyphenated keys, `ghp_`, `github_pat_`, `gho_`, `ghs_`, `ghr_`, `https://[^@]+@github\.com`, `AIza`, `AKIA`, `xox*`, private keys), zero remotes on `mode: private-vault` repos, `continuity/` contract integrity (`RECEIPT_*.md` glob, `continuity/items/*.yaml`, `continuity/events.jsonl` monotonic versions, and `DEC-06` `builder_session_id != reviewer_session_id` enforcement on `CLOSED` items), `capabilities/registry.yaml` ↔ `SKILL.md` + `related_skills` parity, zero v0.12 drift tokens in `templates/g4b/`, and `docs/knowledge/galileo-index.json` schema + `tier-0-public` isolation, and Check 11 (`check_ai_bus_contracts`) `ai-bus` schemas + `docs/ai-bus/BUS_AGENTS.md` hygiene.
- **GALILEO Holon v1 & External Google Drive Knowledge Index (`cap-galileo`, `scripts/galileo_index.py`):** Portable Holon v1 contract (`Curator`, `Researcher`, `True Seeker`, `Citation Authority` with sub-modules in `capabilities/skills/galileo/references/`) backed by `config/schema/knowledge-index.schema.json` and `config/schema/citation-packet.schema.json`. Workspace descriptors bind Drive tier folders strictly via `${VAR_NAME}` placeholders (`tier0_public`, `tier1_personal_private`); `gdrive_file` entries require immutable `drive_file_id`, `web_reference` entries require canonical `https://` `url` + `accessed_date` + `verified_excerpt`, and `galileo_index.py` (`validate`, `add-entry`, `set-status`, `query`, `emit-packet`) enforces `tier-0-public` isolation and `folio` `scriba_cert_required: true` handoffs without prose authoring or autonomous writer spawning.
- **Async AI Bus & Universal Intake Port (`scripts/ai_bus.py`, `docs/ai-bus/BUS_AGENTS.md`):** Vendor-neutral asynchronous postal protocol (`009`-compliant, **Layer 4 / Q3** in `governance/inter-agent-protocol.md` `v1.1.0`; distinct from **Q2 `acp_host.py`** and **Layer 1** human channel adapters) connecting external non-MCP AI tools to MOVE 2.0 via pluggable `GDriveTransport` and `LocalTransport` backends. Physically separates `tier-0-public` (`01_AI_Bus/`: one-way projected `AGENTS.md`, `01_Digests/`, immutable `02_Outbox/` envelopes with conflict-free `.claim.yaml` sidecars, and `03_Inbox/`) from `tier-1-personal-private` personal intake folders bound strictly via `${VAR_NAME}` env placeholders (`ai_bus` block in `workspace.schema.json`). Inbound `ingest` is read-only on Drive, runs deterministic `R0` vetting (extension blocklist, 5 MB cap, `tier-2-secrets` scan with immediate temp purge, `ai-bus-envelope.schema.json` / `ai-bus-stamp.schema.json` validation, and `.stamp.yaml.todo` generation for unstamped safe drops), and stages candidates into `<workspace>/workbench/inbox/ai-bus/` (`LAW-01` / `LAW-02`). Harnesses run `ai_bus.py intake-check --allow-unconfigured` at Mission Control wake-up without altering `compile_mission_control.py` determinism.
- **GitHub CI & PR Gate (`.github/`):** `.github/workflows/move-contracts.yml` enforces `verify_move_contracts.py --root . --strict` on push/PR; `.github/pull_request_template.md` enforces `DEC-06` (`builder_session_id != reviewer_session_id`), `R0`, and privacy checks.

## 6. Documentation Operating Model (`OI-documentation-system`)

- **Minimum Gate Floor (always on):** Gate 1 inline concept brief (`PROMOTION_BRIEF_<ID>.md`) → Gate 2 `docs/blueprints/BLUEPRINT_<ID>-<slug>.md` → Gate 3 working artifact + green `R0` (`verify_move_contracts.py --strict`) → Gate 4 `continuity/receipts/RECEIPT_<ID>.md` + `continuity/current-state.yaml` update. Participant specialists (`galileo`, `solution-architect`, `system-evaluator`, `scriba`, etc.) save bounded evidence reports without heavy whitepapers.
- **3 Proportionality Tiers:** Lite (bounded `OI-*`), Standard (subsystem), Venture/Enterprise (full spec). Ivan or any phase may pull a detailed whitepaper/diagram/spec early when needed.
- **Pre-Gate Forward Prompt & Phase-Entry Readiness Pull:** At each gate, davinci asks "Is there anything else we need to produce for the next phase?" At phase start, inputs are verified for readiness; missing inputs kick back at most once automatically per phase. A 2nd kickback or any kickback crossing an already signed-off Gate HALTs (`LAW-04`) and escalates to Lead / Ivan.
- **`BLOCKING_GAP` vs `NON_BLOCKING_DOC` (`LAW-03`):** A `BLOCKING_GAP` (e.g., missing API contract required to build) pauses the phase and escalates as priority pending topic. A `NON_BLOCKING_DOC` (e.g., portfolio writeup) does not pause `RENDER`; queues into the End-of-Cycle / Late-Night Document Production Queue.
- **Ephemeral vs Living System Docs + deterministic R0 staleness:** Ephemeral per-initiative docs (Spark, Ingestion Brief, Blueprint, Smoke Logs, Receipt, Post-Mortem) vs Living System Docs persistent in Git `docs/` (System Manual, Architecture Diagrams, 5 Extended Ecosystem Role Packs). Living Docs tracked in `docs/catalog.yaml` (`owner`, `watched_paths`, `last_verified_sha`) and checked deterministically by `scripts/docs_staleness_checker.py` (report-only, exit 0) at closeout via `session-closeout-sync`. Closeout report shows only: (a) docs created/updated this cycle, (b) docs flagged stale, (c) single link/count to `docs/catalog.yaml`.
- **Unidirectional Git → Platform projection & per-project FOLIO target:** Git `docs/` is always the only editable Source of Truth (prevents Git ↔ Notion split-brain). `public_facing_platform` declared at onboarding in workspace descriptor; if unset when `folio` runs, `folio` asks Ivan once before staging (Human Publish Gate). Outward publishing flows via `projection-delta.schema.json` under `verify_move_contracts.py --strict` + Human Publish Gate. **Red Line 4:** outward publishing / `git push` to shared remotes requires explicit Ivan approval.
- **`cap-docs-staleness-checker` (`scripts/docs_staleness_checker.py`):** Canonical `<150-line` skill wrapping the R0 staleness checker, registered in `capabilities/registry.yaml`. Compatible participants: `hermes`, `antigravity`, `ivan-bezich`.
- **`SCRIBA` Autonomy Matrix (`L1 / L2 / L3`):** See `capabilities/skills/scriba/SKILL.md` (`L1` checkpoint contract check; `L2` session closeout Git SoT truth-check + projection delta; `L3` release gate with CI green + `scriba-folio-ready` stamp).
