"""Harness-agnostic Outbox service (009-compliant, zero config/routing.yaml)."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Protocol

from app.config import VisualizerSettings
from app.models import AdapterPayload, OutboxDispatchRequest, OutboxMessage


class HarnessAdapter(Protocol):
    name: str

    def format_payload(self, req: OutboxDispatchRequest, message_id: str) -> AdapterPayload: ...


class AntigravityAdapter:
    name = "AntigravityAdapter"

    def format_payload(self, req: OutboxDispatchRequest, message_id: str) -> AdapterPayload:
        ctx = f" [item={req.item_id}]" if req.item_id else ""
        return AdapterPayload(
            adapter="AntigravityAdapter",
            command_hint=f"antigravity enqueue --role {req.target_role}{ctx} --msg {message_id}",
        )


class HermesAdapter:
    name = "HermesAdapter"

    def format_payload(self, req: OutboxDispatchRequest, message_id: str) -> AdapterPayload:
        ctx = f" --item {req.item_id}" if req.item_id else ""
        return AdapterPayload(
            adapter="HermesAdapter",
            command_hint=f"hermes dispatch --role {req.target_role}{ctx} --id {message_id}",
        )


class CliAdapter:
    name = "CliAdapter"

    def format_payload(self, req: OutboxDispatchRequest, message_id: str) -> AdapterPayload:
        ctx = f" --item {req.item_id}" if req.item_id else ""
        return AdapterPayload(
            adapter="CliAdapter",
            command_hint=f"move-cli prompt --role {req.target_role}{ctx} --id {message_id}",
        )


ADAPTER_REGISTRY: dict[str, HarnessAdapter] = {
    "antigravity": AntigravityAdapter(),
    "hermes": HermesAdapter(),
    "cli": CliAdapter(),
}


class OutboxService:
    def __init__(self, settings: VisualizerSettings) -> None:
        self.settings = settings

    def dispatch(self, req: OutboxDispatchRequest) -> OutboxMessage:
        adapter = ADAPTER_REGISTRY[req.target_harness]
        now = datetime.now(timezone.utc)
        message_id = f"out-{uuid.uuid4().hex[:12]}"
        msg = OutboxMessage(
            message_id=message_id,
            created_at=now.strftime("%Y-%m-%dT%H:%M:%SZ"),
            target_harness=req.target_harness,
            target_role=req.target_role,
            item_id=req.item_id,
            session_id=req.session_id,
            prompt=req.prompt,
            adapter_payload=adapter.format_payload(req, message_id),
            status="queued",
        )
        self.settings.outbox_dir.mkdir(parents=True, exist_ok=True)
        stamp = now.strftime("%Y%m%dT%H%M%SZ")
        out_path = self.settings.outbox_dir / f"{stamp}_{message_id}.json"
        out_path.write_text(msg.model_dump_json(indent=2) + "\n", encoding="utf-8")
        return msg

    def list_messages(self, limit: int = 50) -> list[OutboxMessage]:
        if not self.settings.outbox_dir.is_dir():
            return []
        files = sorted(self.settings.outbox_dir.glob("*.json"), reverse=True)
        messages: list[OutboxMessage] = []
        for path in files[:limit]:
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
                messages.append(OutboxMessage(**data))
            except Exception:
                continue
        return messages
