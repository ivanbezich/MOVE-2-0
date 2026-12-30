"""Read-only Unified Inbox service for Sync-Tower MVP (Slice 1 + Slice 2).

Aggregates:
  - MOVE Async AI Bus (continuity/views/ai-bus-intake-status.json + staged receipts)
  - Staging Inbox (staging/inbox/)
  - Ephemeral Oracle Comms Hub summaries (email_bridge, whatsapp_bridge, pickup_tray)
    fetched via COMMS_HUB_BASE_URL with 3s timeout, 15s RAM-only TTL cache, and
    two-layer PII scrubbing (zero tier-1 persistence on C:\\src\\move).
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import Request, urlopen

from .config import MvpSettings
from .outbox_service import OutboxService

ALLOWED_SUFFIXES = (".md", ".yaml", ".yml", ".json")
EXCLUDED_PARTS = {".git", "node_modules", "__pycache__", ".venv", "dist"}
MAX_DEPTH = 3
STALE_ACTIVE_DAYS = 7
_ITEM_ID_RE = re.compile(r"^OI-[a-z0-9][a-z0-9-]{1,62}$")
_VALID_TRACKS = frozenset({"sprint", "runtime", "ops"})

_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_JID_RE = re.compile(r"\b\d{5,}@(?:s\.whatsapp\.net|lid|g\.us)\b", re.IGNORECASE)
_PHONE_RE = re.compile(r"(?:\+?\d[\d\s().-]{6,}\d)")

_CACHE_TTL_SECONDS = 15.0
_CACHE_LOCK = threading.Lock()
_ORACLE_CACHE: dict[str, tuple[float, dict[str, Any]]] = {}


class OracleBridgeError(RuntimeError):
    """Raised when proxying an action to the Oracle Comms Hub fails."""

    def __init__(self, message: str, status_code: int = 503) -> None:
        super().__init__(message)
        self.status_code = status_code


class StagingMoveError(RuntimeError):
    """Raised when moving/archiving a staging/inbox item fails."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.status_code = status_code


def _scrub_pii(text: Any, max_len: int = 240) -> str:
    cleaned = _JID_RE.sub("[redacted-jid]", str(text or ""))
    cleaned = _EMAIL_RE.sub("[redacted-email]", cleaned)
    cleaned = _PHONE_RE.sub("[redacted-phone]", cleaned)
    cleaned = " ".join(cleaned.split()).strip()
    if max_len > 0 and len(cleaned) > max_len:
        return cleaned[: max_len - 1].rstrip() + "…"
    return cleaned


