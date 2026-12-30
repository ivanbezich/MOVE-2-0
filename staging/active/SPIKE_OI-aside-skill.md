# Operational Spike Evidence — `OI-aside-skill` (`cap-aside`)

- **Date:** 2026-12-26
- **Blueprint:** `docs/blueprints/BLUEPRINT_OI-aside-skill.md` (Slice `AS.3`)

## 1. Mode A Live Spike (`read_only` Isolated Subagent)

- **Subagent ID:** `573867cc-d2c3-45d0-8d21-b95e9fd06c45` (`TypeName: research`, `Role: Aside Mode A Spike Auditor`)
- **Contract:** `<=500`-token Mode A `read_only` capsule pointing to `aside/SKILL.md`, `registry.yaml`, `davinci/SKILL.md`, and `AGENTS.md`.
- **Verified 4-Bullet Output:**
  - **Check 1 — PASS:** `aside/SKILL.md` is 81 lines (< 150) and `davinci/SKILL.md` is 111 lines (< 150).
  - **Check 2 — PASS:** `aside/SKILL.md` contains zero hardcoded model or provider names; Step 3 delegates via abstract `config/delegation-scopes.yaml` scopes (`triage`, `bulk_synthesis`, `drafting`) and Guardrails enforce `Harness-Owned Routing (009)`.
  - **Check 3 — PASS:** `capabilities/registry.yaml` (lines 264–268) registers `id: "cap-aside"` (`name: "aside"`) with `status: "active"`, `path: "capabilities/skills/aside/SKILL.md"`, and `privacy_tier: "tier-0-public"`.
  - **Check 4 — PASS:** Operational wiring is present in both `davinci/SKILL.md` (`related_skills` at line 25 and Dynamic Delegation Protocol Rule 2 at line 68) and `AGENTS.md` (Operational Conventions, `Lightweight Side-Delegation (cap-aside)` at lines 49–51).

## 2. Mode B Live Spike (`bounded_write` Non-Overlapping Capture)

- **Artifact:** `staging/active/aside-spike-capture.md`
- **Disjoint-File Collision Guard:** Zero overlap with `aside/SKILL.md`, `registry.yaml`, `davinci/SKILL.md`, or `AGENTS.md`.
- **Git / Red Lines:** Zero destructive Git commands, zero `profile/` writes, zero Tier-2 secrets, zero remote push.
- **Receipt:** `Created staging/active/aside-spike-capture.md cleanly.`

## 3. Deterministic `R0` Verification

- `ASIDE_LINES=81 DAVINCI_LINES=111 JUNCTION_EXISTS=True`
- `py -3 -B scripts/verify_move_contracts.py --root "C:\src\move" --strict` -> `MOVE CONTRACT VERIFICATION PASSED (strict=True)` (exit `0`)
- `py -3 -B scripts/compile_mission_control.py --root "C:\src\move" --verify` -> `MISSION CONTROL VERIFY PASSED` (exit `0`)
