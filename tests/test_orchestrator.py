from __future__ import annotations

from app.config import Settings
from app.models import Severity, TriggerEvent, TriggerSource
from app.orchestrator import CrisisOrchestrator
from app.repositories import ClientRepository, WarRoomRepository
from app.services.detector import CrisisDetector
from app.services.playbooks import PlaybookEngine
from app.services.slack_service import SlackWarRoomService


class StubSlackWarRoomService(SlackWarRoomService):
    def __init__(self) -> None:
        super().__init__(bot_token="")


async def test_handle_event_creates_record(tmp_path) -> None:
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    (data_dir / "clients.json").write_text(
        '{"clients": [{"client_id": "acme-001", "client_name": "Acme Global", "account_manager_name": "Riya", '
        '"account_manager_email": "riya@example.com", "account_manager_slack_user_id": "U1", '
        '"lead_engineer_name": "Arjun", "lead_engineer_slack_user_id": "U2", '
        '"annual_contract_value": 120000, "monthly_recurring_revenue": 10000, "health_score": 40, '
        '"usage_tier": "enterprise", "historical_summary": "Summary", "open_incidents_last_90_days": 2}]}'
    )

    settings = Settings(DATA_DIR=str(data_dir), SLACK_CEO_USER_ID="U3")
    orchestrator = CrisisOrchestrator(
        settings=settings,
        client_repository=ClientRepository(str(data_dir)),
        war_room_repository=WarRoomRepository(str(data_dir)),
        detector=CrisisDetector(settings),
        playbook_engine=PlaybookEngine(),
        slack_service=StubSlackWarRoomService(),
    )

    event = TriggerEvent(
        event_id="evt-1",
        source=TriggerSource.LOG,
        severity=Severity.CRITICAL,
        title="Primary API outage",
        description="5xx rate over threshold",
        client_id="acme-001",
    )

    record = await orchestrator.handle_event(event)
    assert record.slack_channel_name == "crisis-acme-global"
    assert record.assessment.revenue_at_risk == 120000
    assert len(record.assignments) == 3
