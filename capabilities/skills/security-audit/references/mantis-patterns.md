# Harvested Patterns from `google/mantis`

- **Source:** `https://github.com/google/mantis/tree/main/skills` (`Apache-2.0`, Google LLC)
- **Harvested from:** `mantis-critic`, `mantis-chain`, `mantis-history`, `mantis-summarize`, `mantis-threat-model`
- **Scope:** Additive guidance for `cap-security-audit` (`v0.2.0`). Excludes Mantis's 19-skill layout, `.mantis_state.json`, and autonomous crash-reproducer execution.

## 1. Production Viability & Drift Fail-Safe (`mantis-critic`)
Check validated findings against standard **release/production config** (assertions disabled, debug flags off, dev routes absent):
- `VIABLE` — triggerable in default production build.
- `CONDITIONAL_VIABLE` — requires a non-default yet plausible prod flag/config (name it).
- `SAMPLE_OR_TEST` — confined to tests, examples, demos, or fixtures.
- `NON_VIABLE` — compiled out or blocked by non-configurable OS/runtime controls.

**Fail-safe rule:** If a finding's `snapshot_id` mismatches current code, or the file/line disappeared, **never** mark it `NON_VIABLE` (a missing file is not dead code). Default to `CONDITIONAL_VIABLE` with a drift note.

## 2. Exploit-Chain Pass (`mantis-chain`)
After individual findings are validated (`VIABLE` / `CONDITIONAL_VIABLE`), check whether 2+ findings at the **same snapshot** compose into a higher-impact violation (minimum 2 snapshot-matched links).
- **Never inherit `"reproduced"`:** a chain's reproduction status is `statically_confirmed` or `not_attempted` until tested end-to-end.
- **Entry-point privileges:** inherit `privileges_required` and `attacker_position` from the *first* link; set `user_interaction: REQUIRED` if *any* link requires it.
- **Dedupe:** sort constituent signatures (`sha256("chain|" + "|".join(sorted))[:16]`) **plus** line-inclusive `code_paths:line` tiebreak so distinct same-file bugs never collide.

## 3. VCS History Security Pass (`mantis-history`)
Before hunting blindly, screen Git history for past security fixes, reverts, and recurring defect classes (batching diffs; skipping docs/tests/huge refactors).
- **Unsupported VCS:** record `history_status: UNSUPPORTED_VCS` — never fabricate history.
- **Shallow clone:** set `history_status: PARTIAL_SHALLOW` so "no hit" is never read as "clean."
- **Rewrite guard:** before trusting cached history, verify `_analyzed_head` is still an ancestor of `HEAD` (`git merge-base --is-ancestor`). On rebase/force-push, invalidate cache.

## 4. Bottom-Up Security Summaries (`mantis-summarize`)
For large repos, summarize subdirectories post-order (local files + immediate child summaries only, skipping `node_modules`, `vendor`, `.git`, build outputs, `tests/`).
- **Clean-tree rule:** write summaries to `<active-workspace>/staging/active/`, **never** inside a read-only snapshot or dirtying target Git status.

## 5. Fail-Closed Threat-Model Intent & Snapshot Stamp (`mantis-threat-model`)
Stamp every threat model and finding set with `KB_SNAPSHOT: <commit-or-UNPINNED>`. Mark carried models `STALE` when the snapshot is unchanged/drifted.
- **Fail-closed `SAMPLE_OR_TEST_ONLY`:** only classify a whole repo as sample/test if **all 5** hold (otherwise default to `Intent: PRODUCTION`):
  1. No `CRITICAL` or `STANDARD` availability component.
  2. No server/daemon/API/endpoint, container/IaC, or CI publish/release config.
  3. No installable package, library manifest, or `main()`/CLI entrypoint.
  4. Every path sits strictly inside `test*`, `example*`, `sample*`, `tutorial`, `demo`, `docs`, or `fixtures`.
  5. No real (non-mock) untrusted external input crossing a trust boundary.
