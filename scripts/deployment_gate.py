#!/usr/bin/env python3
"""Deterministic post-build deployment gate & upstream/downstream impact sweep.

Modes:
  - pre-commit: fast advisory mode (<2s target); warns on manifest consumer hits,
    skips heavy contract check when --skip-contracts is passed, read-only.
  - pre-push:   blocking mode on branch diff; hard-fails on unreviewed manifest
    consumer hits, stale views (unless --fix), contract failures, and conditional
    live HTTP health probe failures.
  - gate3:      full Gate-3 / Gate-C verification; --skip-contracts forbidden.

Exit codes:
  0  PASS (may include advisory warnings)
  1  FAIL (blocking check failure)
  2  INVALID_CONFIG (missing root, malformed YAML dependency map, or invalid args)
"""

from __future__ import annotations

import argparse
import fnmatch
import json
import re
import subprocess
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

import yaml

if __package__:
    from .delegation_telemetry import check_delegation_compliance, default_runtime_dir
else:
    from delegation_telemetry import check_delegation_compliance, default_runtime_dir

ACK_TRAILER_RE = re.compile(r"^\s*Ack-Consumer:\s*(.+?)\s*$", re.IGNORECASE | re.MULTILINE)
DEFAULT_MAP_REL = "config/dependency-map.yaml"
TEXT_SCAN_SUFFIXES = {".py", ".json", ".yaml", ".yml", ".md", ".ts", ".tsx", ".ps1"}


def _norm(path_str: str) -> str:
    return path_str.replace("\\", "/").lstrip("./")


def _match_any(rel_path: str, patterns: list[str]) -> bool:
    norm = _norm(rel_path)
    for raw in patterns:
        pat = _norm(raw)
        if fnmatch.fnmatch(norm, pat):
            return True
        # Handle directory/** matching files at any depth including nested folders.
        if pat.endswith("/**"):
            prefix = pat[:-3].rstrip("/")
            if norm == prefix or norm.startswith(prefix + "/"):
                return True
    return False


