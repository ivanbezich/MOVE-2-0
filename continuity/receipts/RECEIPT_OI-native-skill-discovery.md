---
receipt_id: RECEIPT_OI-native-skill-discovery
item_id: OI-native-skill-discovery
task_id: OI-native-skill-discovery
phase: EVOLVE
subsystem: COREpurify
status: CLOSED
gate_status: CLOSED
privacy_tier: tier-0-public
builder_session_id: "30e51d62-cdc3-4807-8bca-49a276613ab6"
reviewer_session_id: "74479918-b3cf-45ec-8025-016241263ba9"
anchored_sha: "be8e341"
harvest_status: complete
harvest_audit:
  skill_workflow: "none (machine-local Hermes/Codex configuration only)"
  prompt_pattern: "none"
  template_boilerplate: "none"
  decision_lesson: "Machine-local windows-harness-cli-hygiene.md rule and AGENTS.md Rule 9 update applied via /learn"
  identity_context: "OI-native-skill-discovery CLOSED; Hermes, Codex, and Antigravity all discover MOVE skills natively."
lessons_learned:
  - Hermes render_launch_skills resolves -s/--skills before binding --in cwd, so repo skill directories must be listed in skills.external_dirs alongside trusted_project_dirs.
  - A gitignored NTFS Junction at .agents/skills -> capabilities/skills enables native Codex skill discovery without tracking symlinks in Git.
  - Invoking native codex.exe directly with DEVNULL stdin and file-redirected stdout/stderr avoids Windows codex.cmd pipe hangs.
findings_vs_decisions:
  findings:
    - "Hermes initial (PID 3188, 53.53s, sha256=2fab6bbc6af7...) and restart (PID 31204, 53.13s, sha256=1bdc1858c60f...) PASSED with -s davinci preload and native skill_view loads."
    - "Codex initial (PID 49060, 51.93s, sha256=907cf7ddeec7...) and restart (PID 28916, 71.08s, sha256=f61123cfad98...) PASSED under --sandbox read-only via .agents/skills."
    - "Antigravity native skill loading and verify_move_contracts.py --strict remain intact."
  approved_decisions:
    - "Ivan authorized Hermes skills.external_dirs + gitignored .agents/skills Junction, approved /learn rules, and approved closing OI-native-skill-discovery on 2026-12-25."
  open_items:
    - "None for OI-native-skill-discovery; remaining backlog tracked in Mission Control."
  permitted_next:
    - "Select the next Mission Control priority (e.g., OI-gdrive-concept-intake-audit, OI-future-repos, or OI-a2a-acp-inter-agent-protocol)."
---

# Receipt — `OI-native-skill-discovery` (`CLOSED`)

## Root Causes & Fixes
1. **Hermes (`unknown_skill` on `-s` preload):** `gateway/session_policy.py` (`render_launch_skills`) resolves preloaded skills on the gateway process before binding `--in <cwd>`. Added `C:\src\move\capabilities\skills` to `skills.external_dirs` in `C:\Users\Ivan\AppData\Local\hermes\config.yaml` (backed up to `config.yaml.pre-skill-discovery.bak`).
2. **Codex (missing discovery path):** Added a gitignored NTFS Junction `C:\src\move\.agents\skills -> C:\src\move\capabilities\skills` (with `.agents/.gitignore` containing `/skills` and `/.gitignore`) so Codex discovers MOVE skills natively in `--sandbox read-only` without weakening sandboxing or committing symlinks.

## Live Verification Summary (`initial` + `restart`)
Both Hermes and Codex natively invoked `davinci` (`cap-davinci@0.3.2`) without manual file paths or pasted contracts, verified `cap-ai-systems-engineer@0.1.1` and `cap-business-org-architect@0.1.1` against `capabilities/registry.yaml`, routed shared state migration to AI Systems Engineer and absent-approver onboarding to Business & Org Architect, and noted reader compatibility, rollback evidence, and the approval hold:
- **Hermes:** `initial` PID `3188` (`rc=0`, `53.53s`), `restart` PID `31204` (`rc=0`, `53.13s`).
- **Codex (`--sandbox read-only`):** `initial` PID `49060` (`rc=0`, `51.93s`), `restart` PID `28916` (`rc=0`, `71.08s`).
- **Antigravity:** Untouched; `verify_move_contracts.py --strict` **PASS**.
