from __future__ import annotations

import hashlib
import hmac
import json
from typing import Any

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status

from app.config import Settings, get_settings
from app.models import TriggerEvent
from app.orchestrator import CrisisOrchestrator
from app.repositories import ClientRepository, WarRoomRepository
from app.services.detector import CrisisDetector
from app.services.playbooks import PlaybookEngine
from app.services.slack_service import SlackWarRoomService

router = APIRouter()


def build_orchestrator(settings: Settings) -> CrisisOrchestrator:
    return CrisisOrchestrator(
        settings=settings,
        client_repository=ClientRepository(settings.data_dir),
        war_room_repository=WarRoomRepository(settings.data_dir),
        detector=CrisisDetector(settings),
        playbook_engine=PlaybookEngine(),
        slack_service=SlackWarRoomService(settings.slack_bot_token),
    )


async def get_orchestrator(settings: Settings = Depends(get_settings)) -> CrisisOrchestrator:
    return build_orchestrator(settings)


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/triggers/event")
async def ingest_event(
    event: TriggerEvent,
    orchestrator: CrisisOrchestrator = Depends(get_orchestrator),
) -> dict[str, Any]:
    record = await orchestrator.handle_event(event)
    return {"status": "war_room_created", "record": record.model_dump(mode="json")}


@router.post("/triggers/webhook")
async def ingest_webhook(
    request: Request,
    x_webhook_signature: str | None = Header(default=None, alias="X-Webhook-Signature"),
    settings: Settings = Depends(get_settings),
    orchestrator: CrisisOrchestrator = Depends(get_orchestrator),
) -> dict[str, Any]:
    body = await request.body()
    if x_webhook_signature is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Missing signature")

    expected = hmac.new(settings.webhook_shared_secret.encode(), body, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, x_webhook_signature):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid signature")

    try:
        payload = json.loads(body)
    except json.JSONDecodeError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid JSON") from exc

    event = TriggerEvent.model_validate(payload)
    record = await orchestrator.handle_event(event)
    return {"status": "war_room_created", "record": record.model_dump(mode="json")}
