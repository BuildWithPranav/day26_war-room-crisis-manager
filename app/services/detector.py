from __future__ import annotations

from uuid import uuid4

from app.config import Settings
from app.models import ClientContext, CrisisAssessment, CrisisType, Severity, TriggerEvent, TriggerSource


class CrisisDetector:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def from_log_event(self, client: ClientContext, payload: dict[str, object]) -> TriggerEvent:
        return TriggerEvent(
            event_id=str(uuid4()),
            source=TriggerSource.LOG,
            severity=Severity.CRITICAL,
            title=str(payload.get("title", "Critical outage detected")),
            description=str(payload.get("description", "Service degradation exceeded threshold")),
            raw_payload=payload,
            client_id=client.client_id,
        )

    def from_nps_event(self, client: ClientContext, payload: dict[str, object]) -> TriggerEvent:
        score = int(payload.get("score", 0))
        title = f"Critical customer sentiment drop: NPS/CSAT score {score}"
        description = str(payload.get("comment", "High-value client submitted severe negative feedback."))
        return TriggerEvent(
            event_id=str(uuid4()),
            source=TriggerSource.NPS,
            severity=Severity.HIGH if score > 2 else Severity.CRITICAL,
            title=title,
            description=description,
            raw_payload=payload,
            client_id=client.client_id,
        )

    def from_email_event(self, client: ClientContext, subject: str, body: str) -> TriggerEvent:
        lowered = f"{subject}\n{body}".lower()
        matched = [word for word in self._settings.churn_keyword_list if word in lowered]
        severity = Severity.CRITICAL if matched else Severity.HIGH
        return TriggerEvent(
            event_id=str(uuid4()),
            source=TriggerSource.EMAIL,
            severity=severity,
            title=subject,
            description=body,
            raw_payload={"subject": subject, "body": body},
            client_id=client.client_id,
            detected_keywords=matched,
        )

    def assess(self, event: TriggerEvent, client: ClientContext) -> CrisisAssessment:
        crisis_type = CrisisType.UNKNOWN
        confidence = 0.75
        root_cause = "Insufficient evidence; initial triage required."
        urgency_reason = "Potential business-critical issue detected."
        actions: list[str] = []

        if event.source is TriggerSource.LOG:
            crisis_type = CrisisType.OUTAGE
            confidence = 0.92
            root_cause = "Monitoring indicates a probable production outage or severe degradation."
            urgency_reason = "System reliability failure risks immediate customer downtime and executive escalation."
            actions = [
                "Validate blast radius using service health dashboards.",
                "Roll back the most recent infrastructure or application deploy if correlated.",
                "Prepare customer-safe ETA language within 10 minutes.",
            ]
        elif event.source is TriggerSource.NPS:
            crisis_type = CrisisType.CHURN_RISK
            confidence = 0.88
            root_cause = "Severe dissatisfaction likely tied to unresolved product, service, or trust breakdown."
            urgency_reason = "High ACV account signaled churn risk and requires immediate executive attention."
            actions = [
                "Review last 30 days of support tickets and delivery misses.",
                "Schedule a same-day recovery call with an executive sponsor.",
                "Offer a concrete remediation plan with dates and owners.",
            ]
        elif event.source is TriggerSource.EMAIL:
            crisis_type = CrisisType.LEGAL_RISK if event.detected_keywords and "legal action" in event.detected_keywords else CrisisType.CHURN_RISK
            confidence = 0.9 if event.detected_keywords else 0.7
            root_cause = "Customer communication contains high-risk churn or legal intent indicators."
            urgency_reason = "Direct customer language suggests imminent cancellation, legal escalation, or trust collapse."
            actions = [
                "Acknowledge receipt within 15 minutes with executive visibility.",
                "Assemble factual account timeline before replying substantively.",
                "Route legal-review copy if the message implies breach, liability, or formal complaint.",
            ]

        revenue_at_risk = event.revenue_at_risk_override or max(
            client.annual_contract_value,
            client.monthly_recurring_revenue * 12,
        )

        impact_summary = (
            f"Client {client.client_name} is at risk due to {crisis_type.value.replace('_', ' ')}. "
            f"Health score is {client.health_score}, open incidents in 90 days: {client.open_incidents_last_90_days}."
        )

        return CrisisAssessment(
            event=event,
            client=client,
            crisis_type=crisis_type,
            confidence=confidence,
            root_cause_hypothesis=root_cause,
            impact_summary=impact_summary,
            revenue_at_risk=revenue_at_risk,
            urgency_reason=urgency_reason,
            recommended_actions=actions,
        )
