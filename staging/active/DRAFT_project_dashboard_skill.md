# project-dashboard  
capability_id: cap-project-dashboard  
description: >-  
  Instant read-only in-session dashboard for MOVE 2.0 project status, next topics, and dependency analysis.  
version: "0.1.0"  
author: ivan-bezich  
license: MIT  
platforms: ['windows']  
domain: project-dashboard  
privacy_tier: tier-0-public  
dependencies: "zero personal-intelligence dependency"  
maturity: active  
provenance:  
  created_by: ivan-bezich  
  created_at: "2026-12-05"  
  source_agent: ivan-bezich  
  source_tool: skill_manage  
  context: project-visibility  
  imported_from: null  
compatible_participants:  
  - hermes  
  - antigravity  
  - codex  
  - chatgpt  
  - ollama-local  
tags: ['project-dashboard', 'move', 'workspaces', 'mission-control', 'dependencies']  
related_skills: ['move-resource-query', 'core-organize-structure']  

---

## When to Use  
Use this skill to:  
- Peek at active workspace/bootstrap status (phase, gate_status, holds, WIP warnings).  
- See top next topics from `mission-control-snapshot.json` (ranked_queue).  
- Analyze blocked vs. ready work with dependency highlights.  

---

## Query Interface (Python `R0`)  
```python  
import json  
import subprocess  

def compile_mission_control(root):  
    result = subprocess.run(  
        [r"py", "-3", "-B", r"scripts\compile_mission_control.py", "--root", root, "--pickup"],  
        capture_output=True, text=True, encoding="utf-8"  
    )  
    if result.returncode != 0:  
        return None  
    return json.loads(result.stdout)  
```  

---

## CLI Quick Query (PowerShell `R0`)  
```powershell  
python -c "import json, subprocess; print(json.dumps(subprocess.run([r'py', '-3', r'scripts\\compile_mission_control.py', '--root', r'C:\src\move', '--pickup'], capture_output=True, text=True).stdout, indent=2))"  
```  

---

## On-Screen Display Template  
```markdown  
### 📊 Project Dashboard  
**Workspace:** `{{workspace_name}}` | **Phase:** `{{phase}}` | **Gate Status:** `{{gate_status}}`  

**⚠️ WIP Warnings:**  
- {{wip_warnings | join:", "}}  

**🚀 Next Topics:**  
- {{next_topics | join("\n- ")}}  

**📊 Blocked vs. Ready:**  
- Blocked: {{blocked_count}} | Ready: {{ready_count}}  
- Unblocking: {{unblocking_topics | join(", ")}}  
```  

---

## Privacy & Routing Rules (`009` & `P-02`)  
- **Tier-0 (public):** Safe to return to any participant.  
- **No model routing:** Active harness decides execution; no AI inference.  
- **Read-only:** No `profile_write`, no gate approvals, no auto-claims.  

---

## Integration with `davinci` & `solution-architect`  
When analyzing architecture:  
1. Use `compile_mission_control()` to fetch snapshot.  
2. Surface `ranked_queue` as next topics.  
3. Highlight dependency blockers via `wip_warnings` and `unblocking_topics`.  

---

## Guardrails  
- **No authority transfer:** Never modify workspace state.  
- **Respect LAW-01:** No silent gate approvals.  
- **Respect LAW-06:** No auto-claiming of work.  
- **009 compliant:** No model routing, no AI inference.  

---

## Open Questions for Review  
- Should the dashboard support filtering by workspace type (user/org)?  
- How to handle missing `mission-control-snapshot.json` gracefully?  
- Should the display template include interactive elements (e.g., expandable sections)?  
- Are `wip_limits` and `health_checks` worth visualizing in the dashboard?  
- How to balance brevity vs. detail in the on-screen card?
