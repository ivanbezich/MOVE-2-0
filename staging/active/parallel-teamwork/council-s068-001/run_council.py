#!/usr/bin/env python3
"""Run council-s068-001 parallel workers + fresh cross-family Critic."""

from __future__ import annotations

import concurrent.futures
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

TASKS = [
    ("line_a_move_ui", "OI-move-ui-module", "task_line_a_move_ui.md", "result_line_a_move_ui.md"),
    ("line_b_routing_maint", "OI-routing-maintenance-and-resource-audit", "task_line_b_routing_maint.md", "result_line_b_routing_maint.md"),
    ("line_c_mermaid_sot", "OI-mermaid-sot-convention", "task_line_c_mermaid_sot.md", "result_line_c_mermaid_sot.md"),
]


def main() -> int:
    t_start = time.monotonic()
    router = DelegationRouter(
        policy_path=POLICY_PATH,
        register_path=REGISTER_PATH,
        runtime_dir=RUNTIME_DIR,
    )

    contracts = {
        tid: (RUN_DIR / tfile).read_text(encoding="utf-8")
        for tid, _, tfile, _ in TASKS
    }

    results: dict[str, dict] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
        futures = {}
        for idx, (tid, _, _, _) in enumerate(TASKS):
            if idx > 0:
                time.sleep(0.35)
            futures[tid] = pool.submit(
                router.delegate_task,
                scope="bulk_synthesis",
                prompt=contracts[tid],
                privacy_tier="tier-0-public",
            )
        for tid, fut in futures.items():
            results[tid] = fut.result()

    for tid, item_id, _, rfile in TASKS:
        res = results[tid]
        header = (
            f"# Result: `{tid}` (`{item_id}`)\n\n"
            f"- **status:** `{res.get('status')}`\n"
            f"- **resource_id:** `{res.get('resource_id')}`\n"
            f"- **provider:** `{res.get('provider')}`\n"
            f"- **model:** `{res.get('model')}`\n"
            f"- **latency_ms:** `{res.get('latency_ms')}`\n\n---\n\n"
        )
        body = res.get("output") or json.dumps(res.get("errors") or [], indent=2)
        (RUN_DIR / rfile).write_text(header + body + "\n", encoding="utf-8")

    worker_rids = sorted({str(r.get("resource_id")) for r in results.values() if r.get("resource_id")})
    all_ok = all(r.get("status") == "completed" for r in results.values())

    critic_res: dict = {}
    audit_payload: dict = {}
    if all_ok:
        critic_prompt = (
            "You are an independent read-only Critic auditing 3 parallel council briefs.\n"
            "Return ONLY valid JSON with keys: trace_id, status ('PASS' or 'FAIL'), "
            "per_line (object keyed by line_a_move_ui, line_b_routing_maint, line_c_mermaid_sot with verdict and notes), "
            "contradictions (list), blind_spots (list), defects (list), synthesis (string).\n"
            "Check that: (1) all open questions/acceptance criteria are answered, "
            "(2) MOVE Rule 5 (009: no concrete model/provider names in C:/src/move/) and Rule 6 (LAW-06: tier-1-* blocked from non-ZDR free APIs) are respected, "
            "(3) no unverified claims or scope leaks exist.\n"
            "Use trace_id='tr-s068-pt-council-001'.\n\n"
        )
        for tid, _, _, rfile in TASKS:
            critic_prompt += f"=== CONTRACT {tid} ===\n{contracts[tid]}\n\n"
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
    else:
        audit_payload = {
            "trace_id": "tr-s068-pt-council-001",
            "status": "FAIL",
            "defects": ["One or more parallel workers failed to complete."],
        }

    (RUN_DIR / "audit_council.json").write_text(json.dumps(audit_payload, indent=2), encoding="utf-8")

    wall_seconds = round(time.monotonic() - t_start, 2)
    run_state = {
        "run_id": "council-s068-001",
        "trace_id": "tr-s068-pt-council-001",
        "mode": "council",
        "privacy_tier": "tier-0-public",
        "status": "completed" if all_ok and critic_res.get("status") == "completed" else "failed",
        "provider_spread_count": len(worker_rids),
        "wall_seconds": wall_seconds,
        "critic_verdict": audit_payload.get("status", "FAIL"),
        "tasks": {
            tid: {
                "item_id": item_id,
                "status": results[tid].get("status"),
                "resource_id": results[tid].get("resource_id"),
                "provider": results[tid].get("provider"),
                "model": results[tid].get("model"),
                "latency_ms": results[tid].get("latency_ms"),
            }
            for tid, item_id, _, _ in TASKS
        },
        "critic": {
            "status": critic_res.get("status", "skipped"),
            "resource_id": critic_res.get("resource_id"),
            "provider": critic_res.get("provider"),
            "model": critic_res.get("model"),
            "latency_ms": critic_res.get("latency_ms"),
            "excluded_worker_rids": worker_rids,
        },
    }
    (RUN_DIR / "run_state.json").write_text(json.dumps(run_state, indent=2), encoding="utf-8")
    print(json.dumps(run_state, indent=2))
    return 0 if run_state["status"] == "completed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