class InboxService:
    def __init__(self, settings: MvpSettings) -> None:
        self.settings = settings

    @staticmethod
    def _utc_now_iso() -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    @staticmethod
    def _oracle_config() -> tuple[str, dict[str, str], float]:
        base_url = os.environ.get("COMMS_HUB_BASE_URL", "").strip().rstrip("/")
        headers: dict[str, str] = {"Accept": "application/json"}
        api_token = os.environ.get("COMMS_HUB_API_TOKEN", "").strip()
        if api_token:
            headers["Authorization"] = f"Bearer {api_token}"
        cf_id = os.environ.get("COMMS_HUB_CF_CLIENT_ID", "").strip()
        cf_secret = os.environ.get("COMMS_HUB_CF_CLIENT_SECRET", "").strip()
        if cf_id and cf_secret:
            headers["CF-Access-Client-Id"] = cf_id
            headers["CF-Access-Client-Secret"] = cf_secret
        try:
            timeout_ms = int(os.environ.get("SYNC_TOWER_ORACLE_TIMEOUT_MS", "3000"))
        except ValueError:
            timeout_ms = 3000
        timeout_sec = max(0.2, min(timeout_ms / 1000.0, 15.0))
        return base_url, headers, timeout_sec

    @staticmethod
    def clear_cache() -> None:
        with _CACHE_LOCK:
            _ORACLE_CACHE.clear()

    @staticmethod
    def _extract_title(path: Path) -> str:
        if path.suffix.lower() != ".md":
            return path.stem
        try:
            with path.open("r", encoding="utf-8", errors="replace") as fh:
                for _ in range(30):
                    line = fh.readline()
                    if not line:
                        break
                    stripped = line.strip()
                    if stripped.startswith("# "):
                        heading = stripped[2:].strip()
                        if heading:
                            return heading[:140]
        except OSError:
            pass
        return path.stem

    def _list_staging_dir(
        self,
        subdir: str,
        limit: int = 50,
        *,
        include_age: bool = False,
    ) -> dict[str, Any]:
        checked_at = self._utc_now_iso()
        target_dir = self.settings.move_root / "staging" / subdir
        if not target_dir.is_dir():
            return {
                "status": "ok",
                "checked_at": checked_at,
                "total": 0,
                "items": [],
            }

        target_resolved = target_dir.resolve()
        now_ts = time.time()
        items: list[dict[str, Any]] = []

        for p in target_dir.rglob("*"):
            try:
                if p.is_symlink() or not p.is_file():
                    continue
                resolved = p.resolve()
                rel = resolved.relative_to(target_resolved)
            except (OSError, ValueError):
                continue

            if len(rel.parts) > MAX_DEPTH:
                continue
            if any(part in EXCLUDED_PARTS for part in rel.parts):
                continue
            if resolved.suffix.lower() not in ALLOWED_SUFFIXES:
                continue

            try:
                stat = resolved.stat()
            except OSError:
                continue

            rel_posix = rel.as_posix()
            folder = rel.parent.as_posix() if rel.parent != Path(".") else ""
            modified_ts = float(stat.st_mtime)
            modified_at = datetime.fromtimestamp(modified_ts, tz=timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

            entry: dict[str, Any] = {
                "path": f"staging/{subdir}/{rel_posix}",
                "name": resolved.name,
                "folder": folder,
                "suffix": resolved.suffix.lower(),
                "title": self._extract_title(resolved),
                "size_bytes": int(stat.st_size),
                "modified_ts": modified_ts,
                "modified_at": modified_at,
            }
            if include_age:
                age_days = max(0, int((now_ts - modified_ts) // 86400))
                entry["age_days"] = age_days
                entry["is_stale"] = age_days >= STALE_ACTIVE_DAYS
            items.append(entry)

        items.sort(key=lambda item: (-item["modified_ts"], item["path"]))
        total = len(items)
        return {
            "status": "ok",
            "checked_at": checked_at,
            "total": total,
            "items": items[:limit],
        }

    def list_staging_inbox(self, limit: int = 50) -> dict[str, Any]:
        return self._list_staging_dir("inbox", limit=limit, include_age=False)

    def list_staging_active(self, limit: int = 50) -> dict[str, Any]:
        return self._list_staging_dir("active", limit=limit, include_age=True)

    def _resolve_staging_source(self, rel_path: str) -> tuple[str, Path, Path, Path]:
        """Validate a staging/inbox or staging/active relative path safely."""
        normalized = str(rel_path or "").replace("\\", "/").strip()
        if normalized.startswith("staging/inbox/"):
            subdir = "inbox"
            prefix = "staging/inbox/"
        elif normalized.startswith("staging/active/"):
            subdir = "active"
            prefix = "staging/active/"
        else:
            raise StagingMoveError("path must start with 'staging/inbox/' or 'staging/active/'.", 400)

        rel_part = normalized[len(prefix) :]
        if not rel_part or ".." in Path(rel_part).parts:
            raise StagingMoveError(f"Invalid staging {subdir} relative path.", 400)

        base_dir = self.settings.move_root / "staging" / subdir
        base_resolved = base_dir.resolve()
        candidate = base_dir / rel_part

        cur = candidate
        while cur != base_dir and cur != cur.parent:
            if cur.is_symlink():
                raise StagingMoveError(f"Symlinks in staging/{subdir} cannot be moved.", 403)
            cur = cur.parent
        try:
            resolved = candidate.resolve()
            rel = resolved.relative_to(base_resolved)
        except (OSError, ValueError) as exc:
            raise StagingMoveError(f"Path escapes staging/{subdir}.", 403) from exc

        if any(part in (EXCLUDED_PARTS | {"ai-bus"}) for part in rel.parts):
            raise StagingMoveError(f"Protected or excluded staging/{subdir} path.", 403)
        if not resolved.exists() or not resolved.is_file():
            raise StagingMoveError(f"Staging {subdir} file not found: {normalized}", 404)
        if resolved.suffix.lower() not in ALLOWED_SUFFIXES:
            raise StagingMoveError(f"File type not allowed: {resolved.suffix}", 403)

        return subdir, base_resolved, resolved, rel

    def move_staging_item(
        self,
        rel_path: str,
        destination: str,
        *,
        on_conflict: str = "error",
    ) -> dict[str, Any]:
        dest = str(destination or "").strip().lower()
        if dest not in {"active", "archive"}:
            raise StagingMoveError("destination must be 'active' or 'archive'.", 400)

        conflict_mode = str(on_conflict or "error").strip().lower()
        if conflict_mode not in {"error", "rename"}:
            raise StagingMoveError("on_conflict must be 'error' or 'rename'.", 400)

        subdir, base_resolved, resolved, rel = self._resolve_staging_source(rel_path)
        if subdir == "active" and dest != "archive":
            raise StagingMoveError("Items in staging/active/ can only be archived.", 400)

        candidate = base_resolved / rel
        if dest == "active":
            dest_root = self.settings.move_root / "staging" / "active"
            dest_prefix = "staging/active"
        else:
            dest_root = self.settings.move_root / "staging" / "outputs" / "archive"
            dest_prefix = "staging/outputs/archive"

        target = dest_root / rel
        if target.exists():
            if conflict_mode == "rename":
                stem = target.stem
                suffix = target.suffix
                counter = 2
                while target.exists():
                    target = target.with_name(f"{stem}_{counter}{suffix}")
                    counter += 1
            else:
                raise StagingMoveError(
                    f"Destination already exists: {dest_prefix}/{rel.as_posix()}",
                    409,
                )

        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(resolved), str(target))

        parent = candidate.parent
        while parent != base_resolved and parent.is_dir():
            try:
                if any(parent.iterdir()):
                    break
                parent.rmdir()
            except OSError:
                break
            parent = parent.parent

        moved_to_rel = target.relative_to(dest_root).as_posix()
        return {
            "ok": True,
            "moved_from": f"staging/{subdir}/{rel.as_posix()}",
            "moved_to": f"{dest_prefix}/{moved_to_rel}",
            "destination": dest,
            "staging_inbox": self.list_staging_inbox(),
            "staging_active": self.list_staging_active(),
        }

    def promote_staging_item(
        self,
        rel_path: str,
        item_id: str,
        title: str,
        track: str = "sprint",
        *,
        summary: str | None = None,
        next_action: str | None = None,
    ) -> dict[str, Any]:
        """Promote a staging inbox/active file into a continuity/items/OI-*.yaml card via mc_intake.py."""
        clean_id = str(item_id or "").strip()
        if not _ITEM_ID_RE.match(clean_id):
            raise StagingMoveError("item_id must match '^OI-[a-z0-9][a-z0-9-]{1,62}$'.", 400)
        clean_title = " ".join(str(title or "").split()).strip()
        if not clean_title:
            raise StagingMoveError("title is required.", 400)
        clean_track = str(track or "sprint").strip().lower()
        if clean_track not in _VALID_TRACKS:
            raise StagingMoveError("track must be 'sprint', 'runtime', or 'ops'.", 400)

        subdir, _base_resolved, _resolved, rel = self._resolve_staging_source(rel_path)
        source_posix = f"staging/{subdir}/{rel.as_posix()}"

        mc_intake = self.settings.engine_root / "scripts" / "mc_intake.py"
        if not mc_intake.is_file():
            raise StagingMoveError("scripts/mc_intake.py not found in engine_root.", 500)

        summary_text = " ".join(str(summary or "").split()).strip()
        if len(summary_text) < 15:
            summary_text = f"Promoted from {source_posix}: {clean_title}."
        next_text = " ".join(str(next_action or "").split()).strip()
        if len(next_text) < 10:
            next_text = f"Review {source_posix} and scope next concrete step."

        cmd = [
            sys.executable,
            "-B",
            str(mc_intake),
            "--root",
            str(self.settings.move_root),
            "--item-id",
            clean_id,
            "--title",
            clean_title,
            "--track",
            clean_track,
            "--summary",
            summary_text,
            "--next-action",
            next_text,
            "--skip-compile",
        ]
        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=15,
                check=False,
            )
        except (subprocess.TimeoutExpired, OSError) as exc:
            raise StagingMoveError(f"mc_intake.py failed to run: {exc}", 500) from exc

        if proc.returncode != 0:
            err_msg = (proc.stderr or proc.stdout or f"exit={proc.returncode}").strip()
            lower_err = err_msg.lower()
            status_code = 409 if ("already exists" in lower_err or "fileexistserror" in lower_err) else 400
            raise StagingMoveError(f"mc_intake.py rejected promotion: {err_msg}", status_code)

        # Archive source file ONLY AFTER mc_intake.py succeeded
        move_res = self.move_staging_item(source_posix, "archive", on_conflict="rename")
        return {
            "ok": True,
            "item_id": clean_id,
            "title": clean_title,
            "track": clean_track,
            "source_note": source_posix,
            "archived_to": move_res["moved_to"],
            "staging_inbox": move_res["staging_inbox"],
            "staging_active": move_res["staging_active"],
        }

    @staticmethod
    def _empty_oracle_channels(now_iso: str, status: str = "unconfigured", error_summary: str | None = None) -> dict[str, Any]:
        return {
            "email_bridge": {
                "status": status,
                "checked_at": now_iso,
                "cached": False,
                "error_summary": error_summary,
                "last_poll_at": None,
                "actionable_count": 0,
                "drafts_this_hour": 0,
                "recent_summaries": [],
            },
            "whatsapp_bridge": {
                "status": status,
                "checked_at": now_iso,
                "cached": False,
                "error_summary": error_summary,
                "connection_state": status,
                "stale_command_count": 0,
                "unread_routed_count": 0,
                "recent_drops_summary": [],
            },
            "pickup_tray": {
                "status": status,
                "checked_at": now_iso,
                "cached": False,
                "error_summary": error_summary,
                "queued_count": 0,
                "items": [],
            },
        }

    @staticmethod
    def _sanitize_oracle_payload(raw: dict[str, Any], now_iso: str, cached: bool = False) -> dict[str, Any]:
        eb = raw.get("email_bridge") if isinstance(raw.get("email_bridge"), dict) else {}
        wb = raw.get("whatsapp_bridge") if isinstance(raw.get("whatsapp_bridge"), dict) else {}
        pt = raw.get("pickup_tray") if isinstance(raw.get("pickup_tray"), dict) else {}

        email_summaries = []
        for entry in (eb.get("recent_summaries") or [])[:30]:
            if not isinstance(entry, dict):
                continue
            email_summaries.append(
                {
                    "id": str(entry.get("id") or ""),
                    "timestamp": str(entry.get("timestamp") or ""),
                    "category": str(entry.get("category") or "fyi"),
                    "project_slug": str(entry.get("project_slug") or "unassigned"),
                    "sender_domain": _scrub_pii(entry.get("sender_domain") or "unknown", 80),
                    "subject_redacted": _scrub_pii(entry.get("subject_redacted") or "(no subject)", 140),
                    "summary": _scrub_pii(entry.get("summary") or "", 240),
                    "draft_ready": bool(entry.get("draft_ready", False)),
                    "owner_verified": bool(entry.get("owner_verified", False)),
                }
            )

        wa_drops = []
        for drop in (wb.get("recent_drops_summary") or [])[:30]:
            if not isinstance(drop, dict):
                continue
            wa_drops.append(
                {
                    "id": str(drop.get("id") or ""),
                    "timestamp": str(drop.get("timestamp") or ""),
                    "project_slug": str(drop.get("project_slug") or "unassigned"),
                    "category": str(drop.get("category") or "message"),
                    "summary": _scrub_pii(drop.get("summary") or "", 240),
                }
            )

        pickup_items = []
        for item in (pt.get("items") or [])[:50]:
            if not isinstance(item, dict):
                continue
            pickup_items.append(
                {
                    "pickup_id": str(item.get("pickup_id") or ""),
                    "source": str(item.get("source") or ""),
                    "command": str(item.get("command") or ""),
                    "project_slug": str(item.get("project_slug") or "unassigned"),
                    "title_redacted": _scrub_pii(item.get("title_redacted") or "", 120),
                    "instruction_preview": _scrub_pii(item.get("instruction_preview") or "", 240),
                    "created_at": str(item.get("created_at") or ""),
                    "status": str(item.get("status") or "queued"),
                    "claimed_by": _scrub_pii(item.get("claimed_by"), 64) if item.get("claimed_by") else None,
                    "claimed_at": item.get("claimed_at"),
                    "handled_at": item.get("handled_at"),
                    "resolution_note": _scrub_pii(item.get("resolution_note"), 240) if item.get("resolution_note") else None,
                }
            )

        return {
            "email_bridge": {
                "status": str(eb.get("status") or "ok"),
                "checked_at": now_iso,
                "cached": cached,
                "error_summary": None,
                "last_poll_at": eb.get("last_poll_at"),
                "actionable_count": int(eb.get("actionable_count") or 0),
                "drafts_this_hour": int(eb.get("drafts_this_hour") or 0),
                "recent_summaries": email_summaries,
            },
            "whatsapp_bridge": {
                "status": str(wb.get("status") or "ok"),
                "checked_at": now_iso,
                "cached": cached,
                "error_summary": None,
                "connection_state": str(wb.get("connection_state") or "unknown"),
                "stale_command_count": int(wb.get("stale_command_count") or 0),
                "unread_routed_count": int(wb.get("unread_routed_count") or 0),
                "recent_drops_summary": wa_drops,
            },
            "pickup_tray": {
                "status": str(pt.get("status") or "ok"),
                "checked_at": now_iso,
                "cached": cached,
                "error_summary": None,
                "queued_count": int(pt.get("queued_count") or 0),
                "items": pickup_items,
            },
        }

    def _fetch_oracle_channels(self, *, force_refresh: bool = False) -> dict[str, Any]:
        now_iso = self._utc_now_iso()
        base_url, headers, timeout_sec = self._oracle_config()
        if not base_url:
            return self._empty_oracle_channels(now_iso, status="unconfigured")

        now_mono = time.monotonic()
        with _CACHE_LOCK:
            cached_entry = _ORACLE_CACHE.get(base_url)
            if not force_refresh and cached_entry is not None:
                ts_mono, cached_data = cached_entry
                if (now_mono - ts_mono) < _CACHE_TTL_SECONDS:
                    return self._sanitize_oracle_payload(cached_data, now_iso, cached=True)

        req = Request(f"{base_url}/api/intake/summary?limit=25", headers=headers, method="GET")
        try:
            with urlopen(req, timeout=timeout_sec) as resp:
                raw = json.loads(resp.read().decode("utf-8"))
            if not isinstance(raw, dict):
                raise ValueError("Oracle intake summary must be a JSON object.")
            with _CACHE_LOCK:
                _ORACLE_CACHE[base_url] = (time.monotonic(), raw)
            return self._sanitize_oracle_payload(raw, now_iso, cached=False)
        except HTTPError as exc:
            if exc.code in (401, 403):
                return self._empty_oracle_channels(
                    now_iso,
                    status="auth_error",
                    error_summary=f"Oracle authentication rejected (HTTP {exc.code}).",
                )
            err_msg = f"Oracle HTTP {exc.code}"
        except (URLError, TimeoutError, OSError, ValueError, json.JSONDecodeError) as exc:
            err_msg = f"Oracle unreachable: {exc}"

        # Fall back to last RAM cache if available (degraded), else offline
        with _CACHE_LOCK:
            stale_entry = _ORACLE_CACHE.get(base_url)
        if stale_entry is not None:
            degraded = self._sanitize_oracle_payload(stale_entry[1], now_iso, cached=True)
            for key in ("email_bridge", "whatsapp_bridge", "pickup_tray"):
                degraded[key]["status"] = "degraded"
                degraded[key]["error_summary"] = err_msg
            return degraded

        return self._empty_oracle_channels(now_iso, status="offline", error_summary=err_msg)

    def transition_pickup_item(self, pickup_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        pid = str(pickup_id or "").strip()
        if not pid:
            raise ValueError("pickup_id is required.")
        base_url, headers, timeout_sec = self._oracle_config()
        if not base_url:
            raise OracleBridgeError("Oracle Comms Hub is not configured (COMMS_HUB_BASE_URL unset).", 503)

        body = json.dumps(payload or {}, ensure_ascii=False).encode("utf-8")
        req_headers = {**headers, "Content-Type": "application/json"}
        req = Request(
            f"{base_url}/api/intake/pickup/{quote(pid, safe='')}/transition",
            data=body,
            headers=req_headers,
            method="POST",
        )
        try:
            with urlopen(req, timeout=timeout_sec) as resp:
                data = json.loads(resp.read().decode("utf-8"))
        except HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")
            try:
                parsed = json.loads(err_body)
                msg = str(parsed.get("error") or f"Oracle HTTP {exc.code}")
            except Exception:
                msg = f"Oracle HTTP {exc.code}"
            raise OracleBridgeError(msg, exc.code) from exc
        except (URLError, TimeoutError, OSError, json.JSONDecodeError) as exc:
            raise OracleBridgeError(f"Oracle unreachable: {exc}", 503) from exc

        with _CACHE_LOCK:
            _ORACLE_CACHE.pop(base_url, None)
        return data

    def get_staging_summary(self) -> dict[str, int]:
        """Count files in each staging/ subfolder without reading file contents."""
        wb_dir = self.settings.move_root / "staging"
        counts: dict[str, int] = {}
        for sub in ("inbox", "active", "outputs", "memory"):
            sub_dir = wb_dir / sub
            if not sub_dir.is_dir():
                counts[sub] = 0
                continue
            try:
                counts[sub] = sum(1 for p in sub_dir.rglob("*") if p.is_file())
            except OSError:
                counts[sub] = 0
        return counts

    def get_inbox_state(
        self,
        limit_receipts: int = 20,
        limit_staging: int = 50,
        force_refresh: bool = False,
    ) -> dict[str, Any]:
        now_iso = self._utc_now_iso()
        ai_bus = OutboxService(self.settings).get_ai_bus_inbox_state(limit_receipts=limit_receipts)
        staging_inbox = self.list_staging_inbox(limit=limit_staging)
        staging_active = self.list_staging_active(limit=limit_staging)
        staging_summary = self.get_staging_summary()
        oracle = self._fetch_oracle_channels(force_refresh=force_refresh)

        pending_remote_total = int(((ai_bus.get("pending_remote") or {}).get("total")) or 0)
        staged = ai_bus.get("staged") or {}
        needs_stamp = int(staged.get("needs_stamp") or 0)
        quarantined = int(staged.get("quarantined") or 0)
        ai_bus_attention = pending_remote_total + needs_stamp + quarantined
        staging_count = int(staging_inbox.get("total") or 0)
        pickup_queued = int((oracle["pickup_tray"]).get("queued_count") or 0)
        has_oracle = oracle["pickup_tray"]["status"] not in ("unconfigured",)

        return {
            "privacy_mode": "hybrid-ephemeral" if has_oracle else "tier-0-local-only",
            "generated_at": now_iso,
            "summary": {
                "actionable_total": ai_bus_attention + staging_count + pickup_queued,
                "ai_bus_attention": ai_bus_attention,
                "staging_count": staging_count,
                "pickup_queued": pickup_queued,
            },
            "ai_bus": ai_bus,
            "staging_inbox": staging_inbox,
            "staging_active": staging_active,
            "staging_summary": staging_summary,
            "email_bridge": oracle["email_bridge"],
            "whatsapp_bridge": oracle["whatsapp_bridge"],
            "pickup_tray": oracle["pickup_tray"],
        }
