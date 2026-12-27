"""Async SSE broadcaster watching snapshot, events, leases, sessions, and outbox."""

from __future__ import annotations

import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import AsyncIterator, Callable

from app.config import VisualizerSettings


def _dir_fingerprint(directory: Path, pattern: str) -> tuple[tuple[str, int], ...]:
    if not directory.is_dir():
        return ()
    items: list[tuple[str, int]] = []
    for path in sorted(directory.glob(pattern)):
        try:
            items.append((path.name, path.stat().st_mtime_ns))
        except OSError:
            continue
    return tuple(items)


def _file_mtime(path: Path) -> int:
    try:
        return path.stat().st_mtime_ns if path.is_file() else 0
    except OSError:
        return 0


def format_sse(event: str, data: dict[str, object]) -> str:
    return f"event: {event}\ndata: {json.dumps(data, separators=(',', ':'))}\n\n"


class SseService:
    def __init__(
        self,
        settings: VisualizerSettings,
        poll_interval_s: float = 1.0,
        settings_provider: Callable[[], VisualizerSettings] | None = None,
    ) -> None:
        self._fallback_settings = settings
        self._settings_provider = settings_provider
        self.poll_interval_s = poll_interval_s

    @property
    def settings(self) -> VisualizerSettings:
        if self._settings_provider is not None:
            return self._settings_provider()
        return self._fallback_settings

    def _items_sig(self) -> tuple[tuple[str, int], ...]:
        return _dir_fingerprint(
            self.settings.move_root / "continuity" / "items", "*.yaml"
        )

    def _snapshot_sig(self) -> tuple[int, int, tuple[tuple[str, int], ...]]:
        snap = self.settings.move_root / "continuity" / "views" / "mission-control-snapshot.json"
        evts = self.settings.move_root / "continuity" / "events.jsonl"
        return (_file_mtime(snap), _file_mtime(evts), self._items_sig())

    def _sessions_sig(self) -> tuple[tuple[tuple[str, int], ...], tuple[tuple[str, int], ...]]:
        leases = self.settings.move_root / "continuity" / "leases"
        return (
            _dir_fingerprint(leases, "*.lease.json"),
            _dir_fingerprint(self.settings.sessions_dir, "*.json"),
        )

    def _outbox_sig(self) -> tuple[tuple[str, int], ...]:
        return _dir_fingerprint(self.settings.outbox_dir, "*.json")

    async def stream(self, max_ticks: int | None = None) -> AsyncIterator[str]:
        last_snap = self._snapshot_sig()
        last_sess = self._sessions_sig()
        last_outbox = self._outbox_sig()

        yield format_sse(
            "heartbeat",
            {"ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "status": "connected"},
        )

        ticks = 0
        while max_ticks is None or ticks < max_ticks:
            await asyncio.sleep(self.poll_interval_s)
            ticks += 1
            now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

            cur_snap = self._snapshot_sig()
            if cur_snap != last_snap:
                last_snap = cur_snap
                yield format_sse("snapshot_updated", {"ts": now_iso})

            cur_sess = self._sessions_sig()
            if cur_sess != last_sess:
                last_sess = cur_sess
                yield format_sse("sessions_updated", {"ts": now_iso})

            cur_outbox = self._outbox_sig()
            if cur_outbox != last_outbox:
                last_outbox = cur_outbox
                yield format_sse("outbox_updated", {"ts": now_iso})

            if ticks % 15 == 0:
                yield format_sse("heartbeat", {"ts": now_iso, "status": "alive"})
