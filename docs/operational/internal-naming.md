# Internal Naming Standard (`1.0.0`)

**Internal Naming Standard (`1.0.0`):**
- Functional internal names follow `governance/internal-naming.md` and `governance/internal-naming-vocabulary.yaml` (use `capabilities/skills/internal-naming/SKILL.md` for functional names and `capabilities/skills/system-naming/SKILL.md` for branded identities).
- Independently owned apps declare `application-naming.yaml` at the app root and validate with `py -3 -B scripts/check_application_naming.py --root . --common --app <path>/application-naming.yaml` (or `naming/check_application_naming.py --root . --app application-naming.yaml` inside provisioned workspaces).
- Existing pre-Phase-2.5 workspaces can install the `1.0.0` local `naming/` baseline with `py -3 -B C:/src/move/scripts/install_naming_baseline.py --dest <workspace_root>`.
