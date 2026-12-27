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


class OutboxService:
    def __init__(self, settings: MvpSettings) -> None:
        self.settings = settings
        self.dispatch_dir: Path = settings.move_root / "workbench" / "active" / "dispatch"
        self.outbox_dir: Path = self.dispatch_dir / "outbox"

    def _build_command_hint(self, participant: dict[str, str], rel_envelope_path: str) -> str:
        if participant["quadrant"] == "Q3":
            return f"py -3 -B scripts/ai_bus.py enqueue --envelope {rel_envelope_path}"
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
                "command_hint": self._build_command_hint(participant, rel_path),
            },
            "envelope_path": rel_path,
            "status": "queued",
        }

        self.outbox_dir.mkdir(parents=True, exist_ok=True)
        out_path = self.outbox_dir / filename
        out_path.write_text(json.dumps(envelope, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        return envelope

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

    def get_outbox_state(self, limit: int = 50) -> dict[str, Any]:
        return {
            "participants": PARTICIPANTS,
            "roles": list(ALLOWED_ROLES),
            "messages": self.list_messages(limit=limit),
            "receipts": self.list_dispatch_receipts(limit=20),
        }
