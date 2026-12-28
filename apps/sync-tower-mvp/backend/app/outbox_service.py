"""Harness-agnostic Outbox service for Sync-Tower v1.1.0 (Dispatch Outbox).

Implements Q2 (scripts/acp_host.py) and Q3 (scripts/ai_bus.py) dispatch envelopes
under governance/inter-agent-protocol.md:
  - Zero local A2A HTTP ports
  - Zero hardcoded model or provider names (Rule 5 / Harness-Owned Model Routing)
  - Zero direct profile/ writes or unapproved remote git pushes
  - Strictly tier-0-public for Q3 async postal (e.g., gemini-web)
"""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import MvpSettings

PARTICIPANTS: list[dict[str, str]] = [
    {
        "id": "antigravity",
        "label": "Antigravity (ACP stdio)",
        "quadrant": "Q2",
        "transport": "acp_stdio",
        "adapter": "AcpHostAdapter",
    },
    {
        "id": "hermes",
        "label": "Hermes (ACP stdio)",
        "quadrant": "Q2",
        "transport": "acp_stdio",
        "adapter": "AcpHostAdapter",
    },
    {
        "id": "codex",
        "label": "Codex (CLI exec)",
        "quadrant": "Q2",
        "transport": "cli_exec",
        "adapter": "AcpHostAdapter",
    },
    {
        "id": "gemini-web",
        "label": "Gemini Web (AI Bus Outbox)",
        "quadrant": "Q3",
        "transport": "ai_bus_async",
        "adapter": "AiBusOutboxAdapter",
    },
]

PARTICIPANT_BY_ID: dict[str, dict[str, str]] = {p["id"]: p for p in PARTICIPANTS}

ALLOWED_ROLES: tuple[str, ...] = (
    "DAVINCI",
    "SUBSYSTEM_MANAGER",
    "Builder",
    "Independent Reviewer",
    "custom",
)

ALLOWED_STATUSES: tuple[str, ...] = (
    "queued",
    "running",
    "completed",
    "failed",
    "timeout",
    "cancelled",
)


