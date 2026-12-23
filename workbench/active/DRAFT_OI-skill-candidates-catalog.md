---
item_id: "OI-skill-candidates-catalog"
status: "draft"
privacy_tier: "tier-0-public"
created_at: "2026-12-22"
author_harness: "antigravity"
source_reports:
  - "workbench/inbox/skill-candidates-2026-12-15/MOVE-skill-adoption-report.md"
  - "workbench/inbox/skill-candidates-2026-12-15/skill-catalog.md"
  - "workbench/inbox/skill-candidates-2026-12-15/precanon-vet-2026-12-15-mattpocock-skills.md"
  - "workbench/inbox/skill-candidates-2026-12-15/precanon-vet-2026-12-15-obra-superpowers.md"
registry_checked_against: "capabilities/registry.yaml (38 active capabilities)"
---

# Draft: MOVE 2.0 Skill Candidate Catalog (`OI-skill-candidates-catalog`)

> **Parallel-session note:** Drafted strictly under `workbench/active/` with zero mutations to `continuity/` or `capabilities/`.

## 1. Ground-Truth Reconciliations Since 2026-12-15

The four 2026-12-15 reports were generated when the MOVE engine repo was absent (`C:\Workspace\move`). Re-checking against the live `C:\src\move\capabilities\registry.yaml` (38 active capabilities) changes several preliminary statuses:

| Candidate | 2026-12-15 Status | Live MOVE 2.0 Reality (`capabilities/registry.yaml`) | Updated Recommendation |
| :--- | :--- | :--- | :--- |
| `mattpocock/grill-me` | `ready_to_adopt` (pending repo) | **`cap-grill-me` already active** (`capabilities/skills/grill-me/SKILL.md`) | **`already_active`** (no import needed; close loop) |
| `mattpocock/handoff` | `future` (Hermes memory overlap) | **`cap-hand-off` already active** (`capabilities/skills/hand-off/SKILL.md`) + `scripts/mc_handoff.py` | **`discard` (overlap)** unless a specific delta is needed |
| `mattpocock/tdd` | `discard` (overlap) | Overlaps **`cap-core-render-tdd`** | **`discard` (overlap)** |
| `mattpocock/diagnosing-bugs` | `discard` (overlap) | Overlaps **`cap-core-render-debug`** | **`discard` (overlap)** |
| `mattpocock/research` | `discard` (overlap) | Overlaps **`cap-galileo`** + **`cap-grounded-citations`** | **`discard` (overlap)** |
| `obra/superpowers` (core skills) | `future` (individual) | Overlaps **`cap-core-render-tdd`**, **`cap-core-render-debug`**, **`cap-core-render-verify`**, **`cap-core-render-worktree`** | **`discard` (block/bootstrap/telemetry)**; individual skills only if a specific gap emerges |
| `tt-a1i/archify` (core) | `potential_to_adopt` | Partial overlap with **`cap-move-workflow-diagrams`** | **`potential_to_adopt` [SPIKE-FIRST]** — compare vs `move-workflow-diagrams`, verify CLI & offline/network behavior |

## 2. Resolved Truncated URLs

All three blocked URLs from `skill-catalog.md` are now resolved via web search:

| # | Truncated Entry | Resolved Canonical GitHub URL | Summary |
| :--- | :--- | :--- | :--- |
| 8 | `cloudflare/securit...` | `https://github.com/cloudflare/security-audit-skill` | MIT-licensed coding-agent source-code security audit skill (`security-audit`, multi-phase hunter/validator workflow). Strong candidate for a future `precanon-vet` pass. |
| 9 | `heygen-com/hyperfr...` | `https://github.com/heygen-com/hyperframes` | Open-source agent-native HTML/CSS/JS → MP4 video framework (local FFmpeg or cloud rendering). Defer unless video generation is needed. |
| 10 | `nextlevelbuilder/u...` | `https://github.com/nextlevelbuilder/ui-ux-pro-max-skill` | Local Python BM25 searchable UI/UX design-system database (~80 styles, palettes, font pairings, 20+ stacks). Strong complement to compare alongside `impeccable` / `unslop` / `hallmark`. |

