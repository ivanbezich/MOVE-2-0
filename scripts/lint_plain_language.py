#!/usr/bin/env python3
"""Deterministic plain-language linter driven directly by governance/plain-language-glossary.yaml.

Scans active MOVE Common prose, UI labels, and source files for opaque governance codes
defined in the glossary. Skips code blocks, URLs, virtualenvs, historical archives, and
explicit allow-code escape comments.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path
from typing import Any

import yaml

_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

DEFAULT_ROOTS = ("AGENTS.md", "apps", "capabilities", "governance", "scripts", "config", "templates")
SKIP_PARTS = frozenset({
    ".git",
    ".worktrees",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    "archive",
    "receipts",
    "quarantine",
    "outputs",
    "workbench",
})
SCAN_EXTS = frozenset({".md", ".yaml", ".yml", ".json", ".py", ".ts", ".tsx", ".js", ".jsx", ".css", ".html"})
ALLOW_MARKER = "plain-language: allow-code"

FENCE_RE = re.compile(r"^\s*(```|~~~)")
URL_RE = re.compile(r"https?://\S+")
INLINE_CODE_RE = re.compile(r"`[^`]+`")


def _expand_entry_patterns(code: str, plain_name: str) -> list[tuple[str, re.Pattern[str], str]]:
    """Convert a glossary entry code into concrete regex rules."""
    code = code.strip()
    if code == "OI-*":
        # Exempt durable work-item traceability IDs per Blueprint.
        return []
    if code == "R0-R4":  # plain-language: allow-code
        return [("R0-R4", re.compile(r"\bR[0-4]\b"), plain_name)]  # plain-language: allow-code
    if "/" in code:
        parts = [p.strip() for p in code.split("/") if p.strip()]
        out: list[tuple[str, re.Pattern[str], str]] = []
        for p in parts:
            out.append((p, re.compile(rf"\b{re.escape(p)}\b"), plain_name))
        return out
    if code.isdigit():
        return [(code, re.compile(rf"(?<![\w./:-]){re.escape(code)}(?![\w./:-])"), plain_name)]
    if code == "DEC-06":  # plain-language: allow-code
        return [(code, re.compile(r"\bDEC[-_]?06(?:_[A-Z0-9_]+)?\b|\bdec06(?:Ready|_violations|_waiver|_audit)?\b"), plain_name)]  # plain-language: allow-code
    if re.fullmatch(r"LAW-\d{2}", code):
        num = code.split("-")[1]
        return [(code, re.compile(rf"\bLAW[-_]?{num}\b"), plain_name)]
    return [(code, re.compile(rf"\b{re.escape(code)}\b"), plain_name)]


def load_glossary_rules(root: Path) -> list[tuple[str, re.Pattern[str], str]]:
    """Load match patterns exclusively from governance/plain-language-glossary.yaml."""
    glossary_path = root / "governance" / "plain-language-glossary.yaml"
    if not glossary_path.is_file():
        raise FileNotFoundError(f"Missing glossary file: {glossary_path}")
    data = yaml.load(glossary_path.read_text(encoding="utf-8"), Loader=_YAML_LOADER) or {}
    entries = data.get("entries", [])
    rules: list[tuple[str, re.Pattern[str], str]] = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        code = str(entry.get("code", "")).strip()
        plain = str(entry.get("plain_name", "")).strip()
        if not code or not plain:
            continue
        rules.extend(_expand_entry_patterns(code, plain))
    return rules


def _should_skip(path: Path) -> bool:
    if path.name == "plain-language-glossary.yaml":
        return True
    if any(part in SKIP_PARTS for part in path.parts):
        return True
    return path.suffix not in SCAN_EXTS


def _compile_prefilter(rules: list[tuple[str, re.Pattern[str], str]]) -> re.Pattern[str] | None:
    if not rules:
        return None
    return re.compile("|".join(f"(?:{regex.pattern})" for _, regex, _ in rules))


def iter_target_files(root: Path, rel_paths: list[str] | None = None) -> list[Path]:
    targets = rel_paths if rel_paths else list(DEFAULT_ROOTS)
    files: list[Path] = []
    seen: set[Path] = set()
    for rel in targets:
        p = root / rel
        if p.is_file():
            if not _should_skip(p) and p not in seen:
                seen.add(p)
                files.append(p)
        elif p.is_dir():
            if any(part in SKIP_PARTS for part in p.relative_to(root).parts):
                continue
            for dirpath, dirnames, filenames in os.walk(p):
                dirnames[:] = sorted(d for d in dirnames if d not in SKIP_PARTS)
                dpath = Path(dirpath)
                for fname in sorted(filenames):
                    child = dpath / fname
                    if not _should_skip(child) and child not in seen:
                        seen.add(child)
                        files.append(child)
    return files


def _deprecated_schema_keys(path: Path, rel: str) -> set[str]:
    """Return property names explicitly marked deprecated: true in config/schema/*.schema.json."""
    if not (rel.startswith("config/schema/") and path.name.endswith(".schema.json")):
        return set()
    try:
        data = json.loads(path.read_text(encoding="utf-8", errors="ignore"))
    except (OSError, json.JSONDecodeError):
        return set()
    deprecated: set[str] = set()

    def _walk(node: Any) -> None:
        if isinstance(node, dict):
            props = node.get("properties")
            if isinstance(props, dict):
                for key, val in props.items():
                    if isinstance(val, dict) and val.get("deprecated") is True:
                        deprecated.add(str(key))
                    _walk(val)
            for v in node.values():
                _walk(v)
        elif isinstance(node, list):
            for item in node:
                _walk(item)

    _walk(data)
    return deprecated


def scan_file(
    path: Path,
    root: Path,
    rules: list[tuple[str, re.Pattern[str], str]],
    prefilter: re.Pattern[str] | None = None,
) -> list[dict[str, Any]]:
    findings: list[dict[str, Any]] = []
    is_md = path.suffix == ".md"
    in_fence = False
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return findings

    rel = path.relative_to(root).as_posix()
    deprecated_keys = _deprecated_schema_keys(path, rel)
    for lineno, raw_line in enumerate(lines, start=1):
        if is_md and FENCE_RE.match(raw_line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if ALLOW_MARKER in raw_line:
            continue
        if deprecated_keys and any(f'"{k}"' in raw_line for k in deprecated_keys):
            continue
        scrubbed = URL_RE.sub("", raw_line) if "http" in raw_line else raw_line
        if is_md and "`" in scrubbed:
            # Skip inline code tokens in Markdown prose unless they are bare UI labels.
            scrubbed = INLINE_CODE_RE.sub("", scrubbed)
        if prefilter is not None and not prefilter.search(scrubbed):
            continue
        for code, regex, plain_name in rules:
            for match in regex.finditer(scrubbed):
                findings.append({
                    "file": rel,
                    "line": lineno,
                    "code": code,
                    "match": match.group(0),
                    "suggestion": plain_name,
                })
    return findings


def scan_workspace(
    root: Path,
    rel_paths: list[str] | None = None,
) -> dict[str, Any]:
    rules = load_glossary_rules(root)
    prefilter = _compile_prefilter(rules)
    files = iter_target_files(root, rel_paths)
    findings: list[dict[str, Any]] = []
    for f in files:
        findings.extend(scan_file(f, root, rules, prefilter=prefilter))
    affected_files = sorted({item["file"] for item in findings})
    by_code: dict[str, int] = {}
    for item in findings:
        by_code[item["code"]] = by_code.get(item["code"], 0) + 1
    return {
        "files_scanned": len(files),
        "files_with_findings": len(affected_files),
        "total_findings": len(findings),
        "by_code": dict(sorted(by_code.items(), key=lambda kv: -kv[1])),
        "findings": findings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Lint active MOVE files against plain-language-glossary.yaml.")
    parser.add_argument("--root", default=".", help="Workspace root directory")
    parser.add_argument("--paths", nargs="*", help="Optional relative file or directory paths to scan")
    parser.add_argument("--format", choices=("text", "json"), default="text")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if any findings are reported")
    args = parser.parse_args(argv)

    root = Path(args.root).resolve()
    result = scan_workspace(root, args.paths)

    if args.format == "json":
        print(json.dumps(result, indent=2))
    else:
        print(
            f"Plain-language lint: {result['total_findings']} findings across "
            f"{result['files_with_findings']} / {result['files_scanned']} files."
        )
        if result["by_code"]:
            summary = ", ".join(f"{k}={v}" for k, v in result["by_code"].items())
            print(f"By code: {summary}")
        for item in result["findings"][:40]:
            print(
                f"  {item['file']}:{item['line']} [{item['match']}] -> use '{item['suggestion']}'"
            )
        if result["total_findings"] > 40:
            print(f"  ... ({result['total_findings'] - 40} more findings omitted; use --format json)")

    if args.strict and result["total_findings"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
