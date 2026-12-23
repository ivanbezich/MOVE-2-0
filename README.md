# MOVE 2.1 — Model for Virtuous Operational Evolution

**Version:** `2.1.0` · **Layer:** MOVE Common (`tier-0-public`) · **Canonical Root:** `C:\src\move\` (`~/src/move/` on Unix)

MOVE 2.1 is a personal and multi-agent AI operating ecosystem built for **accountable continuity**. Any fresh AI session or human operator can recover what was approved, what remains open, and what may be done next from authoritative Git records (`continuity/`, `governance/`, `capabilities/`) without relying on old chat history.

---

## Resume Mission Control

On Windows, prefer `py -3 -B scripts/compile_mission_control.py --root . --pickup` when the harness bundles a different Python. Historical reviews describe the state at the time of review.

Maintain `scope` and `decisions_due` with the current handoff. List only the questions that actually require Ivan for this conversation. An empty list records no outstanding request. Omission means unknown. A backlog flag does not create a question here.

After check-in, open MOVE Common alone. Run `python scripts/compile_mission_control.py --root . --pickup` with PyYAML installed. Add `--topic MC1` through `--topic MC6` for a specific design. Schema verification (`--verify`) also requires jsonschema. Use the [local pickup index](continuity/pickup.yaml) and [current decisions](continuity/current-state.yaml) if the command is unavailable. Report any unchecked sources. Never infer approval from a saved view.

Exit 0 means the saved snapshot matches the checked local inputs. Holds and evidence warnings still apply. Exit 1 signals a stale or missing view. Review discrepancies before regenerating with `python scripts/compile_mission_control.py --root . --format all` and checking `--verify`. Exit 2 means pickup is blocked. Preserve pending records and investigate the reported gap. When handing off, update the index and named checkpoint together, then refresh the derived views.

## Constitutional Rules (`AGENTS.md`)

1. **One Active Workspace Per Session:** Strictly one active workspace per session; zero cross-workspace `profile/` merging or symlinks.
2. **Write Boundaries:** `profile_write: approval_required` (human-approved writes only); `workbench_write: autonomous` (`workbench/{inbox,active,outputs}/`).
3. **Zero Nested `.git` Directories:** All MOVE 2.0 repositories under `<SRC_ROOT>` (`C:\src\` on Windows; `~/src/` on Unix) are independent sibling repositories.
4. **Zero `personal-intelligence` Dependency:** `C:\src\move\` has zero `personal-intelligence` dependency, path reference, or runtime import.
5. **Harness-Owned Model Routing (`009` & `P-02`):** The active harness decides model routing. `config/routing.yaml` is prohibited.
6. **Tier-1 Endpoint Bans:** `tier-1-personal-private` data is strictly barred from AutoClaw and free/logging endpoints.
7. **Tier-2 Secret Hygiene:** Secrets are never stored in Git or `workspace.yaml`. Use `${VAR_NAME}` placeholders only.
8. **GALILEO Research Routing (`006`):** All research and deep dives route through `galileo` under the 3-permission boundary (`return_report`, `file_approved_finding`, `adopt_as_authoritative`).

---

## C.O.R.E. Engine vs. Capabilities

MOVE separates **lifecycle states** from **role capabilities**:

- **C.O.R.E. / `COREstream` Lifecycle Engine:** Moves work items through four depth-2 subsystems (`Max Fractal Depth = 2`) and four HITL Macro-Gates (`LAW-01`):
  1. **CONCEIVE (`COREspark`)** — `CLARIFY → SHAPE → FRAME → STABILIZE` → **Gate 1**
  2. **ORGANIZE (`COREpulse`)** — `ANALYZE → STRUCTURE → BLUEPRINT → VALIDATE` → **Gate 2**
  3. **RENDER (`COREpump`)** — `STAGE → SCAFFOLD → FABRICATE → SMOKE-TEST` → **Gate 3**
  4. **EVOLVE (`COREpurify`)** — `INSPECT → REFINE → CERTIFY → HARVEST` → **Gate 4**
- **Capabilities (`capabilities/registry.yaml`):** Role responsibilities invoked across C.O.R.E. states, including `davinci`, `product-manager`, `systems-analyst`, `galileo`, `solution-architect`, `technical-writer`, `scriba` (Git/GitHub Ops, Git SoT truth-checking, `scriba-folio-ready` certification, generic projection deltas), and `folio` (outward `tier-0-public` bundles & DevRel tutorials/quickstarts).

---

## Quickstart (`R0` Contract Verification)

Verify repository contracts, schemas, secret hygiene, and continuity records deterministically:

```powershell
python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict
```

---

## Repository Map

| Path | Purpose |
| :--- | :--- |
| [`AGENTS.md`](AGENTS.md) | Constitutional rules for all AI participants and operators |
| [`manifest.yaml`](manifest.yaml) | MOVE Common layer manifest (`tier-0-public`, zero `personal-intelligence` dependency) |
| [`governance/`](governance/) | Lifecycle (`core-lifecycle.md`), data classification, [federated participant trust](governance/federated-participant-trust.md), GALILEO charter, harvest protocol |
| [`capabilities/`](capabilities/) | Canonical capability registry (`registry.yaml`) and modular skills (`skills/*/SKILL.md`) |
| [`config/schema/`](config/schema/) | JSON Schema for workspace manifests and descriptors (`workspace.schema.json`) |
| [`continuity/`](continuity/) | Authoritative `current-state.yaml` and milestone `receipts/` |
| [`docs/ROADMAP.md`](docs/ROADMAP.md) | Canonical MOVE 2.1 milestone roadmap (`M10`–`M12`) |
| [`docs/architecture/`](docs/architecture/) | [`MOVE_2_1_HOLONIC_ARCHITECTURE.md`](docs/architecture/MOVE_2_1_HOLONIC_ARCHITECTURE.md), [`MOVE_2_0_SYSTEM_MANUAL.md`](docs/architecture/MOVE_2_0_SYSTEM_MANUAL.md), and [`CORE_COREstream_Engine_Whitepaper.md`](docs/architecture/CORE_COREstream_Engine_Whitepaper.md) |
| [`docs/blueprints/`](docs/blueprints/) | Gate-2 Execution Blueprints (`BLUEPRINT_<ID>-<slug>.md`) |
| [`scripts/`](scripts/) | Deterministic `R0` contract verifier (`verify_move_contracts.py`) |
| [`templates/`](templates/) | G4b holistic execution templates (`templates/g4b/`) |
| [`workspaces/`](workspaces/) | `_template/` and `descriptors/` (`ivan-bezich.yaml`, `opusmorph.yaml`) |
| [`.github/`](.github/) | CI contract gate (`workflows/move-contracts.yml`) and `DEC-06` PR template |
