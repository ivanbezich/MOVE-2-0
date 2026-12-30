# Stage 3 Red-Team Critic Synthesis (`del_8c63c47a`)

- **Router:** `mcp-delegation-router:delegate_task` (`scope: deep_reasoning`, `privacy_tier: tier-0-public`)
- **Endpoint:** `gemini-ai-studio-free` (`gemini-3.5-flash-lite`, `always_free`, `3836 ms`)
- **Independence Caveat:** Same vendor family (Google/Gemini) because `oracle-ollama-arm-01` (`qwen3:30b-a3b`) returned Cloudflare HTTP 524 cold-load timeout and `local-ollama` (`qwen3:8b`) exceeded 240s in `<think>`. Schedule a true cross-family review at Gate 2 / Gate 4.

## Scoring Matrix (1–5)

| Dimension | Design A (Lifecycle-Engine-First) | Design B (Adaptive Dual-Deck Intake) | Justification |
| :--- | :---: | :---: | :--- |
| **Proportionality** | **2** | **4** | A adds schema/engine overhead on tiny tools; B adapts cleanly via profile tiers. |
| **Day-2 Upgradability & Drift Safety** | **5** | **3** | A uses 3-way merge, 3-zone partitioning, and `.move-onboarding.lock.yaml`; B relies on manual drift alerts. |
| **Brownfield Recon & Zero-Redundant Entry** | **3** | **5** | A leans on static JSON Schema intake; B uses read-only `recon_scan.py` (`<=150`-line JSON) to avoid redundant questions. |
| **Privacy/Security & Deterministic Enforcement** | **4** | **4** | Both enforce zero-daemon/zero-portal & tier-0/1 bounds; A has stricter pre-flight payload caps, B has platform guards. |
| **Human Review & Context Budget** | **4** | **4** | Both cap `AGENTS.md`, enforce Skim Cards (`<=120` words / 15 lines), and bound PR diffs (`<=300` lines). |
| **Holonic Simplicity & Maintainability** | **3** | **4** | A carries higher upfront migration-engine cost; B is lighter to maintain long term. |

## Blind Spots Flagged (with Parent Fact-Check)
1. **Local Secrets & Cross-Venture Credential Hygiene:** Valid — needs explicit zero-trust secret scanning + `${VAR_NAME}`-only contract across both Git and Drive/Sheets ops.
2. **Multi-Platform OS Divergence:** *Partially inaccurate Critic claim* — both Design A and Design B explicitly specify Windows `.gdoc` stub and `.cmd` `%`-escape guards. Still keep cross-platform PowerShell/POSIX smoke fixtures in Gate 2.
3. **One-Command Transactional Rollback:** Valid — add explicit `onboard rollback <target>` using the staging worktree/tag snapshot if an upgrade fails mid-flight.

## Winning Hybrid Architecture
- **From Design A:** Strict 3-zone partitioning (`managed_core`, `scaffold_once`, `excluded_native_tools`), machine-owned `.move-onboarding.lock.yaml` (`manifest_sha256` + version tracking), pre-flight `MAX_PATCH_BYTES` (`10 MiB`) / `MAX_FILE_BYTES` (`1 MiB`), explicit `retcode == 0`, `.rej`/conflict scan in upgrade & CI, plus **new `eject <path>` command** (fixes A's boundary-bleed weakness).
- **From Design B:** Read-only `recon_scan.py` (`<=150`-line JSON snapshot), progressive `tiny` / `app` / `venture` profiles (upgrade-in-place), 1-page `brief.md` confirm gate on `app`/`venture`, `.move/dual-deck.md` (`Operations` ↔ `Mission Control`), friction-backed `UPGRADE_REQUEST` (`>=2` fails, `>=2 hr/wk`, or safety risk), `Concept -> Alpha -> Beta -> GA`, `.move/parking-lot.md`.
- **Explicitly DROP:** Backstage-style portal server, heavy schema bureaucracy on `tiny` repos, full BMAD persona army, blind whole-repo template patching over `uv`/`poetry`/`npm` lockfiles, and auto-generated `/init` context bloat.

## 3-Persona Stress-Test Verdict
- **(a) Tiny 1-file CLI tool:** `PASS_WITH_CONDITIONS` — must bypass full intake via `tiny` profile (0–2 questions, `AGENTS.md <= 60–80` lines, 0 LLM tokens).
- **(b) Complex multi-agent software app:** `PASS` — hard `AGENTS.md` caps, `OpenSpec` deltas, `<=300`-line PR caps, and exit-`0` runtime smoke tests contain drift.
- **(c) Physical+digital revenue-seeking venture:** `PASS_WITH_CONDITIONS` — requires `.move/dual-deck.md` + Pre-Revenue Cutline + explicit external Hold Gates so legal/physical ops don't collapse under software-only workflows.