def _run_git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def load_dependency_map(map_path: Path) -> tuple[dict[str, Any] | None, str | None]:
    if not map_path.is_file():
        return None, f"Dependency map not found: {map_path}"
    try:
        data = yaml.safe_load(map_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return None, f"Failed to parse dependency map {map_path}: {exc}"
    if not isinstance(data, dict):
        return None, f"Dependency map must be a YAML mapping: {map_path}"
    edges = data.get("edges")
    if not isinstance(edges, list):
        return None, "Dependency map must define an 'edges' list."
    for idx, edge in enumerate(edges):
        if not isinstance(edge, dict):
            return None, f"edges[{idx}] must be a mapping."
        if not edge.get("id") or not isinstance(edge.get("producer_paths"), list) or not isinstance(
            edge.get("consumers"), list
        ):
            return None, f"edges[{idx}] requires 'id', 'producer_paths' (list), and 'consumers' (list)."
    return data, None


def get_changed_files(
    root: Path, mode: str, base_ref: str | None = None, head_ref: str | None = None
) -> tuple[list[str], str, str | None]:
    """Return (changed_paths, diff_label, error_message)."""
    if base_ref or head_ref:
        b = base_ref or "HEAD~1"
        h = head_ref or "HEAD"
        res = _run_git(root, "diff", "--name-only", f"{b}..{h}")
        if res.returncode != 0:
            return [], f"{b}..{h}", f"git diff failed for {b}..{h}: {res.stderr.strip()}"
        files = [_norm(l.strip()) for l in res.stdout.splitlines() if l.strip()]
        return sorted(set(files)), f"{b}..{h}", None

    if mode == "pre-commit":
        res = _run_git(root, "diff", "--cached", "--name-only", "--diff-filter=ACMRD")
        if res.returncode != 0:
            return [], "staged", f"git diff --cached failed: {res.stderr.strip()}"
        files = [_norm(l.strip()) for l in res.stdout.splitlines() if l.strip()]
        return sorted(set(files)), "staged", None

    # pre-push / gate3 default: compare against upstream tracking branch if present, else HEAD~1..HEAD.
    up_res = _run_git(root, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{u}")
    if up_res.returncode == 0 and up_res.stdout.strip():
        upstream = up_res.stdout.strip()
        diff_res = _run_git(root, "diff", "--name-only", f"{upstream}..HEAD")
        if diff_res.returncode == 0:
            files = [_norm(l.strip()) for l in diff_res.stdout.splitlines() if l.strip()]
            return sorted(set(files)), f"{upstream}..HEAD", None

    head_res = _run_git(root, "diff", "--name-only", "HEAD~1..HEAD")
    if head_res.returncode != 0:
        # Initial commit / single-commit repo fallback: check staged/working tree only.
        wt_res = _run_git(root, "status", "--porcelain")
        files = []
        if wt_res.returncode == 0:
            for line in wt_res.stdout.splitlines():
                if len(line) >= 4:
                    files.append(_norm(line[3:].strip().strip('"')))
        return sorted(set(files)), "working-tree", None

    files = [_norm(l.strip()) for l in head_res.stdout.splitlines() if l.strip()]
    return sorted(set(files)), "HEAD~1..HEAD", None


def extract_commit_acks(
    root: Path,
    base_ref: str | None = None,
    head_ref: str | None = None,
    diff_range: str | None = None,
) -> set[str]:
    """Extract 'Ack-Consumer: <path>' trailers from commit messages in the diff range."""
    if base_ref and head_ref:
        rng = f"{base_ref}..{head_ref}"
    elif diff_range and ".." in diff_range:
        rng = diff_range
    else:
        rng = "HEAD"
    cmd = ["log", "--format=%B", rng] if ".." in rng else ["log", "-1", "--format=%B", rng]
    res = _run_git(root, *cmd)
    if res.returncode != 0:
        return set()
    acks: set[str] = set()
    for m in ACK_TRAILER_RE.finditer(res.stdout):
        for raw in m.group(1).split(","):
            tok = raw.strip()
            if tok:
                acks.add(_norm(tok))
    return acks


def analyze_manifest_impact(
    changed_files: list[str],
    dep_map: dict[str, Any],
    acked_paths: set[str],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Return (missing_consumers, satisfied_consumers, acked_consumers)."""
    changed_set = {_norm(p) for p in changed_files}
    missing: list[dict[str, Any]] = []
    satisfied: list[dict[str, Any]] = []
    acked: list[dict[str, Any]] = []
    seen_missing: set[tuple[str, str]] = set()

    for edge in dep_map.get("edges", []):
        edge_id = str(edge["id"])
        producer_paths = [str(p) for p in edge.get("producer_paths", [])]
        matched_producers = [f for f in changed_files if _match_any(f, producer_paths)]
        if not matched_producers:
            continue

        for consumer in edge.get("consumers", []):
            if not isinstance(consumer, dict) or not consumer.get("path"):
                continue
            cpath = _norm(str(consumer["path"]))
            reason = str(consumer.get("reason", ""))
            entry = {
                "edge_id": edge_id,
                "producers": matched_producers,
                "consumer": cpath,
                "reason": reason,
            }
            if cpath in changed_set:
                satisfied.append(entry)
            elif cpath in acked_paths:
                acked.append(entry)
            else:
                key = (edge_id, cpath)
                if key not in seen_missing:
                    seen_missing.add(key)
                    missing.append(entry)

    return missing, satisfied, acked


def advisory_derived_scan(
    root: Path,
    changed_files: list[str],
    dep_map: dict[str, Any],
) -> list[dict[str, Any]]:
    """Lightweight advisory scan to flag unmapped files referencing changed producers' keywords."""
    scan_dirs = [str(d) for d in dep_map.get("advisory_scan_paths", [])]
    if not scan_dirs:
        return []

    mapped_paths: set[str] = set()
    keywords_to_edges: list[tuple[str, list[str]]] = []
    for edge in dep_map.get("edges", []):
        producer_paths = [str(p) for p in edge.get("producer_paths", [])]
        if any(_match_any(f, producer_paths) for f in changed_files):
            kws = [str(k) for k in edge.get("keywords", []) if str(k).strip()]
            if kws:
                keywords_to_edges.append((str(edge["id"]), kws))
            for c in edge.get("consumers", []):
                if isinstance(c, dict) and c.get("path"):
                    mapped_paths.add(_norm(str(c["path"])))
            for p in producer_paths:
                mapped_paths.add(_norm(p))

    if not keywords_to_edges:
        return []

    changed_set = {_norm(f) for f in changed_files}
    warnings: list[dict[str, Any]] = []
    seen: set[tuple[str, str]] = set()

    for rel_dir in scan_dirs:
        base_dir = root / rel_dir
        if not base_dir.is_dir():
            continue
        for candidate in base_dir.rglob("*"):
            if not candidate.is_file() or candidate.suffix.lower() not in TEXT_SCAN_SUFFIXES:
                continue
            rel = _norm(str(candidate.relative_to(root)))
            if rel in mapped_paths or rel in changed_set or "__pycache__" in rel:
                continue
            if rel.startswith("scripts/test_") or "/tests/" in rel:
                continue
            try:
                text = candidate.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            for edge_id, kws in keywords_to_edges:
                hit_kws = [kw for kw in kws if kw in text]
                if hit_kws:
                    key = (edge_id, rel)
                    if key not in seen:
                        seen.add(key)
                        warnings.append(
                            {
                                "edge_id": edge_id,
                                "unmapped_file": rel,
                                "matched_keywords": hit_kws,
                            }
                        )
    return warnings


def probe_http_health(url: str, timeout_seconds: float = 3.0) -> tuple[bool, str]:
    req = urllib.request.Request(url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
            status = getattr(resp, "status", 200)
            if 200 <= status < 300:
                return True, f"HTTP {status} OK ({url})"
            return False, f"HTTP {status} from {url}"
    except urllib.error.HTTPError as exc:
        return False, f"HTTP {exc.code} from {url}: {exc.reason}"
    except Exception as exc:
        return False, f"Unreachable {url}: {exc}"


def _run_py_script(root: Path, rel_script: str, args: list[str]) -> tuple[bool, str]:
    script_path = root / rel_script
    if not script_path.is_file():
        return False, f"Required script missing: {script_path}"
    res = subprocess.run(
        [sys.executable, "-B", str(script_path), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    out = (res.stdout + ("\n" + res.stderr if res.stderr else "")).strip()
    return res.returncode == 0, out


def run_gate(
    root: Path,
    map_path: Path,
    mode: str = "gate3",
    base_ref: str | None = None,
    head_ref: str | None = None,
    acks: list[str] | None = None,
    fix_views: bool = False,
    require_live: bool = False,
    skip_contracts: bool = False,
    http_probe_fn=probe_http_health,
) -> tuple[int, dict[str, Any]]:
    """Run the deployment gate and return (exit_code, report_dict)."""
    report: dict[str, Any] = {
        "mode": mode,
        "root": str(root),
        "map_path": str(map_path),
        "diff_range": None,
        "changed_files": [],
        "blocking_failures": [],
        "warnings": [],
        "checks": {},
        "passed": False,
    }

    if not root.is_dir():
        report["blocking_failures"].append(f"Workspace root does not exist: {root}")
        return 2, report

    if mode == "gate3" and skip_contracts:
        report["blocking_failures"].append("--skip-contracts is forbidden in gate3 mode.")
        return 2, report

    dep_map, map_err = load_dependency_map(map_path)
    if map_err or dep_map is None:
        report["blocking_failures"].append(map_err or "Invalid dependency map.")
        return 2, report

    changed_files, diff_label, diff_err = get_changed_files(root, mode, base_ref, head_ref)
    report["diff_range"] = diff_label
    report["changed_files"] = changed_files
    if diff_err:
        report["blocking_failures"].append(diff_err)
        return 1, report

    acked_paths = {_norm(a) for a in (acks or []) if a.strip()}
    if mode in ("pre-push", "gate3"):
        acked_paths |= extract_commit_acks(root, base_ref, head_ref, diff_range=diff_label)

    # 1. Manifest downstream consumer impact sweep
    missing, satisfied, acked = analyze_manifest_impact(changed_files, dep_map, acked_paths)
    report["checks"]["impact_sweep"] = {
        "missing_consumers": missing,
        "satisfied_consumers": satisfied,
        "acked_consumers": acked,
    }
    if missing:
        for item in missing:
            msg = (
                f"[Impact:{item['edge_id']}] Changed {item['producers']} "
                f"without updating or acknowledging consumer '{item['consumer']}' "
                f"({item['reason']})."
            )
            if mode == "pre-commit":
                report["warnings"].append(msg)
            else:
                report["blocking_failures"].append(msg)

    # 2. Advisory derived reference scan (never blocks)
    unmapped = advisory_derived_scan(root, changed_files, dep_map)
    report["checks"]["advisory_scan"] = {"unmapped_hits": unmapped}
    for hit in unmapped:
        report["warnings"].append(
            f"[Advisory:{hit['edge_id']}] Unmapped file '{hit['unmapped_file']}' "
            f"references keywords {hit['matched_keywords']}."
        )

    # 3. Contract check wrapper (verify_move_contracts.py --strict)
    if skip_contracts:
        report["checks"]["contracts"] = {"status": "skipped"}
    elif mode != "pre-commit":
        ok, out = _run_py_script(root, "scripts/verify_move_contracts.py", ["--root", str(root), "--strict"])
        report["checks"]["contracts"] = {"status": "pass" if ok else "fail", "output": out}
        if not ok:
            report["blocking_failures"].append(f"[Contracts] verify_move_contracts.py --strict failed: {out}")
    else:
        report["checks"]["contracts"] = {"status": "skipped_pre_commit"}

    # 4. Compiled views freshness (compile_mission_control.py --verify; --fix recompiles explicitly)
    if mode != "pre-commit":
        mc_script = root / "scripts/compile_mission_control.py"
        if mc_script.is_file():
            ok, out = _run_py_script(root, "scripts/compile_mission_control.py", ["--root", str(root), "--verify"])
            if not ok and fix_views:
                fix_ok, fix_out = _run_py_script(root, "scripts/compile_mission_control.py", ["--root", str(root)])
                if fix_ok:
                    ok, out = _run_py_script(
                        root, "scripts/compile_mission_control.py", ["--root", str(root), "--verify"]
                    )
                    report["checks"]["views_freshness"] = {
                        "status": "fixed" if ok else "fail_after_fix",
                        "fix_output": fix_out,
                        "output": out,
                    }
                else:
                    report["checks"]["views_freshness"] = {
                        "status": "fix_failed",
                        "fix_output": fix_out,
                    }
            else:
                report["checks"]["views_freshness"] = {
                    "status": "pass" if ok else "fail",
                    "output": out,
                }
            if not ok:
                hint = " Run with --fix to recompile." if not fix_views else ""
                report["blocking_failures"].append(
                    f"[Views] continuity/views/ is stale or invalid.{hint}"
                )
        else:
            report["checks"]["views_freshness"] = {"status": "skipped_no_compiler"}
    else:
        report["checks"]["views_freshness"] = {"status": "skipped_pre_commit"}

    # 5. Conditional live HTTP health probe
    live_cfg = dep_map.get("live_probe") or {}
    probe_url = str(live_cfg.get("url", "http://127.0.0.1:8787/api/health"))
    probe_timeout = float(live_cfg.get("timeout_seconds", 3))
    trigger_paths = [str(p) for p in live_cfg.get("trigger_paths", [])]
    triggered_by = [f for f in changed_files if _match_any(f, trigger_paths)]

    if mode != "pre-commit" and (require_live or triggered_by):
        ok, detail = http_probe_fn(probe_url, probe_timeout)
        report["checks"]["live_probe"] = {
            "status": "pass" if ok else "fail",
            "url": probe_url,
            "triggered_by": triggered_by or ["--require-live"],
            "detail": detail,
        }
        if not ok:
            report["blocking_failures"].append(f"[LiveProbe] {detail}")
    else:
        report["checks"]["live_probe"] = {
            "status": "skipped",
            "url": probe_url,
            "reason": "no trigger_paths changed and --require-live not set" if mode != "pre-commit" else "pre-commit mode",
        }

    # 6. Delegation telemetry compliance (non-pre-commit only; skips cleanly if file absent)
    if mode != "pre-commit":
        rt = default_runtime_dir(root)
        telemetry_path = rt / "routing_telemetry.jsonl"
        if not telemetry_path.is_file():
            report["checks"]["delegation_telemetry"] = {
                "status": "skipped_no_file",
                "telemetry_path": str(telemetry_path),
            }
        else:
            dc = check_delegation_compliance(
                rt,
                touched_paths=changed_files,
                min_touched_for_check=3,
            )
            report["checks"]["delegation_telemetry"] = dc
            if dc.get("status") == "advisory_paid_unjustified":
                report["blocking_failures"].append(f"[DelegationTelemetry] {dc.get('advisory')}")
            elif dc.get("status") == "advisory_missing":
                report["warnings"].append(f"[DelegationTelemetry] {dc.get('advisory')}")
    else:
        report["checks"]["delegation_telemetry"] = {"status": "skipped_pre_commit"}

    rev_res = _run_git(root, "rev-parse", "--short", "HEAD")
    system_revision = rev_res.stdout.strip() if rev_res.returncode == 0 and rev_res.stdout.strip() else None
    report["system_revision"] = system_revision
    report["passed"] = len(report["blocking_failures"]) == 0
    return (0 if report["passed"] else 1), report


def _print_human_report(report: dict[str, Any]) -> None:
    status = "PASS" if report["passed"] else "FAIL"
    rev = report.get("system_revision")
    rev_str = f", rev: {rev}" if rev else ""
    print(f"DEPLOYMENT GATE [{report['mode']}] — {status} (diff: {report['diff_range']}, files: {len(report['changed_files'])}{rev_str})")
    for w in report["warnings"]:
        print(f"  WARN: {w}")
    for err in report["blocking_failures"]:
        print(f"  FAIL: {err}")
    acked = report.get("checks", {}).get("impact_sweep", {}).get("acked_consumers", [])
    for a in acked:
        print(f"  ACK:  [{a['edge_id']}] {a['consumer']} (explicitly acknowledged)")
    live = report.get("checks", {}).get("live_probe", {})
    if live.get("status") == "skipped":
        print(f"  INFO: Live HTTP probe skipped ({live.get('reason')}).")
    elif live.get("status") == "pass":
        print(f"  INFO: Live HTTP probe passed ({live.get('detail')}).")
    dt = report.get("checks", {}).get("delegation_telemetry", {})
    dt_status = dt.get("status")
    if dt_status == "skipped_no_file":
        print(f"  INFO: Delegation telemetry skipped (no file at {dt.get('telemetry_path')}).")
    elif dt_status in ("compliant", "not_required"):
        print(
            f"  INFO: Delegation telemetry passed ({dt_status}, "
            f"events={dt.get('event_count', 0)}, touched={dt.get('touched_count', 0)})."
        )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="MOVE deterministic post-build deployment gate & impact sweep.")
    parser.add_argument("--root", default=".", help="Repository root path (default: .)")
    parser.add_argument("--map", default=DEFAULT_MAP_REL, help="Dependency map YAML path (relative to root or absolute).")
    parser.add_argument("--mode", choices=["pre-commit", "pre-push", "gate3"], default="gate3")
    parser.add_argument("--base", dest="base_ref", default=None, help="Base git ref for explicit diff range.")
    parser.add_argument("--head", dest="head_ref", default=None, help="Head git ref for explicit diff range.")
    parser.add_argument("--ack", action="append", default=[], help="Acknowledge an intentionally unchanged consumer path.")
    parser.add_argument("--fix", action="store_true", help="Auto-recompile stale continuity/views/ snapshots.")
    parser.add_argument("--require-live", action="store_true", help="Require live HTTP health probe even without app changes.")
    parser.add_argument("--skip-contracts", action="store_true", help="Skip verify_move_contracts.py (forbidden in gate3).")
    parser.add_argument("--json", action="store_true", help="Emit machine-readable JSON report.")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    map_p = Path(args.map)
    if not map_p.is_absolute():
        map_p = root / map_p

    code, report = run_gate(
        root=root,
        map_path=map_p,
        mode=args.mode,
        base_ref=args.base_ref,
        head_ref=args.head_ref,
        acks=args.ack,
        fix_views=args.fix,
        require_live=args.require_live,
        skip_contracts=args.skip_contracts,
    )
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        _print_human_report(report)
    return code


if __name__ == "__main__":
    raise SystemExit(main())
