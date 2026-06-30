from __future__ import annotations

from app.config import Settings
from app.models import ClientContext
from app.services.detector import CrisisDetector


def test_email_event_detects_keywords() -> None:
    settings = Settings(CHURN_KEYWORDS="legal action,cancel subscription")
    detector = CrisisDetector(settings)
    client = ClientContext(
        client_id="acme-001",
        client_name="Acme Global",
        account_manager_name="Riya",
        account_manager_email="riya@example.com",
        lead_engineer_name="Arjun",
        annual_contract_value=120000,
        monthly_recurring_revenue=10000,
        health_score=20,
        usage_tier="enterprise",
        historical_summary="Summary",
        open_incidents_last_90_days=1,
    )

    event = detector.from_email_event(
        client,
        subject="We may take legal action",
        body="If this is not fixed we will cancel subscription.",
    )

    assert "legal action" in event.detected_keywords
    assert "cancel subscription" in event.detected_keywords
