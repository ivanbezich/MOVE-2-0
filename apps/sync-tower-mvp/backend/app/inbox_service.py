"""Read-only Unified Inbox service for Sync-Tower MVP (Slice 1: Local Tier-0).

Aggregates local tier-0-public intake channels:
  - MOVE Async AI Bus (continuity/views/ai-bus-intake-status.json + staged receipts)
  - Workbench Inbox (workbench/inbox/)

Slice-2 Oracle channels (email_bridge, whatsapp_bridge, pickup_tray) return
explicit 'unconfigured' / 'slice2_pending' placeholders without any outbound
network calls or tier-1-personal-private persistence.
"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import MvpSettings
from .outbox_service import OutboxService

ALLOWED_SUFFIXES = (".md", ".yaml", ".yml", ".json")
EXCLUDED_PARTS = {".git", "node_modules", "__pycache__", ".venv", "dist"}
MAX_DEPTH = 3


class InboxService:
    def __init__(self, settings: MvpSettings) -> None:
        self.settings = settings

    @staticmethod
    def _utc_now_iso() -> str:
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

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

    def list_workbench_inbox(self, limit: int = 50) -> dict[str, Any]:
        checked_at = self._utc_now_iso()
        inbox_dir = self.settings.move_root / "workbench" / "inbox"
        if not inbox_dir.is_dir():
            return {
                "status": "ok",
                "checked_at": checked_at,
                "total": 0,
                "items": [],
            }

        inbox_resolved = inbox_dir.resolve()
        items: list[dict[str, Any]] = []

        for p in inbox_dir.rglob("*"):
            try:
                if not p.is_file():
                    continue
                resolved = p.resolve()
                resolved.relative_to(inbox_resolved)
                rel = resolved.relative_to(inbox_resolved)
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

            items.append(
                {
                    "path": f"workbench/inbox/{rel_posix}",
                    "name": resolved.name,
                    "folder": folder,
                    "suffix": resolved.suffix.lower(),
                    "title": self._extract_title(resolved),
                    "size_bytes": int(stat.st_size),
                    "modified_ts": modified_ts,
                    "modified_at": modified_at,
                }
            )

        items.sort(key=lambda item: (-item["modified_ts"], item["path"]))
        total = len(items)
        return {
            "status": "ok",
            "checked_at": checked_at,
            "total": total,
            "items": items[:limit],
        }

    def get_inbox_state(self, limit_receipts: int = 20, limit_workbench: int = 50) -> dict[str, Any]:
        now_iso = self._utc_now_iso()
        ai_bus = OutboxService(self.settings).get_ai_bus_inbox_state(limit_receipts=limit_receipts)
        workbench_inbox = self.list_workbench_inbox(limit=limit_workbench)

        pending_remote_total = int(((ai_bus.get("pending_remote") or {}).get("total")) or 0)
        staged = ai_bus.get("staged") or {}
        needs_stamp = int(staged.get("needs_stamp") or 0)
        quarantined = int(staged.get("quarantined") or 0)
        ai_bus_attention = pending_remote_total + needs_stamp + quarantined
        workbench_count = int(workbench_inbox.get("total") or 0)

        return {
            "privacy_mode": "tier-0-local-only",
            "generated_at": now_iso,
            "summary": {
                "actionable_total": ai_bus_attention + workbench_count,
                "ai_bus_attention": ai_bus_attention,
                "workbench_count": workbench_count,
                "pickup_queued": 0,
            },
            "ai_bus": ai_bus,
            "workbench_inbox": workbench_inbox,
            "email_bridge": {
                "status": "unconfigured",
                "mode": "slice2_pending",
                "checked_at": now_iso,
                "actionable_count": 0,
                "drafts_this_hour": 0,
                "recent_summaries": [],
            },
            "whatsapp_bridge": {
                "status": "unconfigured",
                "mode": "slice2_pending",
                "checked_at": now_iso,
                "connection_state": "unconfigured",
                "stale_command_count": 0,
                "unread_routed_count": 0,
                "recent_drops_summary": [],
            },
            "pickup_tray": {
                "status": "unconfigured",
                "mode": "slice2_pending",
                "checked_at": now_iso,
                "queued_count": 0,
                "items": [],
            },
        }
