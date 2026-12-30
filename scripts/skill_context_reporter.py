#!/usr/bin/env python3
"""Deterministic per-skill context/token cost reporter for MOVE skills.

Inspired by gstack's context-bill ledger (ETHOS.md #9 "Earn Its Place").
Measures passive YAML frontmatter, invoked SKILL.md body, linked references/,
and estimated 10-turn / 25-turn cached re-read costs without any LLM calls.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SKILLS_DIR = REPO_ROOT / "capabilities" / "skills"
# Offline byte-to-token heuristic (~4 bytes/token for English/Markdown).
BYTES_PER_TOKEN = 4.0
FRONTMATTER_RE = re.compile(r"\A(---\r?\n.*?\r?\n---\r?\n?)(.*)\Z", re.DOTALL)
FENCED_CODE_RE = re.compile(r"```.*?```|~~~.*?~~~", re.DOTALL)
INLINE_CODE_RE = re.compile(r"`[^`\r\n]+`")
MD_LINK_RE = re.compile(r"\]\(([^)#?\s]+\.md)(?:[?#][^)\s]*)?\)")


@dataclass(frozen=True)
class SkillContextRow:
    skill: str
    path: str
    lines: int
    passive_bytes: int
    passive_tokens: int
    invoked_bytes: int
    invoked_tokens: int
    refs_count: int
    refs_bytes: int
    full_run_bytes: int
    full_run_tokens: int
    reread_10t_tokens: int
    reread_25t_tokens: int


def estimate_tokens(byte_count: int) -> int:
    """Offline byte-based token estimate (ceil at ~4 bytes/token)."""
    if byte_count <= 0:
        return 0
    return int((byte_count + BYTES_PER_TOKEN - 1) // BYTES_PER_TOKEN)


def _split_frontmatter(text: str) -> tuple[str, str]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return "", text
    return match.group(1), match.group(2)


def _collect_local_refs(skill_dir: Path, body: str) -> list[Path]:
    """Return deduplicated local .md reference files inside skill_dir."""
    seen: set[Path] = set()
    refs: list[Path] = []
    skill_root = skill_dir.resolve()
    stripped_body = INLINE_CODE_RE.sub("", FENCED_CODE_RE.sub("", body))
    for raw_target in MD_LINK_RE.findall(stripped_body):
        if raw_target.startswith(("http://", "https://", "file://")):
            continue
        candidate = (skill_dir / raw_target).resolve()
        try:
            candidate.relative_to(skill_root)
        except ValueError:
            continue
        if candidate.is_file() and candidate.name != "SKILL.md" and candidate not in seen:
            seen.add(candidate)
            refs.append(candidate)
    return sorted(refs)


def measure_skill(skill_md: Path, repo_root: Path = REPO_ROOT) -> SkillContextRow:
    raw_bytes = skill_md.read_bytes()
    text = raw_bytes.decode("utf-8", errors="replace")
    frontmatter, body = _split_frontmatter(text)
    passive_bytes = len(frontmatter.encode("utf-8"))
    invoked_bytes = len(raw_bytes)
    refs = _collect_local_refs(skill_md.parent, body)
    refs_bytes = sum(ref.stat().st_size for ref in refs)
    full_run_bytes = invoked_bytes + refs_bytes
    invoked_tokens = estimate_tokens(invoked_bytes)
    try:
        rel_path = skill_md.resolve().relative_to(repo_root.resolve()).as_posix()
    except ValueError:
        rel_path = skill_md.as_posix()

    return SkillContextRow(
        skill=skill_md.parent.name,
        path=rel_path,
        lines=len(text.splitlines()),
        passive_bytes=passive_bytes,
        passive_tokens=estimate_tokens(passive_bytes),
        invoked_bytes=invoked_bytes,
        invoked_tokens=invoked_tokens,
        refs_count=len(refs),
        refs_bytes=refs_bytes,
        full_run_bytes=full_run_bytes,
        full_run_tokens=estimate_tokens(full_run_bytes),
        reread_10t_tokens=invoked_tokens * 10,
        reread_25t_tokens=invoked_tokens * 25,
    )


def scan_skills(skills_dir: Path, repo_root: Path = REPO_ROOT) -> list[SkillContextRow]:
    if not skills_dir.is_dir():
        raise FileNotFoundError(f"Skills directory not found: {skills_dir}")
    rows = [
        measure_skill(skill_md, repo_root=repo_root)
        for skill_md in sorted(skills_dir.glob("*/SKILL.md"))
    ]
    rows.sort(key=lambda r: (r.full_run_bytes, r.invoked_bytes, r.skill), reverse=True)
    return rows


def build_summary(rows: list[SkillContextRow], line_threshold: int | None = None) -> dict[str, Any]:
    over_lines = [r.skill for r in rows if line_threshold is not None and r.lines > line_threshold]
    return {
        "skill_count": len(rows),
        "token_mode": "offline_estimate_4b_per_tok",
        "passive_bytes_total": sum(r.passive_bytes for r in rows),
        "passive_tokens_total": sum(r.passive_tokens for r in rows),
        "invoked_bytes_total": sum(r.invoked_bytes for r in rows),
        "invoked_tokens_total": sum(r.invoked_tokens for r in rows),
        "full_run_bytes_total": sum(r.full_run_bytes for r in rows),
        "full_run_tokens_total": sum(r.full_run_tokens for r in rows),
        "line_threshold": line_threshold,
        "over_line_threshold": over_lines,
    }


def render_markdown(
    rows: list[SkillContextRow],
    summary: dict[str, Any],
    top: int | None = None,
) -> str:
    shown = rows[:top] if top and top > 0 else rows
    lines = [
        "# MOVE Skill Context Report",
        "",
        f"- **Skills scanned:** {summary['skill_count']} (`{summary['token_mode']}`)",
        f"- **Total passive frontmatter:** {summary['passive_bytes_total']:,} B (~{summary['passive_tokens_total']:,} tok)",
        f"- **Total invoked SKILL.md bodies:** {summary['invoked_bytes_total']:,} B (~{summary['invoked_tokens_total']:,} tok)",
        f"- **Total full-run (incl. linked refs):** {summary['full_run_bytes_total']:,} B (~{summary['full_run_tokens_total']:,} tok)",
    ]
    if summary.get("line_threshold") is not None:
        over = summary["over_line_threshold"]
        lines.append(
            f"- **Over {summary['line_threshold']} lines:** {len(over)}"
            + (f" ({', '.join(over)})" if over else "")
        )
    lines.extend(
        [
            "",
            "| Skill | Lines | Passive tok | Invoked tok | Refs | Full-run tok | 10-turn re-read | 25-turn re-read |",
            "|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for row in shown:
        lines.append(
            f"| `{row.skill}` | {row.lines} | ~{row.passive_tokens:,} | ~{row.invoked_tokens:,} "
            f"| {row.refs_count} | ~{row.full_run_tokens:,} | ~{row.reread_10t_tokens:,} | ~{row.reread_25t_tokens:,} |"
        )
    return "\n".join(lines) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Measure passive, invoked, and full-run token estimates across MOVE skills."
    )
    parser.add_argument("--skills-dir", default=str(DEFAULT_SKILLS_DIR), help="Directory containing <skill>/SKILL.md")
    parser.add_argument("--format", choices=("md", "json"), default="md", help="Output format")
    parser.add_argument("--top", type=int, default=0, help="Show only top N heaviest skills in Markdown output")
    parser.add_argument(
        "--line-threshold",
        type=int,
        default=150,
        help="Report skills whose SKILL.md exceeds this line count (default: 150)",
    )
    parser.add_argument("--fail-over-lines", action="store_true", help="Exit 1 if any skill exceeds --line-threshold")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.top < 0:
        parser.error("--top must be >= 0")
    if args.line_threshold < 0:
        parser.error("--line-threshold must be >= 0")
    skills_dir = Path(args.skills_dir)
    try:
        rows = scan_skills(skills_dir)
    except FileNotFoundError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1

    summary = build_summary(rows, line_threshold=args.line_threshold)
    if args.format == "json":
        payload = {"summary": summary, "skills": [asdict(r) for r in rows]}
        print(json.dumps(payload, indent=2))
    else:
        print(render_markdown(rows, summary, top=args.top or None), end="")

    if args.fail_over_lines and summary["over_line_threshold"]:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
