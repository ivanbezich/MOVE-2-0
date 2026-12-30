# Docs Audit Report — `S-103` (`SCRIBA L2` Verified Read-Only)

- **Date:** `2026-12-27`
- **Git SoT:** `main @ 20902ad` (clean against `origin/main` for committed governance; `docs/knowledge/galileo-index.json` has local unstaged additions)
- **Privacy Tier:** `tier-0-public`
- **Mode:** Read-only analysis & patch proposals only — **zero edits made to canon docs or `docs/catalog.yaml`**.
- **Origin:** Executed directly in read-only mode after local Ollama cooldown batch (`JOB-20261227-001..004`) failed 4/4 on `qwen3:4b` `<think>` budget exhaustion (`5.8–7.0 tok/s`) and `.ollama.lock` timeout.

---

## Live `docs_staleness_checker.py` Baseline

- **6/6** `living_system_docs` reported **`stale`** (`sha_mismatch`), **0 fresh**, **0 unverified**.
- **5/5** `role_packs` remain `placeholder` (`watched_paths: []`, `last_verified_sha: null`).

---

## Audit 1 — Architecture Manuals Drift vs. `AGENTS.md` & `governance/core-lifecycle.md`

### 1A. `docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md` (`version: 2.0.0-alpha.1`)
- **Missing 3 Fast-Track Modes + Governed Lane:** §3 lists only `LAW-01`–`LAW-06` and full Gates 1–4. Does not reflect `governance/core-lifecycle.md`'s 3 Fast-Track Modes (**Express**, **Hotfix**, **Mission Control `DAVINCI Takeover`** with Mandatory Universal Pre-Flight Check-In + Sign-Off Gate → `SCRIBA L2/L3`) + **Governed** lane.
- **Stale Sync-Tower path:** §5 references **`apps/sync-tower/`** — removed in `e67794b`; live app is **`apps/sync-tower-mvp/`** (`v1.1.0`, Dispatch Outbox).
- **Stale `SCRIBA` description / typo:** §6 says `ivan-bech` (typo for `ivan-bezich`). §5 omits `SCRIBA` `L1/L2/L3` autonomy matrix (`capabilities/skills/scriba/SKILL.md`).
- **Missing 5-layer protocol reference:** §5 mentions `ai_bus.py` but omits `governance/inter-agent-protocol.md` (`v1.1.0`, Q1/Q2/Q3/Q4 + `acp_host.py`).

### 1B. `docs/architecture/MOVE_2_1_HOLONIC_ARCHITECTURE.md` (`version: 2.1.0`)
- **Outdated Fast-Track definition (§6.1):** Still documents the **retired flat `<= 5`-file fast-track exemption** ("`execution_mode: fast-track` ... `<= 5`-file, reversible patches ... explicit `dec06_waiver`"). Must be replaced with the **3 Fast-Track Modes + Governed Lane** (Express `<= 2` non-contract files, Hotfix rollback-first, Mission Control `DAVINCI Takeover` with Mandatory Universal Pre-Flight Check-In + `SCRIBA L2` + Sign-Off Gate → beta `SCRIBA L3`, Operations Takeover deferred).
- **Stale Sync-Tower path (§7):** References `apps/sync-tower/` instead of `apps/sync-tower-mvp/` (`v1.1.0`, Dispatch Outbox).
- **Missing Lead / Pod updates (§3 & §5):** Lists `3 Core Leads` and `core-render-*` without reflecting `cap-devops-pod` (`cap-ux-ui-engineer` + `cap-deployment-operations`), `cap-ai-systems-engineer`, or `cap-business-org-architect` from `davinci/SKILL.md`.

### 1C. `docs/architecture/CORE_COREstream_Engine_Whitepaper.md` (`version: 1.1.3`)
- **Stale `SCRIBA` skill path & name (§7):** Lists **`notion-post-commit-sync (SCRIBA)`** at `capabilities/skills/notion-post-commit-sync/SKILL.md` (`0.4.0`) — **retired**; canonical path is `capabilities/skills/scriba/SKILL.md` (`0.5.0`).
- **Stale `seed-vault` / `seed.py` paths (§3 & §7):** References `C:\Workspace\seed-vault` and `C:\Workspace\seed-pipeline\scripts\seed.py` — migrated in `OI-seed-migration` to `C:\src\seed-vault` and `C:\src\seed-pipeline\scripts\seed.py`.
- **Stale Notion mirror wording (§3 Phase 4 Pillar 4):** Still describes direct Notion mirror instead of `SCRIBA` generic `projection-delta.schema.json` emitter.
- **Missing proportionality link:** Does not note that `COREstream` full Gates 1–4 apply to the **Governed** lane, while **Express / Hotfix / Mode 3 `DAVINCI Takeover`** follow `governance/core-lifecycle.md`.
- **Stale skill versions in §7 table:** `session-closeout-sync`, `lifecycle-gate-router`, `concept-ideation`, `execution-blueprint-planner`, `implementation-guard` should be re-checked against live `SKILL.md` frontmatter before updating.

