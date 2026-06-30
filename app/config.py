from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_env: str = Field(default="development", alias="APP_ENV")
    app_name: str = Field(default="war-room-crisis-manager", alias="APP_NAME")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT")

    slack_bot_token: str = Field(default="", alias="SLACK_BOT_TOKEN")
    slack_signing_secret: str = Field(default="", alias="SLACK_SIGNING_SECRET")
    slack_account_manager_user_id: str = Field(default="", alias="SLACK_ACCOUNT_MANAGER_USER_ID")
    slack_lead_engineer_user_id: str = Field(default="", alias="SLACK_LEAD_ENGINEER_USER_ID")
    slack_ceo_user_id: str = Field(default="", alias="SLACK_CEO_USER_ID")

    webhook_shared_secret: str = Field(default="change-me", alias="WEBHOOK_SHARED_SECRET")

    enable_email_trigger: bool = Field(default=False, alias="ENABLE_EMAIL_TRIGGER")
    enable_log_trigger: bool = Field(default=True, alias="ENABLE_LOG_TRIGGER")
    enable_nps_trigger: bool = Field(default=True, alias="ENABLE_NPS_TRIGGER")
    enable_keyword_trigger: bool = Field(default=True, alias="ENABLE_KEYWORD_TRIGGER")

    risk_revenue_threshold: float = Field(default=100000, alias="RISK_REVENUE_THRESHOLD")
    churn_keywords: str = Field(
        default="legal action,cancel subscription,terminate contract,breach,refund immediately",
        alias="CHURN_KEYWORDS",
    )

    data_dir: str = Field(default="./data", alias="DATA_DIR")

    @property
    def churn_keyword_list(self) -> list[str]:
        return [item.strip().lower() for item in self.churn_keywords.split(",") if item.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