class OutboxService:
    def __init__(self, settings: MvpSettings) -> None:
        self.settings = settings
        self.dispatch_dir: Path = settings.move_root / "workbench" / "active" / "dispatch"
        self.outbox_dir: Path = self.dispatch_dir / "outbox"

    @staticmethod
    def _ps_quote(value: str) -> str:
        """Single-quote a single-line CLI argument safely for PowerShell/POSIX."""
        return "'" + value.replace("'", "''") + "'"

    def _resolve_descriptor_hint(self) -> str:
        ws_dir = self.settings.move_root / "workspaces" / "descriptors"
        if ws_dir.is_dir():
            yamls = sorted(ws_dir.glob("*.yaml"))
            if len(yamls) == 1:
                return f"workspaces/descriptors/{yamls[0].name}"
        return "workspaces/descriptors/<workspace>.yaml"

    def _build_command_hint(
        self,
        participant: dict[str, str],
        rel_envelope_path: str,
        *,
        message_id: str,
        target_role: str,
        item_id: str | None = None,
        prompt: str = "",
    ) -> str:
        if participant["quadrant"] == "Q3":
            title_src = prompt.splitlines()[0].strip() if prompt.strip() else "AI Bus task"
            title = (title_src[:60] + "...") if len(title_src) > 60 else title_src
            objective = f"Async Q3 dispatch from Sync-Tower outbox ({message_id})."
            needs_file = (
                not prompt
                or "\n" in prompt
                or "\r" in prompt
                or "$" in prompt
                or "`" in prompt
                or '"' in prompt
            )
            prompt_arg = "--prompt-file <path>" if needs_file else f"--prompt {self._ps_quote(prompt)}"
            parts = [
                "py -3 -B scripts/ai_bus.py dispatch",
                f"--workspace-descriptor {self._resolve_descriptor_hint()}",
                f"--title {self._ps_quote(title)}",
                f"--objective {self._ps_quote(objective)}",
                prompt_arg,
                f"--outbox-message-id {message_id}",
                f"--target-participant {participant['id']}",
                f"--target-role {self._ps_quote(target_role)}",
            ]
            if item_id:
                parts.append(f"--item-id {item_id}")
            return " ".join(parts)
        return f"py -3 -B scripts/acp_host.py run-envelope --envelope {rel_envelope_path}"

    def dispatch(self, payload: dict[str, Any]) -> dict[str, Any]:
        target_harness = str(payload.get("target_harness") or "").strip()
        if target_harness not in PARTICIPANT_BY_ID:
            allowed = ", ".join(PARTICIPANT_BY_ID.keys())
            raise ValueError(f"Unsupported target_harness '{target_harness}'. Choose one of: {allowed}.")

        target_role = str(payload.get("target_role") or "DAVINCI").strip()
        if target_role not in ALLOWED_ROLES:
            allowed_r = ", ".join(ALLOWED_ROLES)
            raise ValueError(f"Unsupported target_role '{target_role}'. Choose one of: {allowed_r}.")

        prompt = str(payload.get("prompt") or "").strip()
        if not prompt:
            raise ValueError("prompt is required.")
        if len(prompt) > 20000:
            raise ValueError("prompt exceeds 20000 character limit.")

        participant = PARTICIPANT_BY_ID[target_harness]
        privacy_tier = str(payload.get("privacy_tier") or "tier-0-public").strip()
        if participant["quadrant"] == "Q3" and privacy_tier != "tier-0-public":
            raise ValueError("Q3 async postal (e.g., gemini-web) only allows tier-0-public envelopes.")

        item_id_raw = payload.get("item_id")
        item_id = str(item_id_raw).strip() if item_id_raw else None
        session_id_raw = payload.get("session_id")
        session_id = str(session_id_raw).strip() if session_id_raw else None

        now = datetime.now(timezone.utc)
        message_id = f"out-{uuid.uuid4().hex[:12]}"
        stamp = now.strftime("%Y%m%dT%H%M%SZ")
        filename = f"{stamp}_{message_id}.json"
        rel_path = f"workbench/active/dispatch/outbox/{filename}"

        envelope: dict[str, Any] = {
            "schema_version": "1.1.0",
            "message_id": message_id,
            "envelope_id": message_id,
            "created_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            "target_harness": target_harness,
            "target_role": target_role,
            "quadrant": participant["quadrant"],
            "transport": participant["transport"],
            "privacy_tier": privacy_tier,
            "cwd": str(self.settings.move_root),
            "item_id": item_id,
            "session_id": session_id,
            "prompt": prompt,
            "allowed_write_globs": [],
            "headless": True,
            "adapter_payload": {
                "adapter": participant["adapter"],
                "command_hint": self._build_command_hint(
                    participant,
                    rel_path,
                    message_id=message_id,
                    target_role=target_role,
                    item_id=item_id,
                    prompt=prompt,
                ),
            },
            "envelope_path": rel_path,
            "status": "queued",
        }

        self.outbox_dir.mkdir(parents=True, exist_ok=True)
        out_path = self.outbox_dir / filename
        out_path.write_text(json.dumps(envelope, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return envelope

    def update_status(self, message_id: str, payload: dict[str, Any]) -> dict[str, Any]:
        mid = str(message_id or "").strip()
        if not mid:
            raise ValueError("message_id is required.")
        new_status = str(payload.get("status") or "").strip().lower()
        if new_status not in ALLOWED_STATUSES:
            allowed = ", ".join(ALLOWED_STATUSES)
            raise ValueError(f"Unsupported status '{new_status}'. Choose one of: {allowed}.")
        note_raw = payload.get("resolution_note")
        note = str(note_raw).strip()[:1000] if isinstance(note_raw, str) and note_raw.strip() else None
        receipt_raw = payload.get("receipt_path")
        receipt_path = str(receipt_raw).strip()[:500] if isinstance(receipt_raw, str) and receipt_raw.strip() else None

        if not self.outbox_dir.is_dir():
            raise KeyError(f"Outbox message not found: {mid}")
        for path in sorted(self.outbox_dir.glob("*.json"), reverse=True):
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError, ValueError):
                continue
            if not isinstance(data, dict):
                continue
            if data.get("message_id") == mid or data.get("envelope_id") == mid:
                updated = dict(data)
                updated["status"] = new_status
                updated["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                if note is not None:
                    updated["resolution_note"] = note
                if receipt_path is not None:
                    updated["receipt_path"] = receipt_path
                path.write_text(json.dumps(updated, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                return updated
        raise KeyError(f"Outbox message not found: {mid}")

    def list_messages(self, limit: int = 50) -> list[dict[str, Any]]:
        if not self.outbox_dir.is_dir():
            return []
        files = sorted(self.outbox_dir.glob("*.json"), reverse=True)
        messages: list[dict[str, Any]] = []
        for path in files[:limit]:
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if isinstance(data, dict):
                    messages.append(data)
            except Exception:
                continue
        return messages

    def list_dispatch_receipts(self, limit: int = 20) -> list[dict[str, Any]]:
        """Read-only status/receipt polling from workbench/active/dispatch/."""
        candidates: list[Path] = []
        for subdir in (self.dispatch_dir / "tasks", self.dispatch_dir / "receipts", self.dispatch_dir):
            if subdir.is_dir():
                candidates.extend(
                    p for p in subdir.glob("*.json")
                    if p.name not in {"model_stats.json", "quota_ledger.json"}
                )
        # Deduplicate and sort newest first
        unique = {p.resolve(): p for p in candidates}
        ordered = sorted(unique.values(), key=lambda p: p.stat().st_mtime, reverse=True)
        receipts: list[dict[str, Any]] = []
        for path in ordered[:limit]:
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                if not isinstance(data, dict):
                    continue
                receipts.append(
                    {
                        "id": data.get("envelope_id") or data.get("task_id") or data.get("message_id") or path.stem,
                        "status": data.get("status") or "unknown",
                        "target": data.get("target_harness") or data.get("provider") or data.get("scope") or "",
                        "file": path.name,
                        "updated_at": data.get("created_at") or data.get("timestamp") or "",
                    }
                )
            except Exception:
                continue
        return receipts

    @staticmethod
    def _parse_receipt_yaml(path: Path) -> dict[str, Any]:
        """Minimal dependency-free reader for INTAKE_RECEIPT.yaml scalar fields."""
        data: dict[str, Any] = {}
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            return data
        in_violations = False
        violations_count = 0
        for raw in lines:
            stripped = raw.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if in_violations:
                if stripped.startswith("- "):
                    violations_count += 1
                    continue
                in_violations = False
            if ":" not in stripped or stripped.startswith("- "):
                continue
            key, val = stripped.split(":", 1)
            key = key.strip()
            val = val.strip()
            if key == "violations":
                if val == "[]":
                    violations_count = 0
                else:
                    in_violations = True
                continue
            if (val.startswith("'") and val.endswith("'")) or (val.startswith('"') and val.endswith('"')):
                val = val[1:-1]
            data[key] = None if val in {"null", "~", ""} else val
        data["violations_count"] = violations_count
        return data

    def get_ai_bus_inbox_state(self, limit_receipts: int = 20) -> dict[str, Any]:
        """Read-only AI Bus Inbox state from continuity/views/ai-bus-intake-status.json + staged receipts."""
        status_path = self.settings.move_root / "continuity" / "views" / "ai-bus-intake-status.json"
        if not status_path.is_file():
            return {
                "status": "unconfigured",
                "checked_at": None,
                "transport": None,
                "staging_root": None,
                "pending_remote_known": False,
                "cached": False,
                "pending_remote": {"tier0": 0, "tier1": 0, "total": 0},
                "staged": {"vetted_clean": 0, "needs_stamp": 0, "quarantined": 0, "other_status": 0, "total": 0},
                "receipts": [],
            }
        try:
            snapshot = json.loads(status_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError, ValueError):
            return {
                "status": "error",
                "checked_at": None,
                "transport": None,
                "staging_root": None,
                "pending_remote_known": False,
                "cached": False,
                "pending_remote": {"tier0": 0, "tier1": 0, "total": 0},
                "staged": {"vetted_clean": 0, "needs_stamp": 0, "quarantined": 0, "other_status": 0, "total": 0},
                "receipts": [],
            }

        receipts: list[dict[str, Any]] = []
        staging_raw = snapshot.get("staging_root")
        if isinstance(staging_raw, str) and staging_raw.strip():
            staging_root = Path(staging_raw).resolve()
            allowed_roots = (
                self.settings.move_root.resolve(),
                self.settings.engine_root.resolve(),
            )
            is_allowed = any(
                staging_root == root or root in staging_root.parents
                for root in allowed_roots
            )
            if is_allowed:
                candidates: list[Path] = []
                for lane in ("tier0", "tier1"):
                    lane_dir = staging_root / lane
                    if lane_dir.is_dir():
                        candidates.extend(lane_dir.glob("*/INTAKE_RECEIPT.yaml"))
                candidates.sort(key=lambda p: p.parent.name, reverse=True)
                for receipt_path in candidates[:limit_receipts]:
                    parsed = self._parse_receipt_yaml(receipt_path)
                    if not parsed:
                        continue
                    lane_val = parsed.get("lane") or receipt_path.parent.parent.name
                    is_tier1 = str(lane_val).lower() == "tier1"
                    receipts.append(
                        {
                            "drop_id": "tier1-redacted" if is_tier1 else (parsed.get("drop_id") or receipt_path.parent.name),
                            "lane": lane_val,
                            "remote_name": "[redacted-tier1]" if is_tier1 else (parsed.get("remote_name") or receipt_path.parent.name),
                            "ingested_at": parsed.get("ingested_at") or "",
                            "vetting_status": parsed.get("vetting_status") or "unknown",
                            "approval_status": parsed.get("approval_status") or "unknown",
                            "violations_count": parsed.get("violations_count", 0),
                        }
                    )

        return {
            "status": snapshot.get("status") or "unknown",
            "checked_at": snapshot.get("checked_at"),
            "transport": snapshot.get("transport"),
            "staging_root": None,
            "pending_remote_known": bool(snapshot.get("pending_remote_known", False)),
            "cached": bool(snapshot.get("cached", False)),
            "pending_remote": snapshot.get("pending_remote") or {"tier0": 0, "tier1": 0, "total": 0},
            "staged": snapshot.get("staged") or {"vetted_clean": 0, "needs_stamp": 0, "quarantined": 0, "other_status": 0, "total": 0},
            "receipts": receipts,
        }

    def get_outbox_state(self, limit: int = 50) -> dict[str, Any]:
        return {
            "participants": PARTICIPANTS,
            "roles": list(ALLOWED_ROLES),
            "messages": self.list_messages(limit=limit),
            "receipts": self.list_dispatch_receipts(limit=20),
            "ai_bus_inbox": self.get_ai_bus_inbox_state(limit_receipts=20),
        }
