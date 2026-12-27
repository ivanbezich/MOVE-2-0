"""Live Session & Collaboration service merging leases, heartbeats, events, and optional ConversationService."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

import httpx

from app.config import VisualizerSettings
from app.models import LiveSession

VALID_HARNESSES = {"antigravity", "hermes", "cli", "human-ivan", "other"}


def _parse_iso(ts: str) -> datetime:
    if ts.endswith("Z"):
        ts = ts[:-1] + "+00:00"
    return datetime.fromisoformat(ts)


def _normalize_harness(val: Any) -> str:
    s = str(val or "other").lower()
    return s if s in VALID_HARNESSES else "other"


def _make_session(
    *,
    session_id: str,
    harness: Any,
    actor_role: Any,
    status: str,
    source: str,
    last_seen_at: str,
    is_subagent: bool = False,
    parent_session_id: Any = None,
    active_item_id: Any = None,
    workspace_id: Any = None,
    lease_expires_at: str | None = None,
    existing: LiveSession | None = None,
    default_actor_role: str = "unknown",
) -> LiveSession:
    clamped_status = status if status in ("active", "idle", "stale", "closed") else "active"
    resolved_lease = lease_expires_at if lease_expires_at is not None else (existing.lease_expires_at if existing else None)
    return LiveSession(
        session_id=session_id,
        harness=_normalize_harness(harness),  # type: ignore[arg-type]
        actor_role=str(actor_role or default_actor_role),
        status=clamped_status,  # type: ignore[arg-type]
        is_subagent=bool(is_subagent or parent_session_id is not None),
        parent_session_id=parent_session_id,
        active_item_id=active_item_id,
        workspace_id=workspace_id,
        source=source,  # type: ignore[arg-type]
        last_seen_at=last_seen_at,
        lease_expires_at=resolved_lease,
    )


class SessionService:
    def __init__(self, settings: VisualizerSettings) -> None:
        self.settings = settings

    def _from_leases(self, merged: dict[str, LiveSession], now: datetime) -> None:
        leases_dir = self.settings.move_root / "continuity" / "leases"
        if not leases_dir.is_dir():
            return
        for path in sorted(leases_dir.glob("*.lease.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                sid = str(data.get("session_id") or "")
                if not sid:
                    continue
                expires_raw = str(data.get("expires_at") or "")
                is_active = _parse_iso(expires_raw) > now if expires_raw else False
                merged[sid] = _make_session(
                    session_id=sid,
                    harness=data.get("harness"),
                    actor_role=data.get("actor_role"),
                    status="active" if is_active else "stale",
                    is_subagent=bool(data.get("is_subagent", False)),
                    parent_session_id=data.get("parent_session_id"),
                    active_item_id=data.get("item_id"),
                    workspace_id=data.get("workspace_id"),
                    source="lease",
                    last_seen_at=str(data.get("acquired_at") or now.strftime("%Y-%m-%dT%H:%M:%SZ")),
                    lease_expires_at=expires_raw or None,
                )
            except Exception:
                continue

    def _from_heartbeats(self, merged: dict[str, LiveSession], now: datetime) -> None:
        sessions_dir = self.settings.sessions_dir
        if not sessions_dir.is_dir():
            return
        for path in sorted(sessions_dir.glob("*.json")):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                sid = str(data.get("session_id") or path.stem)
                if not sid:
                    continue
                merged[sid] = _make_session(
                    session_id=sid,
                    harness=data.get("harness"),
                    actor_role=data.get("actor_role"),
                    status=str(data.get("status") or "active"),
                    is_subagent=bool(data.get("is_subagent", False)),
                    parent_session_id=data.get("parent_session_id"),
                    active_item_id=data.get("active_item_id"),
                    workspace_id=data.get("workspace_id"),
                    source="heartbeat",
                    last_seen_at=str(data.get("last_seen_at") or now.strftime("%Y-%m-%dT%H:%M:%SZ")),
                    lease_expires_at=None if sid in merged else data.get("lease_expires_at"),
                    existing=merged.get(sid),
                )
            except Exception:
                continue

    def _from_events(self, merged: dict[str, LiveSession]) -> None:
        events_path = self.settings.move_root / "continuity" / "events.jsonl"
        if not events_path.is_file():
            return
        lines = [ln.strip() for ln in events_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        for line in reversed(lines[-50:]):
            try:
                evt = json.loads(line)
                sid = str(evt.get("session_id") or "")
                if not sid or sid in merged:
                    continue
                merged[sid] = _make_session(
                    session_id=sid,
                    harness=evt.get("harness"),
                    actor_role=evt.get("actor_role"),
                    status="idle",
                    is_subagent=bool(evt.get("is_subagent", False)),
                    parent_session_id=evt.get("parent_session_id"),
                    active_item_id=evt.get("item_id"),
                    workspace_id=evt.get("workspace_id"),
                    source="event",
                    last_seen_at=str(evt.get("timestamp") or ""),
                    lease_expires_at=None,
                )
            except Exception:
                continue

    def _from_conversation_service(self, merged: dict[str, LiveSession], now: datetime) -> None:
        url = self.settings.antigravity_conversation_service_url
        if not url:
            return
        headers: dict[str, str] = {}
        if self.settings.antigravity_conversation_token:
            headers["Authorization"] = f"Bearer {self.settings.antigravity_conversation_token}"
        try:
            resp = httpx.get(url, headers=headers, timeout=1.5)
            if resp.status_code != 200:
                return
            payload = resp.json()
            raw_list = payload.get("sessions", payload) if isinstance(payload, dict) else payload
            if not isinstance(raw_list, list):
                return
            for entry in raw_list:
                if not isinstance(entry, dict):
                    continue
                try:
                    sid = str(entry.get("session_id") or "")
                    if not sid:
                        continue
                    merged[sid] = _make_session(
                        session_id=sid,
                        harness="antigravity",
                        actor_role=entry.get("actor_role"),
                        default_actor_role="antigravity",
                        status=str(entry.get("status") or "active"),
                        is_subagent=bool(entry.get("is_subagent", False)),
                        parent_session_id=entry.get("parent_session_id"),
                        active_item_id=entry.get("active_item_id"),
                        workspace_id=entry.get("workspace_id"),
                        source="conversation_service",
                        last_seen_at=str(entry.get("last_seen_at") or now.strftime("%Y-%m-%dT%H:%M:%SZ")),
                        existing=merged.get(sid),
                    )
                except Exception:
                    continue
        except Exception:
            return

    def list_sessions(self, subagents_only: bool = False) -> list[LiveSession]:
        now = datetime.now(timezone.utc)
        merged: dict[str, LiveSession] = {}
        self._from_events(merged)
        self._from_leases(merged, now)
        self._from_heartbeats(merged, now)
        self._from_conversation_service(merged, now)

        sessions = sorted(merged.values(), key=lambda s: s.last_seen_at, reverse=True)
        if subagents_only:
            sessions = [s for s in sessions if s.is_subagent is True or s.parent_session_id is not None]
        return sessions
