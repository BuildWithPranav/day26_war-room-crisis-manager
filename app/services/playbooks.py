from __future__ import annotations

from app.models import ActionAssignment, CrisisAssessment


class PlaybookEngine:
    def build_assignments(self, assessment: CrisisAssessment) -> list[ActionAssignment]:
        client = assessment.client
        technical_patch = self._technical_patch(assessment)
        apology_script = self._retention_script(assessment)
        executive_update = self._executive_brief(assessment)

        return [
            ActionAssignment(
                owner_role="Account Manager",
                owner_name=client.account_manager_name,
                action_title="Send high-empathy retention response",
                action_body=apology_script,
                due_in_minutes=10,
            ),
            ActionAssignment(
                owner_role="Lead Engineer",
                owner_name=client.lead_engineer_name,
                action_title="Execute technical containment and patch plan",
                action_body=technical_patch,
                due_in_minutes=15,
            ),
            ActionAssignment(
                owner_role="CEO",
                owner_name="CEO",
                action_title="Deliver executive reassurance and unblock escalation",
                action_body=executive_update,
                due_in_minutes=20,
            ),
        ]

    def _technical_patch(self, assessment: CrisisAssessment) -> str:
        if assessment.crisis_type.value == "outage":
            return (
                "1) Confirm current incident severity and affected services. "
                "2) Compare error-rate spike against the last deploy and infra changes. "
                "3) If causality is likely, roll back immediately and post status in the war room. "
                "4) Capture root cause evidence, ETA, and next validation checkpoint."
            )
        return (
            "1) Review product/account telemetry for the client's last 14 days. "
            "2) Identify broken workflow, defect, or SLA miss with strongest evidence. "
            "3) Draft remediation steps with owner and date. "
            "4) Share a concise technical recovery note for customer-facing use."
        )

    def _retention_script(self, assessment: CrisisAssessment) -> str:
        client = assessment.client
        return (
            f"Hi {client.client_name} team — I’m sorry for the disruption and the pressure this has created. "
            f"We’ve opened an executive-priority incident room and assigned engineering leadership immediately. "
            f"Right now, our working assessment is: {assessment.root_cause_hypothesis} "
            "We will send you the next update within 30 minutes with confirmed scope, remediation steps, and timing. "
            "You have my direct ownership until this is fully resolved."
        )

    def _executive_brief(self, assessment: CrisisAssessment) -> str:
        return (
            f"Revenue at risk: ${assessment.revenue_at_risk:,.0f}. "
            f"Confidence: {assessment.confidence:.0%}. "
            "Join the customer recovery thread, reinforce ownership, approve concessions if needed, "
            "and remove blockers across product, support, and engineering."
        )
