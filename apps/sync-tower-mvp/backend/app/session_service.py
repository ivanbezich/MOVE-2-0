"""Chronological Session History service (pickup.yaml + HANDOFF_S-*.md + quarantine seals)."""

from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

import yaml

from .config import MvpSettings, get_anchored_sha

SESSION_NUM_RE = re.compile(r"S-(\d+)", re.IGNORECASE)
_STATUS_ORDER = {"active": 0, "awaiting_human": 1, "stale": 2, "closed": 3}


def _resolve_common_root(root: Path) -> Path:
    """Resolve the shared main checkout root when running inside a linked git worktree."""
    resolved = root.resolve()
    git_marker = resolved / ".git"
    if not git_marker.exists() or git_marker.is_dir():
        return resolved
    try:
        res = subprocess.run(
            ["git", "-C", str(resolved), "rev-parse", "--path-format=absolute", "--git-common-dir"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            return resolved
        common_git = Path(res.stdout.strip()).resolve()
        if common_git.name == ".git" and common_git.parent.is_dir():
            return common_git.parent
    except OSError:
        return resolved
    return resolved


def _parse_iso_utc(raw: Any) -> datetime | None:
    if not isinstance(raw, str) or not raw.strip():
        return None
    text = raw.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def _stat_sig(path: Path) -> str:
    try:
        st = path.stat()
        return f"{st.st_mtime_ns}:{st.st_size}"
    except OSError:
        return "missing"


def _load_leases_by_session(common_root: Path) -> dict[str, list[dict[str, Any]]]:
    by_session: dict[str, list[dict[str, Any]]] = {}
    leases_dir = common_root / "continuity" / "leases"
    if not leases_dir.is_dir():
        return by_session
    for p in sorted(leases_dir.glob("*.lease.json")):
        try:
            data = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, dict):
            continue
        sid = str(data.get("session_id") or "").strip()
        if not sid:
            continue
        by_session.setdefault(sid, []).append(data)
    return by_session


def _load_delegations_by_session(move_root: Path, per_session_limit: int = 20) -> dict[str, list[dict[str, Any]]]:
    by_session: dict[str, list[dict[str, Any]]] = {}
    tel_path = move_root / "workbench" / "active" / "dispatch" / "routing_telemetry.jsonl"
    if not tel_path.is_file():
        return by_session
    try:
        lines = tel_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return by_session
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except Exception:
            continue
        if not isinstance(rec, dict):
            continue
        sid = str(rec.get("session_id") or "").strip()
        if not sid:
            continue
        by_session.setdefault(sid, []).append(rec)
    for sid, items in by_session.items():
        by_session[sid] = list(reversed(items[-per_session_limit:]))
    return by_session


def _load_recent_signals(common_root: Path, limit_events: int) -> list[dict[str, Any]]:
    events_path = common_root / "continuity" / ".mc-local" / "session-events.jsonl"
    if not events_path.is_file():
        return []
    try:
        lines = events_path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return []
    parsed: list[dict[str, Any]] = []
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        try:
            rec = json.loads(line)
        except Exception:
            continue
        if isinstance(rec, dict):
            parsed.append(rec)
    if limit_events <= 0:
        return []
    return list(reversed(parsed[-limit_events:]))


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

    def live_state_signature(self) -> str:
        """Lightweight fingerprint of live session files, signal log, and delegation telemetry."""
        move_root = self._cfg.move_root
        common_root = _resolve_common_root(move_root)
        active_dir = common_root / "continuity" / ".mc-local" / "active-sessions"
        parts: list[str] = []
        if active_dir.is_dir():
            for p in sorted(active_dir.glob("*.json")):
                parts.append(f"s:{p.name}:{_stat_sig(p)}")
        else:
            parts.append("s:none")
        parts.append(f"e:{_stat_sig(common_root / 'continuity' / '.mc-local' / 'session-events.jsonl')}")
        parts.append(f"t:{_stat_sig(move_root / 'workbench' / 'active' / 'dispatch' / 'routing_telemetry.jsonl')}")
        return "|".join(parts)

    def list_live_sessions(self, limit_events: int = 40) -> dict[str, Any]:
        """Return active, awaiting_human, stale, and closed sessions with joined leases, delegations, and signals."""
        move_root = self._cfg.move_root
        common_root = _resolve_common_root(move_root)
        head_sha = get_anchored_sha(move_root)
        now = datetime.now(timezone.utc)

        leases_by_session = _load_leases_by_session(common_root)
        delegations_by_session = _load_delegations_by_session(move_root)
        recent_events = _load_recent_signals(common_root, limit_events=limit_events)

        active_dir = common_root / "continuity" / ".mc-local" / "active-sessions"
        entries: list[dict[str, Any]] = []
        if active_dir.is_dir():
            for p in sorted(active_dir.glob("*.json")):
                try:
                    raw = p.read_text(encoding="utf-8")
                    if not raw.strip():
                        raise ValueError("empty file (0-byte or whitespace)")
                    data = json.loads(raw)
                    if not isinstance(data, dict):
                        raise ValueError("session record is not a JSON object")
                except Exception as exc:
                    sid = p.stem
                    entries.append(
                        {
                            "session_id": sid,
                            "harness": "",
                            "mode": "",
                            "branch": "",
                            "start_sha": "",
                            "drift": False,
                            "handoff_ref": None,
                            "active_lead": None,
                            "active_items": [],
                            "resource_claims": [],
                            "started_at": "",
                            "heartbeat_at": "",
                            "ttl_seconds": 3600,
                            "status": "unknown",
                            "live_status": "stale",
                            "parse_error": str(exc),
                            "leases": leases_by_session.get(sid, []),
                            "delegations": delegations_by_session.get(sid, []),
                        }
                    )
                    continue

                sid = str(data.get("session_id") or p.stem).strip() or p.stem
                status = str(data.get("status") or "active").strip().lower()
                try:
                    ttl_seconds = int(data.get("ttl_seconds") or 3600)
                except (TypeError, ValueError):
                    ttl_seconds = 3600
                if ttl_seconds <= 0:
                    ttl_seconds = 3600

                heartbeat_raw = data.get("heartbeat_at") or data.get("started_at")
                heartbeat_dt = _parse_iso_utc(heartbeat_raw)

                if status == "closed":
                    live_status = "closed"
                elif status == "awaiting_human":
                    live_status = "awaiting_human"
                elif heartbeat_dt is None or now > heartbeat_dt + timedelta(seconds=ttl_seconds):
                    live_status = "stale"
                else:
                    live_status = "active"

                start_sha = str(data.get("start_sha") or "").strip()
                drift = bool(
                    start_sha
                    and head_sha
                    and head_sha != "0000000"
                    and not (head_sha.startswith(start_sha) or start_sha.startswith(head_sha))
                )

                active_items = data.get("active_items")
                resource_claims = data.get("resource_claims")
                entries.append(
                    {
                        "session_id": sid,
                        "harness": str(data.get("harness") or ""),
                        "conversation_id": data.get("conversation_id"),
                        "mode": str(data.get("mode") or ""),
                        "branch": str(data.get("branch") or ""),
                        "worktree_path": data.get("worktree_path"),
                        "start_sha": start_sha,
                        "drift": drift,
                        "handoff_ref": data.get("handoff_ref"),
                        "active_lead": data.get("active_lead"),
                        "active_items": [str(x) for x in active_items] if isinstance(active_items, list) else [],
                        "resource_claims": [str(x) for x in resource_claims] if isinstance(resource_claims, list) else [],
                        "started_at": str(data.get("started_at") or ""),
                        "heartbeat_at": str(data.get("heartbeat_at") or ""),
                        "ttl_seconds": ttl_seconds,
                        "status": status,
                        "live_status": live_status,
                        "leases": leases_by_session.get(sid, []),
                        "delegations": delegations_by_session.get(sid, []),
                    }
                )

        ordered = sorted(
            entries,
            key=lambda s: (_STATUS_ORDER.get(str(s["live_status"]), 9), -_session_sort_key(str(s["session_id"]))),
        )
        return {
            "active_count": sum(1 for s in ordered if s["live_status"] == "active"),
            "awaiting_human_count": sum(1 for s in ordered if s["live_status"] == "awaiting_human"),
            "stale_count": sum(1 for s in ordered if s["live_status"] == "stale"),
            "head_sha": head_sha,
            "sessions": ordered,
            "recent_events": recent_events,
        }
