#!/usr/bin/env python3
"""Targeted Fixer (attempt 2) for line_b_routing_maint + fresh Critic re-audit."""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\src\mcp-delegation-router")
from router_core import DelegationRouter  # noqa: E402

RUN_DIR = Path(__file__).resolve().parent
POLICY_PATH = Path(r"C:\src\move\config\delegation-scopes.yaml")
REGISTER_PATH = Path(r"C:\src\users\ivan-bezich\resources.json")
RUNTIME_DIR = Path.home() / ".move-delegation-router" / "runtime"


def main() -> int:
    t0 = time.monotonic()
    router = DelegationRouter(
        policy_path=POLICY_PATH,
        register_path=REGISTER_PATH,
        runtime_dir=RUNTIME_DIR,
    )

    contract_b = (RUN_DIR / "task_line_b_routing_maint.md").read_text(encoding="utf-8")
    fixer_prompt = (
        contract_b
        + "\n\n## Fixer Instructions (Attempt 2)\n"
        "- Your previous attempt was truncated because it included a literal closing think XML tag in prose.\n"
        "- Do NOT emit literal `<think>` or `</think>` XML tags anywhere in your response; refer to them in plain words as 'reasoning tags' or 'unclosed think tags'.\n"
        "- Ensure ALL 4 Open Questions are explicitly answered with a 1-sentence rationale each, plus Explicit Non-Goals and 009/LAW-06/HITL Guardrails.\n"
    )

    res_b = router.delegate_task(
        scope="bulk_synthesis",
        prompt=fixer_prompt,
        privacy_tier="tier-0-public",
        exclude_resource_ids=["groq-free"],
    )
    header_b = (
        "# Result: `line_b_routing_maint` (`OI-routing-maintenance-and-resource-audit`) [Attempt 2]\n\n"
        f"- **status:** `{res_b.get('status')}`\n"
        f"- **resource_id:** `{res_b.get('resource_id')}`\n"
        f"- **provider:** `{res_b.get('provider')}`\n"
        f"- **model:** `{res_b.get('model')}`\n"
        f"- **latency_ms:** `{res_b.get('latency_ms')}`\n\n---\n\n"
    )
    body_b = res_b.get("output") or json.dumps(res_b.get("errors") or [], indent=2)
    (RUN_DIR / "result_line_b_routing_maint.md").write_text(header_b + body_b + "\n", encoding="utf-8")

    run_state = json.loads((RUN_DIR / "run_state.json").read_text(encoding="utf-8"))
    run_state["tasks"]["line_b_routing_maint"] = {
        "item_id": "OI-routing-maintenance-and-resource-audit",
        "attempt": 2,
        "status": res_b.get("status"),
        "resource_id": res_b.get("resource_id"),
        "provider": res_b.get("provider"),
        "model": res_b.get("model"),
        "latency_ms": res_b.get("latency_ms"),
    }

    worker_rids = sorted(
        {
            str(t.get("resource_id"))
            for t in run_state["tasks"].values()
            if t.get("resource_id")
        }
    )

    tasks_meta = [
        ("line_a_move_ui", "task_line_a_move_ui.md", "result_line_a_move_ui.md"),
        ("line_b_routing_maint", "task_line_b_routing_maint.md", "result_line_b_routing_maint.md"),
        ("line_c_mermaid_sot", "task_line_c_mermaid_sot.md", "result_line_c_mermaid_sot.md"),
    ]
    critic_prompt = (
        "You are an independent read-only Critic auditing 3 parallel council briefs (after Attempt 2 fix on Line B).\n"
        "Return ONLY valid JSON with keys: trace_id, status ('PASS' or 'FAIL'), "
        "per_line (object keyed by line_a_move_ui, line_b_routing_maint, line_c_mermaid_sot with verdict and notes), "
        "contradictions (list), blind_spots (list), defects (list), synthesis (string).\n"
        "Check that: (1) all open questions/acceptance criteria are answered completely without truncation, "
        "(2) MOVE Rule 5 (009: no concrete model/provider names in C:/src/move/) and Rule 6 (LAW-06: tier-1-* blocked from non-ZDR free APIs) are respected, "
        "(3) no unverified claims or scope leaks exist.\n"
        "Use trace_id='tr-s068-pt-council-001'.\n\n"
    )
    for tid, tfile, rfile in tasks_meta:
        critic_prompt += f"=== CONTRACT {tid} ===\n{(RUN_DIR / tfile).read_text(encoding='utf-8')}\n\n"
        critic_prompt += f"=== RESULT {tid} ===\n{(RUN_DIR / rfile).read_text(encoding='utf-8')}\n\n"

    critic_res = router.delegate_task(
        scope="deep_reasoning",
        prompt=critic_prompt,
        privacy_tier="tier-0-public",
        expect_json=True,
        exclude_resource_ids=worker_rids,
    )
    if critic_res.get("status") == "completed":
        audit_payload = json.loads(critic_res["output"])
    else:
        audit_payload = {
            "trace_id": "tr-s068-pt-council-001",
            "status": "FAIL",
            "defects": [f"Critic delegation failed: {critic_res.get('errors')}"],
        }

    (RUN_DIR / "audit_council.json").write_text(json.dumps(audit_payload, indent=2), encoding="utf-8")

    run_state["provider_spread_count"] = len(worker_rids)
    run_state["critic_verdict"] = audit_payload.get("status", "FAIL")
    run_state["fixer_wall_seconds"] = round(time.monotonic() - t0, 2)
    run_state["critic"] = {
        "status": critic_res.get("status", "skipped"),
        "resource_id": critic_res.get("resource_id"),
        "provider": critic_res.get("provider"),
        "model": critic_res.get("model"),
        "latency_ms": critic_res.get("latency_ms"),
        "excluded_worker_rids": worker_rids,
    }
    (RUN_DIR / "run_state.json").write_text(json.dumps(run_state, indent=2), encoding="utf-8")
    print(json.dumps({"line_b": run_state["tasks"]["line_b_routing_maint"], "critic_verdict": run_state["critic_verdict"], "critic": run_state["critic"]}, indent=2))
    return 0 if run_state["critic_verdict"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
