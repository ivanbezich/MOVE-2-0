#!/usr/bin/env python3
"""Deterministic R0 staleness checker for the MOVE Documentation Operating Model.

Reads docs/catalog.yaml, compares the current git blob SHA of each entry's
watched_paths (working-tree content) against last_verified_sha, and emits a JSON
report.

Report-only: always exits 0. Staleness never blocks R0 — closeout decides action.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from pathlib import Path

import yaml


def file_content_sha(root: Path, rel_path: str) -> str | None:
    """Return the SHA-256 of the working-tree file at rel_path, or None if missing/error."""
    file_path = root / rel_path
    if not file_path.is_file():
        return None
    try:
        return hashlib.sha256(file_path.read_bytes()).hexdigest()
    except (OSError, ValueError):
        return None


def entry_sha(root: Path, watched_paths: list[str]) -> str | None:
    """Combine content SHAs of watched paths into a single SHA-256, or None if any missing."""
    shas: list[str] = []
    for p in watched_paths:
        sha = file_content_sha(root, p)
        if sha is None:
            return None
        shas.append(f"{p}:{sha}")
    if not shas:
        return None
    combined = "\n".join(sorted(shas))
    return hashlib.sha256(combined.encode("utf-8")).hexdigest()


def process_entries(entries: list[dict], root: Path, stale_docs: list, unverified: list, counter: dict) -> None:
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        watched = entry.get("watched_paths") or []
        if not watched:
            # No paths to watch (e.g., placeholder role packs) — skip
            continue
        counter["checked"] += 1
        last_verified = entry.get("last_verified_sha")
        current = entry_sha(root, watched)
        record = {
            "id": entry.get("id", "<unknown>"),
            "name": entry.get("name", "<unknown>"),
            "owner": entry.get("owner", "<unknown>"),
            "watched_paths": watched,
        }
        if last_verified is None:
            record["current_sha"] = current
            record["reason"] = "first_baseline_unverified"
            unverified.append(record)
        elif current is None:
            record["last_verified_sha"] = last_verified
            record["current_sha"] = None
            record["reason"] = "watched_path_missing_or_unreadable"
            stale_docs.append(record)
        elif current != last_verified:
            record["last_verified_sha"] = last_verified
            record["current_sha"] = current
            record["reason"] = "sha_mismatch"
            stale_docs.append(record)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Check docs/catalog.yaml staleness against git SHAs (report-only)."
    )
    parser.add_argument("--catalog", required=True, help="Path to docs/catalog.yaml")
    parser.add_argument("--root", required=True, help="Path to MOVE Common repo root")
    args = parser.parse_args()

    root = Path(args.root)
    catalog_path = Path(args.catalog)
    if not root.is_dir():
        print(f"ERROR: --root not found: {root}", file=sys.stderr)
        return 2
    if not catalog_path.is_file():
        print(f"ERROR: --catalog not found: {catalog_path}", file=sys.stderr)
        return 2

    try:
        catalog = yaml.safe_load(catalog_path.read_text(encoding="utf-8"))
    except yaml.YAMLError as exc:
        print(f"ERROR: failed to parse catalog.yaml: {exc}", file=sys.stderr)
        return 2
    if not isinstance(catalog, dict):
        print("ERROR: catalog.yaml must be a YAML mapping", file=sys.stderr)
        return 2

    catalog_hash = hashlib.sha256(
        catalog_path.read_text(encoding="utf-8").encode("utf-8")
    ).hexdigest()

    stale_docs: list = []
    unverified: list = []
    counter = {"checked": 0}

    process_entries(catalog.get("living_system_docs", []) or [], root, stale_docs, unverified, counter)
    process_entries(catalog.get("role_packs", []) or [], root, stale_docs, unverified, counter)

    report = {
        "catalog_hash": catalog_hash,
        "catalog_path": str(catalog_path),
        "root": str(root),
        "entries_checked": counter["checked"],
        "stale_docs": stale_docs,
        "unverified": unverified,
        "summary_counts": {
            "stale": len(stale_docs),
            "unverified": len(unverified),
            "fresh": counter["checked"] - len(stale_docs) - len(unverified),
        },
    }

    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
