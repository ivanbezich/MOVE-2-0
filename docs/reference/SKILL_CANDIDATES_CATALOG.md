---
catalog_id: "move-skill-candidates-catalog"
work_item: "OI-skill-candidates-catalog"
status: "active-reference"
privacy_tier: "tier-0-public"
created_at: "2026-12-22"
last_verified_against: "capabilities/registry.yaml (37 active capabilities after M10.3 consolidation of 4 core-organize-* wrappers)"
source_reports:
  - "staging/outputs/archive/skill-candidates-2026-12-15/MOVE-skill-adoption-report.md"
  - "staging/outputs/archive/skill-candidates-2026-12-15/skill-catalog.md"
  - "staging/outputs/archive/skill-candidates-2026-12-15/precanon-vet-2026-12-15-mattpocock-skills.md"
  - "staging/outputs/archive/skill-candidates-2026-12-15/precanon-vet-2026-12-15-obra-superpowers.md"
---

# MOVE 2.0 Skill Candidate Catalog

Canonical tracking list for external skill repositories and individual skills vetted for possible import into MOVE 2.0 (`capabilities/registry.yaml` tracks **active promoted skills only**).

**Allowed statuses:** `ready_to_adopt` · `spike_first` · `vet_next` · `potential_to_adopt` · `future` · `already_active` · `discard`

## 1. Ground-Truth Reconciliations Against Active Registry

The initial 2026-12-15 vetting reports predated the live `C:\src\move\` checkout. Re-checking against `capabilities/registry.yaml` (37 active capabilities after `M10.3` retired the 4 `core-organize-*` station wrappers into `execution-blueprint-planner`, alongside `cap-security-audit`, `cap-author-skill`, and `cap-web-extract`) resolved these overlaps:

| Candidate | 2026-12-15 Status | Live MOVE 2.0 Registry Match | Current Status |
| :--- | :--- | :--- | :--- |
| `mattpocock/decision-interview` | `ready_to_adopt` (pending repo) | `cap-decision-interview` (`capabilities/skills/decision-interview/SKILL.md`) | `already_active` |
| `mattpocock/handoff` | `future` (memory overlap) | `cap-session-handoff` (`capabilities/skills/session-handoff/SKILL.md`) + `scripts/mission_control_handoff.py` | `discard` (overlap) |
| `mattpocock/tdd` | `discard` (overlap) | `cap-test-driven-development` | `discard` (overlap) |
| `mattpocock/diagnosing-bugs` | `discard` (overlap) | `cap-systematic-debugging` | `discard` (overlap) |
| `mattpocock/research` | `discard` (overlap) | `cap-galileo` + `cap-grounded-citations` | `discard` (overlap) |
| `obra/superpowers` (core skills) | `future` (individual) | `cap-test-driven-development`, `cap-systematic-debugging`, `cap-completion-verifier`, `cap-git-worktree-isolation` | `discard` (block/bootstrap/telemetry) |
| `tt-a1i/archify` (core) | `potential_to_adopt` | Partial overlap with `cap-workflow-diagrams` | `potential_to_adopt` |

## 2. Active Candidate Queue

| Candidate | Source | Version / License | Privacy / Tier-1 | Status | Next Action / Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `writing-for-agents` | `https://github.com/mattpocock/skills` | `1.3.2` / MIT | Prompt-only, no telemetry (Tier-1 safe) | `ready_to_adopt` | Low risk, zero overlap; scope writes to `staging/` / staging |
| `impeccable` | `https://github.com/pbakaus/impeccable` | `4.13.22` / Apache-2.0 | 63 deterministic rules (no LLM/API key); **avoid** `live` mode & plugin hooks | `already_active` (partial fold) | **Link trap:** `dxokal/impecable` redirects to unrelated fork `hsounton/impecable`. CLI static scan (`npx impeccable detect`) folded as MOVE's **UI Anti-Slop Static Scan** in `capabilities/skills/ux-ui-engineer/references/craft-and-critique.md`. |
| `to-questionnaire` | `https://github.com/mattpocock/skills` | `1.3.2` / MIT | Prompt-only, no telemetry (Tier-1 safe) | `spike_first` | Standalone async decision questionnaire; quick local test |
| `security-audit` | `https://github.com/cloudflare/security-audit-skill` | `1.0` / MIT | MIT, zero-overlap DEC-06 fit; imported in `S-007` | `already_active` | Promoted as `cap-security-audit` (`capabilities/skills/security-audit/SKILL.md`); `references/` layout polish queued in `M11` |
| `ui-ux-pro-max` | `https://github.com/nextlevelbuilder/ui-ux-pro-max-skill` | TBD / MIT | Local Python stdlib BM25 (`search.py`); verify no remote tracking | `spike_first` | Mode A vetted (`staging/active/VET_2026-12-22-nextlevelbuilder-ui-ux-pro-max-skill.md`); compare side-by-side with `impeccable` |
| `archify` (core) | `https://github.com/tt-a1i/archify` | `3.3.5` / Apache-2.0 | Needs CLI + network audit | `potential_to_adopt` | Compare delta against `cap-workflow-diagrams` |
| `unslop` | `https://github.com/heydamir/unslop` | unknown / CC-BY-4.0 | Local prompt + scripts; attribution required | `potential_to_adopt` | Compare against `impeccable` to avoid overlapping UI skills |
| `hallmark` | `https://github.com/Nutlope/hallmark` | `2.0.0` / MIT | Together AI dependency (Tier-1 concern) | `potential_to_adopt` | Adopt only if Together AI calls can be stripped or opt-in |

