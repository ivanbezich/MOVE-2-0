"""Read-only, frontmatter-only local S.E.E.D. vault overlay for Sync-Tower MVP.

Security & Privacy Invariants:
- Strictly reads YAML frontmatter ONLY (stops at the closing '---' fence; never reads body prose).
- Strictly read-only in-memory projection (never writes to disk, snapshots, or logs item titles).
- Uses mtime-based cache invalidation so rapid `seed.py` edits/promotions reflect immediately.
- Gracefully returns `{configured: False, items: []}` when SEED_VAULT / SEED_VAULT_PATH is unset or missing.
"""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any

_CACHE: dict[str, tuple[tuple[int, int], dict[str, Any]]] = {}

_ALLOWED_KEYS = {
    "id",
    "title",
    "summary",
    "stage",
    "priority",
    "spark",
    "kind",
    "target_holon",
    "work_mode",
    "horizon",
    "roadmap_ref",
    "appetite",
    "privacy_tier",
    "resolution",
    "promoted_to",
    "updated",
}

_STAGE_RANK = {"ready": 0, "concept": 1, "brainstormed": 2, "raw": 3, "closed": 4}
_PRIORITY_RANK = {"high": 0, "medium": 1, "low": 2}


def _strip_quotes(raw: str) -> str:
    val = raw.strip()
    if len(val) >= 2 and ((val[0] == '"' and val[-1] == '"') or (val[0] == "'" and val[-1] == "'")):
        return val[1:-1]
    return val


def _read_frontmatter_only(path: Path) -> dict[str, str]:
    """Read ONLY lines between opening and closing '---' fences; never read body prose."""
    meta: dict[str, str] = {}
    with path.open("r", encoding="utf-8", errors="ignore") as fh:
        first = fh.readline()
        if first.strip() != "---":
            return meta
        for line in fh:
            if line.strip() == "---":
                break
            if ":" not in line or line[0].isspace() or line.lstrip().startswith("#"):
                continue
            key, raw_val = line.split(":", 1)
            key = key.strip()
            if key not in _ALLOWED_KEYS:
                continue
            val = re.sub(r"\s+#.*$", "", raw_val).strip()
            meta[key] = _strip_quotes(val)
    return meta


def _read_vault_mode(vault: Path) -> str:
    manifest = vault / "manifest.yaml"
    if not manifest.is_file():
        return "private-vault"
    for line in manifest.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.strip().startswith("mode:"):
            return _strip_quotes(line.split(":", 1)[1]) or "private-vault"
    return "private-vault"


def read_seed_overlay(vault_override: str | Path | None = None) -> dict[str, Any]:
    raw_path = (
        str(vault_override)
        if vault_override is not None
        else (os.environ.get("SEED_VAULT", "").strip() or os.environ.get("SEED_VAULT_PATH", "").strip())
    )
    if not raw_path:
        return {
            "configured": False,
            "vault_mode": None,
            "counts": {"raw": 0, "brainstormed": 0, "concept": 0, "ready": 0, "promoted": 0},
            "items": [],
        }

    vault = Path(raw_path).resolve()
    concepts_dir = vault / "concepts"
    if not vault.is_dir() or not concepts_dir.is_dir():
        return {
            "configured": False,
            "vault_mode": None,
            "counts": {"raw": 0, "brainstormed": 0, "concept": 0, "ready": 0, "promoted": 0},
            "items": [],
        }

    files = sorted(concepts_dir.glob("SEED-*.md"))
    max_mtime = max((f.stat().st_mtime_ns for f in files), default=0)
    sig = (len(files), max_mtime)
    cache_key = str(vault)
    cached = _CACHE.get(cache_key)
    if cached and cached[0] == sig:
        return cached[1]

    vault_mode = _read_vault_mode(vault)
    counts = {"raw": 0, "brainstormed": 0, "concept": 0, "ready": 0, "promoted": 0}
    items: list[dict[str, Any]] = []

    for md in files:
        meta = _read_frontmatter_only(md)
        cid = meta.get("id", "").strip()
        if not cid:
            continue
        stage = meta.get("stage", "raw") or "raw"
        resolution = meta.get("resolution", "")
        if stage in counts:
            counts[stage] += 1
        if stage == "closed" and resolution == "promoted":
            counts["promoted"] += 1

        items.append(
            {
                "id": cid,
                "title": meta.get("title", cid),
                "summary": meta.get("summary", ""),
                "stage": stage,
                "priority": meta.get("priority", "medium") or "medium",
                "spark": meta.get("spark", "sporadic") or "sporadic",
                "kind": meta.get("kind", ""),
                "target_holon": meta.get("target_holon", ""),
                "work_mode": meta.get("work_mode", "") or "project",
                "horizon": meta.get("horizon", ""),
                "roadmap_ref": meta.get("roadmap_ref", ""),
                "appetite": meta.get("appetite", ""),
                "privacy_tier": meta.get("privacy_tier", "tier-1-personal-private"),
                "resolution": resolution,
                "promoted_to": meta.get("promoted_to", ""),
                "updated": meta.get("updated", ""),
            }
        )

    items.sort(
        key=lambda x: (
            _STAGE_RANK.get(x["stage"], 9),
            _PRIORITY_RANK.get(x["priority"], 9),
            x["id"],
        )
    )

    payload = {
        "configured": True,
        "vault_mode": vault_mode,
        "counts": counts,
        "items": items,
    }
    _CACHE[cache_key] = (sig, payload)
    return payload
