#!/usr/bin/env python3
"""Deterministic R0 Claim-Time Router for MOVE 2.0 Mission Control (M13.3b).

Matches work-item ``execution_hints`` demand against live ``resource_register``
supply under ``009`` (zero concrete model/harness names), ``LAW-01`` (explicit
register path only, no cross-workspace scanning), and ``LAW-06`` (privacy tier
and ZDR guards).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

LIVE_STATUSES = frozenset({"active", "trial"})
STATUS_RANK = {"active": 0, "trial": 1}
COST_RANK = {
    "local_owned": 0,
    "always_free": 1,
    "free": 2,
    "payg_always_free": 3,
    "trial_credit": 4,
    "paid": 5,
    "unknown": 6,
}
UNATTENDED_AUTONOMY = frozenset({"report_only", "draft_patch"})
DIRECT_STRENGTHS = frozenset({"r0_deterministic", "light", "standard"})


def load_resource_register(path: Path) -> list[dict[str, Any]]:
    """Load resources list from an explicit resource-register JSON file."""
    data = json.loads(path.read_text(encoding="utf-8"))
    resources = data.get("resources", [])
    if not isinstance(resources, list):
        raise ValueError(f"Invalid resource register '{path}': 'resources' must be a list")
    return [r for r in resources if isinstance(r, dict)]


def _effective_cost(resource: dict[str, Any]) -> str:
    billing = resource.get("billing_mode")
    if isinstance(billing, str) and billing in COST_RANK:
        return billing
    cost = resource.get("cost_tier")
    if isinstance(cost, str) and cost in COST_RANK:
        return cost
    return "unknown"


def _is_local_resource(resource: dict[str, Any]) -> bool:
    tags = set(resource.get("tags") or [])
    return (
        resource.get("cost_tier") == "local_owned"
        or resource.get("billing_mode") == "local_owned"
        or "local_only" in tags
    )


def _is_privacy_compatible(
    resource: dict[str, Any],
    *,
    item_privacy_tier: str,
    locality: str,
) -> tuple[bool, str | None]:
    tags = set(resource.get("tags") or [])
    zdr = resource.get("zdr_status", "unknown")
    is_local = _is_local_resource(resource)

    if locality == "local_only" and not is_local:
        return False, "locality=local_only requires local_owned/local_only supply"

    if locality == "remote_private_tunneled" and not is_local:
        if "remote_private_tunneled" not in tags:
            return False, "locality=remote_private_tunneled requires local or tunneled supply"
        if zdr == "not-zdr":
            return False, "remote_private_tunneled rejects zdr_status=not-zdr"

    if item_privacy_tier.startswith("tier-1-"):
        if "tier-1-blocked" in tags:
            return False, "tier-1 item rejects tier-1-blocked resource"
        if zdr == "not-zdr" and not is_local:
            return False, "tier-1 item rejects zdr_status=not-zdr non-local resource"
        eff_cost = _effective_cost(resource)
        if eff_cost == "free" and zdr != "zdr" and not is_local:
            return False, "tier-1 item rejects unverified free non-ZDR endpoint (Rule 6)"

    return True, None


def evaluate_claim_route(
    item: dict[str, Any],
    resources: list[dict[str, Any]] | None = None,
    *,
    caller_capabilities: set[str] | list[str] | None = None,
) -> dict[str, Any]:
    """Deterministically route a work item at claim time.

    Returns a JSON-serializable dict with ``decision`` in
    ``{"execute_direct", "claim_and_delegate", "hold_for_human"}``.
    """
    item_id = str(item.get("item_id") or "")
    lane = str(item.get("lane") or "")
    needs_ivan = bool(item.get("needs_ivan", False))
    item_privacy_tier = str(item.get("privacy_tier") or "tier-0-public")
    hints = item.get("execution_hints") or {}

    strength = str(hints.get("strength") or "standard")
    locality = str(hints.get("locality") or "any_approved")
    scheduling = str(hints.get("scheduling") or "interactive")
    autonomy = str(hints.get("autonomy") or "gated_interactive")
    required_caps = list(hints.get("required_capabilities") or [])
    caller_caps = set(caller_capabilities or ())

    unattended_eligible = (
        lane == "ready"
        and not needs_ivan
        and autonomy in UNATTENDED_AUTONOMY
    )

    reasons: list[str] = []
    if needs_ivan:
        reasons.append("needs_ivan=true requires human confirmation/input")
        return {
            "item_id": item_id,
            "decision": "hold_for_human",
            "reasons": reasons,
            "matched_resources": [],
            "unmatched_capabilities": required_caps,
            "unattended_eligible": unattended_eligible,
        }

    missing_caller_caps = [c for c in required_caps if c not in caller_caps]
    supply = resources or []

    candidates: list[tuple[tuple[int, int, int, str], dict[str, Any], list[str]]] = []
    for res in supply:
        status = str(res.get("status") or "staged")
        if status not in LIVE_STATUSES:
            continue
        ok, _ = _is_privacy_compatible(
            res,
            item_privacy_tier=item_privacy_tier,
            locality=locality,
        )
        if not ok:
            continue

        res_caps = set(res.get("capabilities") or [])
        covered = [c for c in required_caps if c in res_caps]
        if required_caps and not covered and missing_caller_caps:
            continue

        eff_cost = _effective_cost(res)
        sort_key = (
            STATUS_RANK.get(status, 9),
            COST_RANK.get(eff_cost, 6),
            -len(covered),
            str(res.get("resource_id") or ""),
        )
        candidates.append((sort_key, res, covered))

    candidates.sort(key=lambda entry: entry[0])

    matched_resources = [
        {
            "resource_id": res.get("resource_id"),
            "category": res.get("category"),
            "status": res.get("status"),
            "cost_tier": _effective_cost(res),
            "zdr_status": res.get("zdr_status", "unknown"),
            "covered_capabilities": covered,
        }
        for _, res, covered in candidates
    ]

    covered_union = set(caller_caps)
    for _, _, covered in candidates:
        covered_union.update(covered)
    unmatched_caps = [c for c in required_caps if c not in covered_union]

    if unmatched_caps and supply:
        reasons.append(
            f"Unmatched required_capabilities: {', '.join(unmatched_caps)}"
        )
        return {
            "item_id": item_id,
            "decision": "hold_for_human",
            "reasons": reasons,
            "matched_resources": matched_resources,
            "unmatched_capabilities": unmatched_caps,
            "unattended_eligible": unattended_eligible,
        }

    if scheduling == "cooldown_preferred" or strength in {"deep", "frontier"}:
        if matched_resources:
            reasons.append(
                f"strength={strength}, scheduling={scheduling} matched {len(matched_resources)} live resource(s)"
            )
            return {
                "item_id": item_id,
                "decision": "claim_and_delegate",
                "reasons": reasons,
                "matched_resources": matched_resources,
                "unmatched_capabilities": unmatched_caps,
                "unattended_eligible": unattended_eligible,
            }
        if autonomy == "gated_interactive" or strength == "frontier":
            reasons.append(
                f"strength={strength}, autonomy={autonomy} has no matching live supply"
            )
            return {
                "item_id": item_id,
                "decision": "hold_for_human",
                "reasons": reasons,
                "matched_resources": [],
                "unmatched_capabilities": unmatched_caps,
                "unattended_eligible": unattended_eligible,
            }

    if missing_caller_caps and matched_resources:
        reasons.append(
            f"Caller lacks capabilities ({', '.join(missing_caller_caps)}); delegating to matched supply"
        )
        return {
            "item_id": item_id,
            "decision": "claim_and_delegate",
            "reasons": reasons,
            "matched_resources": matched_resources,
            "unmatched_capabilities": unmatched_caps,
            "unattended_eligible": unattended_eligible,
        }

    if strength in DIRECT_STRENGTHS and not missing_caller_caps:
        reasons.append(
            f"Direct execution eligible (strength={strength}, locality={locality})"
        )
        return {
            "item_id": item_id,
            "decision": "execute_direct",
            "reasons": reasons,
            "matched_resources": matched_resources,
            "unmatched_capabilities": unmatched_caps,
            "unattended_eligible": unattended_eligible,
        }

    reasons.append(
        f"Fallback direct execution (strength={strength}, locality={locality})"
    )
    return {
        "item_id": item_id,
        "decision": "execute_direct",
        "reasons": reasons,
        "matched_resources": matched_resources,
        "unmatched_capabilities": unmatched_caps,
        "unattended_eligible": unattended_eligible,
    }
