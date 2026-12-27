"""Chronological Session History service (pickup.yaml + HANDOFF_S-*.md + quarantine seals)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import yaml

from .config import MvpSettings

SESSION_NUM_RE = re.compile(r"S-(\d+)", re.IGNORECASE)


def _session_sort_key(session_id: str) -> int:
    m = SESSION_NUM_RE.search(session_id)
    return int(m.group(1)) if m else -1


def _parse_handoff_meta(path: Path) -> dict[str, str]:
    meta: dict[str, str] = {}
    try:
        text = path.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return meta

    # Parse YAML frontmatter if present
    if text.startswith("---"):
        parts = text.split("---", 2)
        if len(parts) >= 3:
            try:
                fm = yaml.safe_load(parts[1]) or {}
                if isinstance(fm, dict):
                    for k in ("session_id", "topic", "harness", "anchored_sha", "created_at"):
                        if fm.get(k) is not None:
                            meta[k] = str(fm[k])
            except Exception:
                pass
            body = parts[2]
        else:
            body = text
    else:
        body = text

    for line in body.splitlines():
        s = line.strip()
        if s.startswith("- **Goal**"):
            meta["goal"] = s.split("—", 1)[-1].strip() if "—" in s else s[10:].strip(" :-")
            break
    return meta


class SessionService:
    def __init__(self, settings: MvpSettings) -> None:
        self._cfg = settings

    def list_sessions(self, limit: int = 100) -> dict[str, Any]:
        move_root = self._cfg.move_root

        # Load quarantine seals indexed by session_id
        seals_by_id: dict[str, dict[str, Any]] = {}
        q_dir = move_root / "continuity" / "quarantine"
        if q_dir.exists():
            for p in q_dir.glob("*.json"):
                try:
                    data = json.loads(p.read_text(encoding="utf-8"))
                    if isinstance(data, dict):
                        sid = str(data.get("session_id") or p.stem)
                        seals_by_id[sid] = data
                except Exception:
                    continue

        sessions: dict[str, dict[str, Any]] = {}

        # 1. Pickup index sources (authoritative session registry)
        pickup_path = move_root / "continuity" / "pickup.yaml"
        latest_session = ""
        if pickup_path.exists():
            try:
                pickup = yaml.safe_load(pickup_path.read_text(encoding="utf-8")) or {}
                if isinstance(pickup, dict):
                    latest_session = str(pickup.get("latest_session") or "")
                    sources = pickup.get("sources") or {}
                    if isinstance(sources, dict):
                        for key, rel_path in sources.items():
                            if not str(key).startswith("session-s-"):
                                continue
                            sid = "S-" + str(key).split("session-s-", 1)[1].upper()
                            rel_str = str(rel_path).replace("\\", "/")
                            full_path = move_root / rel_str
                            meta = _parse_handoff_meta(full_path) if full_path.exists() else {}
                            seal = seals_by_id.get(sid, {})
                            sessions[sid] = {
                                "session_id": sid,
                                "topic": meta.get("topic") or Path(rel_str).stem,
                                "harness": meta.get("harness") or str(seal.get("harness") or ""),
                                "anchored_sha": meta.get("anchored_sha") or str(seal.get("end_sha") or ""),
                                "created_at": meta.get("created_at") or str(seal.get("closed_at") or ""),
                                "goal": meta.get("goal") or "",
                                "handoff_path": rel_str if full_path.exists() else None,
                                "quarantine_status": str(seal.get("status") or ""),
                                "touched_count": len(seal.get("touched_paths") or []) if seal else 0,
                            }
            except Exception:
                pass

        # 2. Also include any HANDOFF_S-*.md files on disk not yet in pickup.yaml
        outputs_dir = move_root / "workbench" / "outputs"
        if outputs_dir.exists():
            for p in outputs_dir.glob("HANDOFF_S-*.md"):
                m = SESSION_NUM_RE.search(p.name)
                if not m:
                    continue
                sid = f"S-{m.group(1)}"
                if sid in sessions:
                    continue
                meta = _parse_handoff_meta(p)
                seal = seals_by_id.get(sid, {})
                rel_str = f"workbench/outputs/{p.name}"
                sessions[sid] = {
                    "session_id": sid,
                    "topic": meta.get("topic") or p.stem,
                    "harness": meta.get("harness") or str(seal.get("harness") or ""),
                    "anchored_sha": meta.get("anchored_sha") or str(seal.get("end_sha") or ""),
                    "created_at": meta.get("created_at") or str(seal.get("closed_at") or ""),
                    "goal": meta.get("goal") or "",
                    "handoff_path": rel_str,
                    "quarantine_status": str(seal.get("status") or ""),
                    "touched_count": len(seal.get("touched_paths") or []) if seal else 0,
                }

        ordered = sorted(sessions.values(), key=lambda s: _session_sort_key(str(s["session_id"])), reverse=True)
        return {
            "latest_session": latest_session,
            "total": len(ordered),
            "sessions": ordered[:limit],
        }
