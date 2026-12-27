"""Sandboxed read-only Draft & git-diff service."""

from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from fastapi import HTTPException

from app.config import VisualizerSettings
from app.models import (
    DraftContentResponse,
    DraftDiffResponse,
    DraftEntry,
    QuarantineResponse,
    QuarantineSealSummary,
)

ALLOWED_ROOTS: tuple[str, ...] = (
    "workbench",
    "docs/blueprints",
    "docs/architecture",
    "docs/reference",
    "docs/knowledge",
    "continuity/receipts",
)
ALLOWED_SUFFIXES = {".md", ".yaml", ".yml", ".json"}


class DraftService:
    def __init__(self, settings: VisualizerSettings) -> None:
        self.settings = settings
        self.move_root = settings.move_root.resolve()

    def _resolve_sandboxed(self, rel_path: str) -> tuple[Path, str]:
        if not rel_path or Path(rel_path).is_absolute():
            raise HTTPException(status_code=403, detail="Path must be relative and inside allowed roots")

        candidate = (self.move_root / rel_path).resolve()
        for root_name in ALLOWED_ROOTS:
            allowed_base = (self.move_root / root_name).resolve()
            if candidate == allowed_base or candidate.is_relative_to(allowed_base):
                if candidate.suffix.lower() not in ALLOWED_SUFFIXES:
                    raise HTTPException(
                        status_code=403,
                        detail="Access denied: file suffix not allowed (permitted: .json, .md, .yaml, .yml)",
                    )
                normalized = candidate.relative_to(self.move_root).as_posix()
                return candidate, normalized

        raise HTTPException(
            status_code=403,
            detail=(
                "Access denied: path is outside workbench/, docs/blueprints/, "
                "docs/architecture/, docs/reference/, docs/knowledge/, or continuity/receipts/"
            ),
        )

    def list_drafts(self, root_filter: str | None = None) -> list[DraftEntry]:
        if root_filter and root_filter not in ALLOWED_ROOTS:
            raise HTTPException(status_code=403, detail=f"Invalid draft root: {root_filter}")

        roots_to_scan = (root_filter,) if root_filter else ALLOWED_ROOTS
        entries: list[DraftEntry] = []
        for root_name in roots_to_scan:
            base = (self.move_root / root_name).resolve()
            if not base.is_dir():
                continue
            for path in sorted(base.rglob("*")):
                if not path.is_file():
                    continue
                if path.suffix.lower() not in ALLOWED_SUFFIXES:
                    continue
                stat = path.stat()
                rel = path.relative_to(self.move_root).as_posix()
                entries.append(
                    DraftEntry(
                        path=rel,
                        root=root_name,  # type: ignore[arg-type]
                        name=path.name,
                        size_bytes=stat.st_size,
                        modified_at=datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc).strftime(
                            "%Y-%m-%dT%H:%M:%SZ"
                        ),
                    )
                )
        return entries

    def read_draft(self, rel_path: str) -> DraftContentResponse:
        resolved, normalized = self._resolve_sandboxed(rel_path)
        if not resolved.is_file():
            raise HTTPException(status_code=404, detail=f"Draft not found: {normalized}")
        content = resolved.read_text(encoding="utf-8", errors="replace")
        return DraftContentResponse(
            path=normalized,
            content=content,
            size_bytes=resolved.stat().st_size,
        )

    def get_diff(self, rel_path: str) -> DraftDiffResponse:
        resolved, normalized = self._resolve_sandboxed(rel_path)
        if not resolved.exists():
            raise HTTPException(status_code=404, detail=f"Draft not found: {normalized}")

        if not (self.move_root / ".git").exists():
            return DraftDiffResponse(path=normalized, diff="", has_changes=False)

        res = subprocess.run(
            ["git", "-C", str(self.move_root), "diff", "HEAD", "--", normalized],
            capture_output=True,
            text=True,
            check=False,
        )
        diff_text = res.stdout or ""
        return DraftDiffResponse(
            path=normalized,
            diff=diff_text,
            has_changes=bool(diff_text.strip()),
        )

    def list_quarantine(self) -> QuarantineResponse:
        quarantine_dir = (self.move_root / "continuity" / "quarantine").resolve()
        if not quarantine_dir.is_dir():
            return QuarantineResponse(pending_audit_count=0, total_seals=0, advisory=None, seals=[])

        seals: list[QuarantineSealSummary] = []
        for path in sorted(quarantine_dir.glob("*.json"), reverse=True):
            try:
                raw = json.loads(path.read_text(encoding="utf-8"))
                seals.append(QuarantineSealSummary.model_validate(raw))
            except Exception:
                continue

        pending_count = sum(1 for s in seals if s.harvest_status == "pending_audit")
        advisory = (
            f"{pending_count} quarantine seals are pending_audit; run batch cap-harvest."
            if pending_count >= 3
            else None
        )
        return QuarantineResponse(
            pending_audit_count=pending_count,
            total_seals=len(seals),
            advisory=advisory,
            seals=seals,
        )
