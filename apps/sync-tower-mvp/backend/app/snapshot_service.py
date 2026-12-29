"""Snapshot loader, Dual-Deck rank enricher, and pickup state reader."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import yaml

from .config import MvpSettings, get_anchored_sha

_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

CANONICAL_LANES = ("backlog", "ready", "in-progress", "review", "blocked", "done")
AWAITING_GATE_STATUSES = {
    "AWAITING_GATE_1",
    "AWAITING_GATE_2",
    "AWAITING_GATE_3",
    "AWAITING_GATE_4",
}


class SnapshotService:
    def __init__(self, settings: MvpSettings) -> None:
        self._cfg = settings

    @property
    def snapshot_path(self) -> Path:
        return self._cfg.move_root / "continuity" / "views" / "mission-control-snapshot.json"

    def compile_snapshot(self) -> None:
        compiler = self._cfg.engine_root / "scripts" / "compile_mission_control.py"
        if not compiler.exists():
            compiler = self._cfg.move_root / "scripts" / "compile_mission_control.py"
        if not compiler.exists():
            raise FileNotFoundError(f"compile_mission_control.py not found under {self._cfg.engine_root}")
        res = subprocess.run(
            [sys.executable, "-B", str(compiler), "--root", str(self._cfg.move_root), "--format", "json"],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            raise RuntimeError(f"compile_mission_control failed: {res.stderr.strip() or res.stdout.strip()}")

    def load_raw_snapshot(self) -> dict[str, Any]:
        if not self.snapshot_path.exists():
            self.compile_snapshot()
        return json.loads(self.snapshot_path.read_text(encoding="utf-8"))

    def load_pickup(self) -> dict[str, Any]:
        pickup_path = self._cfg.move_root / "continuity" / "pickup.yaml"
        if not pickup_path.exists():
            return {}
        try:
            raw = yaml.load(pickup_path.read_text(encoding="utf-8"), Loader=_YAML_LOADER) or {}
            if not isinstance(raw, dict):
                return {}
            return {
                "current": raw.get("current"),
                "latest_session": raw.get("latest_session"),
                "last_harness": raw.get("last_harness"),
                "scope": raw.get("scope"),
                "return_point": raw.get("return_point"),
                "supersedes": raw.get("supersedes"),
                "decisions_due": raw.get("decisions_due") or [],
                "holds": raw.get("holds") or [],
            }
        except Exception:
            return {}

    def get_overview(self, active_workspace_id: str) -> dict[str, Any]:
        snap = self.load_raw_snapshot()
        pickup = self.load_pickup()

        ranking = snap.get("ranking") or {}
        ranked_queue = ranking.get("ranked_queue") or []
        rank_by_id: dict[str, dict[str, Any]] = {
            str(entry["item_id"]): entry for entry in ranked_queue if isinstance(entry, dict) and entry.get("item_id")
        }

        enriched_items: list[dict[str, Any]] = []
        lane_counts: dict[str, int] = {lane: 0 for lane in CANONICAL_LANES}

        for raw_item in snap.get("items") or []:
            if not isinstance(raw_item, dict):
                continue
            item_id = str(raw_item.get("item_id", ""))
            rank_info = rank_by_id.get(item_id)
            builder_id = raw_item.get("builder_session_id")
            reviewer_id = raw_item.get("reviewer_session_id")
            dec06_ready = bool(builder_id and reviewer_id and str(builder_id) != str(reviewer_id))
            track = str(raw_item.get("track") or "")
            deck = "ops" if track == "ops" else "command"
            gate_status = str(raw_item.get("gate_status") or "PENDING")
            awaiting_gate = bool(raw_item.get("needs_ivan")) or gate_status in AWAITING_GATE_STATUSES
            lane = str(raw_item.get("lane") or "backlog")
            if lane in lane_counts:
                lane_counts[lane] += 1

            enriched = dict(raw_item)
            enriched["deck"] = deck
            enriched["dec06_ready"] = dec06_ready
            enriched["awaiting_gate"] = awaiting_gate
            enriched["rank"] = rank_info.get("rank") if rank_info else None
            enriched["band_label"] = rank_info.get("band_label") if rank_info else None
            enriched["leverage_score"] = rank_info.get("leverage_score") if rank_info else None
            enriched["effective_priority"] = (
                rank_info.get("effective_priority") if rank_info else raw_item.get("priority")
            )
            enriched["rank_reasons"] = rank_info.get("reasons", []) if rank_info else []
            enriched_items.append(enriched)

        # Build two-deck ranked priority lists
        item_lookup = {it["item_id"]: it for it in enriched_items}
        mission_ranked: list[dict[str, Any]] = []
        ops_ranked: list[dict[str, Any]] = []
        for entry in ranked_queue:
            iid = str(entry.get("item_id", ""))
            it = item_lookup.get(iid, {})
            row = {
                "rank": entry.get("rank"),
                "item_id": iid,
                "title": entry.get("title") or it.get("title", ""),
                "lane": entry.get("lane") or it.get("lane", "backlog"),
                "phase": entry.get("phase") or it.get("phase", ""),
                "gate_status": entry.get("gate_status") or it.get("gate_status", ""),
                "band_label": entry.get("band_label", ""),
                "effective_priority": entry.get("effective_priority", ""),
                "leverage_score": entry.get("leverage_score", 0),
                "reasons": entry.get("reasons", []),
                "track": it.get("track") or "unassigned",
                "deck": it.get("deck") or "command",
                "needs_ivan": bool(it.get("needs_ivan")),
                "dec06_ready": bool(it.get("dec06_ready")),
            }
            if row["deck"] == "ops":
                ops_ranked.append(row)
            else:
                mission_ranked.append(row)

        return {
            "workspace_id": active_workspace_id,
            "move_root": str(self._cfg.move_root),
            "anchored_sha": snap.get("anchored_sha") or get_anchored_sha(self._cfg.move_root),
            "compiled_at": snap.get("compiled_at"),
            "projection_hash": snap.get("projection_hash"),
            "pickup": pickup,
            "lane_counts": lane_counts,
            "wip_limits": snap.get("wip_limits") or {},
            "wip_summary": snap.get("wip_summary") or {},
            "wip_warnings": snap.get("wip_warnings") or [],
            "track_summary": snap.get("track_summary") or {},
            "operations_glidepath": snap.get("operations_glidepath") or {},
            "active_leases": snap.get("active_leases") or [],
            "needs_ivan_queue": snap.get("needs_ivan_queue") or [],
            "quarantine_summary": snap.get("quarantine_summary") or {},
            "health_checks": snap.get("health_checks") or [],
            "sprints": snap.get("sprints") or [],
            "ranked_decks": {
                "mission_control": mission_ranked,
                "operations": ops_ranked,
            },
            "items": enriched_items,
        }
