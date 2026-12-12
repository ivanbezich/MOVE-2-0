## Summary

- **Item / Blueprint ID:** `<OI-NNN | MXX-slug>`
- **Blueprint / Artifact Pointer:** `<repo-relative path>`

## `DEC-06` Fresh-Context Review Check (Mandatory)

- **`builder_session_id`:** `<COREpump builder session ID>`
- **`reviewer_session_id`:** `<COREpurify reviewer session ID — must differ from builder_session_id>`
- [ ] Confirmed `builder_session_id != reviewer_session_id` (or explicit Commander waiver attached)

## `R0` Verification & Privacy-Tier Check

- [ ] `python scripts/verify_move_contracts.py --root . --strict` passed (exit `0`)
- [ ] Privacy tier verified (`tier-0-public` only; zero `tier-1-personal-private`, zero `tier-2-local-only`, zero `personal-intelligence` dependency)
- [ ] Zero literal secrets (`ghp_`, `github_pat_`, `gho_`, `ghs_`, `ghr_`, embedded remote URL credentials)
- [ ] Zero `mode: private-vault` remote or exposure
