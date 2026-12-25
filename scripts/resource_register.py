#!/usr/bin/env python3
"""Deterministic R0 CLI for MOVE 2.0 Workspace Resource & Tech-Stack Registers."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import jsonschema

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SCHEMA = REPO_ROOT / "config" / "schema" / "resource-register.schema.json"

PRIVACY_TIERS = ("tier-0-public", "tier-1-personal-private", "tier-1-org-private")
CATEGORIES = (
    "compute",
    "cloud",
    "storage",
    "network",
    "domain",
    "ai_model",
    "saas",
    "database",
    "hardware",
    "integration",
    "other",
)
STATUSES = ("staged", "active", "trial", "paused", "retired")
PROMOTE_STATUSES = ("active", "trial", "paused", "retired")
COST_TIERS = ("free", "always_free", "trial_credit", "paid", "local_owned", "unknown")
SURFACED_BY = ("galileo", "solution-architect", "davinci", "human", "other")

ENV_REF_RE = re.compile(r"^\$\{[A-Z0-9_]+\}$")
SECRET_PATTERNS = (
    re.compile(r"sk-[A-Za-z0-9\-_]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"AIza[0-9A-Za-z\-_]{20,}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"ocid1\.[a-z]+\.oc[0-9]+\.[a-z0-9-]*\.[a-z0-9]{20,}"),
)


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_json(path: Path) -> Any:
    """Load and parse a UTF-8 JSON file."""
    return json.loads(path.read_text(encoding="utf-8"))


def save_json(path: Path, data: Any) -> None:
    """Write JSON data cleanly with UTF-8 encoding and trailing newline."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def split_csv(raw: str | None) -> list[str]:
    """Split a comma-separated string into stripped non-empty items."""
    if not raw:
        return []
    return [part.strip() for part in raw.split(",") if part.strip()]


def validate_register_data(
    data: Any,
    schema_path: Path = DEFAULT_SCHEMA,
) -> list[str]:
    """Validate a resource register dict against schema, tier rules, and secret guards."""
    errors: list[str] = []
    if not schema_path.is_file():
        return [f"Missing resource register schema: {schema_path}"]

    schema = load_json(schema_path)
    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError as exc:
        errors.append(f"Schema validation error: {exc.message}")
        return errors

    reg_tier = data.get("privacy_tier")
    seen_ids: set[str] = set()
    for idx, entry in enumerate(data.get("resources", [])):
        rid = entry.get("resource_id", f"<index:{idx}>")
        if rid in seen_ids:
            errors.append(f"Duplicate resource_id: '{rid}'")
        seen_ids.add(rid)

        entry_tier = entry.get("privacy_tier")
        if reg_tier == "tier-0-public" and entry_tier != "tier-0-public":
            errors.append(
                f"Tier leak: resource '{rid}' has privacy_tier='{entry_tier}' in a 'tier-0-public' register"
            )
        for tag in entry.get("tags", []):
            if reg_tier == "tier-0-public" and tag == "tier-1-blocked":
                errors.append(
                    f"Tier hygiene: resource '{rid}' carries 'tier-1-blocked' tag in a 'tier-0-public' register"
                )

        for ref in entry.get("credential_refs", []):
            if not ENV_REF_RE.match(ref):
                errors.append(
                    f"Invalid credential_ref '{ref}' in resource '{rid}' (must match ${{VAR_NAME}})"
                )

        serialized = json.dumps(entry)
        for pat in SECRET_PATTERNS:
            if pat.search(serialized):
                errors.append(
                    f"Secret/identifier leak detected in resource '{rid}' (matched {pat.pattern})"
                )

    return errors


