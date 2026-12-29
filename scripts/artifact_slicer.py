#!/usr/bin/env python3
"""Deterministic Artifact Skeletonizer & Slice Reader (CCR Pattern).

Zero-LLM Python stdlib CLI that shrinks oversized (>16 KB) JSON, JSONL, log,
and Markdown/web-extract payloads into compact structural skeletons (~500-1500
tokens) while atomically caching redacted originals under:

    <active_workspace>/workbench/.cache/raw/<sha256[:16]>.dat

Subcommands:
    skeletonize   Redact, hash, cache, and emit a structural skeleton stub.
    peek          Retrieve targeted slices (--lines, --grep, --json-path).
    gc            Lease-aware TTL garbage collection (default: 24h TTL).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import secrets
import sys
import time
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

DEFAULT_THRESHOLD_BYTES = 16 * 1024
DEFAULT_MAX_SKELETON_CHARS = 5800  # ~1450 tokens at ~4 chars/token
DEFAULT_PEEK_MAX_LINES = 200
DEFAULT_PEEK_MAX_BYTES = 16 * 1024
DEFAULT_TTL_HOURS = 24.0
DEFAULT_HEAD_LINES = 25
DEFAULT_TAIL_LINES = 25
DEFAULT_JSON_HEAD = 2
DEFAULT_JSON_TAIL = 1

HASH_RE = re.compile(r"^[0-9a-f]{16}$")

# Mirrored from scripts/verify_move_contracts.py plus private-key blocks & Bearer tokens.
SECRET_PATTERNS: list[tuple[str | None, re.Pattern[str], str]] = [
    (
        "PRIVATE KEY",
        re.compile(r"-----BEG" r"IN [A-Z ]*PRIVATE KEY-----[\s\S]*?-----END [A-Z ]*PRIVATE KEY-----"),
        "[REDACTED_PRIVATE_KEY]",
    ),
    ("PRIVATE KEY", re.compile(r"-----BEG" r"IN [A-Z ]*PRIVATE KEY-----"), "[REDACTED_PRIVATE_KEY]"),
    ("sk-", re.compile(r"sk-[A-Za-z0-9\-_]{20,}"), "[REDACTED_SECRET]"),
    ("ghp_", re.compile(r"ghp_[A-Za-z0-9]{20,}"), "[REDACTED_SECRET]"),
    ("github_pat_", re.compile(r"github_pat_[A-Za-z0-9_]{20,}"), "[REDACTED_SECRET]"),
    ("gho_", re.compile(r"gho_[A-Za-z0-9]{20,}"), "[REDACTED_SECRET]"),
    ("ghs_", re.compile(r"ghs_[A-Za-z0-9]{20,}"), "[REDACTED_SECRET]"),
    ("ghr_", re.compile(r"ghr_[A-Za-z0-9]{20,}"), "[REDACTED_SECRET]"),
    (
        "@github.com",
        re.compile(r"https://[^@\s]+@github\.com"),
        "https://" "[REDACTED_SECRET]" "@github.com",
    ),
    ("AIza", re.compile(r"AIza[0-9A-Za-z\-_]{20,}"), "[REDACTED_SECRET]"),
    ("AKIA", re.compile(r"AKIA[0-9A-Z]{16}"), "[REDACTED_SECRET]"),
    ("xox", re.compile(r"xox[baprs]-[A-Za-z0-9\-]{10,}"), "[REDACTED_SECRET]"),
    (None, re.compile(r"(?i)(Bearer\s+)[A-Za-z0-9\-._~+/]{16,}=*"), r"\1[REDACTED_SECRET]"),
]

DEFAULT_SESSION_TTL_SECONDS = 3600

LOG_LEVEL_RE = re.compile(
    r"\b(CRITICAL|FATAL|ERROR|ERR|Traceback|EXCEPTION|WARN|WARNING|INFO|DEBUG|TRACE)\b",
    re.IGNORECASE,
)
IMPORTANT_LOG_RE = re.compile(
    r"\b(CRITICAL|FATAL|ERROR|Traceback|EXCEPTION|WARN|WARNING)\b|"
    r"^\s*File \".*\", line \d+|"
    r"^\s*(?:at\s+\S+\s+\(|[A-Za-z_][A-Za-z0-9_]*(?:Error|Exception):)",
    re.IGNORECASE,
)
NORMALIZE_VOLATILE_RE = re.compile(
    r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}(?:\.\d+)?Z?"
    r"|\b\d{2}:\d{2}:\d{2}(?:\.\d+)?\b"
    r"|0x[0-9a-fA-F]+"
    r"|\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b"
    r"|\b\d+\b"
)
MD_HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
ERROR_KEYS = {"error", "err", "errors", "exception", "traceback", "failure", "failed"}
JSON_PATH_TOKEN_RE = re.compile(
    r"\.?([A-Za-z0-9_$-]+|\*)|\[(\*|(?:-?\d+)?:(?:-?\d+)?|-?\d+|'[^']*'|\"[^\"]*\")\]"
)


# ---------------------------------------------------------------------------
# Workspace, Secret Redaction & Atomic Storage
# ---------------------------------------------------------------------------


def cache_raw_dir(workspace: Path) -> Path:
    return workspace.resolve() / "workbench" / ".cache" / "raw"


def resolve_common_root(workspace: Path) -> Path:
    """Resolve git common root when inside a worktree, otherwise workspace."""
    resolved = workspace.resolve()
    git_entry = resolved / ".git"
    if git_entry.is_file():
        try:
            text = git_entry.read_text(encoding="utf-8").strip()
            if text.startswith("gitdir:"):
                git_dir = Path(text.split(":", 1)[1].strip())
                if not git_dir.is_absolute():
                    git_dir = (resolved / git_dir).resolve()
                commondir_file = git_dir / "commondir"
                if commondir_file.is_file():
                    common_rel = commondir_file.read_text(encoding="utf-8").strip()
                    common_git = (git_dir / common_rel).resolve()
                    return common_git.parent
        except OSError:
            pass
    return resolved


def redact_secrets(text: str) -> tuple[str, int]:
    """Deterministically redact Tier-2 secret patterns before caching or output."""
    total = 0
    out = text
    for hint, pattern, repl in SECRET_PATTERNS:
        if hint is not None and hint not in out:
            continue
        if hint is None and "bearer" not in out.lower():
            continue
        out, count = pattern.subn(repl, out)
        total += count
    return out, total


def atomic_write_bytes(dest: Path, data: bytes) -> None:
    """Write bytes atomically with fsync + temp-rename and Windows retry backoff."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    token = secrets.token_hex(4)
    temp = dest.parent / f".{dest.name}.{os.getpid()}.{token}.tmp"
    backoffs = (0.025, 0.04, 0.06, 0.08, 0.1)
    try:
        with temp.open("wb") as fh:
            fh.write(data)
            fh.flush()
            os.fsync(fh.fileno())
        last_err: PermissionError | None = None
        for attempt, delay in enumerate(backoffs):
            try:
                os.replace(temp, dest)
                return
            except PermissionError as exc:
                last_err = exc
                if attempt < len(backoffs) - 1:
                    time.sleep(delay)
        assert last_err is not None
        raise last_err
    except Exception:
        try:
            temp.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def compute_hash16(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()[:16]


def estimate_tokens(text: str) -> int:
    return max(1, (len(text) + 3) // 4)


# ---------------------------------------------------------------------------
# Format Detection
# ---------------------------------------------------------------------------


def detect_format(text: str, filename: str | None = None, explicit: str = "auto") -> str:
    if explicit and explicit != "auto":
        return explicit

    if filename:
        ext = Path(filename).suffix.lower()
        if ext == ".json":
            try:
                json.loads(text)
                return "json"
            except json.JSONDecodeError:
                pass
        elif ext in {".jsonl", ".ndjson"}:
            return "jsonl"
        elif ext in {".md", ".markdown"}:
            return "markdown"
        elif ext == ".log":
            return "log"

    stripped = text.lstrip()
    if stripped.startswith(("{", "[")):
        try:
            json.loads(stripped)
            return "json"
        except json.JSONDecodeError:
            # Check JSONL if multiple non-empty lines parse as JSON objects/arrays
            sample_lines = [ln.strip() for ln in stripped.splitlines()[:10] if ln.strip()]
            if len(sample_lines) >= 2:
                ok = 0
                for ln in sample_lines[:5]:
                    if ln.startswith(("{", "[")):
                        try:
                            json.loads(ln)
                            ok += 1
                        except json.JSONDecodeError:
                            pass
                if ok >= 2:
                    return "jsonl"

    lines = text.splitlines()
    md_headings = sum(1 for ln in lines[:200] if MD_HEADING_RE.match(ln))
    if md_headings >= 2:
        return "markdown"

    log_hits = sum(1 for ln in lines[:100] if LOG_LEVEL_RE.search(ln))
    if log_hits >= 3:
        return "log"

    return "text"


# ---------------------------------------------------------------------------
# Skeletonizers
# ---------------------------------------------------------------------------


def _compact_value(val: Any, depth: int = 0, max_depth: int = 2, max_str: int = 120) -> Any:
    if isinstance(val, str):
        return val if len(val) <= max_str else f"{val[:max_str]}...(+{len(val) - max_str} chars)"
    if isinstance(val, (int, float, bool)) or val is None:
        return val
    if depth >= max_depth:
        if isinstance(val, list):
            return f"<list len={len(val)}>"
        if isinstance(val, dict):
            return f"<dict keys={len(val)}>"
        return str(val)[:max_str]
    if isinstance(val, list):
        if len(val) <= 3:
            return [_compact_value(x, depth + 1, max_depth, max_str) for x in val]
        return [
            _compact_value(val[0], depth + 1, max_depth, max_str),
            f"<... {len(val) - 2} more ...>",
            _compact_value(val[-1], depth + 1, max_depth, max_str),
        ]
    if isinstance(val, dict):
        items = list(val.items())
        out: dict[str, Any] = {}
        for k, v in items[:15]:
            out[str(k)] = _compact_value(v, depth + 1, max_depth, max_str)
        if len(items) > 15:
            out["..."] = f"+{len(items) - 15} more keys"
        return out
    return str(val)[:max_str]


def _type_name(val: Any) -> str:
    if val is None:
        return "null"
    if isinstance(val, bool):
        return "bool"
    if isinstance(val, int):
        return "int"
    if isinstance(val, float):
        return "float"
    if isinstance(val, str):
        return "str"
    if isinstance(val, list):
        return "array"
    if isinstance(val, dict):
        return "object"
    return type(val).__name__


def _infer_array_schema(items: list[Any], sample_limit: int = 200) -> dict[str, Any]:
    elem_types: Counter[str] = Counter()
    key_types: dict[str, set[str]] = {}
    key_counts: Counter[str] = Counter()
    sample = items[:sample_limit]
    for item in sample:
        t = _type_name(item)
        elem_types[t] += 1
        if isinstance(item, dict):
            for k, v in list(item.items())[:30]:
                ks = str(k)
                key_counts[ks] += 1
                key_types.setdefault(ks, set()).add(_type_name(v))
    schema: dict[str, Any] = {"item_types": dict(elem_types)}
    if key_counts:
        fields: dict[str, str] = {}
        for k, cnt in key_counts.most_common(20):
            ts = "|".join(sorted(key_types[k]))
            fields[k] = f"{ts} ({cnt}/{len(sample)})"
        schema["object_fields"] = fields
        if len(key_counts) > 20:
            schema["extra_fields"] = len(key_counts) - 20
    return schema


def _is_error_item(item: Any) -> bool:
    if not isinstance(item, dict):
        return False
    for k, v in item.items():
        kl = str(k).lower()
        if kl in ERROR_KEYS and v not in (None, False, "", [], {}):
            return True
        if kl in {"status", "level", "severity"} and isinstance(v, str):
            if v.upper() in {"ERROR", "ERR", "FATAL", "CRITICAL", "FAIL", "FAILED"}:
                return True
    return False


def _skeletonize_json_array(items: list[Any], label: str = "root") -> list[str]:
    lines = [
        f"JSON Array ({label}): count={len(items)}",
        f"Schema: {json.dumps(_infer_array_schema(items), ensure_ascii=False)}",
    ]
    if items:
        head = items[:DEFAULT_JSON_HEAD]
        lines.append(f"First {len(head)}:")
        for i, item in enumerate(head):
            lines.append(f"  [{i}] {json.dumps(_compact_value(item), ensure_ascii=False)}")
        if len(items) > DEFAULT_JSON_HEAD:
            lines.append(f"Last 1:")
            lines.append(
                f"  [{len(items) - 1}] {json.dumps(_compact_value(items[-1]), ensure_ascii=False)}"
            )
    errors: list[tuple[int, Any]] = []
    for i, item in enumerate(items):
        if _is_error_item(item):
            errors.append((i, item))
            if len(errors) >= 5:
                break
    if errors:
        lines.append(f"Error/Alert entries (showing {len(errors)}):")
        for idx, item in errors:
            lines.append(f"  [{idx}] {json.dumps(_compact_value(item), ensure_ascii=False)}")
    return lines


def skeletonize_json(text: str) -> str:
    data = json.loads(text)
    if isinstance(data, list):
        return "\n".join(_skeletonize_json_array(data, "root"))
    if isinstance(data, dict):
        lines = [f"JSON Object: keys={len(data)}"]
        err_keys = [k for k in data if str(k).lower() in ERROR_KEYS and data[k] not in (None, False, "", [], {})]
        if err_keys:
            lines.append("Error fields:")
            for k in err_keys[:5]:
                lines.append(f"  {k}: {json.dumps(_compact_value(data[k]), ensure_ascii=False)}")
        lines.append("Top-level keys:")
        for k, v in list(data.items())[:25]:
            if isinstance(v, list):
                lines.extend(f"  {ln}" for ln in _skeletonize_json_array(v, str(k)))
            elif isinstance(v, dict):
                sub_keys = ", ".join(str(sk) for sk in list(v.keys())[:10])
                more = f" (+{len(v) - 10})" if len(v) > 10 else ""
                lines.append(f"  {k}: object(keys={len(v)}: [{sub_keys}]{more})")
            else:
                lines.append(f"  {k}: {_type_name(v)} = {json.dumps(_compact_value(v), ensure_ascii=False)}")
        if len(data) > 25:
            lines.append(f"  ... (+{len(data) - 25} more top-level keys)")
        return "\n".join(lines)
    return f"JSON Scalar ({_type_name(data)}): {json.dumps(_compact_value(data), ensure_ascii=False)}"


def skeletonize_jsonl(text: str) -> str:
    raw_lines = text.splitlines()
    items: list[Any] = []
    errors: list[tuple[int, str]] = []
    bad_json = 0
    for lineno, ln in enumerate(raw_lines, start=1):
        s = ln.strip()
        if not s:
            continue
        try:
            obj = json.loads(s)
            items.append(obj)
            if _is_error_item(obj) and len(errors) < 5:
                errors.append((lineno, json.dumps(_compact_value(obj), ensure_ascii=False)))
        except json.JSONDecodeError:
            bad_json += 1
            if len(errors) < 5:
                errors.append((lineno, f"<non-JSON> {s[:120]}"))
    out = _skeletonize_json_array(items, "jsonl")
    if bad_json:
        out.append(f"Unparseable lines: {bad_json}")
    if errors:
        out.append(f"Sample error/bad lines ({len(errors)}):")
        for lineno, snippet in errors:
            out.append(f"  L{lineno}: {snippet}")
    return "\n".join(out)


def _collapse_signature(line: str) -> str:
    return NORMALIZE_VOLATILE_RE.sub("#", line).strip()[:160]


def skeletonize_log(text: str) -> str:
    lines = text.splitlines()
    total = len(lines)
    head_end = min(DEFAULT_HEAD_LINES, total)
    tail_start = max(head_end, total - DEFAULT_TAIL_LINES)

    out: list[str] = [f"Log/Text summary: total_lines={total}"]
    out.append(f"--- Head (L1-L{head_end}) ---")
    for i in range(head_end):
        ln = lines[i]
        out.append(f"L{i + 1}: {ln[:220]}" + ("..." if len(ln) > 220 else ""))

    if tail_start > head_end:
        out.append(f"--- Middle (L{head_end + 1}-L{tail_start}) ---")
        dup_counts: Counter[str] = Counter()
        dup_samples: dict[str, str] = {}
        important_lines: list[tuple[int, str]] = []
        trace_remaining = 0

        for idx in range(head_end, tail_start):
            lineno = idx + 1
            ln = lines[idx]
            if IMPORTANT_LOG_RE.search(ln):
                important_lines.append((lineno, ln))
                trace_remaining = 3 if "traceback" in ln.lower() or "error" in ln.lower() else 1
            elif trace_remaining > 0 and (ln.startswith((" ", "\t")) or ln.strip()):
                important_lines.append((lineno, ln))
                trace_remaining -= 1
            else:
                sig = _collapse_signature(ln)
                if sig:
                    dup_counts[sig] += 1
                    dup_samples.setdefault(sig, ln[:140])

        collapsed_total = sum(dup_counts.values())
        if collapsed_total:
            out.append(f"[Collapsed {collapsed_total} non-error lines across {len(dup_counts)} unique templates]")
            for sig, cnt in dup_counts.most_common(5):
                out.append(f"  x{cnt}: {dup_samples[sig]}")

        if important_lines:
            max_imp = 40
            out.append(f"[WARN/ERROR/Trace lines: {len(important_lines)} found, showing up to {max_imp}]")
            for lineno, ln in important_lines[:max_imp]:
                out.append(f"L{lineno}: {ln[:220]}" + ("..." if len(ln) > 220 else ""))
            if len(important_lines) > max_imp:
                out.append(f"  ... (+{len(important_lines) - max_imp} more error/warn lines; use peek --grep)")

    if tail_start < total:
        out.append(f"--- Tail (L{tail_start + 1}-L{total}) ---")
        for i in range(tail_start, total):
            ln = lines[i]
            out.append(f"L{i + 1}: {ln[:220]}" + ("..." if len(ln) > 220 else ""))

    return "\n".join(out)


def skeletonize_markdown(text: str) -> str:
    lines = text.splitlines()
    total = len(lines)
    words = len(text.split())
    headings: list[tuple[int, int, str]] = []
    for idx, ln in enumerate(lines, start=1):
        m = MD_HEADING_RE.match(ln)
        if m:
            headings.append((idx, len(m.group(1)), m.group(2).strip()))

    out = [f"Markdown summary: total_lines={total}, words={words}, headings={len(headings)}"]
    lead_end = min(10, total)
    out.append(f"--- Lead (L1-L{lead_end}) ---")
    for i in range(lead_end):
        ln = lines[i]
        out.append(f"L{i + 1}: {ln[:200]}" + ("..." if len(ln) > 200 else ""))

    if headings:
        out.append("--- Heading Tree ---")
        for i, (lineno, level, title) in enumerate(headings[:60]):
            next_line = headings[i + 1][0] if i + 1 < len(headings) else total + 1
            span = max(1, next_line - lineno)
            indent = "  " * (level - 1)
            out.append(f"{indent}{'#' * level} {title[:100]}  (L{lineno}, {span} lines)")
        if len(headings) > 60:
            out.append(f"  ... (+{len(headings) - 60} more headings; use peek --grep '^#')")
    return "\n".join(out)


def build_skeleton(text: str, fmt: str, max_chars: int = DEFAULT_MAX_SKELETON_CHARS) -> str:
    if fmt == "json":
        body = skeletonize_json(text)
    elif fmt == "jsonl":
        body = skeletonize_jsonl(text)
    elif fmt == "markdown":
        body = skeletonize_markdown(text)
    else:
        body = skeletonize_log(text)

    if len(body) > max_chars:
        body = body[: max_chars - 80].rstrip() + "\n... [skeleton truncated to token budget; use peek]"
    return body


# ---------------------------------------------------------------------------
# Minimal Stdlib JSONPath Evaluator
# ---------------------------------------------------------------------------


def _parse_json_path(expr: str) -> list[Any]:
    path = expr.strip()
    if path.startswith("$"):
        path = path[1:]
    if not path:
        return []
    tokens: list[Any] = []
    pos = 0
    while pos < len(path):
        m = JSON_PATH_TOKEN_RE.match(path, pos)
        if not m:
            raise ValueError(f"Unsupported json-path syntax near: {path[pos:]!r}")
        key, bracket = m.group(1), m.group(2)
        if key is not None:
            tokens.append(("key", key))
        else:
            b = bracket.strip()
            if b == "*":
                tokens.append(("key", "*"))
            elif ":" in b:
                parts = b.split(":", 1)
                start = int(parts[0]) if parts[0] else None
                end = int(parts[1]) if parts[1] else None
                tokens.append(("slice", (start, end)))
            elif (b.startswith("'") and b.endswith("'")) or (b.startswith('"') and b.endswith('"')):
                tokens.append(("key", b[1:-1]))
            else:
                tokens.append(("index", int(b)))
        pos = m.end()
    return tokens


def eval_json_path(data: Any, expr: str) -> Any:
    tokens = _parse_json_path(expr)
    current: list[Any] = [data]
    wildcard_used = False

    for kind, value in tokens:
        next_items: list[Any] = []
        if kind == "key":
            if value == "*":
                wildcard_used = True
                for obj in current:
                    if isinstance(obj, dict):
                        next_items.extend(obj.values())
                    elif isinstance(obj, list):
                        next_items.extend(obj)
            else:
                for obj in current:
                    if isinstance(obj, dict) and value in obj:
                        next_items.append(obj[value])
        elif kind == "index":
            for obj in current:
                if isinstance(obj, list) and -len(obj) <= value < len(obj):
                    next_items.append(obj[value])
        elif kind == "slice":
            wildcard_used = True
            start, end = value
            for obj in current:
                if isinstance(obj, list):
                    next_items.extend(obj[start:end])
        current = next_items

    if wildcard_used:
        return current
    if not current:
        return None
    return current[0] if len(current) == 1 else current


# ---------------------------------------------------------------------------
# Lease-Aware Garbage Collection
# ---------------------------------------------------------------------------


def _parse_iso(ts: str) -> datetime:
    cleaned = ts.replace("Z", "+00:00")
    dt = datetime.fromisoformat(cleaned)
    return dt if dt.tzinfo is not None else dt.replace(tzinfo=timezone.utc)


def count_active_leases(workspace: Path) -> int:
    common_root = resolve_common_root(workspace)
    now = datetime.now(timezone.utc)
    active = 0

    leases_dir = common_root / "continuity" / "leases"
    if leases_dir.is_dir():
        for path in leases_dir.glob("*.lease.json"):
            try:
                lease = json.loads(path.read_text(encoding="utf-8"))
                if _parse_iso(str(lease["expires_at"])) > now:
                    active += 1
            except Exception:
                continue

    active_sessions_dir = common_root / "continuity" / ".mc-local" / "active-sessions"
    if active_sessions_dir.is_dir():
        for path in active_sessions_dir.glob("*.json"):
            try:
                record = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(record, dict) or record.get("corrupt"):
                    continue
                if str(record.get("status") or "").strip() != "active":
                    continue
                hb_raw = record.get("heartbeat_at")
                if not isinstance(hb_raw, str) or not hb_raw.strip():
                    continue
                hb = _parse_iso(hb_raw.strip())
                ttl_raw = record.get("ttl_seconds", DEFAULT_SESSION_TTL_SECONDS)
                ttl = max(0, int(ttl_raw))
                if (hb + timedelta(seconds=ttl)) >= now:
                    active += 1
            except Exception:
                continue

    return active


# ---------------------------------------------------------------------------
# CLI Commands
# ---------------------------------------------------------------------------


def cmd_skeletonize(args: argparse.Namespace) -> int:
    t0 = time.perf_counter()
    filename: str | None = None
    if args.input and args.input != "-":
        in_path = Path(args.input)
        raw_bytes = in_path.read_bytes()
        filename = in_path.name
    else:
        raw_bytes = sys.stdin.buffer.read()

    raw_text = raw_bytes.decode("utf-8", errors="replace")
    redacted_text, redactions = redact_secrets(raw_text)
    redacted_bytes = redacted_text.encode("utf-8")

    byte_count = len(redacted_bytes)
    if byte_count <= args.threshold and not args.force:
        if args.json_output:
            print(
                json.dumps(
                    {
                        "skeletonized": False,
                        "bytes": byte_count,
                        "threshold": args.threshold,
                        "redacted": redactions,
                        "content": redacted_text,
                    },
                    ensure_ascii=False,
                )
            )
        else:
            sys.stdout.write(redacted_text)
        return 0

    hash16 = compute_hash16(redacted_bytes)
    workspace = Path(args.workspace)
    dest = cache_raw_dir(workspace) / f"{hash16}.dat"
    if not dest.exists():
        atomic_write_bytes(dest, redacted_bytes)

    fmt = detect_format(redacted_text, filename=filename, explicit=args.format)
    max_chars = args.max_chars
    body = build_skeleton(redacted_text, fmt, max_chars=max_chars)
    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    line_count = redacted_text.count("\n") + (1 if redacted_text and not redacted_text.endswith("\n") else 0)
    est_tok = estimate_tokens(body)
    raw_tok = estimate_tokens(redacted_text)
    ratio = round(raw_tok / max(1, est_tok), 2)

    if args.json_output:
        print(
            json.dumps(
                {
                    "skeletonized": True,
                    "hash": hash16,
                    "format": fmt,
                    "bytes": byte_count,
                    "lines": line_count,
                    "redacted": redactions,
                    "cache_rel": f"workbench/.cache/raw/{hash16}.dat",
                    "raw_est_tokens": raw_tok,
                    "skeleton_est_tokens": est_tok,
                    "compression_ratio": ratio,
                    "elapsed_ms": round(elapsed_ms, 2),
                    "skeleton": body,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
    else:
        print(
            f"[ARTIFACT_SKELETON hash={hash16} format={fmt} bytes={byte_count} "
            f"lines={line_count} redacted={redactions} cache=workbench/.cache/raw/{hash16}.dat]"
        )
        print(
            f"Hint: Use `py -3 -B scripts/artifact_slicer.py peek --hash {hash16} "
            f"(--lines START:END | --grep PATTERN | --json-path PATH)` for targeted slices."
        )
        print("---")
        print(body)
        print("---")
        print(
            f"[END_ARTIFACT_SKELETON hash={hash16} est_tokens={est_tok} "
            f"raw_est_tokens={raw_tok} ratio={ratio}x elapsed_ms={elapsed_ms:.2f}]"
        )
    return 0


def _parse_line_range(spec: str, total_lines: int) -> tuple[int, int]:
    s = spec.strip()
    if ":" not in s:
        n = int(s)
        if n < 1:
            raise ValueError("Line number must be >= 1")
        return n, min(n, total_lines)
    left, right = s.split(":", 1)
    start = int(left) if left else 1
    end = int(right) if right else total_lines
    if start < 1 or end < start:
        raise ValueError(f"Invalid line range: {spec!r}")
    return start, min(end, total_lines)


def _cap_output(lines: list[str], max_lines: int, max_bytes: int) -> tuple[str, bool]:
    truncated = False
    chosen: list[str] = []
    byte_total = 0
    for ln in lines:
        if len(chosen) >= max_lines:
            truncated = True
            break
        enc_len = len(ln.encode("utf-8")) + 1
        if byte_total + enc_len > max_bytes and chosen:
            truncated = True
            break
        chosen.append(ln)
        byte_total += enc_len
    return "\n".join(chosen), truncated


def cmd_peek(args: argparse.Namespace) -> int:
    hash16 = args.hash.strip().lower()
    if not HASH_RE.match(hash16):
        print(f"ERROR: Invalid hash {args.hash!r} (expected 16 lowercase hex chars).", file=sys.stderr)
        return 2

    target = cache_raw_dir(Path(args.workspace)) / f"{hash16}.dat"
    if not target.is_file():
        print(f"ERROR: Cached artifact not found: {target}", file=sys.stderr)
        return 1

    raw_text = target.read_text(encoding="utf-8", errors="replace")
    all_lines = raw_text.splitlines()
    total_lines = len(all_lines)

    if args.json_path:
        try:
            data = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            print(f"ERROR: Artifact {hash16} is not valid JSON: {exc}", file=sys.stderr)
            return 1
        try:
            result = eval_json_path(data, args.json_path)
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        rendered = json.dumps(result, ensure_ascii=False, indent=2)
        out, truncated = _cap_output(rendered.splitlines(), args.max_lines, args.max_bytes)
        print(out)
        if truncated:
            print(f"\n[... truncated at max_lines={args.max_lines} / max_bytes={args.max_bytes} ...]")
        return 0

    if args.grep:
        flags = re.IGNORECASE if args.ignore_case else 0
        try:
            pat = re.compile(args.grep, flags)
        except re.error as exc:
            print(f"ERROR: Invalid regex {args.grep!r}: {exc}", file=sys.stderr)
            return 2
        ctx = max(0, args.context)
        selected_indices: set[int] = set()
        for i, ln in enumerate(all_lines):
            if pat.search(ln):
                lo = max(0, i - ctx)
                hi = min(total_lines - 1, i + ctx)
                for j in range(lo, hi + 1):
                    selected_indices.add(j)
        if not selected_indices:
            print(f"[No matches for {args.grep!r} in {hash16} ({total_lines} lines)]")
            return 0
        sorted_idx = sorted(selected_indices)
        out_lines: list[str] = []
        prev = None
        for idx in sorted_idx:
            if prev is not None and idx > prev + 1:
                out_lines.append("--")
            out_lines.append(f"L{idx + 1}: {all_lines[idx]}")
            prev = idx
        out, truncated = _cap_output(out_lines, args.max_lines, args.max_bytes)
        print(out)
        if truncated:
            print(f"[... truncated at max_lines={args.max_lines} / max_bytes={args.max_bytes} ...]")
        return 0

    if args.lines:
        try:
            start, end = _parse_line_range(args.lines, total_lines)
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 2
        out_lines = [f"L{i}: {all_lines[i - 1]}" for i in range(start, end + 1)]
        out, truncated = _cap_output(out_lines, args.max_lines, args.max_bytes)
        print(out)
        if truncated:
            print(f"[... truncated at max_lines={args.max_lines} / max_bytes={args.max_bytes} ...]")
        return 0

    # Default: header + first 40 lines
    stat = target.stat()
    out_lines = [
        f"[ARTIFACT hash={hash16} bytes={stat.st_size} lines={total_lines}]",
    ]
    out_lines.extend(f"L{i + 1}: {all_lines[i]}" for i in range(min(40, total_lines)))
    if total_lines > 40:
        out_lines.append(f"[... {total_lines - 40} more lines; pass --lines or --grep ...]")
    out, _ = _cap_output(out_lines, args.max_lines, args.max_bytes)
    print(out)
    return 0


def cmd_gc(args: argparse.Namespace) -> int:
    workspace = Path(args.workspace)
    raw_dir = cache_raw_dir(workspace)
    active_leases = count_active_leases(workspace)

    if active_leases > 0 and not args.force:
        print(
            json.dumps(
                {
                    "status": "skipped",
                    "reason": "active_leases",
                    "active_leases": active_leases,
                    "deleted": 0,
                    "freed_bytes": 0,
                }
            )
        )
        return 0

    if not raw_dir.is_dir():
        print(
            json.dumps(
                {
                    "status": "ok",
                    "active_leases": active_leases,
                    "scanned": 0,
                    "deleted": 0,
                    "kept": 0,
                    "freed_bytes": 0,
                    "dry_run": args.dry_run,
                }
            )
        )
        return 0

    now = time.time()
    cutoff = now - (args.ttl_hours * 3600.0)
    tmp_cutoff = now - 3600.0  # stale staging temp files older than 1h
    scanned = 0
    deleted = 0
    kept = 0
    freed_bytes = 0

    for entry in sorted(raw_dir.iterdir()):
        if not entry.is_file():
            continue
        is_dat = entry.suffix == ".dat"
        is_tmp = entry.name.startswith(".") and entry.suffix == ".tmp"
        if not (is_dat or is_tmp):
            continue
        scanned += 1
        try:
            st = entry.stat()
        except OSError:
            continue
        entry_cutoff = cutoff if is_dat else tmp_cutoff
        if st.st_mtime < entry_cutoff:
            if not args.dry_run:
                try:
                    entry.unlink(missing_ok=True)
                except OSError:
                    kept += 1
                    continue
            deleted += 1
            freed_bytes += st.st_size
        else:
            kept += 1

    print(
        json.dumps(
            {
                "status": "ok",
                "active_leases": active_leases,
                "ttl_hours": args.ttl_hours,
                "scanned": scanned,
                "deleted": deleted,
                "kept": kept,
                "freed_bytes": freed_bytes,
                "dry_run": args.dry_run,
            }
        )
    )
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="artifact_slicer.py",
        description="Deterministic Artifact Skeletonizer & Slice Reader (CCR pattern).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_skel = sub.add_parser("skeletonize", help="Shrink >16 KB artifact to a skeleton stub + cache raw.")
    p_skel.add_argument("--input", "-i", default="-", help="Input file path (default: stdin '-').")
    p_skel.add_argument(
        "--format",
        "-f",
        choices=["auto", "json", "jsonl", "log", "markdown", "text"],
        default="auto",
        help="Input format (default: auto).",
    )
    p_skel.add_argument("--workspace", "-w", default=".", help="Active workspace root (default: cwd).")
    p_skel.add_argument(
        "--threshold",
        type=int,
        default=DEFAULT_THRESHOLD_BYTES,
        help=f"Byte threshold before skeletonizing (default: {DEFAULT_THRESHOLD_BYTES}).",
    )
    p_skel.add_argument(
        "--max-chars",
        type=int,
        default=DEFAULT_MAX_SKELETON_CHARS,
        help=f"Soft character cap for skeleton body (default: {DEFAULT_MAX_SKELETON_CHARS}).",
    )
    p_skel.add_argument("--force", action="store_true", help="Skeletonize even if <= threshold.")
    p_skel.add_argument("--json-output", action="store_true", help="Emit structured JSON envelope.")
    p_skel.set_defaults(func=cmd_skeletonize)

    p_peek = sub.add_parser("peek", help="Read targeted slices from a cached raw artifact.")
    p_peek.add_argument("--hash", required=True, help="16-char lowercase hex artifact hash.")
    p_peek.add_argument("--workspace", "-w", default=".", help="Active workspace root (default: cwd).")
    p_peek.add_argument("--lines", help="1-indexed inclusive line range (e.g. 10:40, 25:, :20, 42).")
    p_peek.add_argument("--grep", help="Regex pattern to search.")
    p_peek.add_argument("--context", "-C", type=int, default=0, help="Context lines around --grep matches.")
    p_peek.add_argument("--ignore-case", action="store_true", help="Case-insensitive --grep.")
    p_peek.add_argument("--json-path", help="JSONPath subset query (e.g. $.items[0].name, *.error).")
    p_peek.add_argument("--max-lines", type=int, default=DEFAULT_PEEK_MAX_LINES)
    p_peek.add_argument("--max-bytes", type=int, default=DEFAULT_PEEK_MAX_BYTES)
    p_peek.set_defaults(func=cmd_peek)

    p_gc = sub.add_parser("gc", help="Lease-aware TTL garbage collection for workbench/.cache/raw/.")
    p_gc.add_argument("--workspace", "-w", default=".", help="Active workspace root (default: cwd).")
    p_gc.add_argument("--ttl-hours", type=float, default=DEFAULT_TTL_HOURS)
    p_gc.add_argument("--force", action="store_true", help="Ignore active session leases.")
    p_gc.add_argument("--dry-run", action="store_true", help="Preview deletions without removing files.")
    p_gc.set_defaults(func=cmd_gc)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
