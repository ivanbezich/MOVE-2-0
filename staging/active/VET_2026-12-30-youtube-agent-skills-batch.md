## Pre-Canon Vetting Brief
- **Brief ID:** vet-2026-12-30-youtube-agent-skills-batch
- **Mode:** Mode B (Mixed: top 3 `CODE-VERIFIED`, bottom 3 `PRE-SCREEN (README-ONLY)`)
- **Sources:**
  1. `https://github.com/moonlight-lupin/agent-skills/tree/main/plugins/skill-retrieval`
  2. `https://github.com/rtk-ai/rtk`
  3. `https://github.com/google/mantis`
  4. `https://github.com/Panniantong/Agent-Reach`
  5. `https://github.com/amElnagdy/delegate-skills`
  6. `https://github.com/OthmanAdi/planning-with-files`
- **Local Environment Checked:** `Hermes Agent v1.1.1 (2026.9.24)`, Python `3.14.9`, `~/.hermes` (no `plugins/` dir yet), `rtk` not installed, Windows / PowerShell 5.1.
- **Privacy Tier & Active Workspace:** `tier-0-public` | `C:\src\move`
- **Status:** pending-review
- **Note:** Read-only evaluation. Zero packages installed, imported, or promoted to `capabilities/registry.yaml`.

### Findings / 4-Bucket Disposition Matrix

| Candidate | Evidence | License | Verdict | Target Plane | Verified Findings / Constitutional Check |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **`skill-retrieval`** (`moonlight-lupin/agent-skills`) | `CODE-VERIFIED` | `MIT` (root + plugin `LICENSE`, credits `oneal2000/SR-Agents`) | **ADOPT** *(Hermes local plugin — not `MOVE Common`)* | Harness Local-Only (`~/.hermes/plugins/`) | `plugin.yaml` `v0.9.0`, `requires_hermes: ">=0.21.1"`, `pip_dependencies: ["pyyaml>=6.0"]`. `__init__.py` has zero `subprocess`/`os.system` calls. Registers `llm_request` middleware + `pre_llm_call` & `on_skill_lifecycle` hooks — **all confirmed present** in local `hermes-agent` (`v1.1.1`). |
| **`rtk`** (`rtk-ai/rtk`) | `CODE-VERIFIED` | `Apache-2.0` (`LICENSE`, OSS release `rtk-oss-x86_64-pc-windows-msvc.zip`; `v1.4.0`) | **ADAPT [SPIKE-FIRST]** | Harness Local-Only (CLI binary + hooks) | **Native Windows x64 OSS binary available** (`v1.4.0`, 2026-12-16). Repo includes `hooks/antigravity/` (`README.md`) and `hooks/hermes/` (`rtk-rewrite/` plugin + tests). **Bypass** on `SCRIBA`, `git diff`, and `verify_move_contracts.py` so output compression never hides audit failures. |
| **`google/mantis`** (`skills/`) | `CODE-VERIFIED` *(README + `mantis-critic` header; 19 skills listed)* | `Apache-2.0` | **ADAPT [SPIKE-FIRST]** | MOVE Common *(pattern harvest → `cap-security-audit`)* | 19 modular skills (`mantis-critic`, `mantis-threat-model`, `mantis-review`, `mantis-patch`, etc.). Uses `--target_root` / `--snapshot_root` / `--state_root` + `workspace/findings/` state layout — **not** MOVE-native paths and not a cron scheduler. Harvest critic/threat-model patterns only; skip autonomous exploit repro on host/secret-bearing repos. |
| **`Agent-Reach`** (`Panniantong/Agent-Reach`) | `PRE-SCREEN (README-ONLY)` | `MIT` *(unverified file)* | **PARK** *(needs code-level check if wanted)* | Harness Local-Only (Hermes) / Personal | Overlaps `cap-web-extract`. Logged-in cookie scrapers (X/Reddit/LinkedIn/Xiaohongshu) stay out of `MOVE Common`. Public zero-auth channels only if revisited. |
| **`delegate-skills`** (`amElnagdy/delegate-skills`) | `PRE-SCREEN (README-ONLY)` | `MIT` *(unverified file)* | **SAVE FOR LATER** | Harness Local-Only | Potential `AGENTS.md` Rule #5 conflict (prescribes model/effort fleet routing); overlaps `cap-parallel-teamwork`, `cap-aside`, and `mcp-delegation-router`. |
| **`planning-with-files`** (`OthmanAdi/planning-with-files`) | `PRE-SCREEN (README-ONLY)` | `MIT` *(unverified file)* | **REJECT** *(for MOVE Common)* | Harness Local-Only *(non-MOVE repos only)* | 3-file Markdown memory (`task_plan.md`, `findings.md`, `progress.md`) conflicts with MOVE's deterministic `continuity/`, `mc_boot.py`, `session-handoff`, and `checkpoint` (dual-SoT drift). |

### Ivan Ruling & Signed Next Action
- **Ruling:** [pending]
- **Permitted Next:** Select which `CODE-VERIFIED` item(s) to install/spike (`skill-retrieval` on Hermes, `rtk` OSS Windows binary).
