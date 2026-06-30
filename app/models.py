from __future__ import annotations

from datetime import UTC, datetime
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class TriggerSource(str, Enum):
    LOG = "log"
    NPS = "nps"
    EMAIL = "email"
    WEBHOOK = "webhook"
    CRM = "crm"


class Severity(str, Enum):
    HIGH = "high"
    CRITICAL = "critical"


class CrisisType(str, Enum):
    OUTAGE = "outage"
    CHURN_RISK = "churn_risk"
    LEGAL_RISK = "legal_risk"
    UNKNOWN = "unknown"


class ClientContext(BaseModel):
    client_id: str
    client_name: str
    account_manager_name: str
    account_manager_email: str
    account_manager_slack_user_id: str | None = None
    lead_engineer_name: str
    lead_engineer_slack_user_id: str | None = None
    annual_contract_value: float = Field(ge=0)
    monthly_recurring_revenue: float = Field(ge=0)
    health_score: int = Field(ge=0, le=100)
    usage_tier: str
    historical_summary: str
    open_incidents_last_90_days: int = Field(ge=0)


class TriggerEvent(BaseModel):
    event_id: str
    source: TriggerSource
    severity: Severity
    title: str
    description: str
    raw_payload: dict[str, Any] = Field(default_factory=dict)
    client_id: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(UTC))
    detected_keywords: list[str] = Field(default_factory=list)
    revenue_at_risk_override: float | None = Field(default=None, ge=0)


class CrisisAssessment(BaseModel):
    event: TriggerEvent
    client: ClientContext
    crisis_type: CrisisType
    confidence: float = Field(ge=0, le=1)
    root_cause_hypothesis: str
    impact_summary: str
    revenue_at_risk: float = Field(ge=0)
    urgency_reason: str
    recommended_actions: list[str]


class ActionAssignment(BaseModel):
    owner_role: str
    owner_name: str
    action_title: str
    action_body: str
    due_in_minutes: int = Field(gt=0)


class WarRoomRecord(BaseModel):
    crisis_id: str
    slack_channel_name: str
    slack_channel_id: str | None = None
    assessment: CrisisAssessment
    pinned_summary_ts: str | None = None
    assignments: list[ActionAssignment]
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
