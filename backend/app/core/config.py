import logging
import secrets
from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "SpecialTech AI ERP API"
    app_version: str = "1.5.0"
    app_env: str = "development"
    app_host: str = "0.0.0.0"
    app_port: int = 8000

    # PostgreSQL 15+/17+ async connection string
    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/buildingmachinedb"
    )
    sql_echo: bool = False

    # JWT Secret — MUST be set via JWT_SECRET_KEY env var in production
    # In dev, a random key is generated once per process restart
    jwt_secret_key: str = ""
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7

    cors_origins: List[str] = Field(
        default_factory=lambda: [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:5173",
            "http://localhost:8000",
            "http://127.0.0.1:8000",
        ]
    )

    bootstrap_setup_token: str = ""
    gemini_api_key: str = ""
    local_llm_base_url: str = "http://127.0.0.1:11434/v1"
    local_llm_api_key: str = ""
    allow_local_network_probes: bool = False
    glonass_api_token: str = ""
    onec_api_secret: str = ""

    upload_dir: str = "./uploads"
    frontend_dist_dir: str = "../dist"

    @property
    def upload_path(self) -> Path:
        path = Path(self.upload_dir).resolve()
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def dist_path(self) -> Path:
        return Path(self.frontend_dist_dir).resolve()


@lru_cache
def get_settings() -> Settings:
    settings = Settings()
    if not settings.jwt_secret_key:
        if settings.app_env == "production":
            logger.warning(
                "⚠️ JWT_SECRET_KEY не задан в production! "
                "Все сессии будут сломаны при перезапуске. "
                "Установите переменную окружения JWT_SECRET_KEY."
            )
        # Генерируем ключ один раз при запуске процесса (не каждый раз при запросе)
        settings.jwt_secret_key = secrets.token_urlsafe(32)
    return settings
