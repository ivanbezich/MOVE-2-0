"""Fail-closed read-only Artifact, Quarantine Seal, and Event Log service."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .config import MvpSettings

ALLOWED_ROOTS = (
    "workbench",
    "docs/blueprints",
    "docs/architecture",
    "docs/reference",
    "docs/knowledge",
    "docs/operational",
    "docs/ROADMAP.md",
    "continuity/receipts",
    "apps/sync-tower-mvp",
)
ALLOWED_SUFFIXES = (".md", ".yaml", ".yml", ".json")
MAX_READ_BYTES = 512 * 1024  # 512 KB cap for safe browser rendering


class ArtifactAccessError(PermissionError):
    """Raised when a requested path violates the read-only root or suffix allowlist."""


class ArtifactService:
    def __init__(self, settings: MvpSettings) -> None:
        self._cfg = settings

    def _resolve_allowed(self, rel_path: str) -> tuple[Path, str]:
        cleaned = rel_path.replace("\\", "/").lstrip("/")
        if not cleaned or ".." in Path(cleaned).parts:
            raise ArtifactAccessError("Path traversal or empty path rejected.")

        # Determine which allowed root prefix matches
        matched_root = None
        for root_prefix in ALLOWED_ROOTS:
            if cleaned == root_prefix or cleaned.startswith(root_prefix + "/"):
                matched_root = root_prefix
                break
        if matched_root is None:
            raise ArtifactAccessError(f"Path outside allowed read-only roots: {cleaned}")

        # Prefer app_root for apps/sync-tower-mvp/* so worktree docs (MANUAL.md, PROCESS_RECORD.md) are readable
        if matched_root == "apps/sync-tower-mvp":
            sub_rel = cleaned[len("apps/sync-tower-mvp/"):] if cleaned.startswith("apps/sync-tower-mvp/") else ""
            base_dir = self._cfg.app_root.resolve()
            candidate = (base_dir / sub_rel).resolve()
        else:
            base_dir = (self._cfg.move_root / matched_root).resolve()
            sub_rel = cleaned[len(matched_root) + 1:] if cleaned.startswith(matched_root + "/") else ""
            candidate = (base_dir / sub_rel).resolve()

        # Verify resolved path stays strictly inside base_dir (blocks symlink escapes)
        try:
            candidate.relative_to(base_dir)
        except ValueError as exc:
            raise ArtifactAccessError("Resolved path escaped allowed root.") from exc

        if candidate.suffix.lower() not in ALLOWED_SUFFIXES:
            raise ArtifactAccessError(f"File suffix not in allowlist ({', '.join(ALLOWED_SUFFIXES)}).")

        if not candidate.exists() or not candidate.is_file():
            raise FileNotFoundError(f"Artifact not found: {cleaned}")

        return candidate, cleaned

    def list_artifacts(self, root_filter: str | None = None, limit: int = 200) -> list[dict[str, Any]]:
        items, _total = self.list_artifacts_with_total(root_filter=root_filter, limit=limit)
        return items

    def list_artifacts_with_total(
        self, root_filter: str | None = None, limit: int = 200
    ) -> tuple[list[dict[str, Any]], int]:
        entries: list[dict[str, Any]] = []
        cleaned_filter = root_filter.replace("\\", "/").strip("/") if root_filter else None
        if cleaned_filter and ".." in Path(cleaned_filter).parts:
            raise ArtifactAccessError("Path traversal rejected in root_filter.")

        # Support both exact allowed roots and allowed sub-prefixes (e.g., "workbench/active").
        scan_targets: list[tuple[str, Path, str, int]] = []
        for root_prefix in ALLOWED_ROOTS:
            if root_prefix == "apps/sync-tower-mvp":
                base_dir = self._cfg.app_root
                max_depth = 1
            else:
                base_dir = self._cfg.move_root / root_prefix
                max_depth = 3

            if cleaned_filter:
                if cleaned_filter == root_prefix:
                    scan_targets.append((root_prefix, base_dir, "", max_depth))
                elif cleaned_filter.startswith(root_prefix + "/"):
                    sub = cleaned_filter[len(root_prefix) + 1 :]
                    sub_dir = (base_dir / sub).resolve()
                    try:
                        sub_dir.relative_to(base_dir.resolve())
                    except ValueError as exc:
                        raise ArtifactAccessError("Resolved root_filter escaped allowed root.") from exc
                    scan_targets.append((root_prefix, sub_dir, sub, max_depth))
            else:
                scan_targets.append((root_prefix, base_dir, "", max_depth))

        for root_prefix, scan_dir, sub_prefix, max_depth in scan_targets:
            if not scan_dir.exists():
                continue

            if scan_dir.is_file():
                try:
                    stat = scan_dir.stat()
                except OSError:
                    continue
                if scan_dir.suffix.lower() not in ALLOWED_SUFFIXES:
                    continue
                rel_path = f"{root_prefix}/{sub_prefix}".rstrip("/")
                entries.append(
                    {
                        "path": rel_path,
                        "root": root_prefix,
                        "name": scan_dir.name,
                        "suffix": scan_dir.suffix.lower(),
                        "size_bytes": stat.st_size,
                        "modified_ts": stat.st_mtime,
                    }
                )
                continue

            scan_resolved = scan_dir.resolve()
            for p in scan_dir.rglob("*"):
                try:
                    if not p.is_file():
                        continue
                    p.resolve().relative_to(scan_resolved)
                    stat = p.stat()
                except (OSError, ValueError):
                    continue
                rel_to_scan = p.relative_to(scan_dir)
                depth = len(rel_to_scan.parts) + (len(Path(sub_prefix).parts) if sub_prefix else 0)
                if depth > max_depth:
                    continue
                if any(part in {"node_modules", ".venv", "__pycache__", "dist", ".git"} for part in rel_to_scan.parts):
                    continue
                if p.suffix.lower() not in ALLOWED_SUFFIXES:
                    continue
                joined = f"{sub_prefix}/{rel_to_scan.as_posix()}" if sub_prefix else rel_to_scan.as_posix()
                rel_path = f"{root_prefix}/{joined}"
                entries.append(
                    {
                        "path": rel_path,
                        "root": root_prefix,
                        "name": p.name,
                        "suffix": p.suffix.lower(),
                        "size_bytes": stat.st_size,
                        "modified_ts": stat.st_mtime,
                    }
                )

        # Sort across all matched roots BEFORE applying limit so newer files aren't starved.
        entries.sort(key=lambda e: (-e["modified_ts"], e["path"]))
        return entries[:limit], len(entries)

    def read_artifact(self, rel_path: str) -> dict[str, Any]:
        target, normalized = self._resolve_allowed(rel_path)
        size = target.stat().st_size
        truncated = size > MAX_READ_BYTES
        with target.open("rb") as fh:
            raw_bytes = fh.read(MAX_READ_BYTES)
        content = raw_bytes.decode("utf-8", errors="replace")
        return {
            "path": normalized,
            "name": target.name,
            "suffix": target.suffix.lower(),
            "size_bytes": size,
            "truncated": truncated,
            "content": content,
        }

    def list_quarantine_seals(self, limit: int = 40) -> list[dict[str, Any]]:
        q_dir = self._cfg.move_root / "continuity" / "quarantine"
        if not q_dir.exists():
            return []
        seals: list[dict[str, Any]] = []
        for p in sorted(q_dir.glob("*.json"), reverse=True):
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if not isinstance(data, dict):
                    continue
                seals.append(
                    {
                        "session_id": data.get("session_id", p.stem),
                        "status": data.get("status", "unknown"),
                        "harness": data.get("harness", ""),
                        "stream": data.get("stream", "default"),
                        "start_sha": data.get("start_sha", ""),
                        "end_sha": data.get("end_sha", ""),
                        "closed_at": data.get("closed_at") or data.get("created_at") or "",
                        "touched_count": len(data.get("touched_paths") or []),
                        "touched_paths": (data.get("touched_paths") or [])[:12],
                        "summary": data.get("summary") or data.get("topic") or "",
                    }
                )
            except Exception:
                continue
        seals.sort(key=lambda s: str(s["session_id"]), reverse=True)
        return seals[:limit]

    def list_events(self, item_id: str | None = None, limit: int = 80) -> list[dict[str, Any]]:
        events_path = self._cfg.move_root / "continuity" / "events.jsonl"
        if not events_path.exists():
            return []
        events: list[dict[str, Any]] = []
        for line in events_path.read_text(encoding="utf-8", errors="replace").splitlines():
            line = line.strip()
            if not line:
                continue
            try:
                ev = json.loads(line)
            except Exception:
                continue
            if not isinstance(ev, dict):
                continue
            if item_id and ev.get("item_id") != item_id:
                continue
            events.append(ev)
        events.reverse()
        return events[:limit]