---

## Audit 2 — Roadmap & AI Bus Charter Drift vs. `governance/inter-agent-protocol.md` (`v1.1.0`)

### 2A. `docs/ROADMAP.md` (`version: 2.2.0`)
- **Outdated Execution Modes (§2):** Still shows the **old 2-mode table** (`<= 5` files `fast-track` vs. `governed`). Replace with the **3 Fast-Track Modes + Governed Lane** table from `governance/core-lifecycle.md`.
- **Stale Sync-Tower path (§4 & §5 & §6):** References `apps/sync-tower/` throughout instead of `apps/sync-tower-mvp/` (`v1.1.0`).
- **Stale `M13.4` / `M16` status:** `M13.4` describes Oracle Cloud Hermes provisioning as future work (Oracle Ollama `https://oracle.opusmorph.com` and `move-comms-hub.service` behind CF Access are already live); `M16` says Sync-Tower frontend is untouched (now promoted as `v1.0.0` / `v1.1.0`).
- **Missing `inter-agent-protocol.md` (`v1.1.0`) reference:** Does not cite the 5-layer taxonomy, 3-way ACP disambiguation, or Q1/Q2/Q3/Q4 runtime mapping.
- **Broken relative links check:** Uses `../scripts/...` correctly from `docs/ROADMAP.md`.

### 2B. `docs/ai-bus/BUS_AGENTS.md` & `docs/ai-bus/README.md`
- **Missing 5-Layer & Q3 positioning:** Neither file explicitly cross-references `governance/inter-agent-protocol.md` (`v1.1.0`) to clarify that the **MOVE Async AI Bus is Layer 4 / Q3 Async Cross-Holon Postal** (for web-chat participants like `gemini-web` and offline auditable drops) — distinct from **Q2 `acp_host.py`** (harness-as-client) and **Layer 1 Human Messaging Channel Adapters** (WhatsApp/Email).
- **Zero-trust / Untrusted Input phrasing:** `BUS_AGENTS.md` properly enforces `tier-0-public` only, one-way Git → Drive rule, and `R0` vetting — no privacy bugs found. Add a 1-line link to `governance/inter-agent-protocol.md` and `OWASP ASI01` untrusted-input framing in both headers.
- **`README.md` title drift:** Header still says `MOVE 2.0 Async AI Bus` while `inter-agent-protocol.md` is `MOVE 2.1`.

---

## Audit 3 — `docs/catalog.yaml` Coverage Gap Proposal

**Verified file existence (`2026-12-27`):**
- `EXISTS`: `governance/core-lifecycle.md`
- `EXISTS`: `governance/inter-agent-protocol.md`
- `EXISTS`: `docs/operational/workflow-menu.md`
- `EXISTS`: `apps/sync-tower-mvp/MANUAL.md`
- `EXISTS`: `docs/ROADMAP.md` *(already in catalog)*
- `MISSING`: `VERSION` *(do **not** add until/unless a root `VERSION` file is created)*

**Proposed YAML additions for `living_system_docs:`** *(compute `last_verified_sha` only after content edits are approved & applied)*:

