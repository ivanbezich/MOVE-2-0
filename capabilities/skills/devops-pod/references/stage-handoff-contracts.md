# Stage Handoff Contracts, Pause Packet & Intent Logs (`cap-devops-pod`)

## 1. Deterministic deterministic script Stage Gates (Policy-Before-Action)

| Gate | Transition | Mandatory deterministic script Evidence Before Proceeding |
| :--- | :--- | :--- |
| **Gate A** | Spec / Design → UX/UI & Build | Method Path declared (`BIND` / `SPIKE` 6-line Experiment Contract / `DEFINE-FIRST`, see [workflow-menu.md](../../../../docs/operational/workflow-menu.md)); approved Gate-2 `BLUEPRINT_*.md` for `governed`/`DEFINE-FIRST`; **Must-Load Inputs** verified for UI builds (`PRODUCT.md`, `DESIGN.md`, Brand Guide, core view parity checklist); isolated worktree (`cap-git-worktree-isolation`) when multi-file/risky. |
| **Gate B** | UX/UI + Build → Post-Build `cap-deployment-operations` | Passing unit/integration tests + static build (`tsc` / `vite build`), closed-loop `chrome-devtools` + `a11y-debugging` pass (for UI), `application-naming.yaml` parity, and runtime contract (`bind_host`, `port`, `health_endpoint`, `${VAR_NAME}` env placeholders). |
| **Gate C** | Post-Build `cap-deployment-operations` → Verification & Release | Passing 1-command local launcher + `/api/health` probe, zero Tier-2 secrets in Git, loopback/auth boundary verified, `py -3 -B scripts/deployment_gate.py --root . --mode gate3` PASS (includes `verify_move_contracts.py --strict`, downstream consumer impact sweep, view freshness, and conditional live HTTP probe). |
| **Gate D** | Verification & Release → Gate-4 | Fresh-context Independent Implementation Review reviewer `ACCEPT` (`reviewer_session_id != builder_session_id`) + `RECEIPT_*.md` + Red Line pause packet if any external release/push is requested. |

---

## 2. Spec-Grounded CIV Check (Avoiding "Green-But-Broken")
- Verifier must cross-check implemented behavior against **all** acceptance criteria in `BLUEPRINT_*.md` (plus `PRODUCT.md` and `DESIGN.md` for UI), not merely confirm that existing unit tests pass.
- Any Anti-Rework Escalation Rule 2-strike failure halts the active seat and escalates rather than looping.

---

## 3. GitOps Safety Anchor & "Anatomy of a Good Pause"
- All launcher, packaging, tunnel config, and infra changes must be committed/tracked in Git rather than applied as ad-hoc live mutations.
- Whenever `cap-devops-pod` hits a Red Line (spend, `profile/`, secret/privacy boundary, external deploy/`git push`, or Gate-4), it must present:
  1. **Exact Diff / Scope:** Files and state changes ready for review.
  2. **Deterministic Pre-Check Output:** Fresh deterministic script test, build, health-probe, and `verify_move_contracts.py --strict` results.
  3. **Explicit Rollback Plan:** Exact revert command or previous commit SHA if anything regresses.

---

## 4. Agent Intent Logs
Record *why* non-obvious architectural, UX, or operational trade-offs were chosen (not just command logs) in the workspace's `DESIGN.md`, `continuity/receipts/RECEIPT_*.md`, or `continuity/events.jsonl` so future sessions and Independent Implementation Review reviewers can audit intent.
