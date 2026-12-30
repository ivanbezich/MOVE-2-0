---
receipt_id: "GALILEO-2026-12-27-ai-bus-drive-scheduling"
task_id: "OI-ai-bus-daily-refresh-scheduling"
capability_id: "cap-galileo"
permission_executed: "return_report"
active_workspace: "move-common"
harness: "hermes"
builder_session_id: "hermes-S-091-local"
reviewer_session_id: null
status: "completed"
privacy_tier: "tier-0-public"
sources_checked:
  - "Google Apps Script — Quotas for Google Services (developers.google.com/apps-script/guides/services/quotas)"
  - "Google Apps Script — Installable Triggers / time-driven triggers (developers.google.com/apps-script/guides/triggers/installable)"
  - "Google Drive — Drive API and MCP server quotas (developers.google.com/workspace/drive/api/guides/quotas)"
  - "Google Workspace — Usage tiers and quotas for Google Workspace APIs and MCP servers (developers.google.com/workspace/guides/quota-usage-tiers)"
  - "Google Drive Help — Use Google Drive for desktop (support.google.com/drive/answer/10838124)"
  - "Google Cloud — Execute jobs on a schedule (Cloud Run + Cloud Scheduler) (docs.cloud.google.com/run/docs/execute/jobs-on-schedule)"
  - "Local repo: scripts/ai_bus.py (LocalTransport, cmd_project), staging/active/project_personal_ai_bus.py, C:\\src\\move git remote (github.com:ivanbezich/MOVE-2-0.git), Windows Task Scheduler (\\Gemini_AI_Bus_Sync disabled)"
---

# GALILEO Return Report: Scheduled File Landing in Google Drive Without API Restrictions

> **Permission Boundary (`006`):** `return_report` only — non-authoritative findings staged in `staging/active/`; index entries added to `docs/knowledge/galileo-index.json`. Zero mutations to `continuity/`, `governance/`, or `profile/`. No implementation performed.

## 1. Question

> "Can we run a cron job from Google scripts (Apps Script) so the AI Bus refresh avoids Drive API restrictions? Note Ivan also has the local mounted sync `G:` drive (Google Drive for desktop)."

## 2. Findings

### 2.1 What is actually restricted today
- Drive API quota is charged **per Google Cloud project** (`Drive API and MCP server quotas`, updated 2026-12-12): *per minute per project 1,000,000 quota units*, per minute per user per project 325,000 units, per day per project 1 TiB egress (not yet enforced). Exceeding yields `403 User rate limit exceeded` / `429 Rate limit exceeded` with exponential-backoff guidance.
- The 2026-12-27 403s hit the OAuth client's shared project `1071006060591` (`defaultPerMinutePerProject = 12000`, "Previous quota: Requests per minute"). Moving the call's `X-Goog-User-Project` to Ivan's own project (`gen-lang-client-0854690311`) moved consumption to a private bucket — mitigation, not elimination: it still depends on Google OAuth + Drive REST availability and policy.
- Direction of travel: Google Workspace is standardizing API access (`Usage tiers and quotas…`, updated 2026-12-09). Standard Tier is default/free; GA Workspace MCP servers capped at 5,000 requests/day/project/product; **from 2027-02-01 external AI agents must use Google Workspace MCP servers or `gwscli`**; **from 2027-04-01 standard usage limits are enforced across all Cloud projects**. Any design that minimizes REST API dependence is more future-proof.

### 2.2 Option A — Apps Script time-driven trigger ("cron from Google")
- Mechanically valid cron: installable *time-driven (clock) triggers* run "as frequently as every minute or as infrequently as once per month", always under the creator's account, and are subject to Apps Script trigger quota limits.
- Hard quota envelope (`Quotas for Google Services`, updated 2026-09-03): **Triggers total runtime 90 min/day (consumer gmail.com) / 6 hr/day (Workspace)**, **script runtime 6 min/execution**, **URL Fetch 20,000 calls/day** (consumer), **20 triggers per user per script**, quotas per user reset 24 h after first request; quota errors throw exceptions and stop the script.
- **Fatal limitation for this use case:** Apps Script runs in Google's cloud and can only read Drive/Workspace data — it **cannot read `C:\src\move\` (the Git source of truth), `continuity/` mission-control snapshots, or `profile/` (tier-1 personal private)**. `MOVE_CORE_DIGEST.md` and `MISSION_CONTROL_SUMMARY.md` are compiled locally from the repo (`scripts/ai_bus.py build_core_digest/build_mc_summary` → `compile_mission_control.build_snapshot`), and the Personal bus must be built locally because it reads `profile/` read-only and runs the Tier-2 secret scan + PII redaction (`project_personal_ai_bus.py`). Apps Script would therefore be a **copier between Drive folders or a freshness watchdog**, not the producer.
- Also note: if an Apps Script project uses the **Drive Advanced Service (Drive API v2)** it consumes Drive API quota of the script's linked Cloud project; only the built-in `DriveApp` service avoids Drive REST quota (and is bounded by Apps Script quotas above).

