#!/usr/bin/env python3
"""Read-only, 0-token Phase 0 / Lens 11 pre-flight scanner for MOVE Common.

Measures:
  1. Always-on surface tax (AGENTS.md, capabilities/registry.yaml, SKILL.md
     frontmatter descriptions > 250 chars, top-10 largest active SKILL.md files).
  2. Skill rollout & mirror parity (capabilities/skills/ vs. .agents/skills/).
  3. Repo hygiene snapshot (untracked counts by top-level dir, git worktrees,
     stale path checks).
  4. Optional incoming-reference check (--check-refs <path>) before archiving.
  5. Optional read-only runtime timings (--timings, --with-strict).

Strictly read-only: never writes, moves, or deletes files.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any

TEXT_EXTS = {
    ".md",
    ".yaml",
    ".yml",
    ".json",
    ".jsonl",
    ".py",
    ".ts",
    ".tsx",
    ".js",
    ".ps1",
    ".sh",
    ".toml",
    ".txt",
}
SKIP_DIRS = {
    ".git",
    ".worktrees",
    "node_modules",
    ".venv",
    "__pycache__",
    "dist",
    "build",
    "archive",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
}
FRONTMATTER_RE = re.compile(r"^---\s*\r?\n(.*?)\r?\n---", re.DOTALL)
DESC_RE = re.compile(r"^description:\s*(.+)$", re.MULTILINE)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def est_tokens(byte_count: int) -> int:
    return round(byte_count / 4)


def parse_frontmatter_description(text: str) -> str | None:
    m = FRONTMATTER_RE.match(text)
    if not m:
        return None
    fm_lines = m.group(1).splitlines()
    for idx, line in enumerate(fm_lines):
        if line.startswith("description:"):
            val = line.split(":", 1)[1].strip()
            if val in (">-", ">", "|-", "|"):
                parts: list[str] = []
                for cont in fm_lines[idx + 1 :]:
                    if cont.startswith((" ", "\t")):
                        parts.append(cont.strip())
                    else:
                        break
                return " ".join(parts).strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
                val = val[1:-1]
            return val
    return None


def scan_always_on_tax(root: Path) -> dict[str, Any]:
    agents_md = root / "AGENTS.md"
    registry_yaml = root / "capabilities" / "registry.yaml"
    skills_dir = root / "capabilities" / "skills"

    core_files: dict[str, dict[str, int]] = {}
    for label, p in (("AGENTS.md", agents_md), ("capabilities/registry.yaml", registry_yaml)):
        if p.is_file():
            size = p.stat().st_size
            core_files[label] = {"bytes": size, "est_tokens": est_tokens(size)}

    skill_sizes: list[dict[str, Any]] = []
    long_descriptions: list[dict[str, Any]] = []
    total_desc_bytes = 0

    if skills_dir.is_dir():
        for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
            size = skill_md.stat().st_size
            rel = skill_md.relative_to(root).as_posix()
            text = skill_md.read_text(encoding="utf-8", errors="replace")
            desc = parse_frontmatter_description(text) or ""
            desc_len = len(desc)
            total_desc_bytes += len(desc.encode("utf-8"))
            skill_sizes.append(
                {
                    "skill": skill_md.parent.name,
                    "path": rel,
                    "bytes": size,
                    "lines": text.count("\n") + 1,
                    "est_tokens": est_tokens(size),
                    "desc_chars": desc_len,
                }
            )
            if desc_len > 250:
                long_descriptions.append(
                    {"skill": skill_md.parent.name, "path": rel, "desc_chars": desc_len}
                )

    skill_sizes.sort(key=lambda x: x["bytes"], reverse=True)
    return {
        "core_files": core_files,
        "skill_count": len(skill_sizes),
        "total_skill_desc_bytes": total_desc_bytes,
        "total_skill_desc_est_tokens": est_tokens(total_desc_bytes),
        "descriptions_over_250_chars": long_descriptions,
        "top_10_largest_skills": skill_sizes[:10],
    }


def scan_skill_parity(root: Path) -> dict[str, Any]:
    cap_skills = root / "capabilities" / "skills"
    agent_skills = root / ".agents" / "skills"
    drifted: list[dict[str, Any]] = []
    missing_mirror: list[str] = []
    checked = 0

    if cap_skills.is_dir():
        for skill_dir in sorted(p for p in cap_skills.iterdir() if p.is_dir()):
            skill_md = skill_dir / "SKILL.md"
            if not skill_md.is_file():
                continue
            checked += 1
            mirror_md = agent_skills / skill_dir.name / "SKILL.md"
            if not mirror_md.is_file():
                missing_mirror.append(skill_dir.name)
                continue
            if sha256_file(skill_md) != sha256_file(mirror_md):
                drifted.append(
                    {
                        "skill": skill_dir.name,
                        "issue": "SKILL.md hash mismatch vs .agents/skills/",
                    }
                )
            cap_refs = skill_dir / "references"
            mirror_refs = agent_skills / skill_dir.name / "references"
            if cap_refs.is_dir():
                for ref in sorted(p for p in cap_refs.rglob("*") if p.is_file()):
                    rel = ref.relative_to(cap_refs)
                    mref = mirror_refs / rel
                    if not mref.is_file():
                        drifted.append(
                            {
                                "skill": skill_dir.name,
                                "issue": f"missing mirror reference: {rel.as_posix()}",
                            }
                        )
                    elif sha256_file(ref) != sha256_file(mref):
                        drifted.append(
                            {
                                "skill": skill_dir.name,
                                "issue": f"reference hash mismatch: {rel.as_posix()}",
                            }
                        )

    return {
        "checked_skills": checked,
        "missing_in_agents_skills": missing_mirror,
        "drifted_mirrors": drifted,
        "ok": not missing_mirror and not drifted,
    }


def run_git(root: Path, *args: str) -> tuple[int, str]:
    proc = subprocess.run(
        ["git", "-C", str(root), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    return proc.returncode, proc.stdout


def scan_repo_hygiene(root: Path) -> dict[str, Any]:
    rc, status_out = run_git(root, "status", "--porcelain", "-uall")
    untracked_by_top: Counter[str] = Counter()
    modified_tracked = 0
    if rc == 0:
        for line in status_out.splitlines():
            if not line:
                continue
            code = line[:2]
            path_part = line[3:].strip()
            if code == "??":
                top = path_part.split("/", 1)[0]
                untracked_by_top[top] += 1
            else:
                modified_tracked += 1

    wrc, wt_out = run_git(root, "worktree", "list", "--porcelain")
    worktrees: list[dict[str, str]] = []
    current: dict[str, str] = {}
    if wrc == 0:
        for line in wt_out.splitlines():
            if not line.strip():
                if current:
                    worktrees.append(current)
                    current = {}
                continue
            if " " in line:
                k, v = line.split(" ", 1)
                current[k] = v
            else:
                current[line] = "true"
        if current:
            worktrees.append(current)

    stale_refs: list[str] = []
    bp_dir = root / "docs" / "blueprints"
    if bp_dir.is_dir():
        for bp in sorted(bp_dir.glob("*.md")):
            text = bp.read_text(encoding="utf-8", errors="replace")
            if "apps/sync-tower/" in text:
                stale_refs.append(bp.relative_to(root).as_posix())

    return {
        "modified_tracked_count": modified_tracked,
        "untracked_total": sum(untracked_by_top.values()),
        "untracked_by_top_dir": dict(untracked_by_top.most_common(12)),
        "worktrees": worktrees,
        "blueprints_referencing_legacy_sync_tower": stale_refs,
    }


def check_incoming_refs(root: Path, target: str) -> dict[str, Any]:
    needle_name = Path(target).name
    needle_posix = target.replace("\\", "/")
    hits: list[dict[str, Any]] = []
    self_resolved = (root / target).resolve() if not os.path.isabs(target) else Path(target).resolve()

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fname in filenames:
            p = Path(dirpath) / fname
            if p.suffix.lower() not in TEXT_EXTS:
                continue
            try:
                if p.resolve() == self_resolved:
                    continue
                if p.stat().st_size > 2_000_000:
                    continue
                text = p.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            if needle_name in text or needle_posix in text:
                line_nums = [
                    idx
                    for idx, line in enumerate(text.splitlines(), start=1)
                    if needle_name in line or needle_posix in line
                ]
                hits.append(
                    {
                        "file": p.relative_to(root).as_posix(),
                        "lines": line_nums[:10],
                        "match_count": len(line_nums),
                    }
                )

    return {
        "target": target,
        "needle": needle_name,
        "hit_file_count": len(hits),
        "safe_to_archive": len(hits) == 0,
        "hits": hits[:40],
    }


def run_timed_cmd(label: str, cmd: list[str], cwd: Path) -> dict[str, Any]:
    t0 = time.perf_counter()
    proc = subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    ms = round((time.perf_counter() - t0) * 1000)
    return {"name": label, "ms": ms, "exit_code": proc.returncode}


def probe_http(url: str) -> dict[str, Any]:
    t0 = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=5) as resp:
            body = resp.read()
            ms = round((time.perf_counter() - t0) * 1000)
            return {"name": url, "ms": ms, "http_status": resp.status, "bytes": len(body)}
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        ms = round((time.perf_counter() - t0) * 1000)
        return {"name": url, "ms": ms, "http_status": None, "error": str(exc)}


def run_timings(root: Path, include_strict: bool) -> list[dict[str, Any]]:
    py = sys.executable
    probes: list[tuple[str, list[str]]] = [
        ("session_banner.py", [py, "-B", "scripts/session_banner.py", "--harness", "antigravity"]),
        ("compile --dashboard --top 5", [py, "-B", "scripts/compile_mission_control.py", "--root", ".", "--dashboard", "--top", "5"]),
        ("compile --format all --verify", [py, "-B", "scripts/compile_mission_control.py", "--root", ".", "--format", "all", "--verify"]),
        (
            "ai_bus intake-check (cached)",
            [
                py,
                "-B",
                "scripts/ai_bus.py",
                "intake-check",
                "--workspace-descriptor",
                "workspaces/descriptors/ivan-bezich.yaml",
                "--ttl-seconds",
                "300",
                "--allow-unconfigured",
            ],
        ),
    ]
    if include_strict:
        probes.append(
            ("verify_move_contracts --strict", [py, "-B", "scripts/verify_move_contracts.py", "--root", ".", "--strict"])
        )

    results = [run_timed_cmd(label, cmd, root) for label, cmd in probes]
    results.append(probe_http("http://127.0.0.1:8787/api/health"))
    return results


def render_text(report: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("=== MOVE SYSTEM AUDIT PRE-FLIGHT (read-only, 0 tokens) ===")
    lines.append(f"Root: {report['root']}")

    if "incoming_refs" in report:
        ir = report["incoming_refs"]
        status = "SAFE TO ARCHIVE (0 live refs)" if ir["safe_to_archive"] else f"HOLD ({ir['hit_file_count']} live ref files)"
        lines.append(f"\n[Incoming References] target={ir['target']} -> {status}")
        for h in ir["hits"]:
            lines.append(f"  - {h['file']} (lines {h['lines']})")
        return "\n".join(lines)

    tax = report["always_on_tax"]
    lines.append("\n[1. Always-On Surface Tax]")
    for k, v in tax["core_files"].items():
        lines.append(f"  {k:<32} {v['bytes']:>7,} B  (~{v['est_tokens']:,} tok)")
    lines.append(
        f"  {'SKILL.md descriptions (' + str(tax['skill_count']) + ')':<32} "
        f"{tax['total_skill_desc_bytes']:>7,} B  (~{tax['total_skill_desc_est_tokens']:,} tok)"
    )
    if tax["descriptions_over_250_chars"]:
        lines.append(f"  WARN: {len(tax['descriptions_over_250_chars'])} descriptions > 250 chars:")
        for d in tax["descriptions_over_250_chars"]:
            lines.append(f"    - {d['skill']}: {d['desc_chars']} chars")
    lines.append("  Top 10 largest SKILL.md (hot-path candidates):")
    for s in tax["top_10_largest_skills"]:
        lines.append(f"    - {s['skill']:<28} {s['bytes']:>6,} B  {s['lines']:>3} lines  desc={s['desc_chars']}c")

    par = report["skill_parity"]
    lines.append(f"\n[2. Skill Mirror Parity] checked={par['checked_skills']} ok={par['ok']}")
    if par["missing_in_agents_skills"]:
        lines.append(f"  Missing in .agents/skills/: {', '.join(par['missing_in_agents_skills'])}")
    for d in par["drifted_mirrors"]:
        lines.append(f"  DRIFT: {d['skill']} — {d['issue']}")

    hyg = report["repo_hygiene"]
    lines.append(
        f"\n[3. Repo Hygiene] modified_tracked={hyg['modified_tracked_count']} "
        f"untracked={hyg['untracked_total']} worktrees={len(hyg['worktrees'])}"
    )
    for top, cnt in hyg["untracked_by_top_dir"].items():
        lines.append(f"  ?? {top:<28} {cnt:>4}")
    for wt in hyg["worktrees"]:
        flags = " [PRUNABLE]" if "prunable" in wt else ""
        flags += " [DETACHED]" if "detached" in wt else ""
        lines.append(f"  worktree: {wt.get('worktree', '?')} ({wt.get('branch', wt.get('HEAD', '?'))}){flags}")
    if hyg["blueprints_referencing_legacy_sync_tower"]:
        lines.append("  WARN: Blueprints referencing legacy apps/sync-tower/:")
        for b in hyg["blueprints_referencing_legacy_sync_tower"]:
            lines.append(f"    - {b}")

    if "timings" in report:
        lines.append("\n[4. Runtime Timings]")
        for t in report["timings"]:
            if "http_status" in t:
                lines.append(f"  {t['name']:<36} {t['ms']:>6,} ms  http={t['http_status']}")
            else:
                lines.append(f"  {t['name']:<36} {t['ms']:>6,} ms  exit={t['exit_code']}")

    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description="Read-only MOVE System Audit pre-flight scanner.")
    parser.add_argument("--root", default=".", help="Workspace root (default: .)")
    parser.add_argument("--timings", action="store_true", help="Run fast read-only runtime probes")
    parser.add_argument("--with-strict", action="store_true", help="Include verify_move_contracts --strict in timings")
    parser.add_argument("--check-refs", help="Check live incoming references to a file before archiving")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument(
        "--slice",
        action="store_true",
        help="Opt-in: skeletonize >16 KB output via scripts/artifact_slicer.py (writes workbench/.cache/raw/)",
    )
    args = parser.parse_args()

    root = Path(args.root).resolve()
    report: dict[str, Any] = {"root": str(root)}

    if args.check_refs:
        report["incoming_refs"] = check_incoming_refs(root, args.check_refs)
    else:
        report["always_on_tax"] = scan_always_on_tax(root)
        report["skill_parity"] = scan_skill_parity(root)
        report["repo_hygiene"] = scan_repo_hygiene(root)
        if args.timings or args.with_strict:
            report["timings"] = run_timings(root, include_strict=args.with_strict)

    rendered = json.dumps(report, indent=2) if args.json else render_text(report)
    if args.slice and len(rendered.encode("utf-8")) > 16 * 1024:
        slicer = Path(__file__).resolve().parent / "artifact_slicer.py"
        if slicer.is_file():
            proc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(slicer),
                    "skeletonize",
                    "--input",
                    "-",
                    "--format",
                    "json" if args.json else "text",
                    "--workspace",
                    str(root),
                ],
                input=rendered,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=5,
                check=False,
            )
            if proc.returncode == 0 and "[ARTIFACT_SKELETON " in proc.stdout:
                rendered = proc.stdout.strip()
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
