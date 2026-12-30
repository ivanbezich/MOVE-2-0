#!/usr/bin/env python3
"""Run fresh cross-family DEC-06 Independent Implementation Review on commit c456c25."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, r"C:\src\mcp-delegation-router")
from router_core import DelegationRouter  # noqa: E402

MOVE_ROOT = Path(r"C:\src\move")
OUT_PATH = MOVE_ROOT / "staging" / "active" / "dec06-critic-oi-routing-maint-c456c25.json"


def main() -> int:
    blueprint = (MOVE_ROOT / "docs" / "blueprints" / "BLUEPRINT_OI-routing-maintenance-and-resource-audit.md").read_text(
        encoding="utf-8"
    )
    diff_text = subprocess.check_output(
        ["git", "-C", str(MOVE_ROOT), "show", "c456c25"],
        text=True,
        encoding="utf-8",
        errors="replace",
    )

    prompt = (
        "You are an independent fresh-context DEC-06 Reviewer (COREpurify) auditing commit c456c25 "
        "for OI-routing-maintenance-and-resource-audit in C:/src/move.\n"
        "Audit the commit diff against the Gate-2 Execution Blueprint below.\n"
        "Verify:\n"
        "1. Complete adherence to all 3 blueprint slices and data contracts (sync-diff, spike-test, telemetry-digest).\n"
        "2. Rule 5 (009): zero concrete model or provider names anywhere in the C:/src/move/ commit.\n"
        "3. Rule 6 (LAW-06) & HITL boundaries: tier-1-* blocked from non-ZDR free endpoints; strictly read-only (zero profile/ or delegation-scopes.yaml mutations).\n"
        "4. SKILL.md < 150 lines, registry.yaml registration, AGENTS.md pointer, and clean offline unit test coverage.\n\n"
        "Return ONLY valid JSON with keys:\n"
        '  "verdict": "ACCEPT" or "REJECT",\n'
        '  "blocking_defects": list of strings (empty if ACCEPT),\n'
        '  "non_blocking_notes": list of strings,\n'
        '  "verified_checks": list of strings,\n'
        '  "summary": string\n\n'
        f"=== BLUEPRINT ===\n{blueprint}\n\n"
        f"=== COMMIT c456c25 ===\n{diff_text}\n"
    )

    router = DelegationRouter(
        policy_path=MOVE_ROOT / "config" / "delegation-scopes.yaml",
        register_path=Path(r"C:\src\users\ivan-bezich\resources.json"),
        runtime_dir=Path.home() / ".move-delegation-router" / "runtime",
    )
    res = router.delegate_task(
        scope="deep_reasoning",
        prompt=prompt,
        privacy_tier="tier-0-public",
        expect_json=True,
        exclude_resource_ids=["oracle-ollama-arm-01"],
    )

    audit = json.loads(res["output"]) if res.get("status") == "completed" else {"error": res.get("errors")}
    receipt = {
        "delegation_id": res.get("delegation_id"),
        "status": res.get("status"),
        "resource_id": res.get("resource_id"),
        "provider": res.get("provider"),
        "model": res.get("model"),
        "latency_ms": res.get("latency_ms"),
        "audit": audit,
    }
    OUT_PATH.write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(json.dumps(receipt, indent=2))
    return 0 if res.get("status") == "completed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