## 3. Future / Parked

- `mattpocock/wait-what` — depends on `GLOSSARY.md` convention
- `mattpocock/teach` — stateful multi-session directory workspace
- `tt-a1i/archify-pr` + 4 internal archify team skills
- `heygen-com/hyperframes` (`https://github.com/heygen-com/hyperframes`, URL resolved 2026-12-22) — HTML/CSS/JS → MP4 video framework; outside current MOVE Common priorities
- Remaining 29 unvetted skills in `mattpocock/skills`
- Individual `obra/superpowers` skills (revisit only if a concrete gap surfaces beyond `core-render-*`)

## 4. Already Active / Discarded

- **Already active (`capabilities/registry.yaml`):** `decision-interview` (`cap-decision-interview`), `session-handoff` (`cap-session-handoff`), `security-audit` (`cap-security-audit`)
- **Folded as references (`capabilities/skills/implementation-guard/references/`):** `DietrichGebert/ponytail` (MIT, v5.x — distilled into `lean-coding-rules.md` + `impact-review-checklist.md`; plugin/hooks/band **not** installed)
- **Folded as notes into existing skills:** `pbakaus/impeccable` (`detect` CLI → `ux-ui-engineer/references/craft-and-critique.md` as **UI Anti-Slop Static Scan**); `mattpocock/skills` `tdd` (vertical slices, pre-agreed seams, mock-drift check → `test-driven-development/writing-good-tests.md`, preserving `RED-GREEN-REFACTOR`); `vercel-labs/skills` (`find-skills`, MIT, now supports `hermes-agent` + `antigravity` → `import-skill/SKILL.md` as **discovery-only** `DISABLE_TELEMETRY=1 npx skills find`, `npx skills add` banned)
- **Discarded:** `mattpocock/setup-matt-pocock-skills` (staging conflict), `mattpocock/{tdd,code-review,diagnosing-bugs,research,handoff}` (overlap), `obra/superpowers` (`hermes plugins install`, mandatory bootstrap, telemetry), `thedotmack/claude-mem` (Apache-2.0, v18.2.0 — default usage analytics & auto-update, out-of-Git daemon conflicts with Rules 1 & 2)

## 5. Promotion Rules

1. Run `concept-vetting` before any `spike_first` or `ready_to_adopt` promotion.
2. Verify Tier-1 compatibility (no outbound vendor telemetry or silent cloud calls).
3. Check for overlap against `capabilities/registry.yaml` before creating a new skill.
4. Keep active promoted skills in `capabilities/skills/` + `capabilities/registry.yaml`; keep candidates here.
