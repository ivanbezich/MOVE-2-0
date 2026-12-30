#!/usr/bin/env python3
"""Deterministic CLI for GALILEO Knowledge Index & Citation Packets."""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import jsonschema

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INDEX_SCHEMA = REPO_ROOT / "config" / "schema" / "knowledge-index.schema.json"
DEFAULT_PACKET_SCHEMA = REPO_ROOT / "config" / "schema" / "citation-packet.schema.json"
DEFAULT_COMMON_INDEX = REPO_ROOT / "docs" / "knowledge" / "galileo-index.json"

PRIVACY_TIERS = ("tier-0-public", "tier-1-personal-private")
SOURCE_TYPES = ("gdrive_file", "web_reference", "repo_doc")
STATUSES = ("verified", "stale", "contradicted")
PERMISSIONS = ("return_report", "file_approved_finding", "adopt_as_authoritative")
TARGET_ROLES = ("technical-writer", "folio", "scriba")
AUTHORITY_TIERS = ("A1", "A2", "A3", "A4")
CERTAINTY_LEVELS = ("high", "moderate", "low")
EXCERPT_KINDS = ("verbatim", "asset_descriptor", "lead_only")
TAG_RE = re.compile(r"^[a-z0-9][a-z0-9._/-]{0,63}$")
ISO_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}")
MAX_EXCERPT_WARN_CHARS = 400
BACKLINK_SCAN_DIRS = ("docs", "capabilities", "continuity", "governance", "staging/active")
BACKLINK_EXTS = {".md", ".json", ".yaml", ".yml"}