```yaml
  - id: "doc-core-lifecycle"
    name: "C.O.R.E. Lifecycle Governance (3 Fast-Track Modes + Governed)"
    owner: "davinci"
    privacy_tier: "tier-0-public"
    watched_paths:
      - "governance/core-lifecycle.md"
    last_verified_sha: null   # set after SCRIBA L2 verification
    status: "active"
    notes: "Canonical 4-phase lifecycle, 3 Fast-Track Modes (Express, Hotfix, Mission Control DAVINCI Takeover) + Governed Lane."

  - id: "doc-inter-agent-protocol"
    name: "MOVE 2.1 Inter-Agent Protocol Standard (5-Layer Stack)"
    owner: "ai-systems-engineer"
    privacy_tier: "tier-0-public"
    watched_paths:
      - "governance/inter-agent-protocol.md"
    last_verified_sha: null   # set after SCRIBA L2 verification
    status: "active"
    notes: "5-layer taxonomy, 3-way ACP disambiguation, Q1-Q4 runtime mapping, and Layer 1 human channel adapters."

  - id: "doc-workflow-menu"
    name: "1-Screen Workflow Menu (Bind / Spike / Define-First)"
    owner: "davinci"
    privacy_tier: "tier-0-public"
    watched_paths:
      - "docs/operational/workflow-menu.md"
    last_verified_sha: null   # set after SCRIBA L2 verification
    status: "active"
    notes: "Operational method selector and Experiment Contract template."

  - id: "doc-sync-tower-mvp-manual"
    name: "Sync-Tower MVP Operator Manual"
    owner: "devops-pod"
    privacy_tier: "tier-0-public"
    watched_paths:
      - "apps/sync-tower-mvp/MANUAL.md"
    last_verified_sha: null   # set after SCRIBA L2 verification
    status: "active"
    notes: "Local-first Dual-Deck Sync-Tower v1.1.0 operator manual (Dispatch Outbox, loopback boundary)."
```

*(Note: `doc-ai-bus-charter` in `docs/catalog.yaml` currently stores a 40-char git commit SHA `84edfb6f...` rather than the 64-char SHA-256 content hash used by `docs_staleness_checker.py`, which guarantees a permanent mismatch until re-baselined!)*

---

## Audit 4 — Role-Pack Priority & Minimal Viable Outlines (`docs/catalog.yaml`)

Ranked by **current operational risk & active usage** (`1 = author first`):

1. **`rolepack-security-dpia`** *(Owner: `security-audit`)* — Highest priority: `comms.opusmorph.com` (Cloudflare Access + Baileys WhatsApp bridge) and `tier-0` / `tier-1` / `tier-2` boundaries are live.
   - *Outline:* Privacy-tier checklist (`tier-0/1/2`), `OWASP ASI01` untrusted-input rules, loopback vs. tunnel auth gate, secret-scan & remote-ban verification (`private-vault`), incident stop/rollback.
2. **`rolepack-devops-sre-finops`** *(Owner: `deployment-operations`)* — High priority: Oracle Always Free VM, Cloudflare Tunnel/Access, Sync-Tower `v1.1.0`, local Ollama cooldown runner.
   - *Outline:* 1-command launcher & health probes, `deployment_gate.py` (`pre-commit`/`pre-push`/`gate3`), Oracle keepalive & CF Access check, cost waterfall (`local_owned → always_free → free → paid`), rollback-first runbook.
3. **`rolepack-operator-end-user`** *(Owner: `technical-writer`)* — Medium priority: daily session-start, Sync-Tower Dispatch Outbox, `DAVINCI Takeover` Pre-Flight Check-In.
   - *Outline:* Start/resume/close commands, 3 Fast-Track Modes + Governed quick-card, 5 Red Lines summary, Sync-Tower Dispatch Outbox usage, troubleshooting stale locks/views.
4. **`rolepack-qa-evals`** *(Owner: `system-evaluator`)* — Medium priority: supports `DEC-06` independent review and `M15` holon mileage.
   - *Outline:* `SCRIBA L1/L2/L3` vs. `DEC-06` checklist, 5D Scorecard pointer, Cold-Boot `007` test, smoke-test floor before Gate-3/Sign-Off Gate.
5. **`rolepack-ai-prompt-memory`** *(Owner: `galileo`)* — Lower priority: core rules already live in `galileo/SKILL.md` and `harvest-protocol.md`.
   - *Outline:* `006` 3-permission boundary, Harvest 5-question rule, `profile_write: approval_required`, quarantine seal flow, `<think>`-mode pitfall note for small local models.

---

## Recommended Next Action

Review and approve which fixes to apply in a bounded **`technical-writer` + `SCRIBA L2`** pass (e.g., update `MOVE_2_1_HOLONIC_ARCHITECTURE.md`, `CORE_COREstream_Engine_Whitepaper.md`, `ROADMAP.md`, and `docs/catalog.yaml`, then refresh `last_verified_sha` baselines).
