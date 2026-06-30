from __future__ import annotations

import re
from typing import Any

from slack_sdk.web.async_client import AsyncWebClient

from app.models import ActionAssignment, CrisisAssessment


class SlackWarRoomService:
    def __init__(self, bot_token: str) -> None:
        self._client = AsyncWebClient(token=bot_token) if bot_token else None

    async def create_war_room(
        self,
        channel_name: str,
        participant_user_ids: list[str],
        assessment: CrisisAssessment,
        assignments: list[ActionAssignment],
    ) -> dict[str, Any]:
        if self._client is None:
            return {
                "channel": {"id": "mock-channel", "name": channel_name},
                "summary_ts": "mock-summary-ts",
            }

        created = await self._client.conversations_create(name=channel_name, is_private=True)
        channel_id = created["channel"]["id"]

        valid_users = [user_id for user_id in participant_user_ids if user_id]
        if valid_users:
            await self._client.conversations_invite(channel=channel_id, users=",".join(valid_users))

        summary = self._build_summary(assessment)
        posted = await self._client.chat_postMessage(channel=channel_id, text=summary)
        await self._client.pins_add(channel=channel_id, timestamp=posted["ts"])

        for assignment in assignments:
            await self._client.chat_postMessage(
                channel=channel_id,
                text=(
                    f"*{assignment.owner_role} — {assignment.owner_name}*\n"
                    f"*Action:* {assignment.action_title}\n"
                    f"*Due:* {assignment.due_in_minutes} minutes\n"
                    f"{assignment.action_body}"
                ),
            )

        return {"channel": created["channel"], "summary_ts": posted["ts"]}

    @staticmethod
    def make_channel_name(client_name: str) -> str:
        slug = re.sub(r"[^a-z0-9-]+", "-", client_name.lower()).strip("-")
        return f"crisis-{slug}"[:80]

    @staticmethod
    def _build_summary(assessment: CrisisAssessment) -> str:
        return (
            f":rotating_light: *Crisis War Room Activated*\n"
            f"*Client:* {assessment.client.client_name}\n"
            f"*Type:* {assessment.crisis_type.value}\n"
            f"*Trigger:* {assessment.event.title}\n"
            f"*Root cause hypothesis:* {assessment.root_cause_hypothesis}\n"
            f"*Revenue at risk:* ${assessment.revenue_at_risk:,.0f}\n"
            f"*Historical context:* {assessment.client.historical_summary}\n"
            f"*Urgency:* {assessment.urgency_reason}\n"
            f"*Immediate recommendations:* {'; '.join(assessment.recommended_actions)}"
        )
