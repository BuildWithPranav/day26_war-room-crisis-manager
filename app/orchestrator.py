from __future__ import annotations

from uuid import uuid4

import structlog

from app.config import Settings
from app.models import TriggerEvent, WarRoomRecord
from app.repositories import ClientRepository, WarRoomRepository
from app.services.detector import CrisisDetector
from app.services.playbooks import PlaybookEngine
from app.services.slack_service import SlackWarRoomService

logger = structlog.get_logger(__name__)


class CrisisOrchestrator:
    def __init__(
        self,
        settings: Settings,
        client_repository: ClientRepository,
        war_room_repository: WarRoomRepository,
        detector: CrisisDetector,
        playbook_engine: PlaybookEngine,
        slack_service: SlackWarRoomService,
    ) -> None:
        self._settings = settings
        self._client_repository = client_repository
        self._war_room_repository = war_room_repository
        self._detector = detector
        self._playbook_engine = playbook_engine
        self._slack_service = slack_service

    async def handle_event(self, event: TriggerEvent) -> WarRoomRecord:
        client = self._client_repository.get_client(event.client_id)
        assessment = self._detector.assess(event, client)
        assignments = self._playbook_engine.build_assignments(assessment)
        participant_ids = [
            client.account_manager_slack_user_id or self._settings.slack_account_manager_user_id,
            client.lead_engineer_slack_user_id or self._settings.slack_lead_engineer_user_id,
            self._settings.slack_ceo_user_id,
        ]
        channel_name = self._slack_service.make_channel_name(client.client_name)
        slack_result = await self._slack_service.create_war_room(
            channel_name=channel_name,
            participant_user_ids=participant_ids,
            assessment=assessment,
            assignments=assignments,
        )
        record = WarRoomRecord(
            crisis_id=str(uuid4()),
            slack_channel_name=channel_name,
            slack_channel_id=slack_result["channel"]["id"],
            assessment=assessment,
            pinned_summary_ts=slack_result["summary_ts"],
            assignments=assignments,
        )
        self._war_room_repository.save(record)
        logger.info(
            "war_room_created",
            crisis_id=record.crisis_id,
            client_id=client.client_id,
            channel_name=channel_name,
            revenue_at_risk=assessment.revenue_at_risk,
        )
        return record
