---
name: workspace-resource-query
capability_id: cap-workspace-resource-query
description: >-
  Query MOVE 2.0 workspace descriptors (workspaces/descriptors/*.yaml) and capability registry (capabilities/registry.yaml) for available workspaces, isolation tiers, and active capabilities.
version: "0.2.0"
author: ivan-bezich
license: MIT
platforms: ['windows']
domain: resource-query
privacy_tier: tier-0-public
dependencies: "zero personal-intelligence dependency"
maturity: active
provenance:
  created_by: ivan-bezich
  created_at: "2026-11-30"
  source_agent: ivan-bezich
  source_tool: skill_manage
  context: resource-registry-query
  imported_from: null
compatible_participants:
  - hermes
  - ivan-bezich
  - antigravity
  - chatgpt
  - ollama-local
tags: ['workspace-resource-query', 'move', 'workspaces', 'registry', 'davinci']
related_skills: ['execution-blueprint-planner', 'solution-architect']
---

# MOVE Resource Query Skill

## When to Use

Use this skill when an agent (`davinci`, `solution-architect`, `execution-blueprint-planner`, Antigravity, Hermes) needs to **discover active MOVE 2.0 workspaces and capabilities** for solution architecture:

- "Which user/organization workspaces are registered and what are their isolation tiers?"
- "Where does `ivan-bezich` store `skills/`, `workbench/`, and `profile/`?"
- "Which capabilities are currently `active` in MOVE Common?"
- "What write permissions (`profile_write`, `workbench_write`) apply to this workspace?"

## Registry & Descriptor Locations

- **Workspace Descriptors:** `C:\src\move\workspaces\descriptors\*.yaml` (validated against `C:\src\move\config\schema\workspace.schema.json`)
- **Capability Registry:** `C:\src\move\capabilities\registry.yaml`
- **Workspace Resource / Tech-Stack Register:** `<active_workspace>/resources.json` (validated against `C:\src\move\config\schema\resource-register.schema.json`, template at `C:\src\move\workspaces\_template\resources.json`)

## Resource Register CLI (deterministic script: `scripts/resource_register.py`)

Use `scripts/resource_register.py` to query, stage, promote, and validate workspace compute/cloud/SaaS/hardware resources:

```powershell
python C:\src\move\scripts\resource_register.py query --register <active_workspace>\resources.json --status active --format markdown
python C:\src\move\scripts\resource_register.py query --register <active_workspace>\resources.json --include-register C:\src\organizations\move-infra\resources.json --format markdown
python C:\src\move\scripts\resource_register.py stage --register <active_workspace>\resources.json --id <slug> --name "<name>" --category <compute|cloud|storage|network|domain|ai_model|saas|database|hardware|integration|other> --provider "<provider>" --cost-tier <always_free|free|trial_credit|paid|local_owned|unknown> --surfaced-by <galileo|solution-architect|davinci|human>
python C:\src\move\scripts\resource_register.py promote --register <active_workspace>\resources.json --id <slug> --status active
python C:\src\move\scripts\resource_register.py validate --register <active_workspace>\resources.json
```

Rules:
- Never store literal secrets, API keys, or cloud OCIDs in `resources.json` (`${VAR_NAME}` placeholders only).
- Keep `tier-1-*` resources strictly inside their owning workspace — never in `tier-0-public` `C:\src\move\`.
- Shared MOVE tech-layer resources (cloud accounts, GitHub, Notion, Linear, shared tunnels/domains) live once in `C:\src\organizations\move-infra\resources.json` (`tier-1-org-private`); personal credential bindings remain owned by `ivan-bezich`. Use repeatable `--include-register` on `query` for explicit read-only overlay (`shared-readonly`; never grants write access or inherits credentials, and never auto-include in external client workspaces or `tier-0-public` queries).
- Newly surfaced resources are **staged** (`status: staged`) first; promotion to `active` requires explicit human confirmation.

## Query Interface (Python deterministic script)

```python
from pathlib import Path
import yaml

MOVE_ROOT = Path(r"C:\src\move")

def list_workspace_descriptors(
    workspace_type=None,     # user | organization | template
    isolation_tier=None,     # tier-0-public | tier-1-personal-private | tier-2-secrets
):
    results = []
    for p in sorted((MOVE_ROOT / "workspaces" / "descriptors").glob("*.yaml")):
        data = yaml.safe_load(p.read_text(encoding="utf-8"))
        if workspace_type and data.get("workspace_type") != workspace_type:
            continue
        if isolation_tier and data.get("isolation_tier") != isolation_tier:
            continue
        results.append(data)
    return results

def list_capabilities(status="active", privacy_tier=None):
    reg = yaml.safe_load((MOVE_ROOT / "capabilities" / "registry.yaml").read_text(encoding="utf-8"))
    results = []
    for cap in reg.get("capabilities", []):
        if status and cap.get("status") != status:
            continue
        if privacy_tier and cap.get("privacy_tier") != privacy_tier:
            continue
        results.append(cap)
    return results
```

## CLI Quick Query (PowerShell deterministic script)

```powershell
python -c "import yaml, pathlib, json; ds=[yaml.safe_load(p.read_text(encoding='utf-8')) for p in sorted(pathlib.Path(r'C:\src\move\workspaces\descriptors').glob('*.yaml'))]; print(json.dumps(ds, indent=2))"
python -c "import yaml, pathlib, json; r=yaml.safe_load(pathlib.Path(r'C:\src\move\capabilities\registry.yaml').read_text(encoding='utf-8')); print(json.dumps([c for c in r['capabilities'] if c.get('status')=='active'], indent=2))"
```

## Privacy & Routing Rules

- **Tier-0 (public):** Safe to return to any participant.
- **Tier-1 (personal-private):** Only return to trusted paid/local participants; never merge across workspaces (`one active workspace per session`).
- **Tier-2 (local-only):** Never return actual secret values. Return only `${VAR_NAME}` placeholders (`secret_env_path`).
- **Model routing:** The active harness decides model routing. MOVE 2.0 prescribes no model, provider, or `config/routing.yaml`.

## Integration with `davinci` & `solution-architect`

When `davinci` or `solution-architect` runs Ideation/Blueprint Planning for architecture tasks:
1. Query `C:\src\move\workspaces\descriptors\*.yaml` to confirm target repo, isolation tier, and write rules.
2. Query `C:\src\move\capabilities\registry.yaml` to reuse existing `active` skills before proposing new ones.
3. Run `python "C:\src\move\scripts\verify_move_contracts.py" --root "C:\src\move" --strict` after any descriptor or registry change.
