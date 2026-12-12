---
corestream_state:
  item_id: "M04-consolidate-and-clean"
  phase: "RENDER"
  subsystem: "COREpump"
  gate_status: "AWAITING_GATE_3"
  privacy_tier: "tier-1-personal-private"
  active_agent: "antigravity"
  artifact_pointer: "docs/blueprints/BLUEPRINT_M04-consolidate-and-clean.md"
  builder_session_id: "14751f23-1955-4f47-893e-cf950eccc3d1"
  reviewer_session_id: "pending-gate-2-fresh-reviewer"
---

# Gate-2 Execution Blueprint — `M04-consolidate-and-clean`

- **Source:** GALILEO M04 Consolidation & Cleanup Audit / Commander Request
- **Legacy Source Paths (zero `personal-intelligence` dependency in `C:\src\move\`):**
  - `C:\Workspace\move-2.0` (legacy planning/checkpoint repo)
  - `C:\Workspace\move` (legacy v1 MOVE repo)
  - `C:\Workspace\personal-intelligence` (legacy v1 PI repo; zero `personal-intelligence` dependency in `C:\src\move\`)
- **Target Repos & Modes:**
  - `C:\src\move-archive\` (`archive-vault`, read-only historical preservation)
  - `C:\src\move\` (`public-engine`, `tier-0-public`, zero `personal-intelligence` dependency)
  - `C:\src\users\ivan-bezich\` (`private-vault`, `tier-1-personal-private`, `profile_write: approval_required`)
- **Privacy Tier & Plane:** `tier-1-personal-private` (execution spans `tier-0-public` common engine and `tier-1-personal-private` personal vault) | `personal`
- **Compute Route:** `R0` (local filesystem copy/archive, deterministic Python/PowerShell scrubbing, `verify_move_contracts.py --strict`, regex verification) + HITL approval for `profile_write: approval_required`
- **Phase-3 Builder Agent (`COREpump`):** Antigravity Pro IDE (fresh Phase-3 session, distinct from Organizer and Reviewer)
- **Fresh Phase-4 Reviewer Agent (`COREpurify`, per DEC-06):** Fresh AGY Reviewer / Hermes Reconciler (strictly `builder_session_id != reviewer_session_id`)

---

## 1. MVP Cutline

### IN Scope
1. **Stage A — Archive, Distill/Migrate & Verify (Gate 2 → Gate 3):**
   - **A1 Archive (`C:\src\move-archive\`):** Clean, token-scrubbed, bloat-free historical archive of `C:\Workspace\move-2.0`, `C:\Workspace\move`, and `C:\Workspace\personal-intelligence` (checked out/snapshotted from `skill/move-workflow-diagrams` HEAD so the 11 unmerged commits are preserved; zero `personal-intelligence` dependency in `C:\src\move\`).
   - **A2 `MIGRATE_COMMON` → `C:\src\move\`:** Port and scrub 5 common artifacts (`governance/harvest-protocol.md`, `scripts/audit_local_stack.ps1`, `scripts/benchmark_ollama.ps1`, `docs/architecture/CORE_COREstream_Engine_Whitepaper.md`, `templates/g4b/`).
   - **A3 `MIGRATE_PERSONAL` → `C:\src\users\ivan-bezich\` (HITL `profile_write: approval_required`):** Distill `profile/identity/*`, `profile/memory/*` (resolving all 8 hallucination traps), `profile/resource-registry.yaml`, `workbench/inbox/SEED-move-log-stream.md`, and `workbench/outputs/{local-stack-audit,ollama-benchmark}.{json,md}`.
2. **Stage B — Legacy Purge (ONLY AFTER Stage A passes Fresh QA, Gate 3, and explicit Commander Purge confirmation):**
   - Remove ONLY `C:\Workspace\personal-intelligence` (zero `personal-intelligence` dependency in `C:\src\move\`), `C:\Workspace\move`, `C:\Workspace\move-2.0`, and stray `C:\Workspace\=0.0.9`, `C:\Workspace\=0.9.54`.

### OUT of Scope
- Touching or deleting non-target sibling directories/files in `C:\Workspace\`: `seed-vault/`, `seed-pipeline/`, `free-ai-resource-scout/`, `move-sidecar-viewer/`, `reports/`, `.agents/`, `_quarantine/`, `HKCR/`, `proposal_intake/`, `watch_gateway.py`, `hermes-eval-registry.json`, or any other workspace item not explicitly listed in Stage B.
- Adding any `personal-intelligence` dependency, path, or Tier-1 personal/private content to `C:\src\move\`.
- Writing plaintext tokens (`gho_*`, API keys) into `C:\src\move-archive\`, `C:\src\move\`, or `C:\src\users\ivan-bezich\`.
- Prescribing `R0-R4` model routing or `qwen3:4b` / `model_map` (`009` & `P-02`: active harness decides model routing).
- Executing Stage B deletion before Stage A passes Fresh Reviewer QA and explicit Commander Purge confirmation.

---

## 2. Two-Stage Execution & Safety Gate

```text
[Gate 2 Approved]
       │
       ▼
  STAGE A (Archive + Distill/Migrate + Verify)
   ├─ A1: Archive -> C:\src\move-archive\ (scrub gho_ tokens; exclude node_modules, __pycache__, adapters/dist, nul)
   ├─ A2: MIGRATE_COMMON -> C:\src\move\ (scrub v1 refs)
   └─ A3: MIGRATE_PERSONAL -> C:\src\users\ivan-bezich\ (HITL approval for profile/*; resolve 8 traps)
       │
       ▼
  R0 Deterministic Checks + Fresh Reviewer QA (DEC-06) + Gate 3 + Explicit Purge Confirmation
       │
       ▼ (BLOCKED until all above PASS)
  STAGE B (Purge Legacy Targets)
   └─ Delete ONLY C:\Workspace\personal-intelligence (no PI dep in C:\src\move\), C:\Workspace\move, C:\Workspace\move-2.0, C:\Workspace\=0.0.9, C:\Workspace\=0.9.54
      (Handle Windows IDE lock on move-2.0/ cleanly or defer to post-window-switch command)
```

---

## 3. Exact File Touchlist

### Stage A1 — Archive (`C:\src\move-archive\`)

| Action | Target Path | Responsibility & Scrubbing Rules |
| :--- | :--- | :--- |
| `[CREATE]` | `C:\src\move-archive\move-2.0\` | Clean archive copy of `C:\Workspace\move-2.0` preserving `001..023`, `C05..C08`, `drive-concept-drafts/`, and `migration-handoffs/`. Scrub any `gho_` token in `.git/config` if `.git` is retained, or archive as clean snapshot without plaintext credentials. Exclude `__pycache__/`, `nul`. |
| `[CREATE]` | `C:\src\move-archive\move\` | Clean snapshot of `C:\Workspace\move`. Scrub any `gho_` token in `.git/config`. Exclude `tools/whatsapp-bridge/node_modules/` (~6,158 files), `__pycache__/`, `adapters/dist/`, and `nul`. |
| `[CREATE]` | `C:\src\move-archive\personal-intelligence\` | Clean snapshot of `C:\Workspace\personal-intelligence` (no `personal-intelligence` dependency in `C:\src\move\`) taken from `skill/move-workflow-diagrams` HEAD so all 11 unmerged commits are preserved. **MUST scrub `.git/config` `gho_` token** (replace with `https://github.com/<owner>/<repo>.git` or remove credentialed remote URL). Exclude `tools/whatsapp-bridge/node_modules/`, `__pycache__/`, `adapters/dist/`, and `nul`. |

### Stage A2 — `MIGRATE_COMMON` (`C:\src\move\`, `tier-0-public`)

All files below MUST be scrubbed of v1 `C:\Workspace\move`, `C:\Workspace\personal-intelligence` (zero `personal-intelligence` dependency in `C:\src\move\`), `compute-tiers.yaml`, `build_adapters.py`, and `model_map` (`009`) references, and must pass `verify_move_contracts.py --strict` Check 4:

| Action | Target Path | Responsibility & Scrubbing Rules |
| :--- | :--- | :--- |
| `[CREATE]` | `C:\src\move\governance\harvest-protocol.md` | Port harvest protocol from v1. Repoint all paths to `C:\src\move\` and `C:\src\users\<user>\`. Scrub `C:\Workspace\move`, `C:\Workspace\personal-intelligence` (zero `personal-intelligence` dependency), `compute-tiers.yaml`, `build_adapters.py`, and `model_map` (`009`) refs. |
| `[CREATE]` | `C:\src\move\scripts\audit_local_stack.ps1` | Port local stack audit script. Scrub v1 `C:\Workspace\move` and `C:\Workspace\personal-intelligence` (no `personal-intelligence` dependency) path assumptions; parameterize output path or default to caller-supplied workbench path. |
| `[CREATE]` | `C:\src\move\scripts\benchmark_ollama.ps1` | Port Ollama benchmark script. Scrub v1 path assumptions and any `qwen3:4b` / `model_map` (`009`) routing prescriptions; keep benchmark model list configurable via parameters. |
| `[CREATE]` | `C:\src\move\docs\architecture\CORE_COREstream_Engine_Whitepaper.md` | Port C.O.R.E. / COREstream Engine Whitepaper. Scrub v1 `C:\Workspace\move`, `C:\Workspace\personal-intelligence` (zero `personal-intelligence` dependency), `compute-tiers.yaml`, `build_adapters.py`, and `model_map` (`009`) refs. |
| `[CREATE]` | `C:\src\move\templates\g4b\` | Port `g4b/` template directory cleanly into `C:\src\move\templates\g4b\`. Scrub any v1 paths, `compute-tiers.yaml`, `build_adapters.py`, or `model_map` (`009`) refs; exclude `__pycache__/` and `nul`. |

### Stage A3 — `MIGRATE_PERSONAL` (`C:\src\users\ivan-bezich\`, `tier-1-personal-private`)

> [!IMPORTANT]
> **`profile_write: approval_required`:** All writes under `C:\src\users\ivan-bezich\profile\` require explicit HITL approval before finalizing. `workbench/` writes are autonomous (`workbench_write: autonomous`).

| Action | Target Path | Responsibility & Distillation Rules |
| :--- | :--- | :--- |
| `[CREATE/EDIT]` | `C:\src\users\ivan-bezich\profile\identity\*` | Distill v1 identity files into `C:\src\users\ivan-bezich\profile\identity\`. Scrub v1 paths (`C:\Workspace\move`, `C:\Workspace\personal-intelligence` — zero `personal-intelligence` dependency), `build_adapters.py`, `move_sync_bus.py`, and `R0-R4` model-routing prescriptions. |
| `[CREATE/EDIT]` | `C:\src\users\ivan-bezich\profile\memory\*` | Distill v1 memory files (including `facts.md`) and **resolve all 8 hallucination traps**: (1) flag past 2026 cert dates as `[VERIFY_STATUS]`, (2) align `Domain Advisory` → `opusmorph`, (3) remove `qwen3:4b` hallucination, (4) remove `build_adapters.py` hallucination, (5) remove `move_sync_bus.py` hallucination, (6) remove `hermes/profiles/personal/` hallucination, (7) fix duplicate `## 3.` heading in `facts.md`, (8) scrub remaining v1 path / `compute-tiers.yaml` / `model_map` (`009`) / `R0-R4` stale references. |
| `[CREATE/EDIT]` | `C:\src\users\ivan-bezich\profile\resource-registry.yaml` | Distill resource registry using `${VAR_NAME}` secret placeholders only (zero literal secrets, zero `R0-R4` model routing or `model_map`). |
| `[CREATE]` | `C:\src\users\ivan-bezich\workbench\inbox\SEED-move-log-stream.md` | Migrate `SEED-move-log-stream.md` into personal workbench inbox; update any v1 repo path references to MOVE 2.0 paths. |
| `[CREATE]` | `C:\src\users\ivan-bezich\workbench\outputs\local-stack-audit.json` | Migrate existing local stack audit JSON artifact. |
| `[CREATE]` | `C:\src\users\ivan-bezich\workbench\outputs\local-stack-audit.md` | Migrate existing local stack audit Markdown report. |
| `[CREATE]` | `C:\src\users\ivan-bezich\workbench\outputs\ollama-benchmark.json` | Migrate existing Ollama benchmark JSON artifact. |
| `[CREATE]` | `C:\src\users\ivan-bezich\workbench\outputs\ollama-benchmark.md` | Migrate existing Ollama benchmark Markdown report. |

### Stage B — Legacy Purge (Gated on Stage A QA Pass + Gate 3 + Explicit Purge Confirmation)

| Action | Target Path | Purge Rules |
| :--- | :--- | :--- |
| `[DELETE]` | `C:\Workspace\personal-intelligence` (no `personal-intelligence` dependency in `C:\src\move\`) | Remove only after Stage A archive (`skill/move-workflow-diagrams` HEAD) and distillation are verified. |
| `[DELETE]` | `C:\Workspace\move` | Remove only after Stage A archive and `MIGRATE_COMMON` verification pass. |
| `[DELETE]` | `C:\Workspace\move-2.0` | Remove only after Stage A archive passes. **Windows Lock Note:** If the current IDE window is opened to `move-2.0/`, Stage B deletion of `move-2.0/` must either run cleanly after releasing handles or be deferred to a post-window-switch command if locked by the IDE. |
| `[DELETE]` | `C:\Workspace\=0.0.9` | Remove stray pip/CLI artifact file/dir. |
| `[DELETE]` | `C:\Workspace\=0.9.54` | Remove stray pip/CLI artifact file/dir. |

---

## 4. Data Contracts & Interfaces

1. **Archive Exclusion & Token-Scrubbing Contract (`C:\src\move-archive\`):**
   - **Excluded paths/patterns:** `**/tools/whatsapp-bridge/node_modules/**`, `**/__pycache__/**`, `**/adapters/dist/**`, and any reserved Windows device filename `nul`.
   - **Token scrubbing:** Every `.git/config` inside `C:\src\move-archive\` must have `gho_[A-Za-z0-9_]+` stripped before completion (replace credentialed HTTPS origin URLs with clean `https://github.com/<owner>/<repo>.git`).
   - **Branch preservation:** `C:\src\move-archive\personal-intelligence\` (no `personal-intelligence` dependency in `C:\src\move\`) must be snapshotted from `skill/move-workflow-diagrams` HEAD (preserving the 11 unmerged commits).
2. **MOVE Common Hygiene Contract (`C:\src\move\`):**
   - Zero occurrences of `C:\Workspace\personal-intelligence`, `C:\Workspace\move`, `compute-tiers.yaml`, `build_adapters.py`, `model_map`, or active `personal-intelligence` references.
   - `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict` MUST exit `0`.
3. **Personal Vault Contract (`C:\src\users\ivan-bezich\`):**
   - **Secret discipline:** `${VAR_NAME}` placeholders only in `profile/resource-registry.yaml` (no plaintext tokens/keys).
   - **8 Hallucination Traps Resolved in `profile/memory/*`:**
     1. Past 2026 certification dates tagged `[VERIFY_STATUS]`
     2. `Domain Advisory` aligned to `opusmorph`
     3. Zero `qwen3:4b` references
     4. Zero `build_adapters.py` references
     5. Zero `move_sync_bus.py` references
     6. Zero `hermes/profiles/personal/` references
     7. Duplicate `## 3.` heading in `facts.md` fixed to sequential numbering
     8. Zero `compute-tiers.yaml` / `model_map` / `R0-R4` model-routing prescriptions
4. **Stage B Safety Contract:**
   - Untouched siblings and root files in `C:\Workspace\` (`seed-vault/`, `seed-pipeline/`, `free-ai-resource-scout/`, `move-sidecar-viewer/`, `reports/`, `.agents/`, `_quarantine/`, `HKCR/`, `proposal_intake/`, `watch_gateway.py`, `hermes-eval-registry.json`) MUST have identical existence/modification state before and after Stage B.

---

## 5. Review Focus (Edge Cases & Failure Modes)

- **Plaintext GitHub OAuth Token Leak in `.git/config`:** Copying `.git/` blindly from `C:\Workspace\personal-intelligence` or `C:\Workspace\move` copies `gho_` tokens in `.git/config` (never copy plaintext tokens). The builder must inspect and scrub `.git/config` across all 3 archived repos and verify `0` matches.
- **Unmerged Commits Loss:** Archiving `C:\Workspace\personal-intelligence` from `main` instead of `skill/move-workflow-diagrams` HEAD would lose 11 unmerged commits (no `personal-intelligence` dependency in `C:\src\move\`). Verify `git rev-list --count HEAD` in `C:\src\move-archive\personal-intelligence\` matches `skill/move-workflow-diagrams` HEAD.
- **Windows `nul` & Long-Path Copy Errors:** Legacy repos may contain `nul` or deep `node_modules/` (~6,158 files). Excluding `tools/whatsapp-bridge/node_modules/`, `__pycache__/`, `adapters/dist/`, and `nul` during copy prevents both bloat and Windows copy failures.
- **Check 4 False Positives / Active Refs in `C:\src\move\`:** Any un-scrubbed v1 path or `personal-intelligence` reference in `governance/harvest-protocol.md`, `docs/architecture/CORE_COREstream_Engine_Whitepaper.md`, `scripts/*.ps1`, or `templates/g4b/` will fail `verify_move_contracts.py --strict`.
- **IDE Window Lock on `move-2.0/` during Stage B:** Because the active IDE workspace is `c:\Workspace\move-2.0`, Windows may hold an open directory handle blocking `Remove-Item` on `move-2.0/`. If locked, Stage B must delete the other 4 targets cleanly and emit the exact one-line post-window-switch command for `move-2.0/` rather than failing partially or corrupting state.
- **Premature Purge:** Stage B MUST NOT run in the same unconfirmed pass as Stage A; it requires Stage A verification + Fresh Reviewer QA + explicit Commander Purge confirmation.

---

## 6. Rollback Plan

- **Stage A (Non-Destructive):** All Stage A operations are additive/isolated to `C:\src\move-archive\`, `C:\src\move\`, and `C:\src\users\ivan-bezich\`, leaving `C:\Workspace\` legacy sources untouched. To revert Stage A:
  - Remove newly created archive directories under `C:\src\move-archive\`.
  - Revert `C:\src\move\` via `git -C "C:\src\move" checkout -- .` and `git -C "C:\src\move" clean -fd`.
  - Remove newly added/distilled files under `C:\src\users\ivan-bezich\` (or restore from prior git commit if versioned).
- **Stage B (Irreversible Deletion):** Once `C:\Workspace\personal-intelligence` (no `personal-intelligence` dependency in `C:\src\move\`), `C:\Workspace\move`, and `C:\Workspace\move-2.0` are deleted, the purge is irreversible on disk. Recovery relies strictly on the verified `C:\src\move-archive\` snapshot—which is why Stage B MUST remain blocked until Stage A passes Fresh Reviewer QA (`DEC-06`), Gate 3, and explicit Commander Purge confirmation.

---

## 7. Deterministic Verification Commands (`R0` for Phase 3 SMOKE-TEST)

1. **MOVE Common Contract Gate (must exit `0`):**
   ```powershell
   python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict
   ```
2. **Archive Secret, Bloat & Commit-Count Scan on `C:\src\move-archive\` (must return `0` tokens/bloat and matching commit count):**
   ```powershell
   rg -n "gho_[A-Za-z0-9_]+" "C:\src\move-archive" --hidden
   Get-ChildItem "C:\src\move-archive" -Recurse -Directory -Include "node_modules","__pycache__","dist" | Where-Object { $_.FullName -notmatch "dist" -or $_.FullName -match "adapters\\dist$" } | Measure-Object | Select-Object -ExpandProperty Count
   Get-ChildItem "C:\src\move-archive" -Recurse -Force -Filter "nul" -ErrorAction SilentlyContinue | Measure-Object | Select-Object -ExpandProperty Count
   git -C "C:\src\move-archive\personal-intelligence" rev-list --count HEAD  # zero personal-intelligence dependency in C:\src\move
   ```
3. **Common Migration Scrub Scan on `C:\src\move\` (must return `0` matches):**
   ```powershell
   rg -n "C:\\Workspace\\move|compute-tiers\.yaml|build_adapters\.py|model_map" "C:\src\move\governance\harvest-protocol.md" "C:\src\move\scripts\audit_local_stack.ps1" "C:\src\move\scripts\benchmark_ollama.ps1" "C:\src\move\docs\architecture\CORE_COREstream_Engine_Whitepaper.md" "C:\src\move\templates\g4b"
   ```
4. **Personal Profile Hallucination-Trap & Integrity Scan on `C:\src\users\ivan-bezich\profile\` (0 trap matches, `[VERIFY_STATUS]` present, no duplicate `## 3.` heading):**
   ```powershell
   rg -n "qwen3:4b|build_adapters\.py|move_sync_bus\.py|Domain Advisory|hermes/profiles/personal/|compute-tiers\.yaml|model_map|R0-R4" "C:\src\users\ivan-bezich\profile"
   rg -n "\[VERIFY_STATUS\]" "C:\src\users\ivan-bezich\profile\memory"
   (Select-String -Path "C:\src\users\ivan-bezich\profile\memory\facts.md" -Pattern "^## 3\.").Count  # must be <= 1
   ```
5. **Stage B Pre/Post Non-Target Preservation Check (after Stage B only):**
   ```powershell
   Get-ChildItem "C:\Workspace" -Directory | Select-Object Name
   Test-Path "C:\Workspace\HKCR"; Test-Path "C:\Workspace\proposal_intake"; Test-Path "C:\Workspace\watch_gateway.py"; Test-Path "C:\Workspace\hermes-eval-registry.json"
   ```
   Confirm `seed-vault`, `seed-pipeline`, `free-ai-resource-scout`, `move-sidecar-viewer`, `reports`, `.agents`, `_quarantine`, `HKCR`, `proposal_intake`, `watch_gateway.py`, and `hermes-eval-registry.json` remain intact, while `C:\Workspace\personal-intelligence` (no `personal-intelligence` dependency in `C:\src\move\`), `C:\Workspace\move`, `C:\Workspace\move-2.0`, `=0.0.9`, and `=0.9.54` are removed.

---

## 8. `DEC-06` Builder vs. Fresh Reviewer Assignment

- **Phase-3 Builder (`COREpump`):** Fresh Antigravity Pro IDE session (`builder_session_id` recorded upon Gate 2 approval). Executes Stage A, runs all `R0` verification commands, obtains HITL approval for `C:\src\users\ivan-bezich\profile\*`, and pauses at Gate 3 before Stage B.
- **Phase-4 Fresh Reviewer (`COREpurify`):** Independent fresh reviewer session (`reviewer_session_id != builder_session_id`, e.g. Fresh AGY Reviewer or Hermes Reconciler). Independently verifies `C:\src\move-archive\` (tokens/bloat/11 unmerged commits), `C:\src\move\` (`verify_move_contracts.py --strict` Exit `0`), and `C:\src\users\ivan-bezich\profile\` (all 8 hallucination traps resolved) before Stage B Purge is authorized.