def _format_markdown(entries: list[dict[str, Any]], include_source: bool = False) -> str:
    if not entries:
        return "No matching resources found."
    if include_source:
        lines = [
            "| ID | Name | Category | Provider | Status | Cost | Region | Source | Access |",
            "| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
        ]
        for e in entries:
            lines.append(
                f"| `{e['resource_id']}` | {e['name']} | {e['category']} | {e['provider']} | "
                f"{e['status']} | {e['cost_tier']} | {e.get('region', '-')} | "
                f"{e.get('source_workspace', '-')} | {e.get('access_mode', '-')} |"
            )
        return "\n".join(lines)
    lines = [
        "| ID | Name | Category | Provider | Status | Cost | Region |",
        "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    ]
    for e in entries:
        lines.append(
            f"| `{e['resource_id']}` | {e['name']} | {e['category']} | {e['provider']} | "
            f"{e['status']} | {e['cost_tier']} | {e.get('region', '-')} |"
        )
    return "\n".join(lines)


def cmd_init(args: argparse.Namespace) -> int:
    out_path = Path(args.path)
    if out_path.exists() and not args.force:
        print(f"ERROR: Register already exists: {out_path} (use --force to overwrite)", file=sys.stderr)
        return 1
    data = {
        "schema_version": "1.0.0",
        "workspace_id": args.workspace_id,
        "privacy_tier": args.privacy_tier,
        "updated_at": utc_now_iso(),
        "resources": [],
    }
    errors = validate_register_data(data, Path(args.schema))
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    save_json(out_path, data)
    print(f"Initialized resource register: {out_path}")
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    reg_path = Path(args.register)
    if not reg_path.is_file():
        print(f"ERROR: Register file not found: {reg_path}", file=sys.stderr)
        return 1
    try:
        data = load_json(reg_path)
    except Exception as exc:
        print(f"ERROR: Failed to parse JSON in {reg_path}: {exc}", file=sys.stderr)
        return 1
    errors = validate_register_data(data, Path(args.schema))
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    print(f"VALID: {reg_path} ({len(data.get('resources', []))} resources)")
    return 0


def cmd_stage(args: argparse.Namespace) -> int:
    reg_path = Path(args.register)
    if not reg_path.is_file():
        print(f"ERROR: Register file not found: {reg_path}", file=sys.stderr)
        return 1
    data = load_json(reg_path)

    entry_tier = args.privacy_tier or data.get("privacy_tier", "tier-1-personal-private")
    specs: dict[str, Any] = {}
    if args.specs_json:
        specs = json.loads(args.specs_json)
        if not isinstance(specs, dict):
            print("ERROR: --specs-json must decode to a JSON object", file=sys.stderr)
            return 1

    new_entry: dict[str, Any] = {
        "resource_id": args.id,
        "name": args.name,
        "category": args.category,
        "provider": args.provider,
        "status": "staged",
        "privacy_tier": entry_tier,
        "cost_tier": args.cost_tier,
        "surfaced_by": args.surfaced_by,
    }
    if args.region:
        new_entry["region"] = args.region
    if specs:
        new_entry["specs"] = specs
    constraints = split_csv(args.constraints)
    if constraints:
        new_entry["constraints"] = constraints
    credential_refs = split_csv(args.credential_refs)
    if credential_refs:
        new_entry["credential_refs"] = credential_refs
    if args.source_url:
        new_entry["source_url"] = args.source_url
    if args.verified_at:
        new_entry["verified_at"] = args.verified_at
    tags = split_csv(args.tags)
    if tags:
        new_entry["tags"] = tags
    capabilities = split_csv(args.capabilities)
    if capabilities:
        new_entry["capabilities"] = capabilities
    if args.quotas_json:
        quotas = json.loads(args.quotas_json)
        if not isinstance(quotas, dict):
            print("ERROR: --quotas-json must decode to a JSON object", file=sys.stderr)
            return 1
        new_entry["quotas"] = quotas
    if args.plan:
        new_entry["plan"] = args.plan
    if args.zdr_status:
        new_entry["zdr_status"] = args.zdr_status
    if args.notes:
        new_entry["notes"] = args.notes

    resources: list[dict[str, Any]] = data.setdefault("resources", [])
    replaced = False
    for idx, existing in enumerate(resources):
        if existing.get("resource_id") == args.id:
            if existing.get("status") != "staged" and not args.force:
                print(
                    f"ERROR: Resource '{args.id}' has status='{existing.get('status')}'. "
                    "Refusing to overwrite non-staged entry without --force.",
                    file=sys.stderr,
                )
                return 1
            resources[idx] = new_entry
            replaced = True
            break

    if not replaced:
        resources.append(new_entry)

    data["updated_at"] = utc_now_iso()
    errors = validate_register_data(data, Path(args.schema))
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    save_json(reg_path, data)
    action = "Updated staged" if replaced else "Staged"
    print(f"{action} resource '{args.id}' in {reg_path}")
    return 0


def cmd_promote(args: argparse.Namespace) -> int:
    reg_path = Path(args.register)
    if not reg_path.is_file():
        print(f"ERROR: Register file not found: {reg_path}", file=sys.stderr)
        return 1
    data = load_json(reg_path)

    target = None
    for entry in data.get("resources", []):
        if entry.get("resource_id") == args.id:
            target = entry
            break
    if target is None:
        print(f"ERROR: Resource '{args.id}' not found in {reg_path}", file=sys.stderr)
        return 1

    old_status = target.get("status")
    target["status"] = args.status
    if args.verified_at:
        target["verified_at"] = args.verified_at
    elif args.status == "active" and not target.get("verified_at"):
        target["verified_at"] = utc_now_iso()
    if args.notes:
        target["notes"] = args.notes

    data["updated_at"] = utc_now_iso()
    errors = validate_register_data(data, Path(args.schema))
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    save_json(reg_path, data)
    print(f"Promoted '{args.id}': {old_status} -> {args.status} in {reg_path}")
    return 0


def _matches_query(entry: dict[str, Any], args: argparse.Namespace) -> bool:
    if args.status and entry.get("status") != args.status:
        return False
    if args.category and entry.get("category") != args.category:
        return False
    if args.provider and entry.get("provider", "").lower() != args.provider.lower():
        return False
    if args.cost_tier and entry.get("cost_tier") != args.cost_tier:
        return False
    if args.tag and args.tag not in entry.get("tags", []):
        return False
    if args.capability and args.capability not in entry.get("capabilities", []):
        return False
    if args.zdr_status and entry.get("zdr_status") != args.zdr_status:
        return False
    return True


def cmd_query(args: argparse.Namespace) -> int:
    reg_path = Path(args.register)
    if not reg_path.is_file():
        print(f"ERROR: Register file not found: {reg_path}", file=sys.stderr)
        return 1
    schema_path = Path(args.schema)
    data = load_json(reg_path)
    reg_tier = data.get("privacy_tier")
    include_paths = [Path(p) for p in (args.include_register or [])]

    if not include_paths:
        results = [e for e in data.get("resources", []) if _matches_query(e, args)]
        if args.format == "markdown":
            print(_format_markdown(results))
        else:
            print(json.dumps(results, indent=2))
        return 0

    results = []
    seen_ids: set[str] = set()
    primary_ws = data.get("workspace_id", "")
    for entry in data.get("resources", []):
        rid = entry.get("resource_id")
        if rid:
            seen_ids.add(rid)
        if _matches_query(entry, args):
            row = dict(entry)
            row["source_workspace"] = primary_ws
            row["access_mode"] = "local"
            results.append(row)

    for inc_path in include_paths:
        if not inc_path.is_file():
            print(f"ERROR: Included register file not found: {inc_path}", file=sys.stderr)
            return 1
        try:
            inc_data = load_json(inc_path)
        except Exception as exc:
            print(f"ERROR: Failed to parse JSON in {inc_path}: {exc}", file=sys.stderr)
            return 1
        errors = validate_register_data(inc_data, schema_path)
        if errors:
            for err in errors:
                print(f"ERROR: Invalid included register {inc_path}: {err}", file=sys.stderr)
            return 1
        if reg_tier == "tier-0-public" and inc_data.get("privacy_tier") != "tier-0-public":
            print(
                f"ERROR: Tier leak: cannot include '{inc_data.get('privacy_tier')}' register "
                f"({inc_path}) into a 'tier-0-public' query",
                file=sys.stderr,
            )
            return 1
        inc_ws = inc_data.get("workspace_id", "")
        for entry in inc_data.get("resources", []):
            rid = entry.get("resource_id")
            if rid and rid in seen_ids:
                continue
            if rid:
                seen_ids.add(rid)
            if _matches_query(entry, args):
                row = dict(entry)
                row["source_workspace"] = inc_ws
                row["access_mode"] = "shared-readonly"
                results.append(row)

    if args.format == "markdown":
        print(_format_markdown(results, include_source=True))
    else:
        print(json.dumps(results, indent=2))
    return 0


def _load_register_any(path: Path) -> dict[str, Any]:
    """Load a resource register from JSON or YAML (read-only helper for check-drift)."""
    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() in (".yaml", ".yml"):
        try:
            import yaml  # type: ignore[import-untyped]
        except ImportError as exc:
            raise RuntimeError(
                f"PyYAML is required to read YAML register {path}"
            ) from exc
        data = yaml.safe_load(raw)
        if not isinstance(data, dict):
            raise RuntimeError(f"Expected mapping in YAML register {path}")
        return data
    return load_json(path)


def _check_env_presence(var_name: str) -> dict[str, bool]:
    """Return boolean-only presence in Process and Windows HKCU\\Environment (never values)."""
    in_process = bool(os.environ.get(var_name))
    in_user_reg = False
    if sys.platform == "win32":
        try:
            import winreg

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as key:
                reg_val, _ = winreg.QueryValueEx(key, var_name)
                in_user_reg = bool(reg_val)
        except OSError:
            pass
    return {"process_set": in_process, "user_registry_set": in_user_reg}


def _env_value_silent(var_name: str) -> str:
    """Internal helper to read header credentials without ever returning them in reports."""
    val = os.environ.get(var_name)
    if val:
        return val.strip()
    if sys.platform == "win32":
        try:
            import winreg

            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Environment") as key:
                reg_val, _ = winreg.QueryValueEx(key, var_name)
                if isinstance(reg_val, str) and reg_val.strip():
                    return reg_val.strip()
        except OSError:
            pass
    return ""


def _parse_iso_date(raw: Any) -> datetime | None:
    if not raw or not isinstance(raw, str):
        return None
    text = raw.strip()
    try:
        if len(text) == 10 and text[4] == "-" and text[7] == "-":
            return datetime.strptime(text, "%Y-%m-%d").replace(tzinfo=timezone.utc)
        if text.endswith("Z"):
            text = text[:-1] + "+00:00"
        dt_obj = datetime.fromisoformat(text)
        return dt_obj if dt_obj.tzinfo else dt_obj.replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def _http_get_json(url: str, headers: dict[str, str], timeout: int) -> dict[str, Any]:
    req = urllib.request.Request(url, headers=headers, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = resp.read().decode("utf-8", errors="replace")
        return json.loads(body) if body.strip() else {}


def _build_probe_headers(entry: dict[str, Any]) -> tuple[dict[str, str], bool]:
    """Attach optional CF-Access headers if credential_refs specify them. Never logs values."""
    headers = {"Accept": "application/json", "User-Agent": "move-resource-drift/1.0"}
    refs = [str(r) for r in entry.get("credential_refs") or []]
    id_vars = [r[2:-1] for r in refs if r.startswith("${") and r.endswith("}") and "CF_CLIENT_ID" in r]
    sec_vars = [r[2:-1] for r in refs if r.startswith("${") and r.endswith("}") and "CF_CLIENT_SECRET" in r]
    if id_vars and sec_vars:
        cid = _env_value_silent(id_vars[0])
        csec = _env_value_silent(sec_vars[0])
        if cid and csec:
            headers["CF-Access-Client-Id"] = cid
            headers["CF-Access-Client-Secret"] = csec
            return headers, True
    return headers, False


def _probe_ollama_endpoint(
    endpoint: str, entry: dict[str, Any], timeout: int
) -> dict[str, Any]:
    base = endpoint.rstrip("/")
    headers, cf_auth = _build_probe_headers(entry)
    result: dict[str, Any] = {
        "endpoint": base,
        "reachable": False,
        "cf_access_configured": cf_auth,
        "installed_models": [],
        "loaded_models": [],
        "error": None,
    }
    try:
        tags = _http_get_json(f"{base}/api/tags", headers=headers, timeout=timeout)
        result["reachable"] = True
        result["installed_models"] = [
            str(m.get("name")) for m in tags.get("models", []) if m.get("name")
        ]
        try:
            ps = _http_get_json(f"{base}/api/ps", headers=headers, timeout=timeout)
            result["loaded_models"] = [
                str(m.get("name")) for m in ps.get("models", []) if m.get("name")
            ]
        except Exception:
            pass
    except urllib.error.HTTPError as exc:
        result["error"] = f"HTTP {exc.code}"
    except Exception as exc:
        result["error"] = str(exc)
    return result


def _bench_ollama_model(
    endpoint: str,
    model: str,
    headers: dict[str, str],
    timeout: int,
) -> dict[str, Any]:
    base = endpoint.rstrip("/")
    payload = json.dumps(
        {
            "model": model,
            "prompt": "Reply with one concise sentence explaining why sparse MoE helps CPU inference.",
            "stream": False,
            "think": False,
            "options": {"num_ctx": 2048, "num_predict": 64, "temperature": 0.2},
        }
    ).encode("utf-8")
    req_headers = {**headers, "Content-Type": "application/json"}
    req = urllib.request.Request(
        f"{base}/api/generate", data=payload, headers=req_headers, method="POST"
    )
    t0 = time.time()
    out: dict[str, Any] = {"endpoint": base, "model": model, "warnings": []}
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        wall = time.time() - t0
        eval_n = int(data.get("eval_count") or 0)
        eval_ns = int(data.get("eval_duration") or 1)
        p_n = int(data.get("prompt_eval_count") or 0)
        p_ns = int(data.get("prompt_eval_duration") or 1)
        load_s = float(data.get("load_duration") or 0) / 1e9
        out.update(
            {
                "status": "ok",
                "eval_tok_s": round(eval_n / (eval_ns / 1e9), 2) if eval_n else 0.0,
                "prompt_tok_s": round(p_n / (p_ns / 1e9), 2) if p_n else 0.0,
                "load_s": round(load_s, 2),
                "wall_s": round(wall, 2),
            }
        )
        if load_s > 100.0:
            out["warnings"].append("cf_524_cold_load_risk")
    except urllib.error.HTTPError as exc:
        out["status"] = "cold_load_timeout" if exc.code == 524 else "error"
        out["error"] = f"HTTP {exc.code}"
        if exc.code == 524:
            out["warnings"].append("cf_524_cold_load_risk")
    except Exception as exc:
        out["status"] = "error"
        out["error"] = str(exc)
    return out


def cmd_check_drift(args: argparse.Namespace) -> int:
    reg_path = Path(args.register)
    if not reg_path.is_file():
        print(f"ERROR: Register not found: {reg_path}", file=sys.stderr)
        return 1
    try:
        data = _load_register_any(reg_path)
    except Exception as exc:
        print(f"ERROR: Failed to load register {reg_path}: {exc}", file=sys.stderr)
        return 1

    now = datetime.now(timezone.utc)
    max_age = int(args.max_age_days)
    resources = data.get("resources", [])
    report_items: list[dict[str, Any]] = []
    drift_count = 0

    for entry in resources:
        if args.status and entry.get("status") != args.status:
            continue
        rid = str(entry.get("resource_id") or "")
        if args.id and rid != args.id:
            continue
        verified_raw = entry.get("verified_at") or entry.get("last_verified")
        verified_dt = _parse_iso_date(verified_raw)
        age_days = (now - verified_dt).days if verified_dt else None
        flags: list[str] = []

        if entry.get("status") == "active":
            if age_days is None:
                flags.append("missing_verified_at")
            elif age_days > max_age:
                flags.append("stale")

        cred_status: dict[str, dict[str, bool]] = {}
        for ref in entry.get("credential_refs") or []:
            ref_s = str(ref)
            if ref_s.startswith("${") and ref_s.endswith("}"):
                var_name = ref_s[2:-1]
                presence = _check_env_presence(var_name)
                cred_status[var_name] = presence
                if not presence["process_set"] and presence["user_registry_set"]:
                    flags.append(f"env_not_in_process:{var_name}")

        probe_info: dict[str, Any] | None = None
        if args.probe:
            specs = entry.get("specs") if isinstance(entry.get("specs"), dict) else {}
            native_ep = specs.get("native_endpoint")
            if isinstance(native_ep, str) and native_ep.startswith(("http://", "https://")):
                probe_info = _probe_ollama_endpoint(native_ep, entry, timeout=int(args.timeout))
                if not probe_info["reachable"]:
                    flags.append("unreachable")

        item_status = "drifted" if flags else "fresh"
        if flags:
            drift_count += 1

        row: dict[str, Any] = {
            "resource_id": rid,
            "status": item_status,
            "register_status": entry.get("status"),
            "verified_at": verified_raw,
            "age_days": age_days,
            "flags": flags,
        }
        if cred_status:
            row["credential_presence"] = cred_status
        if probe_info is not None:
            row["probe"] = probe_info
        report_items.append(row)

    bench_result: dict[str, Any] | None = None
    if args.bench:
        if not args.bench_endpoint or not args.bench_model:
            print("ERROR: --bench requires --bench-endpoint and --bench-model", file=sys.stderr)
            return 1
        matched_entry = next(
            (
                e
                for e in resources
                if isinstance(e.get("specs"), dict)
                and str(e["specs"].get("native_endpoint") or "").rstrip("/")
                == args.bench_endpoint.rstrip("/")
            ),
            {},
        )
        headers, _ = _build_probe_headers(matched_entry)
        bench_result = _bench_ollama_model(
            args.bench_endpoint, args.bench_model, headers, timeout=int(args.bench_timeout)
        )
        if bench_result.get("warnings"):
            drift_count += 1

    payload: dict[str, Any] = {
        "register": str(reg_path),
        "checked_at": utc_now_iso(),
        "max_age_days": max_age,
        "total_checked": len(report_items),
        "drift_count": drift_count,
        "items": report_items,
    }
    if bench_result is not None:
        payload["benchmark"] = bench_result

    if args.format == "markdown":
        lines = [
            f"### Resource Drift Report (`{reg_path.name}`)",
            f"- Checked: `{payload['total_checked']}` | Drift items: `{drift_count}` | TTL: `{max_age}d`",
            "",
            "| Resource ID | Drift Status | Age (d) | Flags |",
            "| :--- | :--- | :---: | :--- |",
        ]
        for it in report_items:
            age_s = str(it["age_days"]) if it["age_days"] is not None else "—"
            flag_s = ", ".join(it["flags"]) if it["flags"] else "none"
            lines.append(f"| `{it['resource_id']}` | {it['status']} | {age_s} | {flag_s} |")
        if bench_result is not None:
            lines.extend(
                [
                    "",
                    f"**Benchmark (`{bench_result['model']}`):** `{bench_result.get('status')}`"
                    + (
                        f" — `{bench_result.get('eval_tok_s')} tok/s`, load `{bench_result.get('load_s')}s`"
                        if bench_result.get("status") == "ok"
                        else f" — `{bench_result.get('error', '')}`"
                    ),
                ]
            )
        print("\n".join(lines))
    else:
        print(json.dumps(payload, indent=2))

    if drift_count > 0 and not args.no_fail:
        return 2
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="MOVE 2.0 Workspace Resource & Tech-Stack Register CLI (R0)"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_init = sub.add_parser("init", help="Create an empty valid resource register")
    p_init.add_argument("--path", required=True)
    p_init.add_argument("--workspace-id", required=True)
    p_init.add_argument("--privacy-tier", required=True, choices=PRIVACY_TIERS)
    p_init.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    p_init.add_argument("--force", action="store_true")
    p_init.set_defaults(func=cmd_init)

    p_val = sub.add_parser("validate", help="Validate a resource register JSON file")
    p_val.add_argument("--register", required=True)
    p_val.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    p_val.set_defaults(func=cmd_validate)

    p_stage = sub.add_parser(
        "stage", help="Stage a surfaced resource candidate (does not silently promote)"
    )
    p_stage.add_argument("--register", required=True)
    p_stage.add_argument("--id", required=True)
    p_stage.add_argument("--name", required=True)
    p_stage.add_argument("--category", required=True, choices=CATEGORIES)
    p_stage.add_argument("--provider", required=True)
    p_stage.add_argument("--cost-tier", default="unknown", choices=COST_TIERS)
    p_stage.add_argument("--surfaced-by", default="human", choices=SURFACED_BY)
    p_stage.add_argument("--privacy-tier", choices=PRIVACY_TIERS)
    p_stage.add_argument("--region")
    p_stage.add_argument("--specs-json")
    p_stage.add_argument("--constraints", help="Comma-separated constraints")
    p_stage.add_argument("--credential-refs", help="Comma-separated ${VAR_NAME} refs")
    p_stage.add_argument("--source-url")
    p_stage.add_argument("--verified-at")
    p_stage.add_argument("--tags", help="Comma-separated tags")
    p_stage.add_argument("--capabilities", help="Comma-separated capabilities")
    p_stage.add_argument("--quotas-json", help="Quotas as a JSON object")
    p_stage.add_argument("--plan", help="Service plan name/tier")
    p_stage.add_argument(
        "--zdr-status", choices=("zdr", "not-zdr", "unknown"), help="Zero-data-retention status"
    )
    p_stage.add_argument("--notes")
    p_stage.add_argument("--force", action="store_true")
    p_stage.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    p_stage.set_defaults(func=cmd_stage)

    p_prom = sub.add_parser(
        "promote", help="Promote or transition an existing resource status"
    )
    p_prom.add_argument("--register", required=True)
    p_prom.add_argument("--id", required=True)
    p_prom.add_argument("--status", required=True, choices=PROMOTE_STATUSES)
    p_prom.add_argument("--verified-at")
    p_prom.add_argument("--notes")
    p_prom.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    p_prom.set_defaults(func=cmd_promote)

    p_qry = sub.add_parser("query", help="Query resources for architecture planning")
    p_qry.add_argument("--register", required=True)
    p_qry.add_argument(
        "--include-register",
        action="append",
        help="Optional read-only shared register overlay (repeatable; active --register wins on ID collision)",
    )
    p_qry.add_argument("--status", choices=STATUSES)
    p_qry.add_argument("--category", choices=CATEGORIES)
    p_qry.add_argument("--provider")
    p_qry.add_argument("--cost-tier", choices=COST_TIERS)
    p_qry.add_argument("--tag")
    p_qry.add_argument("--capability", help="Filter resources that expose this capability")
    p_qry.add_argument(
        "--zdr-status",
        choices=("zdr", "not-zdr", "unknown"),
        help="Filter resources by zero-data-retention status",
    )
    p_qry.add_argument("--format", default="json", choices=("json", "markdown"))
    p_qry.add_argument("--schema", default=str(DEFAULT_SCHEMA))
    p_qry.set_defaults(func=cmd_query)

    p_drift = sub.add_parser(
        "check-drift",
        help="Read-only R0 staleness, env-presence, and optional live endpoint drift check",
    )
    p_drift.add_argument("--register", required=True)
    p_drift.add_argument("--id", help="Check a single resource_id")
    p_drift.add_argument("--status", choices=STATUSES, help="Filter by register status")
    p_drift.add_argument("--max-age-days", type=int, default=30)
    p_drift.add_argument("--probe", action="store_true", help="Probe live HTTP endpoints (read-only)")
    p_drift.add_argument("--timeout", type=int, default=5, help="HTTP probe timeout seconds")
    p_drift.add_argument("--bench", action="store_true", help="Explicit opt-in single micro-benchmark")
    p_drift.add_argument("--bench-endpoint", help="Endpoint URL for --bench")
    p_drift.add_argument("--bench-model", help="Model tag for --bench")
    p_drift.add_argument("--bench-timeout", type=int, default=180)
    p_drift.add_argument("--format", default="json", choices=("json", "markdown"))
    p_drift.add_argument("--no-fail", action="store_true", help="Exit 0 even when drift is detected")
    p_drift.set_defaults(func=cmd_check_drift)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
