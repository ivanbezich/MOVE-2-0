#!/usr/bin/env python3
"""Zero-dependency harness-adaptive artifact link formatter (OI-artifact-inspection-links).

Implements locked Q1–Q4 decisions:
- Q1: Plain repo-relative path is the universal anchor, paired with ``file:///``
  for local desktop IDEs and an optional verified Sync-Tower URL.
- Q2: Reuses existing Sync-Tower Drafts UI (``/?tab=drafts&draft=<rel-path>``).
- Q3: Desktop MVP (Antigravity IDE, Hermes CLI, Codex CLI).
- Q4: Always emits plain repo-relative path + ``file:///``; omits the Sync-Tower
  URL unless Sync-Tower is verified reachable and the path is inside an allowed
  root with an allowed suffix.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_SYNC_TOWER_URL = "http://127.0.0.1:8787"
ALLOWED_ROOTS: tuple[str, ...] = (
    "workbench",
    "docs/blueprints",
    "docs/architecture",
    "docs/reference",
    "docs/knowledge",
    "continuity/receipts",
)
ALLOWED_SUFFIXES: frozenset[str] = frozenset({".md", ".yaml", ".yml", ".json"})


def normalize_rel_path(rel_path: str) -> str:
    """Normalize a repository-relative path to POSIX separators without leading ``./``."""
    raw = rel_path.strip().replace("\\", "/")
    while raw.startswith("./"):
        raw = raw[2:]
    return raw


def is_sync_tower_draft_eligible(rel_path: str) -> bool:
    """Return True if ``rel_path`` sits inside an allowed Sync-Tower root and suffix."""
    norm = normalize_rel_path(rel_path)
    if not norm or norm.startswith("/") or (len(norm) >= 2 and norm[1] == ":"):
        return False
    parts = norm.split("/")
    if ".." in parts:
        return False
    if Path(norm).suffix.lower() not in ALLOWED_SUFFIXES:
        return False
    return any(norm == root or norm.startswith(root + "/") for root in ALLOWED_ROOTS)


def probe_sync_tower(base_url: str = DEFAULT_SYNC_TOWER_URL, timeout_seconds: float = 1.5) -> bool:
    """Return True if Sync-Tower ``/api/health`` responds with HTTP 2xx."""
    health_url = base_url.rstrip("/") + "/api/health"
    req = urllib.request.Request(health_url, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=timeout_seconds) as resp:
            status = getattr(resp, "status", 200)
            return 200 <= status < 300
    except (urllib.error.URLError, urllib.error.HTTPError, OSError, ValueError):
        return False


def format_artifact_links(
    rel_path: str,
    *,
    repo_root: Path | None = None,
    sync_tower_url: str = DEFAULT_SYNC_TOWER_URL,
    sync_tower_reachable: bool | None = None,
    timeout_seconds: float = 1.5,
) -> dict[str, Any]:
    """Build harness-adaptive link metadata for a single artifact path."""
    root = (repo_root or Path(__file__).resolve().parent.parent).resolve()
    norm = normalize_rel_path(rel_path)
    abs_path = (root / norm).resolve()
    file_uri = abs_path.as_uri()

    eligible = is_sync_tower_draft_eligible(norm)
    if sync_tower_reachable is None:
        reachable = probe_sync_tower(sync_tower_url, timeout_seconds=timeout_seconds) if eligible else False
    else:
        reachable = bool(sync_tower_reachable)

    preview_url: str | None = None
    if eligible and reachable:
        encoded = urllib.parse.quote(norm, safe="/")
        preview_url = f"{sync_tower_url.rstrip('/')}/?tab=drafts&draft={encoded}"

    return {
        "rel_path": norm,
        "abs_path": str(abs_path),
        "file_uri": file_uri,
        "sync_tower_eligible": eligible,
        "sync_tower_reachable": reachable,
        "sync_tower_url": preview_url,
        "markdown": format_markdown_line(norm, file_uri, preview_url),
    }


def format_markdown_line(rel_path: str, file_uri: str, preview_url: str | None) -> str:
    """Render one compact harness-adaptive Markdown line."""
    label = Path(rel_path).name or rel_path
    parts = [f"[{label}]({file_uri})", f"`{rel_path}`"]
    if preview_url:
        parts.append(f"[Preview in Sync-Tower]({preview_url})")
    return " · ".join(parts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Format harness-adaptive artifact inspection links (OI-artifact-inspection-links)."
    )
    parser.add_argument("rel_path", help="Repository-relative artifact path")
    parser.add_argument("--root", type=Path, default=None, help="Repository root (default: auto)")
    parser.add_argument("--sync-tower-url", default=DEFAULT_SYNC_TOWER_URL)
    parser.add_argument("--offline", action="store_true", help="Skip live probe; omit Sync-Tower link")
    parser.add_argument("--json", action="store_true", help="Emit JSON payload")
    args = parser.parse_args(argv)

    result = format_artifact_links(
        args.rel_path,
        repo_root=args.root,
        sync_tower_url=args.sync_tower_url,
        sync_tower_reachable=False if args.offline else None,
    )
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(result["markdown"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
