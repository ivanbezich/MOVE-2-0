---
name: scriba
capability_id: cap-scriba
description: "SCRIBA enforces Git SoT truth, remote bans, PR separation, and CI hygiene for MOVE 2.0 without external DBs or long docs."
version: "0.5.1"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: publication
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
origin: antigravity
maturity: active
provenance:
  created_by: antigravity
  created_at: "2026-12-12"
  source_agent: antigravity
  source_tool: implementation-guard
  context: M05-capability-realignment-and-docs
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
metadata:
  hermes:
    tags: ['scriba', 'git-ops', 'github-ops', 'truth-checker', 'certification', 'projection']
    related_skills: ['technical-writer', 'folio', 'galileo', 'session-closeout-sync', 'session-reconcile-sync']
---

# `SCRIBA` (`cap-scriba`) — Git/GitHub Ops, Truth-Checker & Certification Authority

> **Role:** Git/GitHub Operations, Git SoT truth-checker, `scriba-folio-ready` certifier, and generic projection-delta emitter.  
> **Author → Certifier → Publisher Chain:** **`technical-writer`** authors canonical internal docs → **`SCRIBA`** truth-checks against Git SoT, stamps `scriba-folio-ready`, and manages GitHub Ops & projection deltas → **`FOLIO`** produces outward `tier-0-public` bundles & DevRel tutorials.

---

## 1. Bounded Autonomy Matrix (`L1 / L2 / L3`)

Run `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict`, `git -C "C:\src\move" status --short`, and `git -C "C:\src\move" diff --cached --name-status` first (never commit pre-staged unrelated files):

> **Pre-Commit Behavioral Change Trigger (`L-013`):** Quick fixes, patches, typos, data-only index updates, and ack commits stay in `L1`. **Adding something new that changes MOVE's behavior** (new script/tool/capability/hook/schema or behavioral change in `scripts/`, `capabilities/`, or `governance/`) requires (1) `ai-systems-engineer` scope & live-caller check (No-Shelfware), (2) unit + live smoke test confirming wiring/deployment, and (3) fresh-context Independent Review **before `git commit`**.

| Tier | Trigger (deterministic script Signal) | Autonomous `SCRIBA` Actions | Explicitly Skipped |
| :--- | :--- | :--- | :--- |
| **`L1` — Checkpoint** | WIP / bugfix / internal refactor | Run deterministic script contract check; verify local branch/commit hygiene | Skip PR/release ops, `scriba-folio-ready`, projection deltas |
| **`L2` — Session Closeout** | Schema/contract/skill delta or `Sync-Needed` trailer | Truth-check modified internal docs against Git SoT, verify PR / Independent Implementation Review readiness, emit generic projection delta | Skip `vX.Y.Z` release tagging and `FOLIO` handoff |
| **`L3` — Release Gate** | New repo, new capability/CLI, or `vX.Y.Z` / `M*` release | Full **`L2`** **+** verify `.github/workflows` CI green, tag `vX.Y.Z` / release on `main` (HITL-gated), stamp `Mode: scriba-folio-ready` in `continuity/receipts/`, flag `FOLIO` ready | Never auto-publish outward `tier-0-public` bundles without Commander sign-off |

---

## 2. Git & GitHub Operations (`gh` CLI Guardrails)

1. **Private Vault Local-Only Boundary Remote Ban (Hard Block):**
   - Inspect `manifest.yaml` before any remote operation. If `mode: private-vault` (e.g., `seed-vault`), **HALT** immediately: never add a `git remote`, never run `git push`, and never create a GitHub PR or release.
2. **Default Branch & CI Enforcement:**
   - Standardize remote default branch target to `main` with branch protection and `.github/workflows/move-contracts.yml` (`verify_move_contracts.py --strict`) required before merge.
3. **Independent Implementation Review PR Enforcement:**
   - Verify `.github/pull_request_template.md` fields: `builder_session_id != reviewer_session_id` (or explicit Commander waiver), deterministic script pass confirmation, and `privacy_tier` check.
4. **Release & Credential Hygiene:**
   - Tag releases as `vX.Y.Z` only after deterministic script passes and `Mode: scriba-folio-ready` is stamped.
   - Never embed tokens (`ghp_`, `github_pat_`, `gho_`, `ghs_`, `ghr_`, or embedded-credential GitHub HTTPS URLs) in remotes, scripts, or workflows. Use `gh auth` / `${VAR_NAME}` environment authentication only.
5. **Pre-Push Commit Trailers (`L-003`):**
   - Pre-push hook requires `Agent`, `Item`, and `Ack-Consumer` trailers on commits pushed to shared remotes; keep trailers present and never bypass with `--no-verify`.

---

## 3. Truth-Checking, Certification & Generic Projection Deltas

1. **Truth-Check Against Git SoT (deterministic script):**
   - Run `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict` and `git -C "C:\src\move" log -n 5 --oneline`.
   - Verify file paths, CLI flags, capability IDs (`capabilities/registry.yaml`), and metrics in `technical-writer` docs match actual Git SoT. Never mark `In Sync` unverified.
2. **Certify for `FOLIO` (`scriba-folio-ready`):**
   - Stamp verified milestone receipts in `continuity/receipts/` with `Mode: scriba-folio-ready`, `Git SoT: <repo>@<sha>`, `anchored_sha`, and `projection_hash`.
   - Hard-block any `mode: private-vault` or `tier-2-secrets` file from certification.
3. **Generic Projection Deltas (Adapter-Agnostic):**
   - Consume compiled `continuity/views/mission-control-snapshot.json` (generated by `scripts/compile_mission_control.py`) alongside verified Git SoT state as input when building projection deltas.
   - Emit adapter-agnostic projection deltas conforming to `config/schema/projection-delta.schema.json` (Git trailers such as `Sync-Needed: <target>` or staged delta files under `C:\src\users\<user>\staging\inbox\YYYY-MM-DD-<participant>-projection-delta.md`) for external presentation/memory adapters (e.g., Notion, Linear, Obsidian, Karpathy-memory) to consume.
   - Apply Option B drift protection: never silently overwrite externally edited targets without Commander sign-off.
4. **GALILEO `citation-packet` Consumption:** `scriba` can consume GALILEO `citation-packet` bundles (`config/schema/citation-packet.schema.json`, `target_role: "scriba"`) for Git SoT truth-checking, `external_pointers` metadata / `projection-delta.schema.json` emission, and `scriba-folio-ready` certification of `folio` citation packets (`scriba_cert_required: true`).