def utc_now_iso() -> str:
    """Return current UTC timestamp in ISO-8601 format."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _git_short_sha(cwd: Path | None = None) -> str | None:
    """Return git short SHA for cwd if available, else None."""
    target = cwd or REPO_ROOT
    try:
        res = subprocess.run(
            ["git", "-C", str(target), "rev-parse", "--short", "HEAD"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        sha = res.stdout.strip()
        return sha if res.returncode == 0 and sha else None
    except (OSError, subprocess.SubprocessError):
        return None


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


def validate_index_data(
    data: Any,
    schema_path: Path = DEFAULT_INDEX_SCHEMA,
) -> list[str]:
    """Validate a knowledge index dict against schema and semantic tier rules."""
    errors: list[str] = []
    if not schema_path.is_file():
        return [f"Missing knowledge index schema: {schema_path}"]

    schema = load_json(schema_path)
    try:
        jsonschema.validate(instance=data, schema=schema)
    except jsonschema.ValidationError as exc:
        errors.append(f"Schema validation error: {exc.message}")
        return errors

    index_tier = data.get("index_privacy_tier")
    seen_ids: set[str] = set()
    for idx, entry in enumerate(data.get("entries", [])):
        eid = entry.get("entry_id", f"<index:{idx}>")
        if eid in seen_ids:
            errors.append(f"Duplicate entry_id: '{eid}'")
        seen_ids.add(eid)

        entry_tier = entry.get("privacy_tier")
        if index_tier == "tier-0-public" and entry_tier != "tier-0-public":
            errors.append(
                f"Tier leak: entry '{eid}' has privacy_tier='{entry_tier}' in a 'tier-0-public' index"
            )

        stype = entry.get("source_type")
        if stype == "gdrive_file":
            dfid = str(entry.get("drive_file_id", "")).strip()
            dftier = entry.get("drive_folder_tier")
            if not dfid:
                errors.append(f"Entry '{eid}' (gdrive_file) requires non-empty drive_file_id")
            if index_tier == "tier-0-public" and dftier != "tier-0-public":
                errors.append(
                    f"Tier leak: gdrive_file '{eid}' has drive_folder_tier='{dftier}' in a 'tier-0-public' index"
                )
            if entry_tier == "tier-0-public" and dftier == "tier-1-personal-private":
                errors.append(
                    f"Tier mismatch: entry '{eid}' is 'tier-0-public' but points to 'tier-1-personal-private' folder"
                )
        elif stype == "web_reference":
            url = str(entry.get("url", ""))
            if not url.startswith("https://"):
                errors.append(f"Entry '{eid}' (web_reference) requires https:// url")
        elif stype == "repo_doc":
            rpath = str(entry.get("repo_path", "")).strip()
            if not rpath:
                errors.append(f"Entry '{eid}' (repo_doc) requires non-empty repo_path")

        if not str(entry.get("verified_excerpt", "")).strip():
            errors.append(f"Entry '{eid}' requires non-empty verified_excerpt")

    return errors


def collect_index_warnings(data: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
    """Collect non-blocking quality warnings and KPI stats for a knowledge index."""
    warnings: list[str] = []
    seen_urls: dict[str, str] = {}
    seen_drive_ids: dict[str, str] = {}
    seen_repo_paths: dict[str, str] = {}
    malformed_tags = 0
    duplicate_refs = 0
    long_excerpts = 0
    bad_dates = 0
    auth_present = 0
    status_counts: dict[str, int] = {}
    excerpt_kind_counts: dict[str, int] = {}

    for entry in data.get("entries", []):
        eid = entry.get("entry_id", "<unknown>")
        st = entry.get("status", "unknown")
        status_counts[st] = status_counts.get(st, 0) + 1
        ek = entry.get("excerpt_kind", "unspecified")
        excerpt_kind_counts[ek] = excerpt_kind_counts.get(ek, 0) + 1

        if entry.get("authority_tier"):
            auth_present += 1

        for tag in entry.get("tags", []):
            if not isinstance(tag, str) or not TAG_RE.match(tag):
                malformed_tags += 1
                warnings.append(f"Malformed tag on '{eid}': {tag!r}")

        excerpt = str(entry.get("verified_excerpt", ""))
        if len(excerpt) > MAX_EXCERPT_WARN_CHARS:
            long_excerpts += 1
            warnings.append(
                f"Long verified_excerpt on '{eid}': {len(excerpt)} chars (target <= {MAX_EXCERPT_WARN_CHARS})"
            )

        adate = str(entry.get("accessed_date", ""))
        if not ISO_DATE_RE.match(adate):
            bad_dates += 1
            warnings.append(f"Non-ISO accessed_date on '{eid}': {adate!r}")

        stype = entry.get("source_type")
        if stype == "web_reference" and entry.get("url"):
            norm_url = str(entry["url"]).strip().rstrip("/").lower()
            if norm_url in seen_urls:
                duplicate_refs += 1
                warnings.append(f"Duplicate url on '{eid}' (matches '{seen_urls[norm_url]}'): {entry['url']}")
            else:
                seen_urls[norm_url] = eid
        elif stype == "gdrive_file" and entry.get("drive_file_id"):
            did = str(entry["drive_file_id"]).strip()
            if did in seen_drive_ids:
                duplicate_refs += 1
                warnings.append(
                    f"Duplicate drive_file_id on '{eid}' (matches '{seen_drive_ids[did]}'): {did}"
                )
            else:
                seen_drive_ids[did] = eid
        elif stype == "repo_doc" and entry.get("repo_path"):
            rpath = str(entry["repo_path"]).strip().replace("\\", "/").lower()
            if rpath in seen_repo_paths:
                duplicate_refs += 1
                warnings.append(
                    f"Duplicate repo_path on '{eid}' (matches '{seen_repo_paths[rpath]}'): {entry['repo_path']}"
                )
            else:
                seen_repo_paths[rpath] = eid

    total = len(data.get("entries", []))
    stats = {
        "entries": total,
        "status": status_counts,
        "authority_tier_present": auth_present,
        "authority_tier_pct": round((auth_present / total) * 100, 1) if total else 0.0,
        "malformed_tags": malformed_tags,
        "duplicate_refs": duplicate_refs,
        "long_excerpts": long_excerpts,
        "bad_dates": bad_dates,
        "excerpt_kind": excerpt_kind_counts,
    }
    return warnings, stats


def cmd_validate(args: argparse.Namespace) -> int:
    index_path = Path(args.index)
    if not index_path.is_file():
        print(f"ERROR: Index file not found: {index_path}", file=sys.stderr)
        return 1
    try:
        data = load_json(index_path)
    except Exception as exc:
        print(f"ERROR: Failed to parse JSON in {index_path}: {exc}", file=sys.stderr)
        return 1

    errors = validate_index_data(data, Path(args.schema))
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    warnings, stats = collect_index_warnings(data)
    print(
        f"VALID: {index_path} (entries={stats['entries']}, tier={data.get('index_privacy_tier')}, warnings={len(warnings)})"
    )
    for warn in warnings:
        print(f"WARNING: {warn}", file=sys.stderr)
    if getattr(args, "stats", False):
        print(json.dumps(stats, indent=2))
    return 0


def scan_backlinks(
    entry_id: str,
    root: Path = REPO_ROOT,
    exclude_path: Path | None = None,
) -> list[str]:
    """Read-only scan for files referencing entry_id across MOVE knowledge/governance dirs."""
    matches: list[str] = []
    exclude_resolved = exclude_path.resolve() if exclude_path else None
    pattern = re.compile(rf"(?<![a-z0-9-]){re.escape(entry_id)}(?![a-z0-9-])")
    for rel_dir in BACKLINK_SCAN_DIRS:
        base = root / rel_dir
        if not base.is_dir():
            continue
        for candidate in base.rglob("*"):
            if not candidate.is_file() or candidate.suffix.lower() not in BACKLINK_EXTS:
                continue
            if exclude_resolved and candidate.resolve() == exclude_resolved:
                continue
            try:
                text = candidate.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if pattern.search(text):
                matches.append(candidate.relative_to(root).as_posix())
    return sorted(matches)


def cmd_add_entry(args: argparse.Namespace) -> int:
    index_path = Path(args.index)
    if not index_path.is_file():
        print(f"ERROR: Index file not found: {index_path}", file=sys.stderr)
        return 1

    data = load_json(index_path)
    entry: dict[str, Any] = {
        "entry_id": args.entry_id,
        "source_type": args.source_type,
        "privacy_tier": args.privacy_tier,
        "status": args.status,
        "title": args.title,
        "accessed_date": args.accessed_date,
        "verified_excerpt": args.verified_excerpt,
        "added_by_permission": args.added_by_permission,
    }

    if args.source_type == "gdrive_file":
        if args.drive_file_id is not None:
            entry["drive_file_id"] = args.drive_file_id
        if args.drive_folder_tier is not None:
            entry["drive_folder_tier"] = args.drive_folder_tier
    elif args.source_type == "web_reference":
        if args.url is not None:
            entry["url"] = args.url
    elif args.source_type == "repo_doc":
        if args.repo_path is not None:
            entry["repo_path"] = args.repo_path

    claims = split_csv(args.claims)
    if claims:
        entry["claims"] = claims
    tags = split_csv(args.tags)
    if tags:
        bad_tags = [t for t in tags if not TAG_RE.match(t)]
        if bad_tags:
            print(
                f"ERROR: Invalid tag format (expected ^[a-z0-9][a-z0-9._/-]{{0,63}}$): {', '.join(repr(t) for t in bad_tags)}",
                file=sys.stderr,
            )
            return 1
        entry["tags"] = tags
    contradicts = split_csv(args.contradicts)
    if contradicts:
        entry["contradicts"] = contradicts
    if args.superseded_by is not None:
        entry["superseded_by"] = args.superseded_by
    if args.conflict_notes is not None:
        entry["conflict_notes"] = args.conflict_notes
    if getattr(args, "authority_tier", None) is not None:
        entry["authority_tier"] = args.authority_tier
    if getattr(args, "certainty", None) is not None:
        entry["certainty"] = args.certainty
    if getattr(args, "excerpt_kind", None) is not None:
        entry["excerpt_kind"] = args.excerpt_kind

    if not entry.get("authority_tier"):
        print(
            f"WARNING: Entry '{args.entry_id}' added without --authority-tier (A1-A4)",
            file=sys.stderr,
        )
    if len(str(entry.get("verified_excerpt", ""))) > MAX_EXCERPT_WARN_CHARS:
        print(
            f"WARNING: Entry '{args.entry_id}' verified_excerpt exceeds {MAX_EXCERPT_WARN_CHARS} chars",
            file=sys.stderr,
        )

    sys_rev = getattr(args, "system_revision", None) or _git_short_sha(index_path.parent)
    if sys_rev:
        entry["system_revision"] = sys_rev
        data["system_revision"] = sys_rev

    data.setdefault("entries", []).append(entry)
    data["updated_at"] = utc_now_iso()

    errors = validate_index_data(data, Path(args.schema))
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    save_json(index_path, data)
    print(f"ADDED: {args.entry_id} -> {index_path}")
    return 0


def cmd_set_status(args: argparse.Namespace) -> int:
    index_path = Path(args.index)
    if not index_path.is_file():
        print(f"ERROR: Index file not found: {index_path}", file=sys.stderr)
        return 1

    data = load_json(index_path)
    target: dict[str, Any] | None = None
    for entry in data.get("entries", []):
        if entry.get("entry_id") == args.entry_id:
            target = entry
            break

    if target is None:
        print(f"ERROR: entry_id '{args.entry_id}' not found in {index_path}", file=sys.stderr)
        return 1

    target["status"] = args.status
    if args.contradicts is not None:
        target["contradicts"] = split_csv(args.contradicts)
    if args.superseded_by is not None:
        target["superseded_by"] = args.superseded_by
    if args.conflict_notes is not None:
        target["conflict_notes"] = args.conflict_notes
    if getattr(args, "authority_tier", None) is not None:
        target["authority_tier"] = args.authority_tier
    if getattr(args, "certainty", None) is not None:
        target["certainty"] = args.certainty
    if getattr(args, "excerpt_kind", None) is not None:
        target["excerpt_kind"] = args.excerpt_kind

    if args.status == "contradicted" and not target.get("contradicts"):
        print(
            "ERROR: Setting status='contradicted' requires non-empty --contradicts entry_ids",
            file=sys.stderr,
        )
        return 1

    sys_rev = getattr(args, "system_revision", None) or _git_short_sha(index_path.parent)
    if sys_rev:
        target["system_revision"] = sys_rev
        data["system_revision"] = sys_rev

    data["updated_at"] = utc_now_iso()
    errors = validate_index_data(data, Path(args.schema))
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    save_json(index_path, data)
    print(f"UPDATED: {args.entry_id} -> status={args.status}")
    if args.status in ("contradicted", "stale"):
        scan_root = Path(args.scan_root) if getattr(args, "scan_root", None) else REPO_ROOT
        hits = scan_backlinks(args.entry_id, root=scan_root, exclude_path=index_path)
        print(f"BACKLINKS ({len(hits)}): {', '.join(hits) if hits else 'none'}")
    return 0


def cmd_query(args: argparse.Namespace) -> int:
    index_path = Path(args.index)
    if not index_path.is_file():
        print(f"ERROR: Index file not found: {index_path}", file=sys.stderr)
        return 1

    def _matches(entry: dict[str, Any]) -> bool:
        if args.status and entry.get("status") != args.status:
            return False
        if args.source_type and entry.get("source_type") != args.source_type:
            return False
        if args.privacy_tier and entry.get("privacy_tier") != args.privacy_tier:
            return False
        if args.tag and args.tag not in entry.get("tags", []):
            return False
        return True

    data = load_json(index_path)
    results: list[dict[str, Any]] = [e for e in data.get("entries", []) if _matches(e)]

    if getattr(args, "include_common", False):
        explicit_common = getattr(args, "common_index", None)
        common_path = Path(explicit_common) if explicit_common else DEFAULT_COMMON_INDEX
        if explicit_common and not common_path.is_file():
            print(f"ERROR: Common index file not found: {common_path}", file=sys.stderr)
            return 1
        if common_path.is_file() and common_path.resolve() != index_path.resolve():
            common_data = load_json(common_path)
            if common_data.get("index_privacy_tier") != "tier-0-public":
                print(
                    f"ERROR: --include-common refuses non-tier-0-public index: {common_path}",
                    file=sys.stderr,
                )
                return 1
            seen_ids = {e.get("entry_id") for e in data.get("entries", [])}
            for entry in common_data.get("entries", []):
                if entry.get("privacy_tier") != "tier-0-public":
                    continue
                if entry.get("entry_id") in seen_ids:
                    continue
                if _matches(entry):
                    merged = dict(entry)
                    merged["_source"] = "common"
                    results.append(merged)
                    seen_ids.add(entry.get("entry_id"))

    print(json.dumps(results, indent=2))
    return 0


def build_citation_snapshot(entry: dict[str, Any]) -> dict[str, Any]:
    """Project an index entry into a citation-packet citation object."""
    snap: dict[str, Any] = {
        "entry_id": entry["entry_id"],
        "source_type": entry["source_type"],
        "privacy_tier": entry["privacy_tier"],
        "status": entry["status"],
        "title": entry["title"],
        "accessed_date": entry["accessed_date"],
        "verified_excerpt": entry["verified_excerpt"],
    }
    for opt in ("drive_file_id", "drive_folder_tier", "url", "repo_path", "authority_tier", "certainty", "excerpt_kind"):
        if opt in entry:
            snap[opt] = entry[opt]
    return snap


def cmd_emit_packet(args: argparse.Namespace) -> int:
    index_path = Path(args.index)
    if not index_path.is_file():
        print(f"ERROR: Index file not found: {index_path}", file=sys.stderr)
        return 1

    data = load_json(index_path)
    errors = validate_index_data(data, Path(args.index_schema))
    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    all_entries = data.get("entries", [])
    requested_ids = split_csv(args.entry_ids)
    if requested_ids:
        by_id = {e["entry_id"]: e for e in all_entries}
        missing = [eid for eid in requested_ids if eid not in by_id]
        if missing:
            print(f"ERROR: Requested entry_id(s) not found: {', '.join(missing)}", file=sys.stderr)
            return 1
        selected = [by_id[eid] for eid in requested_ids]
    else:
        selected = list(all_entries)

    if args.privacy_tier:
        packet_tier = args.privacy_tier
    elif requested_ids:
        packet_tier = (
            "tier-1-personal-private"
            if any(e.get("privacy_tier") == "tier-1-personal-private" for e in selected)
            else "tier-0-public"
        )
    else:
        packet_tier = data.get("index_privacy_tier", "tier-0-public")

    if any(e.get("privacy_tier") == "tier-1-personal-private" for e in selected):
        packet_tier = "tier-1-personal-private"

    if args.target_role == "folio" and packet_tier != "tier-0-public":
        print(
            "ERROR: folio handoff requires privacy_tier='tier-0-public' (tier-1-personal-private entries barred)",
            file=sys.stderr,
        )
        return 1

    scriba_cert_required = True if args.target_role == "folio" else bool(args.scriba_cert_required)

    conflicts: list[dict[str, Any]] = []
    for entry in selected:
        contradicts = entry.get("contradicts", [])
        if contradicts or entry.get("status") == "contradicted":
            conflict_obj: dict[str, Any] = {
                "entry_id": entry["entry_id"],
                "contradicts": list(contradicts),
            }
            if entry.get("conflict_notes") is not None:
                conflict_obj["conflict_notes"] = entry["conflict_notes"]
            conflicts.append(conflict_obj)

    status = args.status
    if status is None:
        has_issues = bool(conflicts) or any(e.get("status") != "verified" for e in selected)
        status = "needs_review" if has_issues else "ready"

    packet: dict[str, Any] = {
        "packet_id": args.packet_id,
        "task_id": args.task_id,
        "target_role": args.target_role,
        "privacy_tier": packet_tier,
        "status": status,
        "scriba_cert_required": scriba_cert_required,
        "generated_at": utc_now_iso(),
        "citations": [build_citation_snapshot(e) for e in selected],
        "conflicts": conflicts,
        "gaps": split_csv(args.gaps),
    }

    packet_schema_path = Path(args.packet_schema)
    if not packet_schema_path.is_file():
        print(f"ERROR: Missing packet schema: {packet_schema_path}", file=sys.stderr)
        return 1
    packet_schema = load_json(packet_schema_path)
    try:
        jsonschema.validate(instance=packet, schema=packet_schema)
    except jsonschema.ValidationError as exc:
        print(f"ERROR: Packet schema validation failed: {exc.message}", file=sys.stderr)
        return 1

    if args.out:
        save_json(Path(args.out), packet)
    print(json.dumps(packet, indent=2))
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="GALILEO Knowledge Index CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_val = sub.add_parser("validate", help="Validate a knowledge index JSON file")
    p_val.add_argument("--index", required=True, help="Path to galileo-index.json")
    p_val.add_argument("--schema", default=str(DEFAULT_INDEX_SCHEMA), help="Path to knowledge-index.schema.json")
    p_val.add_argument("--stats", action="store_true", help="Print JSON KPI summary of index quality")
    p_val.set_defaults(func=cmd_validate)

    p_add = sub.add_parser("add-entry", help="Add an entry to a knowledge index")
    p_add.add_argument("--index", required=True)
    p_add.add_argument("--schema", default=str(DEFAULT_INDEX_SCHEMA))
    p_add.add_argument("--entry-id", required=True)
    p_add.add_argument("--source-type", required=True, choices=SOURCE_TYPES)
    p_add.add_argument("--privacy-tier", required=True, choices=PRIVACY_TIERS)
    p_add.add_argument("--status", default="verified", choices=STATUSES)
    p_add.add_argument("--title", required=True)
    p_add.add_argument("--accessed-date", required=True)
    p_add.add_argument("--verified-excerpt", required=True)
    p_add.add_argument("--added-by-permission", default="return_report", choices=PERMISSIONS)
    p_add.add_argument("--drive-file-id")
    p_add.add_argument("--drive-folder-tier", choices=PRIVACY_TIERS)
    p_add.add_argument("--url")
    p_add.add_argument("--repo-path")
    p_add.add_argument("--claims")
    p_add.add_argument("--tags")
    p_add.add_argument("--contradicts")
    p_add.add_argument("--superseded-by")
    p_add.add_argument("--conflict-notes")
    p_add.add_argument("--authority-tier", choices=AUTHORITY_TIERS, help="Optional source authority tier (A1-A4)")
    p_add.add_argument("--certainty", choices=CERTAINTY_LEVELS, help="Optional GRADE certainty (high|moderate|low)")
    p_add.add_argument("--excerpt-kind", choices=EXCERPT_KINDS, help="Optional excerpt kind (verbatim|asset_descriptor|lead_only)")
    p_add.add_argument("--system-revision", help="Optional git short SHA revision tag (auto-detected if omitted)")
    p_add.set_defaults(func=cmd_add_entry)

    p_set = sub.add_parser("set-status", help="Update entry status and contradiction metadata")
    p_set.add_argument("--index", required=True)
    p_set.add_argument("--schema", default=str(DEFAULT_INDEX_SCHEMA))
    p_set.add_argument("--entry-id", required=True)
    p_set.add_argument("--status", required=True, choices=STATUSES)
    p_set.add_argument("--contradicts")
    p_set.add_argument("--superseded-by")
    p_set.add_argument("--conflict-notes")
    p_set.add_argument("--authority-tier", choices=AUTHORITY_TIERS, help="Optional source authority tier (A1-A4)")
    p_set.add_argument("--certainty", choices=CERTAINTY_LEVELS, help="Optional GRADE certainty (high|moderate|low)")
    p_set.add_argument("--excerpt-kind", choices=EXCERPT_KINDS, help="Optional excerpt kind (verbatim|asset_descriptor|lead_only)")
    p_set.add_argument("--scan-root", help="Optional root dir for read-only backlink scan (defaults to repo root)")
    p_set.add_argument("--system-revision", help="Optional git short SHA revision tag (auto-detected if omitted)")
    p_set.set_defaults(func=cmd_set_status)

    p_q = sub.add_parser("query", help="Query entries in a knowledge index")
    p_q.add_argument("--index", required=True)
    p_q.add_argument("--status", choices=STATUSES)
    p_q.add_argument("--source-type", choices=SOURCE_TYPES)
    p_q.add_argument("--privacy-tier", choices=PRIVACY_TIERS)
    p_q.add_argument("--tag")
    p_q.add_argument("--include-common", action="store_true", help="Read-only federation with tier-0-public common index")
    p_q.add_argument("--common-index", help="Optional path to tier-0-public common index")
    p_q.set_defaults(func=cmd_query)

    p_pkt = sub.add_parser("emit-packet", help="Emit a validated writer citation-packet")
    p_pkt.add_argument("--index", required=True)
    p_pkt.add_argument("--index-schema", default=str(DEFAULT_INDEX_SCHEMA))
    p_pkt.add_argument("--packet-schema", default=str(DEFAULT_PACKET_SCHEMA))
    p_pkt.add_argument("--packet-id", required=True)
    p_pkt.add_argument("--task-id", required=True)
    p_pkt.add_argument("--target-role", required=True, choices=TARGET_ROLES)
    p_pkt.add_argument("--entry-ids")
    p_pkt.add_argument("--privacy-tier", choices=PRIVACY_TIERS)
    p_pkt.add_argument("--status", choices=("ready", "needs_review", "blocked"))
    p_pkt.add_argument("--scriba-cert-required", action="store_true")
    p_pkt.add_argument("--gaps")
    p_pkt.add_argument("--out")
    p_pkt.set_defaults(func=cmd_emit_packet)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
