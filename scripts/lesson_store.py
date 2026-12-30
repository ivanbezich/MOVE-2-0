#!/usr/bin/env python3
"""Deterministic stdlib CLI for MOVE EVOLVE Lesson Delta playbook stores.

Supports plain-Git progressive-disclosure memory (tier-0-public and
tier-1-personal-private / tier-1-org-private kept strictly separate).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"
REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_COMMON_STORE = REPO_ROOT / "docs" / "knowledge" / "lessons.json"
VALID_TIERS = ("tier-0-public", "tier-1-personal-private", "tier-1-org-private")
VALID_SOURCE_TYPES = ("correction", "tool_failure", "method_trace", "reflector")
VALID_STATUSES = ("candidate", "active", "superseded", "retired")
LESSON_ID_RE = re.compile(r"^L-[0-9]{3,}$")
REQUIRED_LESSON_KEYS = {
    "lesson_id",
    "rule",
    "why",
    "scope_tags",
    "source_session",
    "source_type",
    "evidence_ref",
    "status",
    "supersedes",
    "helpful_count",
    "harmful_count",
    "privacy_tier",
    "created_at",
    "updated_at",
}
ALLOWED_LESSON_KEYS = REQUIRED_LESSON_KEYS | {"retire_reason"}


def _utc_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _parse_tags(raw: str) -> list[str]:
    tags: list[str] = []
    seen: set[str] = set()
    for part in raw.split(","):
        tag = part.strip().lower()
        if tag and tag not in seen:
            tags.append(tag)
            seen.add(tag)
    return tags


def load_store(path: Path) -> dict[str, Any]:
    if not path.exists():
        raise FileNotFoundError(f"Lesson store not found: {path}")
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("Lesson store root must be a JSON object")
    return data


def save_store(path: Path, data: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def init_store(path: Path, privacy_tier: str) -> dict[str, Any]:
    if privacy_tier not in VALID_TIERS:
        raise ValueError(f"Invalid privacy_tier: {privacy_tier}")
    data: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "privacy_tier": privacy_tier,
        "lessons": [],
    }
    save_store(path, data)
    return data


def _next_lesson_id(lessons: list[dict[str, Any]]) -> str:
    max_num = 0
    for item in lessons:
        lid = str(item.get("lesson_id") or "")
        m = re.match(r"^L-(\d+)$", lid)
        if m:
            max_num = max(max_num, int(m.group(1)))
    return f"L-{max_num + 1:03d}"


def _find_lesson(data: dict[str, Any], lesson_id: str) -> dict[str, Any]:
    for item in data.get("lessons", []):
        if item.get("lesson_id") == lesson_id:
            return item
    raise KeyError(f"Lesson not found: {lesson_id}")


def _detect_supersede_cycle(lessons_by_id: dict[str, dict[str, Any]]) -> list[str]:
    """Return list of error strings for any cycle in supersedes[] graph."""
    errors: list[str] = []
    state: dict[str, int] = {}  # 0=unvisited, 1=visiting, 2=done

    def dfs(node: str, trail: list[str]) -> None:
        state[node] = 1
        for target in lessons_by_id[node].get("supersedes", []):
            if target not in lessons_by_id:
                continue
            st = state.get(target, 0)
            if st == 1:
                errors.append(f"circular supersedes chain: {' -> '.join(trail + [target])}")
            elif st == 0:
                dfs(target, trail + [target])
        state[node] = 2

    for lid in sorted(lessons_by_id):
        if state.get(lid, 0) == 0:
            dfs(lid, [lid])
    return errors


def validate_store(data: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if set(data.keys()) != {"schema_version", "privacy_tier", "lessons"}:
        extra = sorted(set(data.keys()) - {"schema_version", "privacy_tier", "lessons"})
        missing = sorted({"schema_version", "privacy_tier", "lessons"} - set(data.keys()))
        if extra:
            errors.append(f"unexpected top-level keys: {extra}")
        if missing:
            errors.append(f"missing top-level keys: {missing}")
    if data.get("schema_version") != SCHEMA_VERSION:
        errors.append(f"schema_version must be {SCHEMA_VERSION!r}")
    store_tier = data.get("privacy_tier")
    if store_tier not in VALID_TIERS:
        errors.append(f"invalid store privacy_tier: {store_tier!r}")
    lessons = data.get("lessons")
    if not isinstance(lessons, list):
        errors.append("'lessons' must be an array")
        return errors

    by_id: dict[str, dict[str, Any]] = {}
    for idx, item in enumerate(lessons):
        if not isinstance(item, dict):
            errors.append(f"lessons[{idx}] must be an object")
            continue
        lid = item.get("lesson_id")
        if not isinstance(lid, str) or not LESSON_ID_RE.match(lid):
            errors.append(f"lessons[{idx}] invalid lesson_id: {lid!r}")
            continue
        if lid in by_id:
            errors.append(f"duplicate lesson_id: {lid}")
            continue
        by_id[lid] = item

        missing_k = sorted(REQUIRED_LESSON_KEYS - set(item.keys()))
        extra_k = sorted(set(item.keys()) - ALLOWED_LESSON_KEYS)
        if missing_k:
            errors.append(f"{lid}: missing keys {missing_k}")
        if extra_k:
            errors.append(f"{lid}: unexpected keys {extra_k}")
        if not str(item.get("rule") or "").strip():
            errors.append(f"{lid}: 'rule' must be non-empty")
        if not str(item.get("why") or "").strip():
            errors.append(f"{lid}: 'why' (failure prevented) must be non-empty")
        tags = item.get("scope_tags")
        if not isinstance(tags, list) or not tags or not all(isinstance(t, str) and t.strip() for t in tags):
            errors.append(f"{lid}: 'scope_tags' must be a non-empty list of non-empty strings")
        if item.get("source_type") not in VALID_SOURCE_TYPES:
            errors.append(f"{lid}: invalid source_type {item.get('source_type')!r}")
        if item.get("status") not in VALID_STATUSES:
            errors.append(f"{lid}: invalid status {item.get('status')!r}")
        ltier = item.get("privacy_tier")
        if ltier not in VALID_TIERS:
            errors.append(f"{lid}: invalid privacy_tier {ltier!r}")
        elif store_tier == "tier-0-public" and ltier != "tier-0-public":
            errors.append(f"{lid}: privacy isolation violation ({ltier} inside tier-0-public store)")
        for cnt_key in ("helpful_count", "harmful_count"):
            val = item.get(cnt_key)
            if not isinstance(val, int) or isinstance(val, bool) or val < 0:
                errors.append(f"{lid}: '{cnt_key}' must be a non-negative integer")
        sup = item.get("supersedes")
        if not isinstance(sup, list) or not all(isinstance(s, str) and LESSON_ID_RE.match(s) for s in sup):
            errors.append(f"{lid}: 'supersedes' must be a list of L-XXX IDs")

    for lid, item in by_id.items():
        sup = item.get("supersedes", [])
        if isinstance(sup, list):
            for ref in sup:
                if ref == lid:
                    errors.append(f"{lid}: cannot supersede itself")
                elif ref not in by_id:
                    errors.append(f"{lid}: dangling supersedes reference {ref}")

    errors.extend(_detect_supersede_cycle(by_id))
    return errors


def add_lesson(
    path: Path,
    *,
    rule: str,
    why: str,
    tags: list[str],
    source_session: str,
    source_type: str,
    evidence_ref: str = "",
    status: str = "candidate",
    supersedes: list[str] | None = None,
    privacy_tier: str | None = None,
) -> dict[str, Any]:
    data = load_store(path)
    store_tier = str(data.get("privacy_tier"))
    eff_tier = privacy_tier or store_tier
    if store_tier == "tier-0-public" and eff_tier != "tier-0-public":
        raise ValueError(f"Cannot store {eff_tier} lesson in tier-0-public store")
    if not rule.strip():
        raise ValueError("rule must be non-empty")
    if not why.strip():
        raise ValueError("why must be non-empty")
    if not tags:
        raise ValueError("at least one scope_tag is required")
    if source_type not in VALID_SOURCE_TYPES:
        raise ValueError(f"invalid source_type: {source_type}")
    if status not in VALID_STATUSES:
        raise ValueError(f"invalid status: {status}")

    sup_list = list(supersedes or [])
    for old_id in sup_list:
        old_item = _find_lesson(data, old_id)
        if status == "active":
            old_item["status"] = "superseded"
            old_item["updated_at"] = _utc_iso()

    now = _utc_iso()
    lesson: dict[str, Any] = {
        "lesson_id": _next_lesson_id(data["lessons"]),
        "rule": rule.strip(),
        "why": why.strip(),
        "scope_tags": tags,
        "source_session": source_session.strip(),
        "source_type": source_type,
        "evidence_ref": evidence_ref.strip(),
        "status": status,
        "supersedes": sup_list,
        "helpful_count": 0,
        "harmful_count": 0,
        "privacy_tier": eff_tier,
        "created_at": now,
        "updated_at": now,
    }
    data["lessons"].append(lesson)
    errors = validate_store(data)
    if errors:
        raise ValueError("Validation failed: " + "; ".join(errors))
    save_store(path, data)
    return lesson


def query_lessons(
    data: dict[str, Any],
    *,
    tags: list[str] | None = None,
    status: str = "active",
) -> list[dict[str, Any]]:
    wanted = {t.lower() for t in (tags or []) if t.strip()}
    results: list[dict[str, Any]] = []
    for item in data.get("lessons", []):
        if status != "all" and item.get("status") != status:
            continue
        item_tags = {str(t).lower() for t in item.get("scope_tags", [])}
        if wanted and not (wanted & item_tags):
            continue
        results.append(item)
    return results


def supersede_lesson(path: Path, old_id: str, new_id: str) -> dict[str, Any]:
    data = load_store(path)
    old_item = _find_lesson(data, old_id)
    new_item = _find_lesson(data, new_id)
    if old_id == new_id:
        raise ValueError("Cannot supersede a lesson with itself")
    if old_id not in new_item["supersedes"]:
        new_item["supersedes"].append(old_id)
    old_item["status"] = "superseded"
    now = _utc_iso()
    old_item["updated_at"] = now
    new_item["updated_at"] = now
    errors = validate_store(data)
    if errors:
        raise ValueError("Validation failed: " + "; ".join(errors))
    save_store(path, data)
    return new_item


def record_outcome(path: Path, lesson_id: str, *, helpful: bool) -> dict[str, Any]:
    data = load_store(path)
    item = _find_lesson(data, lesson_id)
    key = "helpful_count" if helpful else "harmful_count"
    item[key] = int(item.get(key, 0)) + 1
    item["updated_at"] = _utc_iso()
    save_store(path, data)
    return item


def audit_store(data: dict[str, Any]) -> dict[str, Any]:
    by_status: dict[str, int] = {s: 0 for s in VALID_STATUSES}
    unscored_active: list[str] = []
    review_candidates: list[str] = []
    tag_counts: dict[str, int] = {}
    for item in data.get("lessons", []):
        st = str(item.get("status") or "")
        if st in by_status:
            by_status[st] += 1
        helpful = int(item.get("helpful_count", 0))
        harmful = int(item.get("harmful_count", 0))
        if st == "active":
            if helpful == 0 and harmful == 0:
                unscored_active.append(str(item.get("lesson_id")))
            if harmful > helpful:
                review_candidates.append(str(item.get("lesson_id")))
            for t in item.get("scope_tags", []):
                key = str(t).lower()
                tag_counts[key] = tag_counts.get(key, 0) + 1
    return {
        "total": len(data.get("lessons", [])),
        "by_status": by_status,
        "unscored_active": unscored_active,
        "review_candidates": review_candidates,
        "active_tags": dict(sorted(tag_counts.items())),
    }


def retire_lesson(path: Path, lesson_id: str, reason: str) -> dict[str, Any]:
    data = load_store(path)
    item = _find_lesson(data, lesson_id)
    item["status"] = "retired"
    item["retire_reason"] = reason.strip() or None
    item["updated_at"] = _utc_iso()
    save_store(path, data)
    return item


def _build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="MOVE EVOLVE Lesson Delta playbook CLI")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp_init = sub.add_parser("init", help="Initialize an empty lesson store")
    sp_init.add_argument("--store", required=True, type=Path)
    sp_init.add_argument("--tier", required=True, choices=VALID_TIERS)

    sp_add = sub.add_parser("add", help="Add a lesson delta entry")
    sp_add.add_argument("--store", required=True, type=Path)
    sp_add.add_argument("--rule", required=True)
    sp_add.add_argument("--why", required=True)
    sp_add.add_argument("--tags", required=True, help="Comma-separated scope tags")
    sp_add.add_argument("--source-session", required=True)
    sp_add.add_argument("--source-type", required=True, choices=VALID_SOURCE_TYPES)
    sp_add.add_argument("--evidence-ref", default="")
    sp_add.add_argument("--status", default="candidate", choices=VALID_STATUSES)
    sp_add.add_argument("--supersedes", action="append", default=[])
    sp_add.add_argument("--privacy-tier", default=None, choices=VALID_TIERS)

    sp_q = sub.add_parser("query", help="Query lessons by scope tag/status")
    sp_q.add_argument("--store", required=True, type=Path)
    sp_q.add_argument("--tags", default="", help="Comma-separated scope tags")
    sp_q.add_argument("--status", default="active", choices=(*VALID_STATUSES, "all"))
    sp_q.add_argument("--include-common", action="store_true", help="Read-only federation with tier-0-public common lessons")
    sp_q.add_argument("--common-store", type=Path, default=None, help="Optional path to tier-0-public common lesson store")
    sp_q.add_argument("--json", action="store_true")

    sp_sup = sub.add_parser("supersede", help="Mark old lesson superseded by new lesson")
    sp_sup.add_argument("--store", required=True, type=Path)
    sp_sup.add_argument("--old", required=True)
    sp_sup.add_argument("--new", required=True)

    sp_out = sub.add_parser("record-outcome", help="Increment helpful or harmful counter")
    sp_out.add_argument("--store", required=True, type=Path)
    sp_out.add_argument("--id", required=True)
    grp = sp_out.add_mutually_exclusive_group(required=True)
    grp.add_argument("--helpful", action="store_true")
    grp.add_argument("--harmful", action="store_true")

    sp_ret = sub.add_parser("retire", help="Retire an obsolete lesson")
    sp_ret.add_argument("--store", required=True, type=Path)
    sp_ret.add_argument("--id", required=True)
    sp_ret.add_argument("--reason", required=True)

    sp_val = sub.add_parser("validate", help="Validate lesson store invariants")
    sp_val.add_argument("--store", required=True, type=Path)

    sp_aud = sub.add_parser("audit", help="Report ACE feedback counts, unscored active lessons, and review candidates")
    sp_aud.add_argument("--store", required=True, type=Path)
    sp_aud.add_argument("--json", action="store_true")

    return p


def main(argv: list[str] | None = None) -> int:
    args = _build_parser().parse_args(argv)
    try:
        if args.cmd == "init":
            data = init_store(args.store, args.tier)
            print(f"INITIALIZED {args.store} ({data['privacy_tier']})")
            return 0
        if args.cmd == "add":
            lesson = add_lesson(
                args.store,
                rule=args.rule,
                why=args.why,
                tags=_parse_tags(args.tags),
                source_session=args.source_session,
                source_type=args.source_type,
                evidence_ref=args.evidence_ref,
                status=args.status,
                supersedes=args.supersedes,
                privacy_tier=args.privacy_tier,
            )
            print(json.dumps(lesson, ensure_ascii=False))
            return 0
        if args.cmd == "query":
            data = load_store(args.store)
            tags = _parse_tags(args.tags) if args.tags else None
            items = query_lessons(data, tags=tags, status=args.status)
            if args.include_common:
                explicit_common = args.common_store
                common_path = explicit_common or DEFAULT_COMMON_STORE
                if explicit_common is not None and not common_path.is_file():
                    raise FileNotFoundError(f"Common lesson store not found: {common_path}")
                if common_path.is_file() and common_path.resolve() != args.store.resolve():
                    common_data = load_store(common_path)
                    if common_data.get("privacy_tier") != "tier-0-public":
                        raise ValueError(
                            f"--include-common refuses non-tier-0-public store: {common_path}"
                        )
                    for it in query_lessons(common_data, tags=tags, status=args.status):
                        if it.get("privacy_tier") != "tier-0-public":
                            continue
                        merged = dict(it)
                        merged["_source"] = "common"
                        items.append(merged)
            if args.json:
                print(json.dumps(items, indent=2, ensure_ascii=False))
            else:
                if not items:
                    print("(no matching lessons)")
                for it in items:
                    tags_s = ",".join(it["scope_tags"])
                    src_tag = " [common]" if it.get("_source") == "common" else ""
                    print(
                        f"{it['lesson_id']} [{it['status']}]{src_tag} ({tags_s}) "
                        f"[+{it['helpful_count']}/-{it['harmful_count']}]: "
                        f"{it['rule']} — why: {it['why']}"
                    )
            return 0
        if args.cmd == "supersede":
            res = supersede_lesson(args.store, args.old, args.new)
            print(f"SUPERSEDED {args.old} -> {res['lesson_id']}")
            return 0
        if args.cmd == "record-outcome":
            res = record_outcome(args.store, args.id, helpful=bool(args.helpful))
            print(
                f"{res['lesson_id']} [+{res['helpful_count']}/-{res['harmful_count']}]"
            )
            return 0
        if args.cmd == "retire":
            res = retire_lesson(args.store, args.id, args.reason)
            print(f"RETIRED {res['lesson_id']} ({res.get('retire_reason') or ''})")
            return 0
        if args.cmd == "validate":
            data = load_store(args.store)
            errors = validate_store(data)
            if errors:
                for err in errors:
                    print(f"ERROR: {err}", file=sys.stderr)
                return 1
            print(f"LESSON STORE VALID ({args.store}, count={len(data.get('lessons', []))})")
            return 0
        if args.cmd == "audit":
            data = load_store(args.store)
            report = audit_store(data)
            if args.json:
                print(json.dumps(report, indent=2, ensure_ascii=False))
            else:
                st = report["by_status"]
                print(
                    f"LESSON STORE AUDIT ({args.store}): total={report['total']} "
                    f"(active={st['active']}, candidate={st['candidate']}, "
                    f"superseded={st['superseded']}, retired={st['retired']})"
                )
                unscored = ", ".join(report["unscored_active"]) or "none"
                review = ", ".join(report["review_candidates"]) or "none"
                print(f"Unscored active (+0/-0): {unscored}")
                print(f"Review candidates (harmful > helpful): {review}")
            return 0
    except (FileNotFoundError, KeyError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