### 2.3 Option B — Local scheduler + write into the Drive for desktop mount (`G:`) — zero API calls
- Google Drive for desktop exposes Drive as a mounted drive; **"any edits you make to files sync automatically to your computer and to Google Drive"** (Drive Help 10838124). Writing plain files into `G:\My Drive\00_MOVE_Engine\...` is a local filesystem operation; the Drive client performs the upload. **No OAuth token, no Drive REST call, no project quota.**
- This is already how the **Personal bus** works: `project_personal_ai_bus.py` wrote `G:\My Drive\00_MOVE_Engine\02_Personal_Private\AGENTS.md` + `01_Digests\PERSONAL_DIGEST.md` on 2026-12-27 13:49 UTC and DriveFS synced them (folder mtime updated). It never touched the Drive API.
- `scripts/ai_bus.py` already contains a **`LocalTransport`** (list/ensure_subfolder/upload_or_update/download via plain `shutil` into a directory) selected by `--transport local` or when `MOVE_AI_BUS_TIER0_LOCAL_DIR` / `ai_bus.tier0_local_dir` resolves to a local directory. Pointing it at `G:\My Drive\00_MOVE_Engine\01_AI_Bus` would let `project` land the same 4 files with zero API usage.
- Trade-offs: the PC must be on and Drive for desktop running at trigger time (true of any local cron); DriveFS sync has a short delay and reports conflicts if the same file is also written by another writer (keep one writer per file); the `G:` mount is per-user session (Ivan's account — already the account that owns the bus).
- Scheduling itself: Windows Task Scheduler or Hermes cron — replacing the dead `\Gemini_AI_Bus_Sync` task (Tool 03.01, disabled, points at removed `C:\Workspace\*` paths).

### 2.4 Option C — Local scheduler + Drive API with own quota project (state after today's fix)
- `MOVE_GDRIVE_QUOTA_PROJECT_ID=gen-lang-client-0854690311` (Hermes-Agent, Drive API already enabled) bills `--quota_project_id` to Ivan's own project bucket. Works, verified 2026-12-27 13:50 UTC.
- Still needs OAuth client + Drive REST; subject to future policy changes (§2.1); fine for low-volume writes/reads (dozens of calls/day) and needed anyway for `intake-check`/`ingest` remote reads unless those also read `G:`.

### 2.5 Option D — Google Cloud Scheduler → Cloud Run job (or Function), service account
- Real Google-side cron on Ivan's own Cloud project (`gcloud scheduler jobs create http … --uri=…/jobs/JOB:run --oauth-service-account-email …`), independent of the PC, quota billed to Ivan's project; requires enabling Cloud Scheduler/Run, billing account, IAM roles (`cloudscheduler.admin`, `run.invoker`), container build. Tier-0 only (tier-1 must stay local); content still has to come from the repo (GitHub or Drive copy).

### 2.6 Option E — GitHub Actions scheduled workflow (repo remote is `git@github.com:ivanbezich/MOVE-2-0.git`)
- Cloud cron on GitHub runners, can regenerate tier-0 digests from the pushed repo and upload via rclone/Drive API. But: requires pushing to a shared remote (currently a Red Line hold), storing Drive credentials as GitHub secrets (tier-2 cloud exposure), no access to `profile/` (tier-1), and an external dependency.

## 3. Comparison

| Criterion | A Apps Script cron | B Local cron → `G:` mount | C Local cron → Drive API (own project) | D Cloud Scheduler → Cloud Run | E GitHub Actions |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Avoids Drive API quota entirely | Partial (DriveApp only; advanced service uses project quota) | **Yes** | No (own project quota) | No (own project quota) | No / rclone quota |
| Can compile tier-0 digests from repo | **No** (no local FS) | **Yes** | Yes | Only if repo mirrored to cloud | Yes (if pushed) |
| Can build tier-1 Personal bus (scan/redact `profile/`) | **No** | **Yes** | Yes | No | No |
| Runs without PC on | Yes | No | No | Yes | Yes |
| New cloud setup / billing / secrets | Low (script project) | None | Already done | High (billing, IAM, image) | Medium (secrets) |
| Policy future-proof (2027 MCP/enforcement) | Risky for Drive REST; DriveApp stays Apps Script quota | **Strongest** — no REST at all | Medium | Medium | Medium |

## 4. Findings vs. Decisions (`006` Boundary)
- **Verified findings:** (1) Drive API quota is per Cloud project and today's 403 came from a shared OAuth project; (2) Apps Script time-driven triggers are real cron but quota-capped (90 min/day trigger runtime, 6 min/execution for consumer accounts) and cannot read the local repo/`profile/`; (3) Drive for desktop mount writes sync automatically and need no API call — already proven by the Personal bus; (4) `ai_bus.py` has a built-in `LocalTransport` that writes the same projection files to a local directory.
- **Recommended (for Principal ruling, not yet applied):** Option **B** as the primary daily scheduler — local cron (Hermes cron or Windows Task Scheduler) running `scripts/ai_bus.py project --transport local` (target `G:\My Drive\00_MOVE_Engine\01_AI_Bus`) and `project_personal_ai_bus.py --json`; keep Option C's quota-project override for API reads (`intake-check`/`ingest`) and manual runs; optionally an Apps Script trigger as a lightweight **freshness watchdog** (it can read Drive files and email if digests are stale — it cannot generate them).
- **Open items for the plan:** (a) confirm `--transport local` writes the same 4 files with the same layout into `01_AI_Bus` (`01_Digests/`, `02_Outbox/_index.md`) and that DriveFS sync completes before the next peek; (b) choose scheduler (Hermes cron vs Windows task) and time (e.g. daily 06:30 America/Chicago); (c) retire or re-point the disabled `\Gemini_AI_Bus_Sync` task; (d) decide whether `intake` reads also switch to the `G:` mount or stay on the API (quota-project mitigated).
- **Permitted next:** Principal choice of option; then a small implementation step (config + scheduler + smoke test) — no code changes made yet per instruction.
