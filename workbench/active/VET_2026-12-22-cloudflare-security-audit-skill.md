## Pre-Canon Vetting Brief
- **Brief ID:** vet-2026-12-22-cloudflare-security-audit-skill
- **Mode:** Mode A (Single Source)
- **Source(s):** `https://github.com/cloudflare/security-audit-skill`
- **License / Author:** MIT License · Cloudflare
- **Privacy Tier & Active Workspace:** `tier-0-public` | `C:\src\move`
- **Verification Mode:** Inline verification via public web search (not an independent air-gapped GALILEO subagent)
- **R0 Verification:** `verify_move_contracts.py --root . --strict` (see session output)
- **Status:** pending-review

### Step 2 — Deconstruction (DAVINCI)
- **Core mechanism:** Multi-phase coding-agent security auditing skill (`skills/security-audit/SKILL.md`) paired with domain-specific companion guides (`AI-AND-LLM.md`, `CLIENT-SIDE.md`, `UNIT-REVIEW.md`, `VALIDATION-AND-REPORTING.md`, `THREAT-MODEL.md`). Orchestrates architectural reconnaissance, coverage-led hunting, independent adversarial validation, and machine-readable output (`findings.json`, `REPORT.md`).
- **Hidden assumptions & cost:** Multi-agent hunter/validator workflow assumes subagent delegation and sandboxed execution; substantial token burn on large codebases; best suited for on-demand security audits (not per-turn bootstrap).
- **Non-goals / boundaries:** Not a runtime WAF or static SAST binary replacement; prompt-driven source audit guidance.

### Step 3 — Claim Verification (Inline)
| Claim | Status | Basis |
| :--- | :--- | :--- |
| Repo exists at `github.com/cloudflare/security-audit-skill` | `VERIFIED` | Public GitHub search result |
| MIT License | `VERIFIED` | GitHub `LICENSE` page confirmed |
| Contains `skills/security-audit/SKILL.md` + domain guides (`AI-AND-LLM.md`, `CLIENT-SIDE.md`, `UNIT-REVIEW.md`, `VALIDATION-AND-REPORTING.md`, `THREAT-MODEL.md`) | `VERIFIED` | GitHub tree results |
| Zero telemetry / zero outbound network calls inside skill scripts | `UNVERIFIED` | Needs line-by-line inspection before promotion (`import-skill`) |
| Exact compatibility with MOVE's `<150 lines` `SKILL.md` progressive-disclosure cap | `UNVERIFIED` | Companion guides split domain depth cleanly; `SKILL.md` itself needs line-count check |

### Step 4 — Dual-Lens Audit (DAVINCI)
- **Constitutional & Invariant Check:**
  - `LAW-01` / `LAW-06` / `Rule #6` (Privacy): Clean fit for `tier-0-public` and local repos; verify no hardcoded cloud endpoints before running on `tier-1-personal-private`.
  - `Rule #5` / `009` (Model routing): Verify upstream `SKILL.md` prescribes no mandatory vendor/model names; strip any if present.
  - `DEC-06` (Separation of duties): **Strong philosophical alignment** — hunter/validator separation mirrors MOVE's Builder != Fresh Reviewer boundary.
  - `Rule #4`: Zero `personal-intelligence` coupling.
- **Baseline Weakness Check:**
  - **Genuine gap in `C:\src\move\`:** Neither `cap-system-evaluator` nor `cap-scriba` nor `cap-core-render-verify` provides dedicated multi-domain source-code security auditing (`AI-AND-LLM`, `CLIENT-SIDE`, `THREAT-MODEL`).

### Step 5 — Proposed Verdict (For Ivan Ruling)
- **Verdict:** **`Adapt [SPIKE-FIRST]`**
- **Target Plane:** `MOVE Common` (`capabilities/skills/security-audit/` after `import-skill` normalization)
- **Rationale:** High-value, zero-overlap capability with permissive MIT license and strong DEC-06 alignment. Requires line-by-line pre-promotion read to confirm zero telemetry, `009` model neutrality, and `<150 lines` progressive disclosure (using `references/` for domain guides).
- **Revisit Trigger:** On Ivan's sign-off, clone/fetch repo into scratch, run `vet_scan.py` + line-by-line audit, then run `import-skill` in an isolated worktree.

### Ivan Ruling & Signed Next Action
- **Ruling:** (pending — Keep / Adapt [SPIKE-FIRST] / Discard / Flag-for-Ivan)
- **Permitted Next:** (pending)