## 3. Consolidated Candidate Table (Proposed Formal Catalog)

### A. Ready to Adopt / Spike-First (Next Wave)
| Candidate | Source | License | Privacy / Tier-1 | Recommended Action |
| :--- | :--- | :--- | :--- | :--- |
| `writing-for-agents` | `mattpocock/skills` (v1.3.2) | MIT | Prompt-only, no telemetry (Tier-1 safe) | **`ready_to_adopt`** — low risk, no active overlap; scope writes to `workbench/` / staging |
| `impeccable` | `pbakaus/impeccable` (v4.13.16) | Apache-2.0 | 63 deterministic rules (no LLM/API key); explicit Hermes plugin support | **`spike_first`** — audit CLI binary & MCP `browser_*` network behavior before promoting |
| `to-questionnaire` | `mattpocock/skills` (v1.3.2) | MIT | Prompt-only, no telemetry (Tier-1 safe) | **`spike_first`** — standalone async decision questionnaire; quick local test |
| `security-audit` | `cloudflare/security-audit-skill` | MIT | Needs `precanon-vet` | **`vet_next`** — high MOVE value (security/audit complement to `system-evaluator` / `scriba`) |
| `ui-ux-pro-max` | `nextlevelbuilder/ui-ux-pro-max-skill` | Needs check | Local Python BM25 script (`search.py`) | **`vet_next`** — compare with `impeccable`, `unslop`, `hallmark` as a single UI-craft bundle decision |
| `archify` (core) | `tt-a1i/archify` (v3.3.5) | Apache-2.0 | Needs CLI + network audit | **`potential_to_adopt`** — compare delta against `cap-move-workflow-diagrams` |
| `unslop` | `heydamir/unslop` | CC-BY-4.0 | Local prompt + scripts; attribution required | **`potential_to_adopt`** — compare against `impeccable` to avoid overlapping UI skills |
| `hallmark` | `Nutlope/hallmark` (v2.0.0) | MIT | Together AI dependency (Tier-1 concern) | **`potential_to_adopt`** — adopt only if Together AI calls can be stripped or opt-in |

### B. Future / Parked
- `mattpocock/wait-what` (depends on `GLOSSARY.md` convention)
- `mattpocock/teach` (stateful multi-session directory workspace)
- `tt-a1i/archify-pr` + 4 internal archify skills
- `heygen-com/hyperframes` (HTML→MP4 video; outside current MOVE Common priorities)
- Remaining 29 unvetted skills in `mattpocock/skills`
- Individual `obra/superpowers` skills (only if a concrete gap surfaces beyond `core-render-*`)

### C. Already Active / Discarded
- **Already active:** `grill-me` (`cap-grill-me`), `hand-off` (`cap-hand-off`)
- **Discarded:** `mattpocock/setup-matt-pocock-skills`, `mattpocock/{tdd,code-review,diagnosing-bugs,research}`, `obra/superpowers` (plugin install, mandatory bootstrap, telemetry), `vercel-labs/skills` (`find-skills`)

## 4. Open Decisions for Ivan

1. **Canonical catalog location:** Should the formal candidate catalog live at:
   - `docs/reference/SKILL_CANDIDATES_CATALOG.md` (discoverable human/agent reference), **or**
   - `capabilities/candidates/catalog.md` (co-located with `capabilities/registry.yaml`, kept clearly separate from active skills)?
2. **First spike batch:** Which candidates do you want to promote/spike first?
   - Option A: `writing-for-agents` + `to-questionnaire` (prompt-only, zero deps) + `impeccable` (UI craft spike)
   - Option B: Run `precanon-vet` on `cloudflare/security-audit-skill` and `nextlevelbuilder/ui-ux-pro-max-skill` first, then pick winners in one pass
   - Option C: Defer spikes; just finalize and commit the catalog doc for now
3. **UI skill deduplication:** Should we evaluate `impeccable` + `unslop` + `hallmark` + `ui-ux-pro-max` as **one** competitive comparison (pick 1 winner) rather than adopting multiple overlapping UI skills?
