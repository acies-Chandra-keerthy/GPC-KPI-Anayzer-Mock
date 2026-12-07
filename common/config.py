"""Single source of settings. Reads .env from the repo root, then the process environment."""
import os
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ROOT / ".env", env_file_encoding="utf-8", extra="ignore")

    # Neon
    neon_owner_url: str | None = None
    app_rw_url: str | None = None
    agent_ro_url: str | None = None
    agent_rw_url: str | None = None

    # Agent bus
    pubsub_emulator_host: str | None = None
    pubsub_project_id: str = "kpi-local"

    # LLM (Phase 6)
    llm_api_key: str | None = None
    llm_large_model: str | None = None
    llm_small_model: str | None = None

    # Alerts (Phase 5B)
    alert_channel: str = "gchat"
    gchat_webhook_url: str | None = None
    console_base_url: str = "http://localhost:8000"


@lru_cache
def settings() -> Settings:
    s = Settings()
    # google-cloud-pubsub reads these from os.environ, not from our settings object.
    if s.pubsub_emulator_host:
        os.environ.setdefault("PUBSUB_EMULATOR_HOST", s.pubsub_emulator_host)
    os.environ.setdefault("PUBSUB_PROJECT_ID", s.pubsub_project_id)
    return s
