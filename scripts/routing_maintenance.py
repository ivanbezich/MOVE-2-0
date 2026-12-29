#!/usr/bin/env python3
"""Read-only maintenance CLI for MOVE 3-Layer Delegation Routing.

Subcommands:
  - sync-diff: Compare workspace resources.json vs profile/resource-registry.yaml.
  - spike-test: Run bounded synthetic tier-0-public readiness checks on an endpoint.
  - telemetry-digest: Summarize runtime telemetry, stats, quotas, and routing proposals.

Invariants:
  - Rule 5 (Harness-Owned Model Routing): Zero concrete model or provider names in MOVE Common.
  - Rule 6 (Data Classification & Per-Plane Isolation): tier-1-* blocked from non-ZDR free endpoints.
  - Rule 2: Strictly read-only; never mutates profile/ or config/delegation-scopes.yaml.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import yaml

DEEP_STRENGTHS = frozenset({"deep", "frontier"})


def _read_hermes_env(var_name: str) -> str:
    env_path = Path.home() / ".hermes" / ".env"
    if not env_path.is_file():
        return ""
    try:
        for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = line.strip()
            if not s or s.startswith("#") or "=" not in s:
                continue
            k, v = s.split("=", 1)
            if k.strip() == var_name:
                return v.strip().strip('"').strip("'")
    except Exception:
        return ""
    return ""


def get_env_secret(var_name: str) -> str:
    if not var_name:
        return ""
    val = os.environ.get(var_name)
    if val:
        return val
    if os.name == "nt":
        try:
            import winreg  # type: ignore

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as key:
                return str(winreg.QueryValueEx(key, var_name)[0])
        except Exception:
            pass
    return _read_hermes_env(var_name)


def _extract_endpoint(res: dict[str, Any]) -> dict[str, Any]:
    ep = res.get("routing_endpoint") or (res.get("specs") or {}).get("routing_endpoint") or {}
    return ep if isinstance(ep, dict) else {}


def _is_local_resource(res: dict[str, Any]) -> bool:
    tags = set(res.get("tags") or [])
    return (
        res.get("cost_tier") == "local_owned"
        or res.get("billing_mode") == "local_owned"
        or "local_only" in tags
    )


def is_tier1_blocked(res: dict[str, Any]) -> tuple[bool, str]:
    """Return (blocked, reason) for tier-1-* payloads under Data Classification & Per-Plane Isolation."""
    tags = set(res.get("tags") or [])
    zdr = str(res.get("zdr_status") or "unknown")
    is_local = _is_local_resource(res)
    if is_local:
        return False, "local_owned"
    if "tier-1-blocked" in tags:
        return True, "tagged tier-1-blocked"
    if zdr == "not-zdr":
        return True, "zdr_status=not-zdr"
    cost = str(res.get("billing_mode") or res.get("cost_tier") or "unknown")
    if cost == "free" and zdr != "zdr":
        return True, "free non-ZDR endpoint"
    return False, f"zdr_status={zdr}"


def compute_sync_diff(register_path: Path, registry_path: Path) -> dict[str, Any]:
    reg_data = json.loads(register_path.read_text(encoding="utf-8"))
    reg_list = [r for r in (reg_data.get("resources") or []) if isinstance(r, dict)]
    yaml_data = yaml.safe_load(registry_path.read_text(encoding="utf-8")) or {}
    yaml_list = [r for r in (yaml_data.get("resources") or []) if isinstance(r, dict)]

    by_id_reg = {str(r.get("resource_id")): r for r in reg_list if r.get("resource_id")}
    by_id_yaml = {str(r.get("resource_id")): r for r in yaml_list if r.get("resource_id")}

    only_in_register = sorted(set(by_id_reg) - set(by_id_yaml))
    only_in_registry = sorted(set(by_id_yaml) - set(by_id_reg))
    drifted: list[dict[str, Any]] = []
    in_sync_count = 0

    for rid in sorted(set(by_id_reg) & set(by_id_yaml)):
        r_a = by_id_reg[rid]
        r_b = by_id_yaml[rid]
        ep_a = _extract_endpoint(r_a)
        ep_b = _extract_endpoint(r_b)
        diffs: dict[str, dict[str, Any]] = {}
        pairs = [
            ("status", r_a.get("status"), r_b.get("status")),
            ("cost_tier", r_a.get("cost_tier"), r_b.get("cost_tier")),
            ("zdr_status", r_a.get("zdr_status"), r_b.get("zdr_status")),
            ("routing_endpoint.model", ep_a.get("model"), ep_b.get("model")),
            ("routing_endpoint.priority_rank", ep_a.get("priority_rank"), ep_b.get("priority_rank")),
        ]
        for field, val_reg, val_yaml in pairs:
            if val_reg != val_yaml:
                diffs[field] = {"register": val_reg, "registry": val_yaml}
        if diffs:
            drifted.append({"resource_id": rid, "diffs": diffs})
        else:
            in_sync_count += 1

    return {
        "register_path": str(register_path),
        "registry_path": str(registry_path),
        "in_sync_count": in_sync_count,
        "drifted": drifted,
        "only_in_register": only_in_register,
        "only_in_registry": only_in_registry,
    }


def strip_fences(text: str) -> str:
    cleaned = text.strip()
    cleaned = re.sub(r"^```[a-zA-Z0-9_-]*\s*\n", "", cleaned)
    cleaned = re.sub(r"\n```\s*$", "", cleaned)
    return cleaned.strip()


def evaluate_spike_result(
    status_code: int,
    content: str,
    latency_ms: int,
    *,
    max_latency_ms: int,
    expect_json: bool = False,
    tier1_privacy_verified: bool = True,
) -> dict[str, Any]:
    reasons: list[str] = []
    if status_code != 200:
        reasons.append(f"http_status={status_code}")
    if latency_ms > max_latency_ms:
        reasons.append(f"latency_ms={latency_ms}>{max_latency_ms}")
    if "<think>" in content or "</think>" in content:
        reasons.append("leaked_reasoning_tags")
    cleaned = strip_fences(content)
    if not cleaned or len(cleaned) < 2:
        reasons.append("empty_or_truncated_output")
    elif expect_json:
        try:
            json.loads(cleaned)
        except Exception:
            reasons.append("invalid_json")
    if not tier1_privacy_verified:
        reasons.append("tier1_privacy_check_failed")
    return {
        "passed": len(reasons) == 0,
        "status_code": status_code,
        "latency_ms": latency_ms,
        "max_latency_ms": max_latency_ms,
        "reasons": reasons,
    }


def run_spike_test(
    register_path: Path,
    resource_id: str,
    *,
    latency_ms: int = 5000,
    deep_latency_ms: int = 8000,
    expect_json: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    reg_data = json.loads(register_path.read_text(encoding="utf-8"))
    resources = [r for r in (reg_data.get("resources") or []) if isinstance(r, dict)]
    target = next((r for r in resources if r.get("resource_id") == resource_id), None)
    if not target:
        raise KeyError(f"Resource '{resource_id}' not found in {register_path}")

    ep = _extract_endpoint(target)
    base_url = str(ep.get("base_url") or "").rstrip("/")
    model_name = str(ep.get("model") or "")
    if not base_url or not model_name:
        raise ValueError(f"Resource '{resource_id}' lacks routing_endpoint.base_url or model")

    strength = str(ep.get("model_strength") or "standard")
    max_lat = deep_latency_ms if strength in DEEP_STRENGTHS else latency_ms
    blocked, block_reason = is_tier1_blocked(target)
    tier1_privacy_ok = _is_local_resource(target) or str(target.get("zdr_status") or "") == "zdr" or blocked

    if dry_run:
        return {
            "mode": "dry_run",
            "resource_id": resource_id,
            "model_strength": strength,
            "max_latency_ms": max_lat,
            "tier1_blocked": blocked,
            "tier1_block_reason": block_reason,
            "tier1_privacy_verified": tier1_privacy_ok,
            "passed": tier1_privacy_ok,
        }

    headers: dict[str, str] = {"Content-Type": "application/json", "User-Agent": "move-routing-maintenance/0.1"}
    api_key_env = str(ep.get("api_key_env") or "")
    if api_key_env:
        token = get_env_secret(api_key_env)
        if token:
            headers["Authorization"] = f"Bearer {token}"
    for hdr, env_var in (ep.get("extra_headers_env") or {}).items():
        val = get_env_secret(str(env_var))
        if val:
            headers[str(hdr)] = val

    prompt = 'Return ONLY valid JSON: {"ok": true}' if expect_json else "Reply with OK."
    payload: dict[str, Any] = {
        "model": model_name,
        "messages": [
            {"role": "system", "content": "Return only the requested synthetic test response."},
            {"role": "user", "content": prompt},
        ],
    }
    if ep.get("protocol") == "ollama_chat":
        url = f"{base_url}/api/chat"
        payload["stream"] = False
        if ep.get("think") is False:
            payload["think"] = False
    else:
        url = f"{base_url}/chat/completions"

    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=headers, method="POST")
    t0 = time.monotonic()
    status_code = 0
    content = ""
    try:
        with urllib.request.urlopen(req, timeout=max(10.0, max_lat / 1000.0 + 2.0)) as resp:
            status_code = resp.status
            body = json.loads(resp.read().decode("utf-8"))
            if isinstance(body.get("message"), dict):
                content = str(body["message"].get("content") or "")
            else:
                content = str(body["choices"][0]["message"]["content"])
    except urllib.error.HTTPError as exc:
        status_code = exc.code
        content = exc.reason or f"HTTP {exc.code}"
    elapsed_ms = int((time.monotonic() - t0) * 1000)

    eval_res = evaluate_spike_result(
        status_code,
        content,
        elapsed_ms,
        max_latency_ms=max_lat,
        expect_json=expect_json,
        tier1_privacy_verified=tier1_privacy_ok,
    )
    return {
        "mode": "live",
        "resource_id": resource_id,
        "tier1_blocked": blocked,
        "tier1_block_reason": block_reason,
        **eval_res,
    }


def compute_telemetry_digest(runtime_dir: Path, *, min_proposal_runs: int = 3) -> dict[str, Any]:
    telemetry_path = runtime_dir / "routing_telemetry.jsonl"
    stats_path = runtime_dir / "model_stats.json"
    quota_path = runtime_dir / "quota_ledger.json"
    proposals_path = runtime_dir / "routing_proposals.yaml"

    by_resource: dict[str, dict[str, Any]] = {}
    if telemetry_path.is_file():
        for line in telemetry_path.read_text(encoding="utf-8").splitlines():
            s = line.strip()
            if not s:
                continue
            rec = json.loads(s)
            rid = str(rec.get("resource_id") or "unknown")
            bucket = by_resource.setdefault(
                rid,
                {
                    "calls": 0,
                    "ok": 0,
                    "fail": 0,
                    "errors_402": 0,
                    "errors_404": 0,
                    "errors_429": 0,
                    "timeouts": 0,
                    "tokens_in": 0,
                    "tokens_out": 0,
                    "cached_tokens": 0,
                },
            )
            bucket["calls"] += 1
            if isinstance(rec.get("tokens_in"), (int, float)):
                bucket["tokens_in"] += int(rec["tokens_in"])
            if isinstance(rec.get("tokens_out"), (int, float)):
                bucket["tokens_out"] += int(rec["tokens_out"])
            if isinstance(rec.get("cached_tokens"), (int, float)):
                bucket["cached_tokens"] += int(rec["cached_tokens"])
            if rec.get("valid"):
                bucket["ok"] += 1
            else:
                bucket["fail"] += 1
                err = str(rec.get("error") or "")
                err_class = str(rec.get("error_class") or "")
                if err_class == "quota" or "402" in err:
                    bucket["errors_402"] += 1
                if "404" in err:
                    bucket["errors_404"] += 1
                if err_class == "rate_limit" or "429" in err:
                    bucket["errors_429"] += 1
                if err_class == "timeout" or "Timeout" in err or "timed out" in err.lower():
                    bucket["timeouts"] += 1

    stats = json.loads(stats_path.read_text(encoding="utf-8")) if stats_path.is_file() else {}
    quota = json.loads(quota_path.read_text(encoding="utf-8")) if quota_path.is_file() else {}
    now = time.time()
    active_cooldowns = [
        rid for rid, q in quota.items()
        if isinstance(q, dict)
        and (
            q.get("exhausted")
            or float((q.get("rate_limit_state") or {}).get("cooldown_until") or q.get("cooldown_until") or 0) > now
        )
    ]
    quota_parked = [
        rid for rid, q in quota.items()
        if isinstance(q, dict)
        and bool((q.get("quota_state") or {}).get("parked"))
        and (
            float((q.get("quota_state") or {}).get("parked_until") or 0) == 0.0
            or float((q.get("quota_state") or {}).get("parked_until") or 0) > now
        )
    ]
    circuit_open = [
        rid for rid, q in quota.items()
        if isinstance(q, dict)
        and (q.get("circuit_state") or {}).get("state") == "open"
        and now < float((q.get("circuit_state") or {}).get("opened_at") or 0) + float((q.get("circuit_state") or {}).get("cooldown_secs") or 120)
    ]

    ready_proposals: list[dict[str, Any]] = []
    if proposals_path.is_file():
        prop_data = yaml.safe_load(proposals_path.read_text(encoding="utf-8")) or {}
        pending = prop_data.get("pending_proposals") or {}
        for scope, info in pending.items():
            if isinstance(info, dict) and int(info.get("validated_runs", 0)) >= min_proposal_runs:
                ready_proposals.append({"scope": scope, **info})

    return {
        "runtime_dir": str(runtime_dir),
        "telemetry_by_resource": by_resource,
        "stats_entries": len(stats),
        "active_cooldowns_or_exhausted": sorted(active_cooldowns),
        "quota_parked": sorted(quota_parked),
        "circuit_open": sorted(circuit_open),
        "proposals_ready_for_hitl": ready_proposals,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MOVE Routing Maintenance CLI (read-only)")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_sync = sub.add_parser("sync-diff", help="Diff workspace resources.json vs profile/resource-registry.yaml")
    p_sync.add_argument("--register", type=Path, required=True)
    p_sync.add_argument("--registry", type=Path, required=True)
    p_sync.add_argument("--fail-on-drift", action="store_true")
    p_sync.add_argument("--json", action="store_true")

    p_spike = sub.add_parser("spike-test", help="Run synthetic tier-0-public readiness probe on an endpoint")
    p_spike.add_argument("--register", type=Path, required=True)
    p_spike.add_argument("--resource-id", required=True)
    p_spike.add_argument("--latency-ms", type=int, default=5000)
    p_spike.add_argument("--deep-latency-ms", type=int, default=8000)
    p_spike.add_argument("--expect-json", action="store_true")
    p_spike.add_argument("--dry-run", action="store_true")
    p_spike.add_argument("--json", action="store_true")

    p_tel = sub.add_parser("telemetry-digest", help="Summarize runtime telemetry, quotas, and HITL proposals")
    p_tel.add_argument("--runtime-dir", type=Path, required=True)
    p_tel.add_argument("--min-proposal-runs", type=int, default=3)
    p_tel.add_argument("--json", action="store_true")

    args = parser.parse_args(argv)
    if args.cmd == "sync-diff":
        res = compute_sync_diff(args.register, args.registry)
        print(json.dumps(res, indent=2))
        if args.fail_on_drift and (res["drifted"] or res["only_in_register"] or res["only_in_registry"]):
            return 2
        return 0
    if args.cmd == "spike-test":
        res = run_spike_test(
            args.register,
            args.resource_id,
            latency_ms=args.latency_ms,
            deep_latency_ms=args.deep_latency_ms,
            expect_json=args.expect_json,
            dry_run=args.dry_run,
        )
        print(json.dumps(res, indent=2))
        return 0 if res.get("passed") else 1

    res = compute_telemetry_digest(args.runtime_dir, min_proposal_runs=args.min_proposal_runs)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
