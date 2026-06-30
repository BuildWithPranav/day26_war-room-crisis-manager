from __future__ import annotations

from fastapi import FastAPI

from app.api import router
from app.config import get_settings
from app.logging import configure_logging

settings = get_settings()
configure_logging(settings.log_level)

app = FastAPI(title="AI War Room Crisis Manager", version="1.0.0")
app.include_router(router)
